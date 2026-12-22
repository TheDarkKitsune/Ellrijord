"""Contrast of the UI kit's colour pairs (UI Pass 2 B2.1, B2R-02 and B2R-12).

    python -B tools/check_ui_contrast.py                                  the pairs, from game/ui_kit/eui_tokens.rpy
    python -B tools/check_ui_contrast.py --shots output/ui-pass2/b2.1/screenshots --write docs/ui_pass2/phase-B2.1/CONTRAST.md

With --shots it also measures real screenshots: inside each named box it takes the surface (the most common colour) and
the colour furthest from it in luminance, so what is measured is what the player sees, art and anti-aliasing included.
Text must reach 4.5:1, and the edges, tracks and focus rings that show where a control is must reach 3:1 (WCAG 2.2, AA).
Fails when a pair is below its limit.
"""
import argparse
from collections import Counter
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
TOKENS = ROOT / 'game/ui_kit/eui_tokens.rpy'
TEXT, EDGE = 4.5, 3.0


def tokens():
    found = {}
    for name, value in re.findall(r'^\s*(EUI_[A-Z0-9_]+) = "(#[0-9a-f]{6})(?:[0-9a-f]{2})?"', TOKENS.read_text(encoding='utf-8'), re.M):
        found[name] = value
    return found


def luminance(rgb):
    def line(c):
        c = c / 255.0
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (line(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ratio(a, b):
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def rgb(value):
    return tuple(int(value[i:i + 2], 16) for i in (1, 3, 5))


# (theme, what, foreground token or colour, background token or colour, limit)
PAIRS = [
    ('Normal', 'Text on the panel', 'EUI_COCOA', 'EUI_PAPER', TEXT),
    ('Normal', 'Descriptions on the panel', 'EUI_MUTED', 'EUI_PAPER', TEXT),
    ('Normal', 'Group labels, values and chosen rows', 'EUI_ROSE_DEEP', 'EUI_PAPER', TEXT),
    ('Normal', 'Chosen row text on its surface', 'EUI_ROSE_DEEP', 'EUI_PAPER_2', TEXT),
    ('Normal', 'Text on the pink main button', 'EUI_COCOA', 'EUI_PINK', TEXT),
    ('Normal', 'Page list on plum', 'EUI_ON_DARK', 'EUI_PLUM', TEXT),
    ('Normal', 'Edge of buttons, fields, tracks and switches', 'EUI_CONTROL_LINE', 'EUI_PAPER', EDGE),
    ('Normal', 'Focus ring', 'EUI_ROSE', 'EUI_PAPER', EDGE),
    ('High contrast', 'Text and descriptions on the panel', 'EUI_HC_INK', 'EUI_PAPER', TEXT),
    ('High contrast', 'Group labels and values', 'EUI_HC_ACCENT', 'EUI_PAPER', TEXT),
    ('High contrast', 'Text on a chosen or hovered row', 'EUI_HC_INK', 'EUI_HC_TINT', TEXT),
    ('High contrast', 'Chosen row text', 'EUI_HC_ACCENT', 'EUI_HC_TINT', TEXT),
    ('High contrast', 'Text on a filled button', 'EUI_WHITE', 'EUI_HC_ACCENT', TEXT),
    ('High contrast', 'Unavailable control text', 'EUI_HC_OFF_TEXT', '#efe8e2', TEXT),
    ('High contrast', 'Page list on plum', 'EUI_WHITE', 'EUI_PLUM', TEXT),
    ('High contrast', 'Edge of controls', 'EUI_HC_INK', 'EUI_WHITE', EDGE),
    ('High contrast', 'Edge of rows that are not chosen, hairlines', 'EUI_HC_SOFT', 'EUI_PAPER', EDGE),
    ('High contrast', 'Gold focus ring on a filled button', 'EUI_HC_GOLD', 'EUI_HC_ACCENT', EDGE),
    ('High contrast', 'Gold lines on plum', 'EUI_HC_GOLD', 'EUI_PLUM', EDGE),
    ('High contrast', 'Dialogue text on the window over white', '#fffaf4', '#1f2228', TEXT),
]

# (what, screenshot, box x0 y0 x1 y1, limit)
SHOTS = [
    ('Main button text, normal', 'settings-display-en_gb', (1575, 942, 1780, 968), TEXT),
    ('Slider track edge, normal', 'settings-text-en_gb', (900, 362, 1040, 402), EDGE),
    ('Button edge, normal', 'settings-display-en_gb', (960, 500, 1000, 516), EDGE),
    ('Description, normal', 'settings-display-en_gb', (513, 606, 1040, 634), TEXT),
    ('Page list, chosen, high contrast', 'settings-display-high-contrast', (135, 175, 300, 212), TEXT),
    ('Page list, other, high contrast', 'settings-display-high-contrast', (135, 268, 300, 305), TEXT),
    ('Description, high contrast', 'settings-display-high-contrast', (513, 606, 1040, 634), TEXT),
    ('Filled button text, high contrast', 'settings-display-high-contrast', (1570, 942, 1780, 968), TEXT),
    ('Value, high contrast', 'settings-text-high-contrast', (1085, 330, 1153, 356), TEXT),
    ('Slider track, high contrast', 'settings-text-high-contrast', (900, 374, 1140, 390), EDGE),
    ('Reset button edge, high contrast', 'settings-display-high-contrast', (200, 946, 260, 962), EDGE),
    ('Reset button text, high contrast', 'settings-display-high-contrast', (155, 958, 350, 986), TEXT),
    ('Prompt text, high contrast', 'confirm-reset-settings-high-contrast', (640, 495, 1280, 525), TEXT),
    ('Remap warning, high contrast', 'settings-remap-conflict-high-contrast', (640, 510, 1280, 545), TEXT),
    ('Classic dialogue, high contrast', 'probe-say-classic-high-contrast', (420, 915, 1500, 1000), TEXT),
    ('KOMIC dialogue, high contrast', 'probe-say-komic-high-contrast', (440, 930, 1500, 1000), TEXT),
    ('Classic choice, high contrast', 'choice-classic-high-contrast', (740, 270, 1180, 315), TEXT),
    ('Classic choice in focus, high contrast', 'choice-classic-high-contrast', (620, 384, 1300, 428), TEXT),
    ('KOMIC choice, high contrast', 'choice-komic-high-contrast', (770, 240, 1150, 300), TEXT),
    ('KOMIC dialogue at 40% over white', 'say-komic-40-on-bright', (440, 930, 1400, 1000), TEXT),
    ('KOMIC dialogue at 40% over black', 'say-komic-40-on-dark', (440, 930, 1400, 1000), TEXT),
    ('Ellrijord dialogue at 40% over white', 'say-ellrijord-40-on-bright', (340, 805, 1400, 870), TEXT),
    ('Ellrijord dialogue at 40% over black', 'say-ellrijord-40-on-dark', (340, 805, 1400, 870), TEXT),
    ('Ellrijord dialogue, high contrast', 'probe-say-ellrijord-high-contrast', (340, 805, 1400, 870), TEXT),
]
REPORT_ONLY = ()
STORY_PAPER = 'derived/dialogue_box.png'


def measure(path, box):
    from PIL import Image
    colours = Counter(Image.open(path).convert('RGB').crop(box).get_flattened_data())
    # The surface may be slightly graded: group by 8 levels.
    surface = Counter()
    for c, n in colours.items():
        surface[tuple(v // 8 for v in c)] += n
    key = surface.most_common(1)[0][0]
    same = [(c, n) for c, n in colours.items() if tuple(v // 8 for v in c) == key]
    back = max(same, key=lambda cn: cn[1])[0]
    # A handful of stray pixels must not decide it: at least 0.1 % of the box.
    need = max(4, sum(colours.values()) // 1000)
    fore, count = back, 0
    for c, n in sorted(colours.items(), key=lambda cn: -ratio(cn[0], back)):
        count += n
        fore = c
        if count >= need:
            break
    return fore, back, ratio(fore, back)


def komic():
    """[(theme, what, fore, back, ratio, limit)]: KOMIC's words where its glow is weakest behind them, over a pure white
    scene. Narration can fill the whole area, so that is what is measured; a name stands in the middle of its top line."""
    import numpy as np
    from PIL import Image
    text = (ROOT / 'game/ui_kit/eui_dialogue.rpy').read_text(encoding='utf-8')
    number = lambda name: float(re.search(r'define %s = ([0-9.]+)' % name, text).group(1))
    side, edge = (int(v) for v in re.search(r'EUI_KOMIC_WINDOW = \((\d+), (\d+)\)', text).groups())
    glow = np.asarray(Image.open(ROOT / 'game/gui/ellrijord/komic/window.png').getchannel('A')).astype(float) / 255
    height, top, bottom, width = [int(number('EUI_KOMIC_' + n)) for n in ('HEIGHT', 'PAD_TOP', 'PAD_BOTTOM', 'WIDTH')]
    row = lambda y: y if y < edge else (edge if y < height - edge else glow.shape[0] - (height - y))
    col = lambda x: x if x < side else (side if x < 1920 - side else glow.shape[1] - (1920 - x))
    rows, left = [], (1920 - width) // 2
    for opacity in (0.4, 0.6, 0.8, 1.0):
        faint = number('EUI_KOMIC_FAINTEST')
        strength = opacity if opacity >= 0.8 else faint + (opacity - 0.4) / 0.4 * (0.8 - faint)
        # Letters start a few pixels inside the area.
        weakest = min(glow[row(y), col(x)] for y in range(top + 6, height - bottom - 6, 2) for x in range(left + 4, left + width - 4, 4)) * strength
        grey = round(255 * (1 - weakest))
        rows.append(('KOMIC', 'Dialogue at %d%% opacity, weakest spot, white scene' % (opacity * 100), '#f8fcff', '#%02x%02x%02x' % ((grey,) * 3),
                     ratio((248, 252, 255), (grey,) * 3), TEXT))
    for name, what in (('choice', 'Story choice, white scene'), ('choice_hover', 'Story choice in focus, white scene')):
        art = Image.open(ROOT / ('game/gui/ellrijord/komic/%s.png' % name)).convert('RGBA')
        r_, g_, b_, a_ = art.getpixel((art.width // 2, art.height // 2))
        back = tuple(round(v * a_ / 255 + 255 * (1 - a_ / 255)) for v in (r_, g_, b_))
        rows.append(('KOMIC', what, '#f8fcff', '#%02x%02x%02x' % back, ratio((248, 252, 255), back), TEXT))
        if name == 'choice_hover':
            rows.append(('KOMIC', 'Coral edge of the choice in focus', '#ba464c', '#%02x%02x%02x' % back, ratio((186, 70, 76), back), EDGE))
            rows.append(('KOMIC', 'Cream edge of the choice in focus', '#fffaf4', '#%02x%02x%02x' % back, ratio((255, 250, 244), back), EDGE))
    return rows


def classic():
    """The same for Classic: its words, names and focused choice where the art is weakest behind them, over pure white."""
    import numpy as np
    from PIL import Image
    folder = ROOT / 'game/gui/ellrijord/classic'
    window = np.asarray(Image.open(folder / 'window.png').convert('RGBA')).astype(float)[120:250]
    focus = np.asarray(Image.open(folder / 'choice_hover.png').convert('RGBA')).astype(float)[14:56]
    idle = np.asarray(Image.open(folder / 'choice_idle.png').convert('RGBA')).astype(float)[14:56]

    def over(art, x0, x1, scene, pick):
        part = art[:, x0:x1]
        seen = (part[..., 0] * part[..., 3] + scene * (255 - part[..., 3])) / 255
        return (int(round(float(pick(seen)))),) * 3
    code = lambda c: '#%02x%02x%02x' % c
    rows = []
    at = lambda x: int(x * 1905 / 1920)
    for what, fore, x0, x1 in (('Dialogue, weakest spot (x 402 to 1634), white scene', '#f6f1ee', 402, 1634),
                               ("Speaker's name (x 640 to 1280), white scene", '#ff82d7', 640, 1280)):
        back = over(window, at(x0), at(x1), 255, np.max)
        rows.append(('Classic', what, fore, code(back), ratio(rgb(fore), back), TEXT))
    # The band along the bottom of the screen lies over the last line and dims words and window alike (letters end at y 1002).
    band = np.asarray(Image.open(ROOT / 'game/gui/clean_ui/gui/quickmenu_ui.png').convert('RGBA')).astype(float)
    keep = 1 - band[1002 - (1080 - band.shape[0]), :, 3].max() / 255
    fore, back = [tuple(int(round(v * keep)) for v in c) for c in (rgb('#f6f1ee'), over(window, at(402), at(1634), 255, np.max))]
    rows.append(('Classic', 'Dialogue, last line under the bottom band, white scene', code(fore), code(back), ratio(fore, back), TEXT))
    back = over(focus, 80, 830, 255, np.max)
    rows.append(('Classic', 'Story choice in focus, weakest spot, white scene', '#ffffff', code(back), ratio((255,) * 3, back), TEXT))
    back = over(idle, 80, 830, 255, np.max)
    rows.append(('Classic', 'Story choice not in focus, weakest spot, white scene', '#f0f0f0', code(back), ratio(rgb('#f0f0f0'), back), TEXT))
    for name, scene in (('white', 255), ('black', 0)):
        a, b = over(focus, 440, 470, scene, np.mean), over(idle, 440, 470, scene, np.mean)
        rows.append(('Classic', 'Choice in focus beside one that is not, middle, %s scene' % name, code(a), code(b), ratio(a, b), EDGE))
    return rows


def along_choices(shots):
    """[(screenshot, lowest ratio, colours)]: the long choices over a bright scene in the game itself, measured in windows
    of 100 pixels along their whole text area, in every font and at every text size that test_ui_b3.py photographs."""
    import numpy as np
    from PIL import Image
    rows = []
    for path in sorted(shots.glob('choice-*long-on-bright.png')):
        if 'high-contrast' in path.name:
            continue
        image = Image.open(path).convert('RGB')
        a = np.asarray(image).astype(float)
        # Rows of a choice: its surface differs from the bright scene around it (white letters hardly do).
        half = 500 if '-classic' in path.name else 300
        x0, x1 = 960 - half, 960 + half
        scene = np.array([0xfb, 0xf7, 0xee], float)
        inside = (np.abs(a[:880, x0:x1] - scene).max(axis=2) > (40 if '-ellrijord' not in path.name else 2)).mean(axis=1) > 0.3
        bands, start = [], None
        for y, on in enumerate(list(inside) + [False]):
            if on and start is None:
                start = y
            elif not on and start is not None:
                if y - start >= 40:
                    bands.append((start + 14, y - 14))
                start = None
        worst = None
        if len(bands) != 3:
            raise SystemExit('%s: expected three choices, found %s' % (path.name, bands))
        for top, bottom in bands:
            letters = measure(path, (x0, top, x1, bottom))[0]
            for x in range(x0, x1, 100):
                fore, back, value = measure(path, (x, top, x + 100, bottom))
                # Windows without letters, or with no more than the soft edge of one, say nothing.
                if ratio(fore, letters) < 1.3 and (worst is None or value < worst[1]):
                    worst = (path.stem, value, fore, back)
        rows.append(worst or (path.stem, 0.0, (0, 0, 0), (0, 0, 0)))
    return rows


def story():
    """The Ellrijord style: ink on its paper at every opacity over a pure black scene (the paper is light, so black is the
    hard case), the names on their plate, the choices, and the quick menu."""
    import numpy as np
    from PIL import Image
    known, art = tokens(), ROOT / 'game/gui/ellrijord'
    code = lambda c: '#%02x%02x%02x' % tuple(int(round(v)) for v in c)
    pixels = lambda path: np.asarray(Image.open(path).convert('RGBA')).astype(float)
    source = (ROOT / 'game/ui_kit/eui_story_style.rpy').read_text(encoding='utf-8')
    body = re.search(r'return (0\.7 \+ .*)', source).group(1)
    rows = []

    def worst(image, fore, scene, strength=1.0):
        """The surface behind the words where it is hardest to read against, over this scene."""
        h, w = image.shape[:2]
        part = image[h // 3:h - h // 3, w // 3:w - w // 3].reshape(-1, 4)
        alpha = part[:, 3:4] / 255 * strength
        seen = part[:, :3] * alpha + scene * (1 - alpha)
        return min((tuple(int(round(v)) for v in c) for c in np.unique(seen.round(), axis=0)), key=lambda c: ratio(rgb(fore), c))
    paper = pixels(art / STORY_PAPER)
    ink, night_text = known['EUI_COCOA'], known['EUI_ON_DARK']
    for opacity in (0.4, 0.6, 0.8, 1.0):
        strength = eval(body, {'opacity': opacity})
        back = worst(paper, ink, 0, strength)
        rows.append(('Ellrijord', 'Dialogue at %d%% opacity, black scene' % (opacity * 100), ink, code(back), ratio(rgb(ink), back), TEXT))
    plate = pixels(art / 'story/nameplate.png')
    names = [('the usual colour', night_text)] + re.findall(r'^define (\w+) = Character\([^\n]*?color="(#[0-9a-f]{6})"', ''.join(
        f.read_text(encoding='utf-8-sig') for f in (ROOT / 'game/scripts').rglob('*.rpy')), re.M)
    for who, colour in names:
        back = worst(plate, colour, 255)
        rows.append(('Ellrijord', "Speaker's name, %s, white scene" % who, colour, code(back), ratio(rgb(colour), back), TEXT))
    for name, what, fore in (('choice', 'Story choice', ink), ('choice_hover', 'Story choice in focus', ink), ('quick_hover', 'Quick menu, in focus', ink), ('quick_on', 'Quick menu, switched on', '#ffffff')):
        for scene, value in (('white', 255), ('black', 0)):
            under = pixels(art / ('story/%s.png' % name))
            if name.startswith('quick'):
                bar = worst(pixels(art / 'story/choice.png'), fore, value)
                back = worst(under, fore, np.array(bar, float))
            else:
                back = worst(under, fore, value)
            rows.append(('Ellrijord', '%s, %s scene' % (what, scene), fore, code(back), ratio(rgb(fore), back), TEXT))
    # What shows the focus is the edge: rose and twice as thick, where the others have a thin brown one.
    focus = Image.open(art / 'story/choice_hover.png').convert('RGBA')
    edge, inside = focus.getpixel((focus.width // 2, 16))[:3], focus.getpixel((focus.width // 2, focus.height // 2))[:3]
    rows.append(('Ellrijord', 'Edge of the choice in focus, on its own surface', code(edge), code(inside), ratio(edge, inside), EDGE))
    rows.append(('Ellrijord', 'Edge of the choice in focus, beside the paper of the others', code(edge), known['EUI_PAPER'], ratio(edge, rgb(known['EUI_PAPER'])), EDGE))
    usual = Image.open(art / 'story/choice.png').convert('RGBA')
    rows.append(('Ellrijord', 'Edge of a choice, on its paper', code(usual.getpixel((usual.width // 2, 13))[:3]), known['EUI_PAPER'], ratio(usual.getpixel((usual.width // 2, 13))[:3], rgb(known['EUI_PAPER'])), EDGE))
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--shots', type=Path)
    parser.add_argument('--choices', type=Path, help='screenshots of test_ui_b3.py, to measure long choices over a bright scene')
    parser.add_argument('--write', type=Path)
    args = parser.parse_args()
    known = tokens()
    colour = lambda v: v if v.startswith('#') else known[v]
    failed, rows, seen = [], [], []
    for theme, what, fore, back, limit in PAIRS:
        value = ratio(rgb(colour(fore)), rgb(colour(back)))
        rows.append((theme, what, colour(fore), colour(back), value, limit))
        if value < limit:
            failed.append('%s, %s: %.2f' % (theme, what, value))
    for row in komic() + classic() + story():
        rows.append(row)
        if row[4] < row[5]:
            failed.append('%s, %s: %.2f' % (row[0], row[1], row[4]))
    if args.shots:
        for what, name, box, limit in SHOTS:
            fore, back, value = measure(args.shots / (name + '.png'), box)
            seen.append((what, name, '#%02x%02x%02x' % fore, '#%02x%02x%02x' % back, value, limit))
            if value < limit and what not in REPORT_ONLY:
                failed.append('%s (%s): %.2f' % (what, name, value))
    lines = ['# Contrast', '', 'Made by `tools/check_ui_contrast.py`. Text needs 4.5:1. Edges, tracks and focus rings need 3:1.', '',
             '## Colour pairs', '', '| Theme | Pair | Colours | Ratio | Needs |', '|---|---|---|---|---|']
    lines += ['| %s | %s | `%s` on `%s` | %.2f | %.1f |' % r for r in rows]
    if seen:
        lines += ['', '## Measured in screenshots', '',
                  'The most common colour in a small area of the real screen, and the colour furthest from it.', '',
                  '| What | Screenshot | Colours | Ratio | Needs |', '|---|---|---|---|---|']
        lines += ['| %s | `%s` | `%s` on `%s` | %.2f | %s |' % (w, n, f, b, v, 'reported only' if w in REPORT_ONLY else '%.1f' % l)
                  for w, n, f, b, v, l in seen]
    if args.choices:
        lines += ['', '## Long choices over a bright scene, measured in the game', '',
                  'The lowest value in any window of 100 pixels along the words, in focus and not. Text needs 4.5:1.', '', '| Screenshot | Colours | Lowest ratio |', '|---|---|---|']
        for name, value, fore, back in along_choices(args.choices):
            lines.append('| `%s` | `#%02x%02x%02x` on `#%02x%02x%02x` | %.2f |' % ((name,) + tuple(fore) + tuple(back) + (value,)))
            if value < TEXT:
                failed.append('%s: %.2f' % (name, value))
    text = '\n'.join(lines) + '\n'
    if args.write:
        args.write.parent.mkdir(parents=True, exist_ok=True)
        args.write.write_text(text, encoding='utf-8', newline='\n')
    print(text)
    if failed:
        raise SystemExit('Too low: ' + '; '.join(failed))
    print('All %d pairs pass.' % (len(rows) + len([s for s in seen if s[0] not in REPORT_ONLY])))


if __name__ == '__main__':
    main()
