"""Draws the main menu's own art: logo, panel, buttons, icons and capsule, for the light, dark and twilight menus.

    python -B tools/build_main_menu_assets.py            into game/gui/main_menu/
    python -B tools/build_main_menu_assets.py --check    draw again in a temporary folder and compare
    python -B tools/build_main_menu_assets.py --out DIR  somewhere else

Everything is twice its size on the 1920x1080 canvas; the game draws it with oversample=2. The owner's design is
art_source/main_menu/reference.png. The letters of the title are traced from it; everything else is drawn here, so no
part of the picture itself is in the game. Positions marked "zoom" were read from enlarged pieces of that picture.
The falling petals (petals/) follow the painted one in game/gui/menu/petal.png, which is the first of them, at the size it is shown.
The subtitle is set in Lora (SIL OFL 1.1, game/fonts/lora).
"""
import argparse
from concurrent.futures import ProcessPoolExecutor
import filecmp
import math
from pathlib import Path
import sys
import tempfile

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / 'art_source/main_menu/reference.png'
PAINTED_PETAL = ROOT / 'game/gui/menu/petal.png'
OUT = ROOT / 'game/gui/main_menu'
LORA = ROOT / 'game/fonts/lora/Lora-Italic-VariableFont_wght.ttf'
SS = 3                      # drawn this much larger, then reduced
K = 1920 / 1672.0           # a pixel of the reference on the game's canvas

THEMES = {
    'light': dict(
        title=[(0, '#4d1f45'), (.42, '#86305a'), (.78, '#c4486c'), (.9, '#dc7079'), (1, '#f0a98f')], title_edge='#fff6ee', subtitle='#64202f',
        glow='#fff0e4', glow_power=(1.0, .95), leaf='#6d2f4d', leaf_rose='#cf5f80', leaf_pale='#f4b3bb', flourish='#eeb0b4',
        petal='#fff8f6', petal_in='#f9b9c8', petal_line='#d9577f', gold=('#fff0cf', '#f6c48d', '#dd8d64'), arc='#fff0cf',
        panel=('#fff5ee', '#fde7e2'), band=('#fbd9d2', '#f3a9b2'), band_light='#fff6f0', line='#d98594', sprig_gold=('#d9ab62', '#a97a3c'),
        button=('#fffaf5', '#fdeee5'), button_line='#edcfc6', shadow='#8a4a5a', primary=('#dc6896', '#c24d7a', '#a53b66'), primary_line='#8f3058',
        stitch='#ec9cac', gem=('#f193ae', '#c24a72')),
    'dark': dict(
        title=[(0, '#fff6ee'), (.4, '#ffd9e2'), (.75, '#f59dbb'), (.9, '#f0a58f'), (1, '#f6cf9a')], title_edge='#4a2350', subtitle='#ffeadb',
        glow='#2a1540', glow_power=(.95, .9), leaf='#d987a6', leaf_rose='#f0a0b8', leaf_pale='#b76a92', flourish='#a35f8c',
        petal='#fff1f3', petal_in='#f19db7', petal_line='#c24a78', gold=('#fff3d2', '#f3c987', '#c98452'), arc='#ffe3ae',
        panel=('#39294c', '#271b38'), band=('#6a4a72', '#4d3560'), band_light='#a87f9c', line='#d9ab72', sprig_gold=('#e8c27a', '#b98a4c'),
        button=('#523d63', '#443154'), button_line='#8a6c96', shadow='#0c0716', primary=('#d45f8e', '#bb4774', '#9c3660'), primary_line='#f0a0b8',
        stitch='#c58aa8', gem=('#f7abc2', '#c24a78')),
    'twilight': dict(
        title=[(0, '#3f1f63'), (.42, '#7b3483'), (.78, '#c14f8d'), (.9, '#dd7487'), (1, '#f2ad8e')], title_edge='#fdf1fb', subtitle='#4d2060',
        glow='#f7e4fa', glow_power=(1.0, .92), leaf='#5b3277', leaf_rose='#b45fa8', leaf_pale='#dcaee0', flourish='#d3a5dc',
        petal='#fff6fd', petal_in='#e9b4e3', petal_line='#a64f9f', gold=('#fff0cf', '#f7c391', '#dc8a72'), arc='#ffe9cf',
        panel=('#f8effb', '#efdcf2'), band=('#e6c9ec', '#c799d3'), band_light='#fdf5ff', line='#a56bb4', sprig_gold=('#d3a266', '#a0703f'),
        button=('#fdf8ff', '#f5e8f7'), button_line='#d5b8dd', shadow='#4d2a66', primary=('#b766b4', '#9b4a9b', '#7d3a84'), primary_line='#672d70',
        stitch='#b98ac8', gem=('#d58ad0', '#8d4396')),
}
INK, ACCENT, GOLD = '#2a1a17', '#7a2446', '#ffd76a'         # high contrast, as in game/ui_kit/eui_tokens.rpy


# ------------------------------------------------------------------ drawing

def rgb(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def mix(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(rgb(a), rgb(b)))


def bezier(points, n=40):
    """A smooth line through all the points (Catmull-Rom)."""
    P = [np.array(p, float) for p in points]
    P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
    out = []
    for i in range(1, len(P) - 2):
        for t in np.linspace(0, 1, n, endpoint=False):
            a, b, c, d = P[i - 1:i + 3]
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out + [P[-2]])


def curve(p0, p1, p2, p3, n=30):
    t = np.linspace(0, 1, n)[:, None]
    p0, p1, p2, p3 = (np.array(p, float) for p in (p0, p1, p2, p3))
    return (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t * t * p2 + t ** 3 * p3


class Canvas:
    """RGBA picture; positions are given in units, `unit` output pixels each, from `origin`."""

    def __init__(self, w, h, unit=2.0, origin=(0, 0)):
        self.size = (w, h)
        self.k, self.o = unit * SS, np.array(origin, float)
        self.px = np.zeros((h * SS, w * SS, 4), np.float32)       # colour times alpha, alpha

    def blend(self, cover, color, x=0, y=0):
        h, w = cover.shape
        c = np.asarray(color, np.float32) / 255
        c = np.broadcast_to(c, (h, w, 3))
        a = cover[..., None].astype(np.float32)
        part = self.px[y:y + h, x:x + w]
        part[...] = np.concatenate([c * a, a], 2) + part * (1 - a)

    def cover(self, points):
        P = (np.asarray(points, float) - self.o) * self.k
        H, W = self.px.shape[:2]
        x0, y0 = np.clip(np.floor(P.min(0)).astype(int) - 1, 0, (W, H))
        x1, y1 = np.clip(np.ceil(P.max(0)).astype(int) + 2, 0, (W, H))
        if x1 <= x0 or y1 <= y0:
            return None, 0, 0
        im = Image.new('L', (int(x1 - x0), int(y1 - y0)), 0)
        ImageDraw.Draw(im).polygon([tuple(p) for p in P - (x0, y0)], fill=255)
        return np.asarray(im, np.float32) / 255, int(x0), int(y0)

    def grid(self, shape, x, y):
        """The unit positions of a piece's pixels."""
        h, w = shape
        return (np.arange(w) + x)[None, :] / self.k + self.o[0], (np.arange(h) + y)[:, None] / self.k + self.o[1]

    def poly(self, points, color, alpha=1.0, shade=None):
        m, x, y = self.cover(points)
        if m is None:
            return
        if shade is not None:                       # shade(X, Y) -> 0..1 between the two colours of `color`
            t = np.clip(shade(*self.grid(m.shape, x, y)), 0, 1)
            t = np.broadcast_to(t, m.shape)[..., None]
            color = np.array(rgb(color[0])) * (1 - t) + np.array(rgb(color[1])) * t
        else:
            color = rgb(color) if isinstance(color, str) else color
        self.blend(m * alpha, color, x, y)

    def stroke(self, path, w0, w1, color, alpha=1.0, wm=None):
        """A line along `path`, its width going from w0 (over wm in the middle) to w1."""
        P = np.asarray(path, float)
        d = np.gradient(P, axis=0)
        n = np.stack([-d[:, 1], d[:, 0]], 1) / np.maximum(np.hypot(*d.T), 1e-6)[:, None]
        t = np.linspace(0, 1, len(P))
        w = np.interp(t, [0, 1], [w0, w1]) if wm is None else np.interp(t, [0, .5, 1], [w0, wm, w1])
        self.poly(np.concatenate([P + n * w[:, None] / 2, (P - n * w[:, None] / 2)[::-1]]), color, alpha)
        for p, r in ((P[0], w0 / 2), (P[-1], w1 / 2)):
            if r > .4:
                self.dot(p, r, color, alpha)

    def dot(self, p, r, color, alpha=1.0):
        a = np.linspace(0, 2 * math.pi, 40)
        self.poly(np.stack([p[0] + r * np.cos(a), p[1] + r * np.sin(a)], 1), color, alpha)

    def alpha(self):
        return Image.fromarray((self.px[..., 3] * 255).astype(np.uint8))

    def under(self, cover, color):
        """Puts a colour beneath everything drawn so far."""
        c = np.asarray(rgb(color), np.float32) / 255
        a = cover[..., None].astype(np.float32)
        self.px = self.px + np.concatenate([np.broadcast_to(c, a.shape[:2] + (3,)) * a, a], 2) * (1 - self.px[..., 3:])

    def image(self):
        w, h = self.size
        p = self.px.reshape(h, SS, w, SS, 4).mean((1, 3))
        a = p[..., 3:]
        c = np.where(a > 1e-4, p[..., :3] / np.maximum(a, 1e-4), 0)
        return Image.fromarray((np.clip(np.concatenate([c, a], 2), 0, 1) * 255 + .5).astype(np.uint8), 'RGBA')


def blurred(im, radius):
    """A soft copy of a mask. Worked out on a small copy, where a wide blur is quick."""
    f = max(1, int(radius // 6))
    small = im.resize((max(1, im.width // f), max(1, im.height // f)), Image.BOX).filter(ImageFilter.GaussianBlur(radius / f))
    return np.asarray(small.resize(im.size, Image.BICUBIC), np.float32) / 255


def leaf(c, base, tip, width, color, vein=None, light=.22):
    b, t = np.array(base, float), np.array(tip, float)
    d = t - b
    n = np.array([-d[1], d[0]]) / np.hypot(*d) * width / 2
    up = curve(b, b + d * .22 + n * 1.35, b + d * .68 + n * 1.25, t)
    down = curve(b, b + d * .22 - n * 1.35, b + d * .68 - n * 1.25, t)
    base_c = rgb(color) if isinstance(color, str) else color
    c.poly(np.concatenate([up, down[::-1]]), base_c)
    mid = curve(b, b + d * .33 + n * .12, b + d * .66 + n * .12, t)
    c.poly(np.concatenate([up, mid[::-1]]), tuple(v + (255 - v) * light for v in base_c))       # the lit half
    if vein:
        c.stroke(mid[2:-5], width * .05, width * .02, vein, .8)


def blossom(c, at, R, turn, T, petals=(0, 1, 2, 3, 4), stamens=True):
    x, y = at
    half = np.concatenate([curve((.02, 0), (.12, -.16), (.30, -.46), (.62, -.455)), curve((.62, -.455), (.86, -.45), (1.0, -.26), (1.0, -.105)),
                           curve((1.0, -.105), (.94, -.07), (.88, -.03), (.84, 0), 8)])
    shape = np.concatenate([half, (half * (1, -1))[::-1]])
    for i in petals:
        a = math.radians(turn + i * 72)
        m = np.array([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]])
        c.poly((shape * 1.0) @ m * R + (x, y), T['petal_line'])
        inner = (shape - (.52, 0)) * (.93, .885) + (.52, 0)
        c.poly(inner @ m * R + (x, y), (T['petal_in'], T['petal']), shade=lambda X, Y: (np.hypot(X - x, Y - y) / R - .08) / .62)
        for k in (-.16, 0, .16):
            c.stroke(curve((.30, k * .8), (.45, k * 1.1), (.58, k * 1.3), (.70, k * 1.5)) @ m * R + (x, y), .012 * R, .004 * R, T['petal_in'], .55)
    if stamens:
        c.dot((x, y), .10 * R, T['petal_line'], .9)
        for i in range(10):
            a = math.radians(turn + 18 + i * 36)
            r = R * (.40 if i % 2 else .30)
            q = (x + r * math.cos(a), y + r * math.sin(a))
            c.stroke(np.linspace((x, y), q, 6), .022 * R, .012 * R, T['petal_line'], .85)
            c.dot(q, .032 * R, T['gold'][2])
        c.dot((x, y), .055 * R, T['gold'][1])


def star(c, at, up, side, waist, colors, down=None, diagonal=0):
    """A compass star with lit and shaded sides."""
    x, y = at
    down = down or up
    if diagonal:
        for a in (45, 135, 225, 315):
            q = (x + diagonal * math.cos(math.radians(a)), y + diagonal * math.sin(math.radians(a)))
            for s, col in ((90, colors[1]), (-90, colors[2])):
                e = math.radians(a + s)
                c.poly([(x, y), q, (x + waist * .55 * math.cos(e), y + waist * .55 * math.sin(e))], col)
    w = waist * .7071
    tips = [((x, y - up), (x - w, y - w), (x + w, y - w)), ((x + side, y), (x + w, y - w), (x + w, y + w)),
            ((x, y + down), (x + w, y + w), (x - w, y + w)), ((x - side, y), (x - w, y + w), (x - w, y - w))]
    for i, (tip, a, b) in enumerate(tips):
        c.poly([(x, y), tip, a], colors[0] if i in (0, 3) else colors[1])
        c.poly([(x, y), tip, b], colors[1] if i in (0, 3) else colors[2])


def sparkle(c, at, r, color, alpha=1.0):
    x, y = at
    p = []
    for i in range(4):
        a, b = math.radians(90 * i - 90), math.radians(90 * i)
        A, B = (x + r * math.cos(a), y + r * math.sin(a)), (x + r * math.cos(b), y + r * math.sin(b))
        m = (x + r * .14 * (math.cos(a) + math.cos(b)), y + r * .14 * (math.sin(a) + math.sin(b)))
        p.append(curve(A, m, m, B, 16))
    c.poly(np.concatenate(p), color, alpha)


# ------------------------------------------------------------------ logo

ZOOM = 3.0                  # the piece of the reference from (510, 0), three times its size
LOGO = (760, 306)           # on the canvas
LOGO_AT = (-6 * ZOOM / K, 0)


def title_cover(c):
    """The title's letters, traced from the reference: where it is darker than the light around them."""
    ref = Image.open(REFERENCE).convert('RGB').crop((510, 0, 1160, 270))
    ref = np.asarray(ref, np.float32)
    g = np.clip(ref[..., 1] + 4 * np.clip(ref[..., 2] - ref[..., 0] - 2, 0, 60), 0, 255)       # the evening sky is dark too, but blue
    H, W = c.px.shape[:2]
    # Same place and size as on the canvas.
    s = c.k * ZOOM                                 # canvas pixels per pixel of the reference
    ox, oy = c.o * -c.k
    big = Image.fromarray(g).resize((round(650 * s), round(270 * s)), Image.BICUBIC).convert('L').filter(ImageFilter.GaussianBlur(s * .55))
    field = np.full((H, W), 255, np.float32)
    x, y = round(ox), round(oy)
    a = np.asarray(big)
    h, w = min(H - y, a.shape[0]), min(W - x, a.shape[1])
    field[y:y + h, x:x + w] = a[:h, :w]
    X, Y = c.grid((H, W), 0, 0)
    limit = np.interp(Y, [0, 540, 600, 640], [150, 160, 198, 204])
    m = np.clip((limit - field) / 14 + .5, 0, 1)
    # Only the letters: not the leaves, the star, the subtitle or the strokes underneath.
    top = np.select([X < 785, X < 940, X < 1120, X < 1572, X < 1640], [260, 340, 284, 345, 222], 208)
    low = np.select([X < 330, X < 905, X < 1062], [582, 588, 640], 560)
    keep = (X > 240) & (X < 1680) & (Y > top) & (Y < low)
    keep &= ~((X > 1652) & (Y > 420)) & ~((X < 262) & (Y < 560)) & ~((X > 905) & (X < 1035) & (Y < 286)) & ~((X < 318) & (Y < 380)) & ~((X > 858) & (X < 905) & (Y > 564)) & ~((X > 565) & (X < 590) & (Y < 300))
    return m * keep


def logo(T):
    c = Canvas(LOGO[0] * 2, LOGO[1] * 2, unit=2 * K / ZOOM, origin=LOGO_AT)
    # The arc and its little stars
    a = np.radians(np.linspace(-153, -27, 120))
    c.stroke(np.stack([972 + 438 * np.cos(a), 500 + 438 * np.sin(a)], 1), 1.5, 1.5, T['arc'], 1, wm=9)
    for x, y, r in ((675, 170, 25), (634, 213, 16), (1248, 166, 25), (1296, 214, 16), (727, 128, 8)):
        sparkle(c, (x, y), r, T['gold'][0])
        sparkle(c, (x, y), r * .55, T['gold'][1])
    # Left branch
    stem = bezier([(262, 660), (190, 600), (140, 520), (120, 440), (128, 380), (150, 345)])
    c.stroke(stem, 10, 3, T['leaf'])
    c.stroke(bezier([(340, 678), (390, 688), (442, 687)]), 10, 2, T['leaf'])
    for b, t, w, col in (((130, 380), (117, 303), 30, 'leaf'), ((136, 366), (211, 286), 34, 'leaf_rose'), ((132, 386), (195, 360), 28, 'leaf'),
                         ((120, 484), (57, 407), 40, 'leaf'), ((166, 574), (178, 482), 42, 'leaf_rose'), ((168, 594), (63, 558), 42, 'leaf_rose'),
                         ((250, 660), (228, 556), 46, 'leaf_pale'), ((250, 668), (150, 660), 44, 'leaf_pale')):
        leaf(c, b, t, w, T[col], vein=T['title_edge'])
    c.stroke(bezier([(124, 462), (136, 440), (150, 430)]), 3, 1.5, T['leaf'])
    blossom(c, (222, 690), 46, 160, T, petals=(0, 1, 4), stamens=False)
    # Right branch
    stem = bezier([(1494, 690), (1610, 662), (1715, 605), (1790, 530), (1824, 460), (1822, 415)])
    c.stroke(stem, 3, 6, T['leaf'], wm=11)
    for b, t, w, col in (((1826, 456), (1883, 393), 36, 'leaf'), ((1792, 528), (1772, 468), 32, 'leaf'), ((1786, 536), (1877, 514), 38, 'leaf'),
                         ((1692, 612), (1803, 630), 40, 'leaf_rose'), ((1602, 660), (1652, 564), 38, 'leaf_pale'), ((1680, 606), (1725, 512), 28, 'leaf_pale'),
                         ((1600, 662), (1692, 690), 14, 'leaf_pale'), ((1770, 330), (1748, 262), 34, 'leaf_pale'), ((1800, 325), (1824, 260), 34, 'leaf_pale')):
        leaf(c, b, t, w, T[col], vein=T['title_edge'])
    # The breath of wind under the title
    for path, w in (([(668, 606), (740, 596), (810, 592), (868, 604)], 13), ([(1085, 612), (1110, 604), (1138, 588)], 7),
                    ([(1142, 603), (1260, 586), (1380, 584), (1500, 604), (1590, 578)], 17), ([(1300, 602), (1420, 604), (1520, 612)], 7),
                    ([(1480, 592), (1580, 574), (1660, 540), (1697, 492), (1690, 456), (1672, 440)], 9)):
        c.stroke(bezier(path), 1, 1, T['flourish'], .9, wm=w)
    leaf(c, (892, 610), (868, 572), 18, T['flourish'])
    # The title, with a fine light edge
    m = title_cover(c)
    H, W = m.shape
    im = Image.fromarray((m * 255).astype(np.uint8))
    edge = np.clip(blurred(im, c.k * 2.6) * 3.2, 0, 1)
    c.blend(edge, rgb(T['title_edge']))
    _x, Y = c.grid((H, W), 0, 0)
    stops = T['title']
    t = np.clip((Y - 225) / (632 - 225), 0, 1)
    col = np.stack([np.interp(t, [s for s, _c in stops], [rgb(v)[i] for _s, v in stops]) for i in range(3)], 2)
    c.blend(m, np.broadcast_to(col, (H, W, 3)))
    # Light from above left, on the letters' edges
    s = int(c.k * 2)
    lit = np.clip(m - np.roll(np.roll(m, s, 0), s, 1), 0, 1) * m
    c.blend(lit * .32, (255, 235, 240))
    # Subtitle
    f = ImageFont.truetype(str(LORA), 100)
    f.set_variation_by_axes([660])
    text = 'Tales of Light and Void'
    box = f.getbbox(text)
    size = 100 * (966 * c.k) / (box[2] - box[0])
    f = ImageFont.truetype(str(LORA), round(size))
    f.set_variation_by_axes([660])
    im = Image.new('L', (W, H), 0)
    ImageDraw.Draw(im).text(((482 - c.o[0]) * c.k, (708 - c.o[1]) * c.k), text, font=f, fill=255, anchor='ls')
    m = np.asarray(im, np.float32) / 255
    c.blend(np.clip(blurred(im, c.k * 2.2) * 2.6, 0, 1), rgb(T['title_edge']))
    c.blend(m, rgb(T['subtitle']))
    blossom(c, (315, 672), 74, -92, T)
    blossom(c, (1790, 366), 80, -90, T)
    star(c, (970, 172), 138, 126, 27, T['gold'], down=126, diagonal=86)
    # The light it stands in: close and bright, then wide and faint, and a little shadow
    shape = c.alpha()
    near, wide = T['glow_power']
    glow = 1 - (1 - np.clip(blurred(shape, c.k * 9) * 1.9, 0, 1) * near) * (1 - np.clip(blurred(shape, c.k * 26) * 1.35, 0, 1) * wide)
    fade = np.minimum(np.clip(np.minimum(np.arange(H), np.arange(H)[::-1]) / (c.k * 24), 0, 1)[:, None], np.clip(np.minimum(np.arange(W), np.arange(W)[::-1]) / (c.k * 24), 0, 1)[None, :])
    c.under(glow * fade * fade * (3 - 2 * fade), T['glow'])
    return c.image()


# ------------------------------------------------------------------ panel

PANEL = (538, 420)          # width on the canvas; the height stretches
SHADOW = 26                 # room around it for the shadow


def panel_path(inset=0.0, h=PANEL[1]):
    """The panel's outline: round corners, a small point at the top, a wave at the bottom."""
    w, r = PANEL[0] / 2.0, 82.0
    x = np.linspace(-w + r, w - r, 400)
    top = -11 * np.exp(-(np.abs(x) / 13.0) ** 1.25)
    low = h - 11 * np.exp(-((np.abs(x) - 128) / 34.0) ** 2)
    q = np.linspace(0, math.pi / 2, 40)
    e = 2 / 2.35                                    # a little squarer than a circle
    cs, sn = np.cos(q) ** e, np.sin(q) ** e
    P = np.concatenate([np.stack([x, top], 1), np.stack([w - r + r * sn, r - r * cs], 1), np.stack([w - r + r * cs, h - r + r * sn], 1),
                        np.stack([x[::-1], low[::-1]], 1), np.stack([-w + r - r * sn, h - r + r * cs], 1), np.stack([-w + r - r * cs, r - r * sn], 1)])
    if inset:
        d = np.roll(P, -2, 0) - np.roll(P, 2, 0)
        n = np.stack([-d[:, 1], d[:, 0]], 1) / np.maximum(np.hypot(*d.T), 1e-6)[:, None]
        P = P + n * inset
    return P


def panel(T, contrast=False):
    c = Canvas((PANEL[0] + 2 * SHADOW) * 2, (PANEL[1] + 2 * SHADOW) * 2, origin=(-PANEL[0] / 2 - SHADOW, -SHADOW))
    if contrast:
        c.poly(panel_path(), INK)
        c.poly(panel_path(3), '#ffffff')
        c.poly(panel_path(8), ACCENT)
        c.poly(panel_path(10), '#ffffff')
        return c.image()
    shade = lambda X, Y: (Y - 90) / (PANEL[1] - 180.0)
    c.poly(panel_path(), T['band'], shade=shade)
    c.poly(panel_path(1.4), T['band_light'], .75)
    c.poly(panel_path(3.2), T['band'], shade=shade)
    c.poly(panel_path(7.4), T['line'])
    c.poly(panel_path(8.8), T['panel'], shade=shade)
    shape = c.alpha()
    s = np.roll(blurred(shape, c.k * 8), int(c.k * 5), 0) * .42
    c.under(s, T['shadow'])
    return c.image()


Z4 = 4 / K                  # a unit of the 4x pieces ("zoom") on the canvas


def sprig(T, top=True):
    """The little branch in the panel's left corners (the right ones are its mirror image)."""
    if top:
        c = Canvas(156, 144, unit=2 / Z4, origin=(125, 118))
        c.stroke(bezier([(140, 366), (155, 310), (180, 262), (235, 200), (300, 164)]), 7, 3, mix(T['sprig_gold'][1], T['petal_line'], .35))
        for b, t, w, col in (((180, 262), (158, 194), 36, T['petal_line']), ((182, 266), (258, 247), 36, T['petal_line']), ((228, 207), (272, 131), 34, T['sprig_gold'][0]),
                             ((264, 188), (342, 205), 28, T['sprig_gold'][0]), ((294, 168), (388, 131), 34, T['sprig_gold'][0])):
            leaf(c, b, t, w, col, vein=T['sprig_gold'][1] if col != T['petal_line'] else T['petal_line'])
    else:
        c = Canvas(168, 108, unit=2 / Z4, origin=(140, 240))
        c.stroke(bezier([(426, 426), (350, 414), (280, 382), (215, 328)]), 2, 5, T['sprig_gold'][1], wm=5)
        for b, t, w in (((220, 334), (153, 249), 46), ((230, 364), (152, 349), 26), ((298, 380), (270, 309), 32), ((302, 408), (226, 406), 28), ((348, 396), (321, 359), 14)):
            leaf(c, b, t, w, T['sprig_gold'][0], vein=T['sprig_gold'][1])
    return c.image()


def panel_blossom(T):
    c = Canvas(496, 160, unit=2 / Z4, origin=(962 - 124 * Z4, 322))
    for s in (1, -1):
        f = lambda *p: [(962 + s * (x - 962), y) for x, y in p]
        g0, g1 = T['sprig_gold']
        c.stroke(bezier(f((720, 505), (650, 462), (605, 402), (560, 381), (508, 391))), 10, 3, g0, wm=9)
        c.stroke(bezier(f((632, 440), (600, 437), (570, 432), (552, 416), (566, 410))), 7, 4, g0)
        for b, t, w in (((760, 492), (540, 526), 34), ((790, 500), (608, 530), 36)):
            leaf(c, *f(b, t), w, g0, vein=g1)
        for b, t, w in (((880, 474), (778, 404), 46), ((820, 476), (678, 407), 48), ((890, 480), (738, 540), 62)):
            leaf(c, *f(b, t), w, T['petal_line'], vein=T['petal_in'], light=.30)
    blossom(c, (962, 468), 128, -90, T)
    shape = c.alpha()
    c.under(np.clip(blurred(shape, c.k * 10) * .8, 0, .7), T['glow'])
    return c.image()


def divider(T):
    """The line with a star under the panel's upper edge, and the jewel on its point."""
    c = Canvas(560, 180, origin=(-140, -42))
    y = 28
    for s in (1, -1):
        c.stroke(np.linspace((s * 31, y), (s * 134, y), 30), 2.4, .4, T['gem'][1])
        c.dot((s * 31, y), 3.2, T['gem'][1])
        c.dot((s * 25, -15), 1.8, T['gem'][1])
    lit = '#%02x%02x%02x' % tuple(int(v) for v in mix(T['gem'][0], '#ffffff', .35))
    for at, r in (((0, y), 16.5), ((0, -15), 12)):
        star(c, at, r, r, r * .36, (lit, T['gem'][0], T['gem'][1]))
    return c.image()


# ------------------------------------------------------------------ controls

BUTTON = (404, 59)
ROOM = 10                   # around a button, for its shadow


def capsule_path(w, h, inset=0.0, x=0, y=0):
    r = h / 2.0 - inset
    a = np.linspace(-math.pi / 2, math.pi / 2, 60)
    R = np.stack([x + w - h / 2.0 + r * np.cos(a), y + h / 2.0 + r * np.sin(a)], 1)
    L = np.stack([x + h / 2.0 - r * np.cos(a), y + h / 2.0 - r * np.sin(a)], 1)
    return np.concatenate([R, L])


TILE = (60, 60)             # the square buttons, top right


def tile_path(w, h, inset=0.0, x=0, y=0):
    """A rounded square. The corners of the rings around it follow its own."""
    r = 17 + (w - TILE[0]) / 2.0 - inset
    q = np.linspace(0, math.pi / 2, 30)
    e = 2 / 2.35
    s, k = r * np.sin(q) ** e, r * np.cos(q) ** e
    x0, y0, x1, y1 = x + inset, y + inset, x + w - inset, y + h - inset
    return np.concatenate([np.stack([x1 - r + s, y0 + r - k], 1), np.stack([x1 - r + k, y1 - r + s], 1),
                           np.stack([x0 + r - s, y1 - r + k], 1), np.stack([x0 + r - k, y0 + r - s], 1)])


def badge(T, contrast=False):
    """The mark on the News button while there is something to read: 22 across, with a star."""
    c = Canvas(56, 56, origin=(-14, -14))
    c.dot((0, 0), 12.6, '#ffffff')
    c.dot((0, 0), 11, ACCENT if contrast else T['primary'][1])
    sparkle(c, (0, 0), 7.4, '#ffffff')
    if not contrast:
        c.under(np.roll(blurred(c.alpha(), c.k * 1.4), int(c.k * 1), 0) * .4, T['shadow'])
    return c.image()


def button(T, kind, contrast=False, size=BUTTON, path=capsule_path):
    w, h = size
    c = Canvas((w + 2 * ROOM) * 2, (h + 2 * ROOM) * 2, origin=(-ROOM, -ROOM))
    if kind == 'ring':
        c.poly(path(w + 16, h + 16, x=-8, y=-8), GOLD if contrast else '#fff6df')
        c.poly(path(w + 12, h + 12, x=-6, y=-6), INK if contrast else '#c98a2b')
        hole, x, y = c.cover(path(w + 4, h + 4, x=-2, y=-2))
        c.px[y:y + hole.shape[0], x:x + hole.shape[1]] *= (1 - hole)[..., None]
        return c.image()
    if contrast:
        dark = kind != 'idle'
        c.poly(path(w, h), INK)
        c.poly(path(w, h, 2.5), ACCENT if dark else '#ffffff')
        return c.image()
    if kind == 'idle':
        c.poly(path(w, h), T['button_line'])
        c.poly(path(w, h, 1), T['button'], shade=lambda X, Y: Y / h)
    else:
        a, b, d = T['primary']
        if kind == 'primary_hover':
            a, b, d = ('#%02x%02x%02x' % tuple(int(v) for v in mix(x, T['primary'][2], .30)) for x in (a, b, d))
        c.poly(path(w, h), T['primary_line'])
        c.poly(path(w, h, 1.2), (a, b), shade=lambda X, Y: Y / (h * .5))
        low, x, y = c.cover(path(w, h, 1.2))
        _X, Y = c.grid(low.shape, x, y)
        c.blend(low * np.clip((Y - h * .5) / (h * .5), 0, 1), rgb(d), x, y)
        # a soft light along the upper edge
        c.stroke(np.linspace((h * .42, 3.2), (w - h * .42, 3.2), 40), .5, .5, '#ffffff', .22, wm=1.8)
    shape = c.alpha()
    c.under(np.roll(blurred(shape, c.k * 2.6), int(c.k * 2.4), 0) * (.34 if kind == 'idle' else .44), T['shadow'])
    return c.image()


CAPSULE = (176, 86)         # stretches in the middle, by whole stitches
STITCH = 15.0


def capsule(T, contrast=False):
    w, h = CAPSULE
    c = Canvas((w + 2 * ROOM) * 2, (h + 2 * ROOM) * 2, origin=(-ROOM, -ROOM))
    if contrast:
        c.poly(capsule_path(w, h), INK)
        c.poly(capsule_path(w, h, 2.5), '#ffffff')
        return c.image()
    c.poly(capsule_path(w, h), T['band_light'])
    c.poly(capsule_path(w, h, 1.6), T['panel'], shade=lambda X, Y: Y / h * .8)
    i, r = 8.0, h / 2.0 - 8
    straight, bend = w - h, math.pi * r
    n = round(bend / STITCH)
    for side in (0, 1):
        for k in range(int(straight / STITCH)):         # the same from tile to tile
            x0 = h / 2.0 + (k + .18) * STITCH
            c.stroke(np.linspace((x0, i if side == 0 else h - i), (x0 + STITCH * .64, i if side == 0 else h - i), 4), 1.7, 1.7, T['stitch'])
        for k in range(n):
            a = (np.linspace(k + .18, k + .82, 8) / n - .5) * math.pi
            x = (w - h / 2.0 + r * np.cos(a)) if side else (h / 2.0 - r * np.cos(a))
            c.stroke(np.stack([x, h / 2.0 + r * np.sin(a)], 1), 1.7, 1.7, T['stitch'])
    shape = c.alpha()
    c.under(np.roll(blurred(shape, c.k * 3), int(c.k * 2.6), 0) * .42, T['shadow'])
    return c.image()


# ------------------------------------------------------------------ icons: white, coloured by the game

WHITE = '#ffffff'


def icon(name):
    c = Canvas(80, 80)                                  # 40 x 40 on the canvas
    def cut(points):
        m, x, y = c.cover(points)
        c.px[y:y + m.shape[0], x:x + m.shape[1]] *= (1 - m)[..., None]
    def rounded(x0, y0, x1, y1, r):
        q = np.linspace(0, math.pi / 2, 12)
        s, k = r * np.sin(q), r * np.cos(q)
        return np.concatenate([np.stack([x1 - r + s, y0 + r - k], 1), np.stack([x1 - r + k, y1 - r + s], 1), np.stack([x0 + r - s, y1 - r + k], 1), np.stack([x0 + r - k, y0 + r - s], 1)])
    def circle(x, y, r):
        a = np.linspace(0, 2 * math.pi, 60)
        return np.stack([x + r * np.cos(a), y + r * np.sin(a)], 1)
    if name == 'play':
        P = np.array([(9.5, 6.5), (33, 20), (9.5, 33.5)])
        c.poly(P, WHITE)
        for i in range(3):
            c.stroke(np.linspace(P[i], P[(i + 1) % 3], 3), 3.4, 3.4, WHITE)
    elif name == 'bookmark':
        c.poly(np.concatenate([rounded(10, 5, 30, 35, 2.2)[:12], [(30, 35), (20, 27.5), (10, 35)], rounded(10, 5, 30, 35, 2.2)[36:]]), WHITE)
    elif name == 'folder':
        c.poly(rounded(4, 7.5, 18, 20, 2.4), WHITE)
        c.poly([(15, 7.7), (20, 12), (15, 14)], WHITE)
        c.poly(rounded(4, 11, 34, 32, 2.4), WHITE)
        cut([(7.4, 17.6), (36.5, 17.6), (36.5, 16.2), (7.4, 16.2)])
        c.poly([(9, 17.6), (37.5, 17.6), (34, 32), (5.5, 32)], WHITE)
    elif name == 'gear':
        for i in range(8):
            a = math.radians(i * 45)
            m = np.array([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]])
            c.poly(np.array([(9, -4.3), (15.6, -3.0), (15.6, 3.0), (9, 4.3)]) @ m + (20, 20), WHITE)
        c.poly(circle(20, 20, 11.8), WHITE)
        cut(circle(20, 20, 5.2))
    elif name == 'people':
        for x in (8.6, 31.4):
            c.poly(circle(x, 14.5, 4.4), WHITE)
            c.poly(np.concatenate([curve((x - 7, 30), (x - 7, 20), (x + 7, 20), (x + 7, 30))]), WHITE)
        body = curve((9.6, 35), (9.6, 18.4), (30.4, 18.4), (30.4, 35))
        cut(np.concatenate([curve((7.8, 36), (7.8, 16.2), (32.2, 16.2), (32.2, 36))]))
        cut(circle(20, 11.5, 8.2))
        c.poly(body, WHITE)
        c.poly(circle(20, 11.5, 6.3), WHITE)
    elif name == 'power':
        a = np.radians(np.linspace(-52, 232, 80))
        c.stroke(np.stack([20 + 13 * np.cos(a), 21.5 + 13 * np.sin(a)], 1), 4, 4, WHITE)
        c.stroke(np.linspace((20, 5.8), (20, 19.5), 4), 4, 4, WHITE)
    elif name == 'book':
        for s in (1, -1):
            f = lambda pts: [(20 + s * x, y) for x, y in pts]
            c.stroke(f(curve((0, 11.4), (4, 7.2), (11, 7), (15.6, 9))), 2.5, 2.5, WHITE)            # the page's upper edge
            c.stroke(f(curve((0, 33.2), (4, 29.6), (11, 29.4), (16.8, 31))), 2.7, 2.7, WHITE)
            c.stroke(f([(16.8, 12.2), (16.8, 21), (16.8, 31)]), 2.7, 2.7, WHITE)
            for y in (15.4, 20.4):
                c.stroke(f(curve((4.4, y + .9), (7, y - .6), (10, y - .9), (12.8, y - .4))), 1.9, 1.9, WHITE)
        c.stroke(np.linspace((20, 11.4), (20, 33), 4), 2.7, 2.7, WHITE)
    elif name == 'envelope':
        c.poly(rounded(3.6, 8, 36.4, 32.6, 3.4), WHITE)
        cut(rounded(6.4, 10.8, 33.6, 29.8, 1.2))
        c.stroke([(5.4, 10.2), (12.6, 16.6), (20, 23)], 2.8, 2.8, WHITE)
        c.stroke([(34.6, 10.2), (27.4, 16.6), (20, 23)], 2.8, 2.8, WHITE)
        for s in (1, -1):
            c.stroke([(20 + s * 7.4, 21.6), (20 + s * 10.4, 24.8), (20 + s * 13.4, 28)], 1.6, 1.6, WHITE)
    elif name == 'music':
        for x, y in ((10.6, 30), (28.8, 26.6)):
            a = np.linspace(0, 2 * math.pi, 50)
            c.poly(np.stack([x + 5.6 * np.cos(a) - 1.0 * np.sin(a), y - 1.6 * np.cos(a) + 4.2 * np.sin(a)], 1), WHITE)
        c.stroke(np.linspace((15.0, 29), (15.0, 9.5), 4), 2.8, 2.8, WHITE)
        c.stroke(np.linspace((33.2, 25.6), (33.2, 6.2), 4), 2.8, 2.8, WHITE)
        c.poly([(13.6, 8.6), (34.6, 4.6), (34.6, 11), (13.6, 15)], WHITE)
    elif name == 'sparkle':
        sparkle(c, (20, 20), 18, WHITE)
    elif name == 'enderfall':
        # zoom: the emblem of the version capsule, 5x, from (178, 148)
        c = Canvas(80, 72, unit=2 * 38 / 166.0, origin=(178 - 4, 148 - 6))
        def shape(points):
            m, x, y = c.cover(points)
            c.px[y:y + m.shape[0], x:x + m.shape[1]] *= (1 - m)[..., None]
        for s in (1, -1):
            f = lambda p: (262 + s * (p[0] - 262), p[1])
            outline = np.concatenate([curve((180, 152), (222, 158), (258, 178), (257, 246)), curve((257, 246), (214, 240), (180, 218), (180, 152))])
            c.poly([f(p) for p in outline], WHITE)
            shape([f(p) for p in np.concatenate([curve((217, 193), (238, 200), (250, 216), (252, 243)), curve((252, 243), (230, 232), (218, 216), (217, 193))])])
            c.poly([f(p) for p in np.concatenate([curve((252, 262), (240, 240), (196, 238), (182, 291)), curve((182, 291), (216, 296), (244, 290), (252, 262))])], WHITE)
        c.stroke(np.linspace((262, 212), (262, 272), 6), 6, 5, WHITE)
    return c.image()


ICONS = ('play', 'bookmark', 'folder', 'gear', 'people', 'book', 'envelope', 'power', 'music', 'sparkle', 'enderfall')


# ------------------------------------------------------------------ falling petals

PETAL = 128                 # 64 on the canvas; the game draws them at six tenths of that to all of it
# Each: colours at the base, in the middle, at the edge and at the tip; how wide, where it is widest, how deep the notch in
# the tip, how much it bends, and which edge curls over (0: none).
PETALS = {
    'blush': dict(colors=('#f6b676', '#f3cbe0', '#fff1ee', '#f3a0c4'), width=.36, at=.60, notch=.13, bend=.05, curl=0),
    'rose': dict(colors=('#f3a56f', '#ee9fc0', '#fcd3dc', '#db6a9c'), width=.31, at=.55, notch=.09, bend=-.12, curl=1),
    'cream': dict(colors=('#f4bd7c', '#fbe3de', '#fffaf4', '#f7bfd0'), width=.40, at=.64, notch=.07, bend=.03, curl=-1),
    'slim': dict(colors=('#f6b676', '#eebfe0', '#ffeaf0', '#e98ab8'), width=.21, at=.52, notch=.0, bend=.20, curl=1),
}


def one_petal(look, X, Y):
    """Colour and cover of a petal from (0, 0) to its tip at (1, 0)."""
    base, middle, edge, tip = (np.array(rgb(v), float) for v in look['colors'])
    u = np.clip(X, 1e-4, 1)
    v = Y - look['bend'] * 4 * u * (1 - u)
    k = look['at'] / (1 - look['at'])                                   # widest at u = `at`
    w = look['width'] * (u ** (k * .62) * (1 - u) ** .62) / (look['at'] ** (k * .62) * (1 - look['at']) ** .62) + .012 * (1 - u)
    t = v / np.maximum(w, 1e-4)
    end = 1 - look['notch'] * np.exp(-(v / .055) ** 2) - .012 * np.sin(v * 46) ** 2 * (u > .7)
    cover = ((X > 0) & (X < end) & (np.abs(t) < 1)).astype(float)

    def over(c, color, a):
        a = np.clip(a, 0, 1)[..., None]
        return c * (1 - a) + color * a
    c = over(np.broadcast_to(middle, X.shape + (3,)), edge, np.abs(t) ** 2.4 * .9)
    c = over(c, tip, np.clip((u - .52) / .48, 0, 1) ** 1.6 * (.95 - .35 * np.abs(t)))
    c = over(c, base, np.clip(1 - u / .36, 0, 1) ** 1.2)
    c = over(c, tip * .86, .34 * np.clip(1 - np.abs(np.sin(t * 7.6)) / .13, 0, 1) * np.clip(u * 3, 0, 1) * np.clip((.93 - u) * 4, 0, 1))      # veins
    c = over(c, np.array((255, 255, 255.)), .50 * np.exp(-((t + .42) / .24) ** 2) * np.exp(-((u - .56) / .24) ** 2))                          # light
    c = over(c, tip * .80, .30 * np.clip((t - .25) / .75, 0, 1) ** 1.5)                                                                      # shade
    if look['curl']:
        s = t * look['curl'] - (.62 + .9 * (u - .55) ** 2 * 4)          # beyond this line the edge lies folded over
        c = over(c, tip * .78, .55 * np.exp(-(np.minimum(s, 0) / .10) ** 2))
        c = np.where((s > 0)[..., None], over(np.broadcast_to(edge, c.shape), tip, .30 * np.clip(1 - s / .3, 0, 1)), c)
    c = over(c, tip * .74, .55 * np.clip((np.abs(t) - .90) / .10, 0, 1))                                                                     # its line
    return c, cover


def painted_petal(n):
    """The owner's petal without what turns to dirt at this size: the glow and sparkles around it, the white dots on it and
    its ragged edge. As large as the drawn ones."""
    im = Image.open(PAINTED_PETAL).convert('RGBA').crop((238, 482, 818, 1062))
    solid = im.getchannel('A').point(lambda v: 255 if v > 200 else 0)
    ImageDraw.floodfill(solid, (290, 290), 128)                          # the petal itself, not the sparkles beside it
    solid = solid.point(lambda v: 255 if v == 128 else 0).filter(ImageFilter.GaussianBlur(7))
    cover = np.clip((np.asarray(solid, float) / 255 - .56) / .10 + .5, 0, 1)      # a smooth outline, just inside the old one
    paint = im.convert('RGB')
    calm = paint.filter(ImageFilter.MedianFilter(31)).filter(ImageFilter.GaussianBlur(2))
    c, q = np.asarray(paint, float), np.asarray(calm, float)
    dots = Image.fromarray((((c - q)[..., 1] > 11) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(2))
    d = np.asarray(dots, float)[..., None] / 255
    c = c * (1 - d) + q * d
    # The same fine rose line along the edge as the others have.
    inner = np.asarray(Image.fromarray((cover * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6)), float) / 255
    line = np.clip((.93 - inner) / .43, 0, 1)[..., None] * .38
    c = c * (1 - line) + np.array(rgb('#cf6f98')) * line
    rgba = np.concatenate([c * cover[..., None], cover[..., None] * 255], 2)
    small = [Image.fromarray(rgba[..., i].astype(np.float32)).resize((round(n * .86),) * 2, Image.LANCZOS) for i in range(4)]
    px = np.stack([np.asarray(v, float) for v in small], 2)
    a = np.clip(px[..., 3:], 0, 255)
    px = np.concatenate([np.where(a > 1, px[..., :3] / np.maximum(a / 255, 1e-3), 0), a], 2)
    out = Image.new('RGBA', (n, n))
    out.paste(Image.fromarray((np.clip(px, 0, 255) + .5).clip(0, 255).astype(np.uint8), 'RGBA'), (round(n * .08), round(n * .11)))
    return out


def petal(name):
    n, f = PETAL, 6
    if name == 'painted':
        return painted_petal(n)
    y, x = (np.mgrid[0:n * f, 0:n * f] + .5) / (n * f) - .5
    px = np.zeros((n * f, n * f, 4))

    def put(look, angle, size, at):
        a = math.radians(angle)
        X, Y = (x - at[0]) / size, (y - at[1]) / size
        c, m = one_petal(look, X * math.cos(a) + Y * math.sin(a), Y * math.cos(a) - X * math.sin(a))
        m = m[..., None]
        px[:] = np.concatenate([c * m, m], 2) + px * (1 - m)
    if name == 'flower':
        look = dict(PETALS['blush'], width=.35, notch=.12, bend=0, colors=('#e0709c', '#f7c3d8', '#fff4f2', '#f6b3cc'))
        for i in range(5):
            put(look, i * 72 - 90, .47, (0, .02))
        for i in range(10):
            a, d = math.radians(i * 36 - 72), .15 if i % 2 else .11
            spot = np.hypot(x - d * math.cos(a), y - .02 - d * math.sin(a)) < .017
            px[spot] = (*rgb('#f3c06a'), 1)
        px[np.hypot(x, y - .02) < .035] = (*rgb('#d95f8c'), 1)
    else:
        put(PETALS[name], -45, .92 if name != 'slim' else .96, (-.33, .33))
    p = px.reshape(n, f, n, f, 4).mean((1, 3))
    a = p[..., 3:]
    rgba = np.concatenate([np.where(a > 1e-4, p[..., :3] / np.maximum(a, 1e-4), 0), a * 255], 2)
    return Image.fromarray((np.clip(rgba, 0, 255) + .5).astype(np.uint8), 'RGBA')


def jobs():
    """Every picture: its path, what draws it, and the theme."""
    rv = {}
    for name in THEMES:
        for what in ('logo', 'panel', 'sprig_top', 'sprig_bottom', 'blossom', 'divider', 'capsule', 'button', 'button_on', 'button_on_hover', 'tile', 'tile_on', 'badge'):
            rv['%s/%s.png' % (name, what)] = (what, name, False)
    for what in ('panel', 'capsule', 'button', 'button_on', 'ring', 'tile', 'tile_on', 'tile_ring', 'badge'):
        rv['high_contrast/%s.png' % what] = (what, 'light', True)
    rv['ring.png'] = ('ring', 'light', False)
    rv['tile_ring.png'] = ('tile_ring', 'light', False)
    for name in ICONS:
        rv['icons/%s.png' % name] = ('icon', name, False)
    for name in ['painted', 'flower', *PETALS]:
        rv['petals/%s.png' % name] = ('petal', name, False)
    return rv


def draw(what, theme, contrast):
    if what == 'icon':
        return icon(theme)
    if what == 'petal':
        return petal(theme)
    T = THEMES[theme]
    kinds = {'button': 'idle', 'button_on': 'primary', 'button_on_hover': 'primary_hover', 'ring': 'ring'}
    if what in kinds:
        return button(T, kinds[what], contrast)
    tiles = {'tile': 'idle', 'tile_on': 'primary', 'tile_ring': 'ring'}
    if what in tiles:
        return button(T, tiles[what], contrast, TILE, tile_path)
    if what in ('panel', 'capsule', 'badge'):
        return {'panel': panel, 'capsule': capsule, 'badge': badge}[what](T, contrast)
    return {'logo': logo, 'sprig_top': sprig, 'sprig_bottom': lambda T: sprig(T, False), 'blossom': panel_blossom, 'divider': divider}[what](T)


def save(task):
    path, args = task
    path.parent.mkdir(parents=True, exist_ok=True)
    draw(*args).save(path, optimize=True)


def build(out, only=None):
    todo = {p: a for p, a in jobs().items() if not only or any(o in p for o in only)}
    # The big ones first; four at a time.
    order = sorted(todo, key=lambda p: ('logo' not in p, 'panel' not in p, p))
    with ProcessPoolExecutor(4) as pool:
        list(pool.map(save, [(out / p, todo[p]) for p in order]))
    return sorted(todo)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--out', type=Path, default=OUT)
    parser.add_argument('--only', nargs='*')
    args = parser.parse_args()
    if not args.check:
        print(len(build(args.out, args.only)), 'pictures')
        return
    with tempfile.TemporaryDirectory() as temp:
        names = build(Path(temp))
        have = sorted(p.relative_to(OUT).as_posix() for p in OUT.rglob('*.png'))
        wrong = [n for n in names if not (OUT / n).exists() or not filecmp.cmp(OUT / n, Path(temp) / n, shallow=False)]
    if wrong or set(have) != set(names):
        sys.exit('Not up to date: %s' % (wrong or sorted(set(have) ^ set(names))))
    print('game/gui/main_menu is up to date (%d pictures)' % len(names))


if __name__ == '__main__':
    main()
