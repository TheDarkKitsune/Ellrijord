"""Build the Ellrijord UI kit assets used by game/ui_kit (reproducible, no network).

    python -B tools/build_ui_kit_assets.py           build into game/gui/ellrijord/
    python -B tools/build_ui_kit_assets.py --check   rebuild in a temp folder and compare

Inputs (read only):
  * art_source/ui_kit/PNG_2x  (the original components)
  * game/gui/menu/mainmenu_bg*.png                                          (the game's own menu art)
  * game/gui/KOMIC/*                                                        (the KOMIC style's own art)
  * art_source/menu_art/character-selection-background.png                  (the observatory, supplied by the owner)

Outputs:
  * game/gui/ellrijord/<Folder>/<name>.png  unmodified copies of the curated kit PNG_2x files
  * game/gui/ellrijord/derived/*            assets built from the kit by this script, never edited by hand
  * game/gui/ellrijord/komic/*              the KOMIC art made stretchable and completed
  * game/gui/ellrijord/classic/*            two pieces of Classic's art, darker behind the words
  * game/gui/ellrijord/assets.json          sha256 + source of every output
  * game/gui/ellrijord/PROVENANCE.md        human-readable provenance

Derived assets come in three kinds:
  * "crop"  pixel-identical pieces of a kit PNG (journal halves, tiled-period stitched frames)
  * "drawn" states the kit does not ship (card hover, focus rings, sliders, toggles, scrollbar, masks).
            They are drawn from the kit's own CSS (Original_Source/styles.css) and the board renderer's
            dial/toggle helpers. The drawing code is first checked against kit PNGs it can reproduce
            (validate()); the build stops if it drifts.
  * "blur"  pre-blurred copies of the game's own art for the backdrops of menus and credits.
"""
import argparse
import filecmp
import hashlib
import json
from pathlib import Path
import shutil
import sys
import tempfile

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
KIT = ROOT / 'art_source' / 'ui_kit'
SRC = KIT / 'PNG_2x'
MENU_ART = ROOT / 'game' / 'gui' / 'menu'
OUT = ROOT / 'game' / 'gui' / 'ellrijord'
OBSERVATORY = ROOT / 'art_source' / 'menu_art' / 'character-selection-background.png'
SS = 8  # supersampling factor for drawn assets

# Kit files copied unchanged (PNG_2x; the game draws them with oversample=2).
CURATED = {
    'Nine_Slice': ['button_hover', 'button_normal', 'button_primary', 'card', 'choice', 'hint', 'plain', 'stitched'],
    'Buttons': ['disabled', 'focus', 'hover', 'icon_normal', 'normal', 'pressed', 'primary', 'primary_disabled',
                'primary_hover', 'small'],
    'Tabs': ['normal', 'selected'],
    'Panels': ['journal', 'plain', 'stitched'],
    'Menus': ['binding_listening', 'checkbox_checked', 'checkbox_unchecked', 'select', 'stat_card'],
    'Dialogue': ['choice_hover', 'choice_normal', 'choice_number', 'choice_selected', 'dialogue_box', 'history',
                 'nameplate', 'speech_bubble'],
    'Journal': ['hint', 'memory_found', 'memory_locked', 'plush_found', 'plush_missing', 'quest_pinned',
                'quest_progress', 'quest_progress_fill', 'quest_state_done', 'quest_state_empty',
                'quest_state_locked', 'sticker_found', 'sticker_locked'],
    'Notifications': ['collect', 'default', 'memory', 'task', 'warn'],
    'Loading': ['bar', 'bar_fill'],
    'Interaction': ['keyboard_key', 'keyboard_key_wide'],
    'Collectibles': ['dot_collected', 'dot_empty'],
    'Map': ['house_blank', 'player_marker'],
    'Icons': None,  # every icon
}

# Palette (Style_Guide/palette.json and styles.css).
C = dict(
    paper=(255, 250, 244), paper2=(253, 241, 234), line=(236, 211, 203), line_strong=(223, 185, 174),
    rose=(196, 86, 122), rose_deep=(163, 63, 98), pink=(242, 184, 198), pink2=(247, 211, 220),
    white=(255, 255, 255), cocoa=(74, 54, 49),
    # board renderer (UI_Review_Archive/20-your-design-kit/design_pass2/build.cjs) dial() and toggle()
    dial_track=(245, 225, 220), dial_fill=(220, 136, 163), dial_knob=(233, 157, 178),
    toggle_on=(223, 137, 164), toggle_off=(227, 210, 201), toggle_line=(214, 182, 171),
    # B2.1: the edge of a control the player can use (button, field, track, switch), at least 3:1 on paper,
    # paper-2 and white. Decorative lines keep the kit's line and line-strong.
    control=(169, 128, 117),
    # B3: the edge of the story nameplate and portrait ring
    gold=(232, 194, 122),
    # Phase C: the gold of the focus ring, and the pale pink of the safe answer in a prompt (the owner's designs)
    focus=(212, 168, 80), soft=(250, 224, 232),
)

# High contrast (B2.1): dark edges on light surfaces; dark rose for "chosen"; gold for the outer focus ring,
# which has to show on the plum backdrop as well. Mirrored by EUI_HC_* in game/ui_kit/eui_tokens.rpy.
HC = dict(
    ink=(42, 26, 23), accent=(122, 36, 70), accent_dark=(84, 20, 46), tint=(247, 211, 220), gold=(255, 215, 106),
    soft=(110, 75, 68), off_fill=(239, 232, 226), off_line=(140, 119, 112), night=(18, 12, 28),
)

BOARD = 4.0 / 3.0  # the boards use a 1440x810 grid; the game canvas is 1920x1080
KOMIC_FADE = 150              # rows of the gradient above KOMIC's window (EUI_KOMIC_FADE in eui_dialogue.rpy)
CLASSIC_CURVE = 100           # rows of Classic's window that don't stretch (EUI_CLASSIC_CURVE)
NIGHT = (23, 17, 28)          # the dark of Classic's and KOMIC's windows, and the pink of their names (EUI_NAME_PINK)
NAME_PINK = (247, 178, 208)
TWO_X = 2.0        # everything below is drawn in PNG_2x pixels


# --------------------------------------------------------------------------- drawing helpers

def mask(size, box, radius):
    """Anti-aliased coverage of a rounded rectangle. box=(x0, y0, x1, y1) in pixels, may be fractional."""
    w, h = size
    im = Image.new('L', (w * SS, h * SS), 0)
    x0, y0, x1, y1 = [round(v * SS) for v in box]
    r = max(0, round(radius * SS))
    r = min(r, (x1 - x0) // 2, (y1 - y0) // 2)
    ImageDraw.Draw(im).rounded_rectangle((x0, y0, x1 - 1, y1 - 1), radius=r, fill=255)
    return im.reduce(SS)


def paint(canvas, coverage, rgb, alpha=1.0):
    layer = Image.new('RGBA', canvas.size, tuple(rgb) + (0,))
    layer.putalpha(coverage.point(lambda v: round(v * alpha)))
    canvas.alpha_composite(layer)
    return canvas


def box_shape(size, box, radius, fill, border=None, width=0.0, alpha=1.0):
    """A CSS box: border (width) drawn under a fill inset by width, as browsers paint it."""
    canvas = Image.new('RGBA', size, (0, 0, 0, 0))
    if border is not None and width > 0:
        paint(canvas, mask(size, box, radius), border)
        x0, y0, x1, y1 = box
        paint(canvas, mask(size, (x0 + width, y0 + width, x1 - width, y1 - width), max(0.0, radius - width)), fill)
    else:
        paint(canvas, mask(size, box, radius), fill)
    if alpha < 1.0:
        canvas.putalpha(canvas.getchannel('A').point(lambda v: round(v * alpha)))
    return canvas


def ring(size, box, radius, offset, width, rgb):
    """CSS outline: `width` px wide, `offset` px outside box, following its corner radius."""
    x0, y0, x1, y1 = box
    outer = mask(size, (x0 - offset - width, y0 - offset - width, x1 + offset + width, y1 + offset + width),
                 radius + offset + width)
    inner = mask(size, (x0 - offset, y0 - offset, x1 + offset, y1 + offset), radius + offset)
    canvas = Image.new('RGBA', size, (0, 0, 0, 0))
    return paint(canvas, ImageChops.subtract(outer, inner), rgb)


def app_sign(name):
    """The sign of an app on the PC (Stage 3), drawn here in the kit's colours after the owner's desktop designs: 96px at 1x."""
    k, n = 8, 192
    im = Image.new('RGBA', (n * k, n * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    def box(x0, y0, x1, y1, r, fill, line=None, width=0):
        d.rounded_rectangle([v * k for v in (x0, y0, x1, y1)], radius=r * k, fill=fill, outline=line, width=width * k)

    def dot(x, y, r, fill):
        d.ellipse([v * k for v in (x - r, y - r, x + r, y + r)], fill=fill)

    def shape(points, fill):
        d.polygon([(x * k, y * k) for x, y in points], fill=fill)

    white, rose, pink = (255, 253, 250), (222, 118, 146), (246, 184, 199)
    if name == 'bulletin':
        box(20, 34, 172, 168, 20, (244, 206, 112), (226, 178, 74), 5)
        box(40, 54, 152, 148, 8, (255, 247, 220))
        for y, x in ((78, 132), (98, 132), (118, 108)):
            box(60, y, x, y + 8, 4, (226, 178, 74))
        dot(96, 34, 15, rose)
        dot(92, 30, 5, (250, 205, 216))
    elif name == 'routine':
        box(20, 34, 172, 170, 20, (253, 226, 232), rose, 5)
        box(20, 34, 172, 82, 20, rose)
        box(20, 62, 172, 82, 0, rose)
        for x in (58, 134):
            box(x - 6, 18, x + 6, 50, 6, (190, 86, 116))
        for y in (96, 120, 144):
            for x in (42, 74, 106, 138):
                if (x, y) != (138, 144):
                    box(x, y, x + 16, y + 14, 4, white if (x + y) % 3 else pink)
        d.line([(v[0] * k, v[1] * k) for v in ((118, 142), (134, 158), (164, 122))], fill=(163, 63, 98), width=11 * k, joint='curve')
        for x, y in ((118, 142), (134, 158), (164, 122)):
            dot(x, y, 5.4, (163, 63, 98))
    elif name == 'journal':
        box(32, 20, 164, 168, 16, (139, 184, 224), (94, 146, 194), 5)
        box(32, 20, 56, 168, 12, (94, 146, 194))
        box(46, 150, 160, 164, 6, (255, 250, 244))
        shape(((74, 146), (98, 146), (98, 184), (86, 173), (74, 184)), rose)
        c, r = (110, 82), 34
        shape([(c[0] + (r if i % 2 == 0 else r * 0.36) * np.sin(i * np.pi / 4), c[1] - (r if i % 2 == 0 else r * 0.36) * np.cos(i * np.pi / 4)) for i in range(8)], (250, 218, 132))
    elif name == 'minigames':
        body, edge = (186, 166, 222), (146, 122, 192)
        for grow, fill in ((5, edge), (0, body)):
            box(28 - grow, 52 - grow, 164 + grow, 122 + grow, 35 + grow, fill)
            for (x0, y0), (x1, y1) in (((54, 92), (37, 142)), ((138, 92), (155, 142))):
                for i in range(41):     # a grip: a thick line that gets thinner
                    t = i / 40
                    dot(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, 28 - 9 * t + grow, fill)
        box(48, 84, 84, 96, 4, (250, 218, 132))
        box(60, 72, 72, 108, 4, (250, 218, 132))
        for x, y, fill in ((126, 74, pink), (126, 104, white), (111, 89, white), (141, 89, pink)):
            dot(x, y, 7, fill)
    elif name == 'personalise':
        box(18, 30, 174, 164, 18, (255, 250, 244), (223, 185, 174), 5)
        box(32, 44, 160, 150, 8, (174, 216, 240))
        dot(126, 72, 13, (252, 220, 130))
        shape(((32, 150), (32, 124), (74, 84), (112, 124), (112, 150)), (132, 196, 160))
        shape(((78, 150), (124, 108), (160, 138), (160, 150)), (102, 172, 136))
    elif name == 'power':
        d.arc([v * k for v in (40, 44, 152, 156)], -52, 232, fill=rose, width=16 * k)
        box(88, 28, 104, 96, 8, rose)
    return im.resize((n, n), Image.LANCZOS)


HOTSPOT = (255, 230, 156)


def hotspot_shape(size, box, radius, line, width, fill):
    """An outline with a faint field of the same colour inside it."""
    canvas = paint(Image.new('RGBA', size, (0, 0, 0, 0)), mask(size, box, radius), line, fill)
    return over(canvas, ring(size, box, radius, -width, width, line))


def target_shape(size, box, radius):
    """A gold line outside a box with a soft light around it (CSS outline and box-shadow); the box itself stays clear."""
    x0, y0, x1, y1 = box
    wide = mask(size, (x0 - 34, y0 - 34, x1 + 34, y1 + 34), radius + 34).filter(ImageFilter.GaussianBlur(18))
    light = ImageChops.subtract(wide, mask(size, box, radius))
    canvas = paint(Image.new('RGBA', size, (0, 0, 0, 0)), light, HOTSPOT, 0.85)
    return over(canvas, ring(size, box, radius, 12, 10, HOTSPOT))


def focus_ring(size, box, radius):
    """Keyboard and controller focus, as in the owner's designs (Phase C): the control's edge turns rose and a gold ring
    stands just outside it. The rose edge is the part that reads on paper, the gold one the part that reads on plum."""
    return over(ring(size, box, radius, 3, 6, C['focus']), ring(size, box, radius, -4, 4, C['rose_deep']))


def circle(size, centre, r, fill, border=None, width=0.0):
    cx, cy = centre
    return box_shape(size, (cx - r, cy - r, cx + r, cy + r), r, fill, border, width)


def over(*layers):
    out = Image.new('RGBA', layers[0].size, (0, 0, 0, 0))
    for layer in layers:
        out.alpha_composite(layer)
    return out


def recolour(im, old, new, fill):
    """`im` with its `old` edge colour replaced by `new`. Pixels between `old` and `fill` (anti-aliasing) keep their
    share of each; shadows and anything else that isn't on that line are left alone."""
    a = np.asarray(im).astype(float)
    old, new, fill = (np.array(c, dtype=float) for c in (old, new, fill))
    span = old - fill
    t = ((a[..., :3] - fill) @ span) / (span @ span)
    off = np.abs(a[..., :3] - (fill + t[..., None] * span)).max(axis=-1)
    hit = (off < 14) & (t > 0.02) & (t < 1.12) & (a[..., 3] > 60)
    out = a.copy()
    t = np.clip(t, 0, 1)[..., None]
    out[..., :3] = np.where(hit[..., None], fill + t * (new - fill), a[..., :3])
    return Image.fromarray(out.round().astype('uint8'), 'RGBA')


def polyline(size, points, width, rgb):
    """A round-capped line through points (2x pixels), for the tick in the high-contrast switch."""
    m = Image.new('L', (size[0] * SS, size[1] * SS), 0)
    d = ImageDraw.Draw(m)
    pts = [(x * SS, y * SS) for x, y in points]
    d.line(pts, fill=255, width=round(width * SS), joint='curve')
    r = width * SS / 2
    for x, y in pts:
        d.ellipse((x - r, y - r, x + r, y + r), fill=255)
    return paint(Image.new('RGBA', size, (0, 0, 0, 0)), m.reduce(SS), rgb)


def focus_rings(size, box, radius, widths):
    """The high-contrast focus indicator: white, ink and gold rings outside `box`. White separates it from a
    dark control, ink shows on paper and gold shows on the plum backdrop, whatever it sits next to."""
    layers, offset = [], 0
    for width, rgb in zip(widths, (C['white'], HC['ink'], HC['gold'])):
        layers.append(ring(size, box, radius, offset, width, rgb))
        offset += width
    return over(*layers)


def with_alpha(im, alpha):
    im = im.copy()
    im.putalpha(im.getchannel('A').point(lambda v: round(v * alpha)))
    return im


def kit(rel):
    return Image.open(SRC / (rel + '.png')).convert('RGBA')


def difference(a, b):
    """Mean and max per-channel difference after compositing both over the same mid-tone background."""
    bg = Image.new('RGBA', a.size, (120, 90, 96, 255))
    da = np.asarray(Image.alpha_composite(bg, a)).astype(int)
    db = np.asarray(Image.alpha_composite(bg, b)).astype(int)
    d = np.abs(da - db)[..., :3]
    return float(d.mean()), int(d.max())


# --------------------------------------------------------------------------- validation of the drawing code

def validate():
    """Draw kit components the kit already ships and compare. Returns rows for PROVENANCE.md."""
    checks = [
        ('Nine_Slice/card', box_shape((256, 192), (0, 0, 256, 192), 32, C['white'], C['line'], 4)),
        ('Nine_Slice/choice', box_shape((256, 160), (0, 0, 256, 160), 28, C['paper2'], C['line'], 4)),
        ('Nine_Slice/plain', box_shape((256, 192), (0, 0, 256, 192), 36, C['paper'], C['line'], 4)),
        ('Nine_Slice/button_normal', box_shape((320, 100), (0, 0, 320, 100), 50, C['paper'], C['line_strong'], 4)),
        ('Nine_Slice/button_hover', box_shape((320, 100), (0, 0, 320, 100), 50, C['white'], C['rose'], 4)),
        ('Buttons/focus', over(box_shape((512, 132), (16, 16, 496, 116), 50, C['paper'], C['line_strong'], 4),
                               ring((512, 132), (16, 16, 496, 116), 50, 6, 6, C['rose']))),
        ('Tabs/selected', tab_shape(C['white'], C['line_strong'])),
        ('Tabs/normal', tab_shape(C['paper2'], C['line'])),
        ('Buttons/icon_normal', circle((92, 92), (46, 46), 46, C['paper'], C['line_strong'], 4)),
    ]
    rows = []
    for rel, drawn in checks:
        mean, peak = difference(drawn, kit(rel))
        rows.append((rel, mean, peak))
        if mean > 1.5:
            raise SystemExit('Drawing code no longer matches the kit for {}: mean {:.2f}'.format(rel, mean))
    return rows


def tab_shape(fill, border):
    """CSS .tab: 2px border except the bottom, 12px top radius (Tabs/*.png, 300x88 at 2x)."""
    size = (300, 88)
    canvas = Image.new('RGBA', size, (0, 0, 0, 0))
    # Extend the shape below the canvas so only the top corners are rounded and there is no bottom border.
    paint(canvas, mask(size, (0, 0, 300, 88 + 40), 24), border)
    paint(canvas, mask(size, (4, 4, 296, 88 + 40), 20), fill)
    return canvas


# --------------------------------------------------------------------------- crops of kit PNGs

def dash_gaps(a):
    """Boolean masks of gap (non-dash) columns on the top dash row and gap rows on the left dash column."""
    H, W = a.shape[:2]
    fill = a[H // 2, W // 2, :3].astype(int)
    rows = [(a[y, W // 4:3 * W // 4, :3].astype(int).std(axis=0).sum(), y) for y in range(H // 3)]
    cols = [(a[H // 4:3 * H // 4, x, :3].astype(int).std(axis=0).sum(), x) for x in range(W // 3)]
    y = max(rows)[1]
    x = max(cols)[1]
    gap_cols = np.abs(a[y, :, :3].astype(int) - fill).sum(axis=1) <= 6
    gap_rows = np.abs(a[:, x, :3].astype(int) - fill).sum(axis=1) <= 6
    return gap_cols, gap_rows


def tile_period(src, mins, period, repeats=8):
    """Rebuild a dashed-border nine-slice so its edges tile at the dash period instead of stretching.

    Each corner is the smallest even size (>= mins) whose inner edge falls in the middle of a gap between
    dashes, so every seam lands on plain paper. The tile holds `repeats` consecutive periods so large panels
    need few draw calls. The score emulates Ren'Py's Frame(tile="integer") at the source size and compares
    premultiplied colour (the RGB of nearly transparent shadow pixels is invisible noise).
    Returns (image, borders_2x, (mean, max)).
    """
    a = np.asarray(src)
    H, W = a.shape[:2]
    gap_cols, gap_rows = dash_gaps(a)

    def centred(gaps, i):
        return gaps[i - 1] and gaps[i] and (gaps[i + 1] if i + 1 < len(gaps) else True)

    def near(gaps, lo, hi, step):
        # Look within two dash periods of the minimum: a gap centred on the seam first, then any gap.
        hi = lo + step * 2 * period if abs(hi - lo) > 2 * period else hi
        for strict in (True, False):
            for i in range(lo, hi, step):
                if (centred(gaps, i) if strict else (gaps[i - 1] and gaps[i])):
                    return i
        raise SystemExit('No gap-aligned slicing found')

    left = near(gap_cols, mins[0], W // 2, 2)
    right = W - near(gap_cols, W - mins[2], W // 2, -2)
    top = near(gap_rows, mins[1], H // 2, 2)
    bottom = H - near(gap_rows, H - mins[3], H // 2, -2)
    tx = period * max(1, min(repeats, (W - left - right) // period))
    ty = period * max(1, min(repeats, (H - top - bottom) // period))

    def mapping(n, start, end, tile):
        span = n - start - end
        count = max(1, round(span / tile))
        mid = [start + int(i * count * tile / span) % tile for i in range(span)]
        return list(range(start)) + mid + list(range(start + tile, start + tile + end))

    cols = list(range(left + tx)) + list(range(W - right, W))
    rows = list(range(top + ty)) + list(range(H - bottom, H))
    piece = a[np.ix_(rows, cols)]
    pm = piece.astype(int)
    pm[..., :3] = pm[..., :3] * pm[..., 3:4] // 255
    ref = a.astype(int)
    ref[..., :3] = ref[..., :3] * ref[..., 3:4] // 255
    rebuilt = pm[np.ix_(mapping(H, top, bottom, ty), mapping(W, left, right, tx))]
    err = np.abs(rebuilt - ref)
    return Image.fromarray(piece), (left, top, right, bottom), (float(err.mean()), int(err.max()))


def journal_halves():
    """Split Panels/journal at its spine. Each half keeps the spine band in a fixed border."""
    src = kit('Panels/journal')
    W, H = src.size  # 1672 x 1032; core 1480 x 840 at offset 96
    mid = W // 2
    left = src.crop((0, 0, mid, H))
    right = src.crop((mid, 0, W, H))
    # Spine band = 48%..52% of the 1480 px core (CSS: linear-gradient(90deg, ... 48%, ... 50%, ... 52%)).
    band = round(1480 * 0.02) + 2
    # The band on its own, over the full core height (border rows included), so a wider book can draw it
    # at 4 % of its width as the CSS gradient does, instead of the fixed width inside the halves.
    x0, x1 = 96 + round(1480 * 0.48), 96 + round(1480 * 0.52)
    spine = src.crop((x0, 96, x1, 96 + 840))
    return left, right, band, spine


# --------------------------------------------------------------------------- drawn states

def drawn_assets():
    """Everything the kit does not ship, at 2x. Returns {name: (image, note)}."""
    out = {}

    # Card button hover / selected (CSS .card-btn:hover, .card-btn.sel { box-shadow: 0 0 0 3px pink-2 }).
    out['card_hover'] = (box_shape((256, 192), (0, 0, 256, 192), 32, C['white'], C['rose'], 4),
                         'Nine_Slice/card with the rose hover border (styles.css .card-btn:hover)')
    sel = Image.new('RGBA', (268, 204), (0, 0, 0, 0))
    sel = over(box_shape(sel.size, (0, 0, 268, 204), 38, C['pink2']),
               box_shape(sel.size, (6, 6, 262, 198), 32, C['white'], C['rose'], 4))
    out['card_selected'] = (sel, 'card with rose border and 3px pink-2 ring (styles.css .card-btn.sel); outset 3')

    # Choice-style rows reuse Dialogue/choice_hover; focus rings for rounded boxes (CSS :focus-visible).
    fr = (128 + 24, 96 + 24)  # 64x48 box (1x) + 6 px outline on every side
    out['focus_round'] = (focus_ring(fr, (12, 12, 140, 108), 32),
                          'rose edge and gold ring around a 16px-radius box; outset 6')
    out['focus_capsule'] = (focus_ring((512, 132), (16, 16, 496, 116), 50),
                            'rose edge and gold ring of a capsule; outset 8')

    # Slider (board dial(): track #f5e1dc stroke #dfb9ae h8; fill #dc88a3; knob r9 #e99db2 stroke #c4567a).
    thick = 8 * BOARD * TWO_X          # 21.3
    stroke = 1 * BOARD * TWO_X         # 2.7
    knob_r = 9 * BOARD * TWO_X         # 24
    can_h = 72                         # 36 px tall at 1x: room for the knob and its focus ring
    y0 = (can_h - thick) / 2
    out['slider_track'] = (box_shape((96, can_h), (0, y0, 96, y0 + thick), thick / 2, C['dial_track'],
                                     C['control'], stroke), 'board dial() track with the control edge')
    out['slider_fill'] = (box_shape((96, can_h), (0, y0, 96, y0 + thick), thick / 2, C['dial_fill'], C['rose'], stroke),
                          'board dial() fill with a rose edge')
    out['slider_track_disabled'] = (with_alpha(out['slider_track'][0], 0.5), 'track at CSS disabled opacity .5')
    out['slider_fill_disabled'] = (with_alpha(out['slider_fill'][0], 0.5), 'fill at CSS disabled opacity .5')
    k = (can_h, can_h)
    centre = (can_h / 2, can_h / 2)
    out['slider_knob'] = (circle(k, centre, knob_r, C['dial_knob'], C['rose'], stroke), 'board dial() knob')
    out['slider_knob_hover'] = (circle(k, centre, knob_r, C['pink2'], C['rose'], 4.0),
                                'knob hover: lighter fill, 2px rose border (kit hover convention)')
    out['slider_knob_focus'] = (over(circle(k, centre, knob_r, C['dial_knob'], C['rose'], stroke),
                                     focus_ring(k, (centre[0] - knob_r, centre[1] - knob_r, centre[0] + knob_r,
                                                    centre[1] + knob_r), knob_r)),
                                'knob with the rose edge and gold ring of the focus')
    out['slider_knob_disabled'] = (with_alpha(out['slider_knob'][0], 0.5), 'knob at opacity .5')
    for name in ('slider_track', 'slider_fill', 'slider_track_disabled', 'slider_fill_disabled'):
        img, note = out[name]
        out['v' + name] = (img.transpose(Image.Transpose.ROTATE_90), note + ' (vertical)')

    # Toggle (board toggle(): 45x26 r13, on #df89a4 / off #e3d2c9, stroke #d6b6ab, knob r10 #fffaf4).
    tw, th = 45 * BOARD * TWO_X, 70  # 120 x 70 (69.3 rounded to an even size: 60 x 35 at 1x)
    pad = 12                                          # 6 px at 1x for the focus ring
    size = (round(tw + 2 * pad), round(th + 2 * pad))
    box = (pad, pad, pad + tw, pad + th)
    kr = 10 * BOARD * TWO_X
    ky = pad + th / 2
    for on in (False, True):
        kx = pad + (31 if on else 14) * BOARD * TWO_X
        fill = C['toggle_on'] if on else C['toggle_off']
        state = 'on' if on else 'off'
        edge = C['rose'] if on else C['control']
        base = over(box_shape(size, box, th / 2, fill, edge, stroke), circle(size, (kx, ky), kr, C['paper'], edge, 2.0))
        hover = over(box_shape(size, box, th / 2, fill, C['rose'], 4.0), circle(size, (kx, ky), kr, C['paper']))
        out['toggle_' + state] = (base, 'board toggle() ' + state)
        out['toggle_{}_hover'.format(state)] = (hover, 'toggle ' + state + ' with 2px rose border on hover')
        out['toggle_{}_focus'.format(state)] = (over(base, focus_ring(size, box, th / 2)),
                                                'toggle ' + state + ' with the rose edge and gold ring of the focus')
        out['toggle_{}_disabled'.format(state)] = (with_alpha(base, 0.5), 'toggle ' + state + ' at opacity .5')

    # Round icon button (Buttons/icon_normal) hover and focus, as for capsules.
    out['icon_hover'] = (circle((92, 92), (46, 46), 46, C['white'], C['rose'], 4),
                         'Buttons/icon_normal with the capsule hover surface (white, rose border)')
    out['icon_disabled'] = (with_alpha(kit('Buttons/icon_normal'), 0.5), 'Buttons/icon_normal at opacity .5')
    out['icon_focus_ring'] = (focus_ring((116, 116), (12, 12, 104, 104), 46),
                              'rose edge and gold ring around the round icon button; outset 6')
    # Checkbox (Menus/checkbox_*, 25 px, radius 3): rose hover border and the focus-visible ring.
    out['checkbox_hover_ring'] = (ring((50, 50), (0, 0, 50, 50), 6, 0, 4, C['rose']),
                                  '2px rose border drawn over Menus/checkbox_* on hover')
    out['checkbox_focus_ring'] = (focus_ring((74, 74), (12, 12, 62, 62), 6),
                                  'rose edge and gold ring around the 25px checkbox; outset 6')
    # Select field hover: the kit select with its border in rose (as capsule hover).
    out['select_hover'] = (over(kit('Menus/select'), ring((440, 84), (4, 4, 436, 80), 16, 0, 4, C['rose'])),
                           'Menus/select with a rose border on hover')

    # Scrollbar (not in the kit): paper-2 track with line border; pink thumb, dial-fill on hover.
    out['vscroll_track'] = (box_shape((20, 80), (0, 0, 20, 80), 10, C['paper2'], C['line_strong'], 2),
                            'scrollbar track, kit paper-2/line-strong colours')
    out['vscroll_thumb'] = (box_shape((20, 80), (0, 0, 20, 80), 10, C['dial_fill'], C['rose'], 2),
                            'scrollbar thumb, dial fill with a rose edge')
    out['vscroll_thumb_hover'] = (box_shape((20, 80), (0, 0, 20, 80), 10, C['rose'], C['rose_deep'], 2),
                                  'scrollbar thumb hover')

    # Control outlines (B2.1): the kit capsule, round button and select field with the control edge.
    out['ctl_normal'] = (box_shape((320, 100), (0, 0, 320, 100), 50, C['paper'], C['control'], 4),
                         'Nine_Slice/button_normal with the control edge')
    out['ctl_select'] = (recolour(kit('Menus/select'), C['line_strong'], C['control'], C['white']),
                         'Menus/select with the control edge')
    out['ctl_icon'] = (circle((92, 92), (46, 46), 46, C['paper'], C['control'], 4),
                       'Buttons/icon_normal with the control edge')
    # Secondary capsule on the plum backdrop (Settings: Reset to defaults): cream outline, no surface.
    out['cap_outline'] = (with_alpha(ring((320, 100), (0, 0, 320, 100), 50, -4, 4, C['paper']), 0.62),
                          'cream capsule outline for secondary actions on plum')
    out['cap_outline_hover'] = (box_shape((320, 100), (0, 0, 320, 100), 50, (64, 48, 78), C['paper'], 4),
                                'the same capsule hovered: plum-2 surface')

    # Phase C: the two answers of a prompt. The safe one is filled pale pink even without the focus; one that loses
    # something is an outline in rose.
    out['cap_soft'] = (box_shape((320, 100), (0, 0, 320, 100), 50, C['soft'], C['rose_deep'], 4), 'the safe answer of a prompt')
    out['cap_soft_hover'] = (box_shape((320, 100), (0, 0, 320, 100), 50, C['pink2'], C['rose_deep'], 5), 'the same, hovered')
    out['cap_danger'] = (box_shape((320, 100), (0, 0, 320, 100), 50, C['paper'], C['rose'], 4), 'an answer or button that loses something')
    # The row the player is at, and the new one of two values: Nine_Slice/choice in the same pale pink.
    out['row_now'] = (box_shape((256, 160), (0, 0, 256, 160), 28, C['soft'], C['rose'], 4), 'Nine_Slice/choice filled pale pink with a rose edge')
    # Stage 3: the outline of something in a room that can be used, over the picture of the room, and the light around what
    # Mini Tsuki points at. Gold, with a thin dark line outside it so that it also shows on a pale wall.
    spot = ((160, 160), (0, 0, 160, 160), 52)
    out['hotspot'] = (over(hotspot_shape(*spot, HOTSPOT, 11, 0.14), ring(*spot, -3, 3, NIGHT)),
                      'something in a room that can be used: 4px gold line, faint gold field')
    out['target'] = (target_shape((288, 288), (88, 88, 200, 200), 56), 'what the tutorial points at: a 5px gold line 6px outside it, and a glow; outset 44')
    # Stage 3: the PC's apps and its power sign.
    for name in ('bulletin', 'routine', 'journal', 'minigames', 'personalise', 'power'):
        out['app_' + name] = (app_sign(name), 'the PC, drawn in the kit\'s colours after the owner\'s desktop designs')
    # A soft light, white: drawn in any colour behind the chosen character and as the small lights of that screen.
    y, x = np.mgrid[0:256, 0:256]
    far = np.clip(1 - np.hypot(x - 127.5, y - 127.5) / 127.5, 0, 1) ** 1.8
    glow = Image.new('RGBA', (256, 256), C['white'] + (0,))
    glow.putalpha(Image.fromarray((far * 255).round().astype('uint8')))
    out['glow'] = (glow, 'a round light that fades out')
    for name, mark in signs().items():
        out['sign_' + name] = (paint(Image.new('RGBA', mark.size, (255, 255, 255, 0)), mark, C['white']), 'sign, tinted at runtime')

    # Masks (white; tinted or used with AlphaMask at runtime).
    out['mask_pill'] = (box_shape((160, 72), (0, 0, 160, 72), 36, C['white']), 'white pill, 36 px tall at 1x')
    out['mask_round12'] = (box_shape((96, 96), (0, 0, 96, 96), 24, C['white']), 'white 12px-radius rectangle')
    out['mask_round4'] = (box_shape((48, 48), (0, 0, 48, 48), 8, C['white']), 'white 4px-radius rectangle')
    out['mask_circle'] = (circle((256, 256), (128, 128), 128, C['white']), 'white circle')
    out['circle_ring'] = (ring((256, 256), (4, 4, 252, 252), 124, 0, 4, C['line_strong']),
                          'line-strong circle outline, 2 px at 128 px (board badgeIcon)')

    # Main-menu strip (board menu(): rect 672x63 at 1440, radius 25, fill #21192f at 90 %, 1 px stroke
    # #e8c27a88). At 2x of 1080p that is 168 px tall, radius 66.7 and a 2.67 px stroke centred on the edge;
    # 2 px of margin holds the outer half of the stroke (outset 1 at 1x).
    plum, gold, sw = (33, 25, 47), (232, 194, 122), 8 / 3
    size, (x0, y0, x1, y1), r = (404, 172), (2, 2, 402, 170), 200 / 3
    strip = Image.new('RGBA', size, (0, 0, 0, 0))
    paint(strip, mask(size, (x0, y0, x1, y1), r), plum, 230 / 255)
    stroke = ImageChops.subtract(
        mask(size, (x0 - sw / 2, y0 - sw / 2, x1 + sw / 2, y1 + sw / 2), r + sw / 2),
        mask(size, (x0 + sw / 2, y0 + sw / 2, x1 - sw / 2, y1 - sw / 2), r - sw / 2))
    paint(strip, stroke, gold, 136 / 255)
    out['menu_strip'] = (strip, 'board main-menu strip: plum at 90 % with a gold hairline; outset 1')
    # Vertical fade (board #fade gradient): white, transparent at the top to opaque at the bottom.
    fade = Image.new('RGBA', (4, 256), (255, 255, 255, 0))
    fade.putalpha(Image.linear_gradient('L').resize((4, 256)))
    out['vfade'] = (fade, 'white vertical fade, tinted at runtime (board #fade)')
    return out


def signs():
    """Phase C: the signs on badges and menu buttons that the kit has no icon for, as 96 px masks (48 px at 1x)."""
    n, size = 96, (96, 96)
    out = {}

    def draw(paint_it):
        m = Image.new('L', (n * SS, n * SS), 0)
        paint_it(ImageDraw.Draw(m), lambda *v: tuple(round(x * SS) for x in v))
        return m.reduce(SS)

    def line(d, s, pts, w):
        d.line([s(*p) for p in pts], fill=255, width=round(w * SS), joint='curve')
        for x, y in pts:
            d.ellipse(s(x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=255)

    bars = ImageChops.lighter(mask(size, (28, 22, 42, 74), 4), mask(size, (54, 22, 68, 74), 4))
    out['pause'] = bars

    def play(d, s):
        pts = [(34, 26), (34, 70), (70, 48)]
        d.polygon([s(*p) for p in pts], fill=255)
        line(d, s, pts + pts[:1], 7)
    out['play'] = draw(play)

    def controller(d, s):
        d.rounded_rectangle(s(12, 28, 84, 70), radius=20 * SS, fill=255)
        for box in ((24, 45, 46, 52), (31.5, 37.5, 38.5, 59.5)):
            d.rounded_rectangle(s(*box), radius=2 * SS, fill=0)
        for x, y in ((60, 54), (70, 43)):
            d.ellipse(s(x - 5, y - 5, x + 5, y + 5), fill=0)
    out['controller'] = draw(controller)

    def home(d, s):
        line(d, s, [(16, 48), (48, 20), (80, 48)], 8)
        line(d, s, [(26, 46), (26, 76), (70, 76), (70, 46)], 8)
        line(d, s, [(48, 74), (48, 58)], 9)
    out['home'] = draw(home)

    def bag(d, s):
        d.arc(s(32, 12, 64, 48), 180, 360, fill=255, width=7 * SS)
        d.rounded_rectangle(s(18, 32, 78, 80), radius=12 * SS, fill=255)
        d.rounded_rectangle(s(25, 39, 71, 73), radius=6 * SS, fill=0)
        d.rectangle(s(24, 50, 72, 57), fill=255)
        d.rounded_rectangle(s(42, 47, 54, 65), radius=3 * SS, fill=255)
    out['bag'] = draw(bag)

    def arrow(d, s):
        line(d, s, [(16, 48), (78, 48)], 7)
        line(d, s, [(58, 28), (78, 48), (58, 68)], 7)
    out['arrow'] = draw(arrow)

    def diamond(d, s):
        d.polygon([s(*p) for p in ((48, 20), (68, 48), (48, 76), (28, 48))], fill=255)
    out['diamond'] = draw(diamond)
    out['minus'] = mask(size, (24, 43, 72, 53), 5)
    out['ring'] = ImageChops.subtract(mask(size, (20, 20, 76, 76), 28), mask(size, (37, 37, 59, 59), 11))
    out['paw'] = kit('Icons/paw').resize(size, Image.LANCZOS).getchannel('A')

    def warn(d, s):
        d.polygon([s(*p) for p in ((40, 24), (56, 24), (51.5, 58), (44.5, 58))], fill=255)
        d.ellipse(s(40, 16, 56, 32), fill=255)
        d.ellipse(s(42, 66, 54, 78), fill=255)
    out['warn'] = draw(warn)
    out['check'] = polyline(size, [(24, 50), (41, 67), (74, 30)], 10, C['white']).getchannel('A')
    return out


def high_contrast_assets():
    """The kit's components in the high-contrast palette, on the same canvas and nine-slice as the originals."""
    out = {}
    ink, accent, tint, white, paper = HC['ink'], HC['accent'], HC['tint'], C['white'], C['paper']

    # Surfaces.
    out['plain'] = box_shape((256, 192), (0, 0, 256, 192), 36, paper, ink, 5)
    out['card'] = box_shape((256, 192), (0, 0, 256, 192), 32, white, ink, 5)
    out['card_hover'] = box_shape((256, 192), (0, 0, 256, 192), 32, white, accent, 8)
    out['card_selected'] = over(box_shape((268, 204), (0, 0, 268, 204), 38, accent),
                                box_shape((268, 204), (10, 10, 258, 194), 28, tint))
    out['row_idle'] = box_shape((256, 160), (0, 0, 256, 160), 28, white, HC['soft'], 3)
    out['row_hover'] = box_shape((256, 160), (0, 0, 256, 160), 28, tint, ink, 5)
    out['row_selected'] = box_shape((256, 160), (0, 0, 256, 160), 28, tint, accent, 8)
    out['nav_idle'] = with_alpha(ring((256, 160), (0, 0, 256, 160), 28, -3, 3, paper), 0.85)
    for name, rel in (('shadow', 'Panels/plain'), ('history', 'Dialogue/history'), ('toast', 'Notifications/default')):
        out[name] = recolour(kit(rel), C['line'], ink, paper)
    out['toast_warn'] = recolour(kit('Notifications/warn'), (227, 155, 107), (138, 31, 31), (255, 241, 231))
    out['stat'] = recolour(kit('Menus/stat_card'), C['line'], ink, white)
    out['nameplate'] = recolour(kit('Dialogue/nameplate'), C['line_strong'], ink, white)
    out['keycap'] = recolour(kit('Interaction/keyboard_key'), C['line_strong'], ink, white)
    out['menu_strip'] = box_shape((404, 172), (0, 0, 404, 172), 68, HC['night'], HC['gold'], 6)

    # Story choices over the scene (the game's own Classic and KOMIC choices in high contrast).
    out['game_choice'] = box_shape((256, 160), (0, 0, 256, 160), 24, HC['night'], paper, 4)
    out['game_choice_hover'] = over(box_shape((256, 160), (0, 0, 256, 160), 24, HC['accent_dark'], HC['gold'], 10))

    # Capsules.
    cap = ((320, 100), (0, 0, 320, 100), 50)
    out['cap_normal'] = box_shape(*cap, white, ink, 5)
    out['cap_hover'] = box_shape(*cap, tint, ink, 8)
    out['cap_danger'] = box_shape(*cap, white, accent, 7)
    out['cap_disabled'] = box_shape(*cap, HC['off_fill'], HC['off_line'], 4)
    out['cap_primary'] = box_shape(*cap, accent, ink, 5)
    out['cap_primary_hover'] = over(box_shape(*cap, HC['accent_dark'], ink, 5), ring(cap[0], cap[1], 50, -10, 5, white))
    out['cap_outline'] = box_shape(*cap, HC['night'], paper, 5)
    out['cap_outline_hover'] = box_shape(*cap, HC['accent_dark'], HC['gold'], 8)
    out['cap_ring'] = focus_rings((512, 132), (16, 16, 496, 116), 50, (5, 6, 5))
    out['focus_round'] = focus_rings((160, 128), (16, 16, 144, 112), 28, (5, 6, 5))

    spot = ((160, 160), (0, 0, 160, 160), 52)
    out['hotspot'] = over(over(hotspot_shape(*spot, HC['gold'], 14, 0.24), ring(*spot, -4, 4, HC['night'])), ring(*spot, -16, 3, HC['night']))

    # Tabs, field.
    out['tab'] = tab_shape(white, ink)
    out['tab_selected'] = tab_shape(tint, accent)
    out['select'] = recolour(kit('Menus/select'), C['line_strong'], ink, white)
    out['select_hover'] = over(out['select'], ring((440, 84), (0, 0, 440, 84), 20, -8, 8, accent))

    # Sliders.
    thick, can_h = 8 * BOARD * TWO_X, 72
    y0 = (can_h - thick) / 2
    bar = ((96, can_h), (0, y0, 96, y0 + thick), thick / 2)
    k, centre, r = (can_h, can_h), (can_h / 2, can_h / 2), 24
    out['slider_track'] = box_shape(*bar, white, ink, 5)
    out['slider_fill'] = box_shape(*bar, accent, ink, 5)
    out['slider_track_disabled'] = box_shape(*bar, HC['off_fill'], HC['off_line'], 4)
    out['slider_fill_disabled'] = box_shape(*bar, HC['off_line'], HC['off_line'], 4)
    for name in ('slider_track', 'slider_fill', 'slider_track_disabled', 'slider_fill_disabled'):
        out['v' + name] = out[name].transpose(Image.Transpose.ROTATE_90)
    out['slider_knob'] = over(circle(k, centre, r, white, ink, 6), circle(k, centre, 7, accent))
    out['slider_knob_hover'] = over(circle(k, centre, r, tint, ink, 8), circle(k, centre, 7, accent))
    out['slider_knob_focus'] = over(out['slider_knob'], focus_rings(k, (12, 12, 60, 60), r, (4, 5, 3)))
    out['slider_knob_disabled'] = circle(k, centre, r, HC['off_fill'], HC['off_line'], 6)

    # Switches: off is an empty track with a dark ring; on is filled and its knob carries a tick.
    tw, th, pad = 45 * BOARD * TWO_X, 70, 12
    size, box = (round(tw + 2 * pad), round(th + 2 * pad)), (pad, pad, pad + tw, pad + th)
    kr, ky = 10 * BOARD * TWO_X, pad + th / 2
    rings = focus_rings(size, box, th / 2, (3, 5, 4))
    for on in (False, True):
        kx = pad + (31 if on else 14) * BOARD * TWO_X
        state = 'on' if on else 'off'
        tick = [(kx - 11, ky + 1), (kx - 3, ky + 9), (kx + 12, ky - 9)]

        def switch(fill, edge, width, mark):
            parts = [box_shape(size, box, th / 2, fill, edge, width), circle(size, (kx, ky), kr - 1, white, edge, 5)]
            return over(*(parts + ([polyline(size, tick, 6, mark)] if on else [])))

        base = switch(accent if on else white, ink, 5, ink)
        out['toggle_' + state] = base
        out['toggle_%s_hover' % state] = switch(HC['accent_dark'] if on else tint, ink, 8, ink)
        out['toggle_%s_focus' % state] = over(base, rings)
        out['toggle_%s_disabled' % state] = switch(HC['off_line'] if on else HC['off_fill'], HC['off_line'], 4, HC['off_line'])

    # Round button, checkbox, scrollbar, badge edge.
    disc = ((92, 92), (46, 46), 46)
    out['icon_normal'] = circle(*disc, white, ink, 5)
    out['icon_hover'] = circle(*disc, tint, ink, 8)
    out['icon_disabled'] = circle(*disc, HC['off_fill'], HC['off_line'], 4)
    out['icon_focus_ring'] = focus_rings((116, 116), (12, 12, 104, 104), 46, (3, 5, 4))
    # Classic's and KOMIC's round quick buttons.
    for name, (img, _source, _note) in round_buttons('', HC['night'], 1.0, white, 5, HC['accent'], white, white, HC['gold']).items():
        out[name] = img
    out['checkbox_unchecked'] = box_shape((50, 50), (0, 0, 50, 50), 6, white, ink, 5)
    out['checkbox_checked'] = over(box_shape((50, 50), (0, 0, 50, 50), 6, accent, ink, 5),
                                   polyline((50, 50), [(12, 26), (21, 35), (38, 15)], 6, white))
    out['checkbox_focus_ring'] = focus_rings((74, 74), (12, 12, 62, 62), 6, (3, 5, 4))
    out['vscroll_track'] = box_shape((20, 80), (0, 0, 20, 80), 10, white, HC['soft'], 3)
    out['vscroll_thumb'] = box_shape((20, 80), (0, 0, 20, 80), 10, accent, ink, 3)
    out['vscroll_thumb_hover'] = box_shape((20, 80), (0, 0, 20, 80), 10, HC['accent_dark'], ink, 3)
    out['circle_ring'] = ring((256, 256), (4, 4, 252, 252), 124, -2, 6, ink)
    return out


KOMIC = ROOT / 'game/gui/KOMIC'
CLASSIC = ROOT / 'game' / 'gui' / 'Classic'



def komic_assets():
    """KOMIC (Phase C): an even gradient over the scene, dark pills for the choices and cream round buttons."""
    out = {}
    # The window: transparent at the top, even below its first 150 rows; one column, stretched. 1x artwork.
    fade = KOMIC_FADE
    ramp = np.concatenate([(np.arange(fade) + 0.5) / fade, np.ones(10)]) * 255
    art = np.zeros((len(ramp), 8, 4))
    art[..., :3], art[..., 3] = NIGHT, ramp[:, None]
    out['window'] = (Image.fromarray(art.round().astype('uint8'), 'RGBA'), 'drawn', 'the window: a gradient that is even behind the words; 1x')

    # Story choices, outset 8: a dark pill with a cream edge; two pink edges in focus.
    size, box, r = (256, 192), (16, 16, 240, 176), 80
    pink, cream = NAME_PINK, C['paper']
    out['choice'] = (over(with_alpha(box_shape(size, box, r, NIGHT), 0.92), ring(size, box, r, -3, 3, cream)), 'drawn', 'story choice; outset 8')
    out['choice_hover'] = (over(with_alpha(box_shape(size, box, r, NIGHT), 0.96), ring(size, box, r, -4, 4, pink), ring(size, box, r, 4, 4, pink)),
                           'drawn', 'story choice in focus; outset 8')
    out.update(round_buttons('KOMIC', C['paper'], 1.0, (214, 186, 178), 3, C['soft'], C['rose_deep'], C['rose_deep']))
    return out


def round_buttons(what, fill, alpha, edge, width, focus_fill, focus_edge, on_fill, ring_colour=None):
    """The three states of a round quick button: 50 px, outset 6, at 2x. Its sign is drawn over it in the game."""
    n, box, r = 124, (12, 12, 112, 112), 50
    gold = ring_colour or C['focus']
    disc = lambda colour, a: with_alpha(box_shape((n, n), box, r, colour), a)
    return {
        'round_idle': (over(disc(fill, alpha), ring((n, n), box, r, -width, width, edge)), 'drawn', what + ' quick button; outset 6'),
        'round_hover': (over(disc(focus_fill, 1.0), ring((n, n), box, r, -5, 5, focus_edge), ring((n, n), box, r, 4, 5, gold)), 'drawn',
                        what + ' quick button in focus; outset 6'),
        'round_on': (over(disc(on_fill, 1.0), ring((n, n), box, r, -width, width, edge)), 'drawn', what + ' quick button that is on; outset 6'),
    }


def quick_glyphs():
    """KOMIC's line icons as masks, without the tiny English words the hover art had under them (mirrored on Back).
    Quick save, quick load and the menu had no KOMIC art: same line, same size."""
    n = 144
    def glyph(name):
        im = Image.open(KOMIC / 'QuickMenuButtons' / ('btn_' + name + '_idle.png')).convert('RGBA').crop((4, 6, 76, 78))
        a = np.asarray(im).astype(float)
        dark = np.clip((255 - a[..., 0]) / 199.0, 0, 1) * (a[..., 3] > 210)
        return Image.fromarray((dark * 255).round().astype('uint8')).resize((n, n), Image.LANCZOS)

    def quick(g):
        """The same icon a little smaller, up and to the left, with a bolt beside it."""
        small, m = g.resize((116, 116), Image.LANCZOS), Image.new('L', (n, n), 0)
        m.paste(small, (4, 8))
        cut, bolt = Image.new('L', (n * SS, n * SS), 0), Image.new('L', (n * SS, n * SS), 0)
        pts = [(x * SS, y * SS) for x, y in ((106, 64), (84, 98), (98, 98), (90, 124), (116, 86), (101, 86), (110, 64))]
        ImageDraw.Draw(cut).line(pts + pts[:1], fill=255, width=12 * SS, joint='curve')
        for d in (ImageDraw.Draw(cut), ImageDraw.Draw(bolt)):
            d.polygon(pts, fill=255)
        return ImageChops.lighter(ImageChops.subtract(m, cut.reduce(SS)), bolt.reduce(SS))

    lines = Image.new('L', (n, n), 0)
    for y in (52, 72, 92):
        lines = ImageChops.lighter(lines, mask((n, n), (46, y - 3.5, 98, y + 3.5), 3.5))
    icons = dict(auto=glyph('continue'), skip=glyph('skip'), save=glyph('save'), load=glyph('load'), settings=glyph('options'), menu=lines,
                 history=glyph('history'))
    icons['back'] = icons['auto'].transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    icons['quick_save'], icons['quick_load'] = quick(icons['save']), quick(icons['load'])
    return icons


def story_assets():
    """The Ellrijord dialogue style: the kit's stitched paper, in Phase C with cream and lavender name plates and
    stitched choices. Its box is the kit's own dialogue box; these are the pieces the kit has no picture for."""
    out = {}
    plum, paper = (33, 25, 47), C['paper']
    # The names' plates are 59 px tall and get taller with large text.
    cap = ((320, 118), (0, 0, 320, 118), 58)
    out['nameplate'] = (box_shape(*cap, paper, C['control'], 3), 'drawn', "speaker's name: cream")
    out['nameplate_player'] = (box_shape(*cap, (235, 220, 239), (150, 120, 170), 3), 'drawn', "the player's own name: lavender")
    # What of the speaker's portrait shows: all of it down to the chin, then less and less; and softly cut at the sides.
    y, x = np.mgrid[0:600, 0:464]
    soft = lambda a: np.clip(a, 0, 1) ** 2 * (3 - 2 * np.clip(a, 0, 1))
    fade = soft((599 - y) / 150) * soft(np.minimum(x, 463 - x) / 20)
    out['portrait_fade'] = (Image.merge('RGBA', [Image.new('L', (464, 600), 255)] * 3 + [Image.fromarray((fade * 255).round().astype('uint8'))]), 'drawn', "the fade of a speaker's portrait, a mask")
    # The older round portraits: the picture inside their white ring, with a soft edge.
    y, x = np.mgrid[0:416, 0:416]
    disc = soft((186 - np.hypot(x - 207.5, y - 207.5)) / 22)
    out['portrait_disc'] = (Image.merge('RGBA', [Image.new('L', (416, 416), 255)] * 3 + [Image.fromarray((disc * 255).round().astype('uint8'))]), 'drawn', 'the soft edge of an older round portrait, a mask')

    # Choices, outset 8/8/8/10: stitched paper with an edge that shows on paper-white scenes and a soft shadow.
    # In focus: pale pink, a rose edge and the gold ring. The middle is 20 px, two stitches, and repeats.
    size, box, r = (192, 196), (16, 16, 176, 176), 28
    shade = mask(size, (16, 24, 176, 184), r).filter(ImageFilter.GaussianBlur(5))
    shadow = paint(Image.new('RGBA', size, (0, 0, 0, 0)), shade, plum, 0.34)
    stitches = Image.new('L', (size[0] * SS, size[1] * SS), 0)
    d = ImageDraw.Draw(stitches)
    thick, inset, turn = 2.4, 12, 20
    x0, y0, x1, y1 = box[0] + inset, box[1] + inset, box[2] - inset, box[3] - inset
    for k in range(4):
        for a, b in ((x0 + turn + 8 + 20 * k, x0 + turn + 20 + 20 * k),):
            if b <= x1 - turn:
                for y in (y0, y1):
                    d.rectangle([v * SS for v in (a, y - thick / 2, b, y + thick / 2)], fill=255)
                for x in (x0, x1):
                    d.rectangle([v * SS for v in (x - thick / 2, a, x + thick / 2, b)], fill=255)
    for cx, cy, start in ((x0 + turn, y0 + turn, 180), (x1 - turn, y0 + turn, 270), (x1 - turn, y1 - turn, 0), (x0 + turn, y1 - turn, 90)):
        for a in (8, 52):
            d.arc([v * SS for v in (cx - turn - thick / 2, cy - turn - thick / 2, cx + turn + thick / 2, cy + turn + thick / 2)],
                  start + a, start + a + 32, fill=255, width=round(thick * SS))
    stitches = stitches.reduce(SS)
    sewn = lambda im, colour: paint(im, stitches, colour)
    out['choice'] = (sewn(over(shadow, box_shape(size, box, r, paper, C['control'], 3)), (228, 204, 194)), 'drawn', 'story choice; outset 8/8/8/10')
    out['choice_hover'] = (sewn(over(shadow, box_shape(size, box, r, C['soft'], C['rose_deep'], 5), ring(size, box, r, 5, 5, C['focus'])), (232, 180, 198)),
                           'drawn', 'story choice in focus')
    out['choice_high_contrast'] = (box_shape(size, box, r, C['white'], HC['ink'], 7), 'drawn', 'story choice, high contrast')
    out['choice_hover_high_contrast'] = (over(ring(size, box, r, 0, 10, HC['gold']), box_shape(size, box, r, HC['accent'], HC['ink'], 6)),
                                         'drawn', 'story choice in focus, high contrast')
    # The quick menu: one long capsule, and KOMIC's line icons as white masks, so every button has its own sign.
    size, box = (192, 150), (16, 16, 176, 126)
    shade = mask(size, (16, 24, 176, 134), 55).filter(ImageFilter.GaussianBlur(5))
    out['bar'] = (over(paint(Image.new('RGBA', size, (0, 0, 0, 0)), shade, plum, 0.34), box_shape(size, box, 55, paper, C['control'], 3)), 'drawn', 'the quick menu; outset 8/8/8/12')
    out['bar_high_contrast'] = (box_shape(size, box, 55, C['white'], HC['ink'], 7), 'drawn', 'the quick menu, high contrast')
    cap = ((320, 92), (0, 0, 320, 92), 46)
    out['quick_hover'] = (box_shape(*cap, C['pink2'], C['rose_deep'], 5), 'drawn', 'quick button in focus')
    out['quick_on'] = (box_shape(*cap, C['rose_deep']), 'drawn', 'quick button that is on')
    for name, g in quick_glyphs().items():
        sign = paint(Image.new('RGBA', g.size, (0, 0, 0, 0)), g, C['white']).crop((30, 30, 114, 114) if not name.startswith('quick') else (24, 26, 120, 122))
        out['icon_' + name] = (sign.resize((64, 64), Image.LANCZOS), 'KOMIC/QuickMenuButtons', 'quick menu sign, ' + name.replace('_', ' ') + ', a white mask')
    return out


def classic_assets():
    """Classic (Phase C): a dark window under a long curve, dark choices and outlined round buttons."""
    out = {}
    cream, dark_rose = (250, 236, 228), (96, 48, 72)

    def window(fill, alpha, width):
        """The curve is part of a circle: 85 px lower at the screen's edges than in the middle. 1x artwork."""
        w, h, drop = 1920, CLASSIC_CURVE + 10, 85.0
        radius = (960.0 ** 2 + drop ** 2) / (2 * drop)
        y, x = np.mgrid[0:h * 4, 0:w]
        y, x = (y + 0.5) / 4, x + 0.5
        depth = radius + 2 - np.hypot(x - 960, y - radius - 2)         # how far below the curve
        shrink = lambda a: np.clip(a, 0, 1).reshape(h, 4, w).mean(axis=1)
        inside, line = shrink(depth * 4), shrink(np.minimum(depth, width - depth) * 4)
        a = inside * alpha * (1 - line) + line
        rgb = (np.array(fill)[None, None] * (inside * alpha * (1 - line))[..., None] + np.array(cream)[None, None] * line[..., None]) / np.maximum(a, 1e-6)[..., None]
        return Image.fromarray(np.dstack([rgb, a * 255]).clip(0, 255).round().astype('uint8'), 'RGBA')
    out['window'] = (window(NIGHT, 0.95, 3), 'drawn', 'the dialogue window: a curve with a cream line; 1x')
    out['window_high_contrast'] = (window((4, 7, 14), 0.98, 4), 'drawn', 'the same in high contrast; 1x')

    # The portrait's frame: 226 px, a cream edge and a soft rose band inside it.
    n, box = 452, (0, 0, 452, 452)
    out['portrait_back'] = (circle((n, n), (n / 2, n / 2), 216, (24, 19, 28)), 'drawn', "behind the speaker's portrait")
    out['portrait_ring'] = (over(ring((n, n), box, 226, -28, 22, (230, 204, 199)), ring((n, n), box, 226, -8, 8, cream)), 'drawn', "around the speaker's portrait")

    # Story choices, outset 8: pink edge and gold ring in focus.
    size, box, r = (256, 192), (16, 16, 240, 176), 24
    out['choice'] = (over(with_alpha(box_shape(size, box, r, NIGHT), 0.92), ring(size, box, r, -4, 4, cream)), 'drawn', 'story choice; outset 8')
    out['choice_hover'] = (over(with_alpha(box_shape(size, box, r, NIGHT), 0.96), ring(size, box, r, -5, 5, NAME_PINK), ring(size, box, r, 5, 4, C['focus'])),
                           'drawn', 'story choice in focus; outset 8')
    out.update(round_buttons('Classic', NIGHT, 0.72, cream, 3, dark_rose, NAME_PINK, NAME_PINK))
    return out


def backdrops():
    """Pre-blurred main-menu art (board: blur 10 at 1440x810 = 13.3 at 1920x1080), and the crystal landscape behind the
    credits, blurred less so that it stays a landscape."""
    out = {}
    for mode, art, blur in (('light', 'menu/mainmenu_bg', 10 * BOARD), ('dark', 'menu/mainmenu_bg2', 10 * BOARD), ('twilight', 'menu/mainmenu_bg3', 10 * BOARD),
                            ('crystal', 'news/news_background', 5.0)):
        im = Image.open(MENU_ART.parent / (art + '.png')).convert('RGB')
        scale = max(1920 / im.width, 1080 / im.height)
        im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
        x, y = (im.width - 1920) // 2, (im.height - 1080) // 2
        im = im.crop((x, y, x + 1920, y + 1080)).filter(ImageFilter.GaussianBlur(blur))
        out['backdrop_' + mode] = (im, 'gui/{}.png, cover 1920x1080, Gaussian blur {:.1f}'.format(art, blur))
    # Phase C: the observatory of the owner's designs, behind Settings, History, saves and the choice of character.
    im = Image.open(OBSERVATORY).convert('RGB')
    scale = max(1920 / im.width, 1080 / im.height)
    im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
    x, y = (im.width - 1920) // 2, (im.height - 1080) // 2
    out['backdrop_observatory'] = (im.crop((x, y, x + 1920, y + 1080)), 'art_source/menu_art/character-selection-background.png (supplied by the owner), cover 1920x1080')
    return out


# --------------------------------------------------------------------------- build

def save_png(im, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path, optimize=False, compress_level=9)


def build(out_dir):
    if not SRC.is_dir():
        raise SystemExit('Kit not found: ' + str(SRC))
    rows = validate()
    records = []

    def record(rel, kind, source, note=''):
        data = (out_dir / rel).read_bytes()
        records.append(dict(path=rel, kind=kind, source=source, note=note,
                            sha256=hashlib.sha256(data).hexdigest()))

    for folder, names in CURATED.items():
        names = names if names is not None else sorted(p.stem for p in (SRC / folder).glob('*.png'))
        for name in names:
            rel = '{}/{}.png'.format(folder, name)
            (out_dir / folder).mkdir(parents=True, exist_ok=True)
            shutil.copyfile(SRC / rel, out_dir / rel)
            record(rel, 'kit', 'PNG_2x/' + rel)

    tiled = {}
    for name, rel, mins, crop_top in (
            ('stitched', 'Nine_Slice/stitched', (40, 40, 40, 40), 0),
            ('stitched_shadow', 'Panels/stitched', (146, 164, 146, 132), 0),
            ('dialogue_box', 'Dialogue/dialogue_box', (146, 164, 146, 132), 0),
            # Nine_Slice/hint is clipped in the kit (no bottom edge); Journal/hint is the whole dashed box.
            ('hint', 'Journal/hint', (24, 24, 24, 24), 0)):
        src = kit(rel)
        if crop_top:
            src = src.crop((0, crop_top, src.width, src.height))
        img, borders, score = tile_period(src, mins, 10)
        save_png(img, out_dir / 'derived' / (name + '.png'))
        tiled[name] = dict(borders_2x=borders, size_2x=img.size, rebuild_error=score)
        record('derived/{}.png'.format(name), 'crop', 'PNG_2x/' + rel,
               'dash-period tiles; 2x borders {}; re-tiling error mean {:.3f} max {}'.format(borders, *score))

    left, right, band, spine = journal_halves()
    save_png(spine, out_dir / 'derived' / 'journal_spine.png')
    record('derived/journal_spine.png', 'crop', 'PNG_2x/Panels/journal.png',
           'the spine band (48%..52% of the core width) over the full core height; drawn at 4% of the book width')
    save_png(left, out_dir / 'derived' / 'journal_left.png')
    save_png(right, out_dir / 'derived' / 'journal_right.png')
    record('derived/journal_left.png', 'crop', 'PNG_2x/Panels/journal.png', 'left half; spine band {} px at 2x'.format(band))
    record('derived/journal_right.png', 'crop', 'PNG_2x/Panels/journal.png', 'right half; spine band {} px at 2x'.format(band))

    for name, (img, note) in sorted(drawn_assets().items()):
        save_png(img, out_dir / 'derived' / (name + '.png'))
        record('derived/{}.png'.format(name), 'drawn', 'styles.css / build.cjs', note)

    for name, img in sorted(high_contrast_assets().items()):
        save_png(img, out_dir / 'high_contrast' / (name + '.png'))
        record('high_contrast/{}.png'.format(name), 'drawn', 'high-contrast palette', 'high-contrast ' + name.replace('_', ' '))

    for name, (img, source, note) in sorted(komic_assets().items()):
        save_png(img, out_dir / 'komic' / (name + '.png'))
        record('komic/{}.png'.format(name), 'komic', source, note)

    for name, (img, source, note) in sorted(story_assets().items()):
        save_png(img, out_dir / 'story' / (name + '.png'))
        record('story/{}.png'.format(name), 'drawn' if source == 'drawn' else 'komic', source, note)

    for name, (img, source, note) in sorted(classic_assets().items()):
        save_png(img, out_dir / 'classic' / (name + '.png'))
        record('classic/{}.png'.format(name), 'classic', source, note)

    for name, (img, note) in sorted(backdrops().items()):
        path = out_dir / 'derived' / (name + '.jpg')
        path.parent.mkdir(parents=True, exist_ok=True)
        img.save(path, quality=90, optimize=True, subsampling=0)
        record('derived/{}.jpg'.format(name), 'blur', 'game/gui', note)

    manifest = dict(generator='tools/build_ui_kit_assets.py', resolution='PNG_2x (draw with oversample=2)',
                    validation=[dict(asset=r, mean=round(m, 3), max=p) for r, m, p in rows],
                    tiled=tiled, journal_spine_band_2x=band, files=records)
    (out_dir / 'assets.json').write_text(json.dumps(manifest, indent=1) + '\n', encoding='utf-8')
    write_provenance(out_dir, rows, records)
    return rows, tiled, records


def write_provenance(out_dir, rows, records):
    kinds = {}
    for r in records:
        kinds.setdefault(r['kind'], []).append(r)
    lines = [
        '# Ellrijord UI kit assets: provenance',
        '',
        'Generated by `tools/build_ui_kit_assets.py`. Do not edit these files by hand; rerun the tool.',
        '',
        '* **kit**: unmodified copies of `art_source/ui_kit/PNG_2x`',
        '  (the original Tsuki\'s Day Off UI components, exported by the owner). {} files.'.format(len(kinds.get('kit', []))),
        '* **crop**: pixel-identical pieces of kit PNGs (journal halves; dashed frames rebuilt so the dashes tile',
        '  at their own period instead of stretching). {} files.'.format(len(kinds.get('crop', []))),
        '* **drawn**: states the kit does not ship, drawn from the kit CSS and the Pass 2 board helpers.',
        '  {} files.'.format(len(kinds.get('drawn', []))),
        '* **komic**: the KOMIC style\'s own art (game/gui/KOMIC) made stretchable and completed. {} files.'.format(len(kinds.get('komic', []))),
        '* **classic**: two pieces of the Classic style\'s own art, darker behind the words. {} files.'.format(len(kinds.get('classic', []))),
        '* **blur**: pre-blurred copies of the game\'s own menu and news art. {} files.'.format(len(kinds.get('blur', []))),
        '',
        'All PNGs are 2x (`komic/window.png` and `classic/*` are 1x); the game loads them with `oversample=2`, so their logical size is half the pixel size.',
        '',
        '## Drawing check',
        '',
        'Before building, the drawing code redraws kit components and compares them with the kit PNGs',
        '(mean and max absolute difference per channel, 0-255):',
        '',
        '| Kit PNG | Mean | Max |',
        '|---|---|---|',
    ]
    lines += ['| {} | {:.3f} | {} |'.format(r, m, p) for r, m, p in rows]
    lines += ['', '## Files', '', '| File | Kind | Source | Note |', '|---|---|---|---|']
    lines += ['| {} | {} | {} | {} |'.format(r['path'], r['kind'], r['source'], r['note']) for r in records]
    (out_dir / 'PROVENANCE.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--check', action='store_true', help='rebuild in a temp folder and compare with the game copy')
    args = parser.parse_args()
    if args.check:
        with tempfile.TemporaryDirectory(prefix='eui-assets-') as temp:
            temp = Path(temp)
            build(temp)
            fresh = sorted(p.relative_to(temp).as_posix() for p in temp.rglob('*') if p.is_file())
            current = sorted(p.relative_to(OUT).as_posix() for p in OUT.rglob('*') if p.is_file())
            stale = [p for p in fresh if p not in current or not filecmp.cmp(temp / p, OUT / p, shallow=False)]
            extra = [p for p in current if p not in fresh]
            if stale or extra:
                raise SystemExit('Out of date: {}\nNot produced by the tool: {}'.format(stale, extra))
            print('game/gui/ellrijord is up to date ({} files)'.format(len(fresh)))
        return
    if OUT.exists():
        shutil.rmtree(OUT)
    rows, tiled, records = build(OUT)
    for r, m, p in rows:
        print('drawing check {:28s} mean {:.3f} max {}'.format(r, m, p))
    for name, t in tiled.items():
        print('tiled {:16s} borders(2x) {} size {} rebuild error {}'.format(name, t['borders_2x'], t['size_2x'], t['rebuild_error']))
    total = sum((OUT / r['path']).stat().st_size for r in records)
    print('{} files, {:.1f} MB'.format(len(records), total / 1e6))


if __name__ == '__main__':
    sys.exit(main())
