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
    # Phase C, Stage 1
    ('Normal', 'The safe answer of a question', 'EUI_ROSE_DEEP', 'EUI_BADGE_ROSE', TEXT),
    ('Normal', 'The safe answer, in focus', 'EUI_TAG_ROSE', 'EUI_PINK_2', TEXT),
    ('Normal', 'Status: unlocked, available', '#2c6a4c', '#dcefe5', TEXT),
    ('Normal', 'Status: coming soon, locked', 'EUI_COCOA', 'EUI_PAPER_2', TEXT),
    ('Normal', 'Status: a track that is playing', 'EUI_COCOA', 'EUI_PINK_2', TEXT),
    ('Normal', 'Status: coming later, and "1 of 2"', 'EUI_PLUM_2', 'EUI_LAVENDER_2', TEXT),
    ('Normal', 'Descriptions on a chosen row', 'EUI_MUTED', 'EUI_PAPER_2', TEXT),
    ('Normal', "A story's name on the band of its picture, over white", '#fffaf4', '#5a5360', TEXT),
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
    ('Description, normal', 'settings-display-en_gb', (513, 755, 1040, 783), TEXT),
    ('Page list, chosen, high contrast', 'settings-display-high-contrast', (135, 175, 300, 212), TEXT),
    ('Page list, other, high contrast', 'settings-display-high-contrast', (135, 268, 300, 305), TEXT),
    ('Description, high contrast', 'settings-display-high-contrast', (513, 752, 1040, 780), TEXT),
    ('Filled button text, high contrast', 'settings-display-high-contrast', (1570, 942, 1780, 968), TEXT),
    ('Value, high contrast', 'settings-text-high-contrast', (1085, 330, 1153, 356), TEXT),
    ('Slider track, high contrast', 'settings-text-high-contrast', (900, 374, 1140, 390), EDGE),
    ('Reset button edge, high contrast', 'settings-display-high-contrast', (200, 946, 260, 962), EDGE),
    ('Reset button text, high contrast', 'settings-display-high-contrast', (155, 958, 350, 986), TEXT),
    ('Prompt text, high contrast', 'confirm-reset-settings-high-contrast', (520, 488, 1400, 516), TEXT),
    ('Remap warning, high contrast', 'settings-remap-conflict-high-contrast', (700, 590, 1220, 618), TEXT),
    ('Classic dialogue, high contrast', 'probe-say-classic-high-contrast', (540, 842, 1500, 880), TEXT),
    ('KOMIC dialogue, high contrast', 'probe-say-komic-high-contrast', (440, 828, 1500, 870), TEXT),
    ('Classic choice, high contrast', 'choice-classic-high-contrast', (760, 612, 1160, 648), TEXT),
    ('Classic choice in focus, high contrast', 'choice-classic-high-contrast', (640, 726, 1280, 762), TEXT),
    ('KOMIC choice, high contrast', 'choice-komic-high-contrast', (800, 630, 1120, 666), TEXT),
    ('KOMIC choice in focus, high contrast', 'choice-komic-high-contrast', (740, 736, 1180, 772), TEXT),
    ('KOMIC dialogue at 40% over white', 'say-komic-40-on-bright', (440, 828, 1400, 870), TEXT),
    ('KOMIC dialogue at 40% over black', 'say-komic-40-on-dark', (440, 828, 1400, 870), TEXT),
    ('Ellrijord dialogue at 40% over white', 'say-ellrijord-40-on-bright', (490, 806, 1400, 848), TEXT),
    ('Ellrijord dialogue at 40% over black', 'say-ellrijord-40-on-dark', (490, 806, 1400, 848), TEXT),
    ('Ellrijord dialogue, high contrast', 'probe-say-ellrijord-high-contrast', (490, 806, 1400, 848), TEXT),
]
# Phase C, Stage 1: measured in the pictures of capture_ui_stage1.py, in the normal look and in high contrast.
SHOTS_STAGE1 = [(what, look + '/' + name, box, TEXT) for look in ('standard', 'contrast') for what, name, box in (
    ('News: the title on the picture', 'news-posts', (110, 488, 360, 530)),
    ('Roadmap: words on the background', 'roadmap', (300, 150, 1700, 215)),
    ('Extras: Gallery on its picture', 'extras', (120, 540, 290, 590)),
    ('Extras: the line under a name', 'extras', (1245, 250, 1520, 275)),
    ('Collections: not found yet', 'collections-some', (930, 415, 1080, 450)),
    ('Achievements: locked', 'achievements-some', (1700, 420, 1830, 455)),
    ('Music room: the artist', 'music-playing', (330, 590, 530, 625)),
    ('DLC library: the name on its picture', 'dlc-starlit', (120, 650, 400, 690)),
    ('DLC library: a name in the list', 'dlc-starlit', (1505, 508, 1590, 530)),
    ('DLC library: available', 'dlc-free', (1505, 356, 1600, 376)),
    ('Secrets Vault: the line of a code', 'vault-some', (880, 440, 1200, 470)))]
# Phase C, Stage 2: the same for the pictures of capture_ui_stage2.py.
SHOTS_STAGE2 = [(what, look + '/' + name, box, TEXT) for look in ('standard', 'contrast') for what, name, box in (
    ('Player Hub: the day over the scene', 'overview', (1105, 55, 1275, 92)),
    ('Player Hub: the place on its picture', 'overview', (225, 700, 330, 740)),
    ('Player Hub: a tab that isn\'t open', 'overview', (1425, 185, 1580, 216)),
    ('Player Hub: the open tab', 'overview', (188, 185, 292, 216)),
    ('Quests: what kind it is', 'quests-active', (276, 474, 384, 503)),
    ('Quests: how far it is', 'quests-active', (776, 535, 842, 561)),
    ('Inventory: an empty place', 'inventory-some', (460, 670, 560, 710)),
    ('Collectibles: not found yet', 'collectibles-some', (1160, 490, 1280, 530)),
    ('Characters: affinity', 'characters', (1306, 520, 1454, 546)),
    ('Characters: the pink tag', 'characters', (1015, 520, 1165, 546)),
    ('Characters: Year 1', 'characters', (1203, 520, 1270, 546)),
    ('Map: a room on the plan', 'map-home', (480, 505, 580, 535)),
    ('Map: where you are', 'map-home', (1015, 348, 1175, 378)),
    ('Map: a place that is locked', 'map-school', (1390, 585, 1540, 612)))]
# Phase C, Stage 3: the same for the pictures of capture_ui_stage3.py.
SHOTS_STAGE3 = [(what, look + '/' + name, box, TEXT) for look in ('standard', 'contrast') for what, name, box in (
    ('Room: day and time', 'room-home-bed', (128, 40, 352, 66)),
    ('Room: the place', 'room-home-bed', (128, 72, 378, 110)),
    ('Room: nobody is here', 'room-home-bed', (1694, 138, 1858, 164)),
    ('Room: an action', 'room-home-bed', (752, 992, 832, 1020)),
    ('Room: the name of something in the picture', 'room-home-bed', (1330, 656, 1438, 684)),
    ('Room: how long a conversation takes', 'room-friends-aria', (1016, 246, 1350, 272)),
    ('Tutorial: which step', 'tutorial-pc', (482, 698, 584, 724)),
    ('Map: about the chosen place', 'map-night', (1318, 300, 1616, 326)),
    ('Map: when a place is open', 'map-night', (1388, 448, 1512, 472)),
    ('Map: the chosen place on the picture', 'map-night', (608, 320, 732, 344)),
    ('Wait: until when', 'wait', (1220, 520, 1316, 544)),
    ('Popup: what happened', 'popup-quest', (890, 514, 1018, 540)),
    ('Popup: the words', 'popup-quest', (566, 568, 1340, 596)),
    ('PC: the name of an app', 'pc-desktop-daylight', (84, 544, 164, 572)),
    ('PC: Shut down', 'pc-bulletin', (94, 1015, 222, 1042)),
    ('PC: the day', 'pc-bulletin', (1678, 1036, 1734, 1058)),
    ('PC, Daily routines: the remark', 'pc-routine', (834, 268, 1280, 296)),
    ('PC, Wallpaper: which one is applied', 'pc-personalise', (1568, 638, 1646, 664)))]
# Phase C, Stage 4: the same for the pictures of capture_ui_stage4.py.
SHOTS_STAGE4 = [(what, look + '/' + name, box, TEXT) for look in ('standard', 'contrast') for what, name, box in (
    ('Games: what the game is', 'games', (440, 396, 720, 424)),
    ('Games: how far you are', 'games', (460, 606, 730, 630)),
    ('Games: Play', 'games', (610, 674, 680, 704)),
    ('Memory: the size of a board', 'memory-setup', (956, 394, 1026, 420)),
    ('Memory: more will open', 'memory-setup', (232, 752, 770, 780)),
    ('Memory: the title on the picture', 'memory-play', (60, 30, 590, 68)),
    ('Memory: what a number means', 'memory-play', (120, 110, 180, 134)),
    ('Memory: what Tsuki says', 'memory-play', (1312, 792, 1534, 820)),
    ('Memory: the hint', 'memory-play', (1336, 944, 1816, 972)),
    ('Memory: a new best', 'memory-done-best', (1540, 476, 1626, 500)),
    ('Fishing: what the lake holds', 'fishing-setup', (230, 258, 440, 286)),
    ('Fishing: the rod you have', 'fishing-setup', (1380, 200, 1580, 226)),
    ('Fishing: the time and the rod', 'fishing-hooked', (52, 78, 190, 104)),
    ('Fishing: a number at the top', 'fishing-hooked', (484, 70, 548, 96)),
    ('Fishing: the hint over the water', 'fishing-hooked', (715, 1006, 1190, 1034)),
    ('Fishing: the guardian listens', 'fishing-legend', (838, 168, 1100, 192)),
    ('Fishing: slowed', 'fishing-slowed', (812, 642, 900, 668)),
    ('Pause: Resume fishing', 'fishing-pause', (860, 534, 1060, 560)),
    ('Result: how it ended', 'fishing-result', (155, 176, 480, 202)),
    ('Result: the points', 'fishing-result', (180, 220, 300, 280)),
    ('Result: how rare a fish is', 'fishing-result', (1180, 236, 1260, 260)),
    ('Journal: not caught yet', 'fishing-journal', (640, 412, 784, 440)),
    ('Journal: the story of a fish', 'fishing-journal', (990, 520, 1700, 594)),
    ('Midgard: the heading', 'map-midday', (130, 50, 620, 96)))]
# Phase C, Stage 5: the same for the pictures of capture_ui_stage5.py.
SHOTS_STAGE5 = [(what, look + '/' + name, box, TEXT) for look in ('standard', 'contrast') for what, name, box in (
    ('Controller gone: the words', 'controller-lost', (546, 536, 1372, 566)),
    ('Controller gone: Continue', 'controller-lost', (900, 672, 1018, 700)),
    ('Choose a controller: the question', 'controller-choose', (734, 468, 1186, 494)),
    ('Choose a controller: a name', 'controller-choose', (594, 556, 812, 582)),
    ('Calibration: which step', 'controller-step-dpad', (782, 476, 1140, 498)),
    ('Calibration: if there is no such button', 'controller-step-dpad', (718, 520, 1200, 546)),
    ('Calibration: what the buttons do', 'controller-step-dpad', (618, 762, 1300, 788)),
    ('Keyboard: Shift', 'keyboard', (394, 768, 460, 796)),
    ('Keyboard: Done', 'keyboard', (1408, 768, 1476, 796)),
    ('Start: press any button', 'start', (690, 934, 1232, 972)),
    ('Auto-forward sign', 'sign-auto', (1718, 660, 1860, 684)),
    ('Skipping sign', 'sign-skip', (1774, 672, 1860, 698)))]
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


def code(colour):
    return '#%02x%02x%02x' % tuple(int(round(float(v))) for v in colour)


def art(name):
    import numpy as np
    from PIL import Image
    return np.asarray(Image.open(ROOT / ('game/gui/ellrijord/%s.png' % name)).convert('RGBA')).astype(float)


def seen(pixel, scene, strength=1.0):
    """A pixel of the art over a plain scene."""
    a = pixel[3] / 255 * strength
    return tuple(int(round(v * a + s * (1 - a))) for v, s in zip(pixel[:3], (scene,) * 3 if isinstance(scene, (int, float)) else scene))


def dark_styles():
    """[(theme, what, fore, back, ratio, limit)] for Classic and KOMIC (Phase C): the names, words, choices and quick
    buttons over a pure white scene, the hard case for light words on a dark window."""
    text = (ROOT / 'game/ui_kit/eui_dark_styles.rpy').read_text(encoding='utf-8')
    value = lambda name: eval(re.search(r'define %s = (.+?)(?:\s+#[^"].*)?$' % name, text, re.M).group(1))
    behind = dict(re.findall(r'"(classic|komic|ellrijord)": "(#[0-9a-f]{6})"', re.search(r'EUI_NAME_BEHIND = \{.*\}', text).group(0)))
    rows = []

    def row(theme, what, fore, back, limit=TEXT):
        fore = rgb(fore) if isinstance(fore, str) else fore
        rows.append((theme, what, code(fore), code(back), ratio(fore, back), limit))
    # KOMIC: the gradient reaches its full strength before the name begins, so words and name have the same surface.
    glow = art('komic/window')
    fade, low = int(value('EUI_KOMIC_FADE')), value('EUI_KOMIC_STRENGTH')
    if glow[fade + 1, 0, 3] < 254 or value('EUI_KOMIC_PAD_TOP') < 1:
        raise SystemExit('KOMIC: the gradient is not even behind the words')
    for name, strength in zip((40, 80, 100), low):
        back = seen(glow[fade + 1, 0], 255, strength)
        row('KOMIC', 'Dialogue at %d%% opacity, white scene' % name, '#f8fcff', back)
        row('KOMIC', "Speaker's name at %d%% opacity, white scene" % name, '#ffd9e6', back)
    # A character's own colour is made to read on this surface by eui_readable(); it must be the hardest one there is.
    for style, hardest in (('komic', seen(glow[fade + 1, 0], 255, low[0])), ('classic', seen(art('classic/window')[-3, 960], 255))):
        if luminance(rgb(behind[style])) + 0.002 < luminance(hardest):
            raise SystemExit('EUI_NAME_BEHIND["%s"] should be %s' % (style, code(hardest)))
    back = seen(art('classic/window')[-3, 960], 255)
    row('Classic', 'Dialogue, white scene', '#f6f1ee', back)
    row('Classic', "Speaker's name, white scene", value('EUI_NAME_PINK'), back)
    for theme, folder in (('Classic', 'classic'), ('KOMIC', 'komic')):
        for name, what in (('choice', 'Story choice'), ('choice_hover', 'Story choice in focus')):
            a = art('%s/%s' % (folder, name))
            h, w = a.shape[:2]
            middle = seen(a[h // 2, w // 2], 255)
            row(theme, what + ', white scene', '#fffaf4', middle)
            row(theme, 'Edge of the ' + what.lower() + ', on its own surface', tuple(a[h // 2, 17, :3]), middle, EDGE)
        for state, ink in (('idle', '#fffaf4' if folder == 'classic' else '#4a3631'), ('hover', '#fffaf4' if folder == 'classic' else '#4a3631'), ('on', '#33202c' if folder == 'classic' else '#ffffff')):
            a = art('%s/round_%s' % (folder, state))
            # Classic's buttons stand on its window or on its band; KOMIC's are solid.
            row(theme, 'Quick button sign, ' + state, ink, seen(a[62, 62], seen(art('classic/window')[-3, 960], 255) if folder == 'classic' else 255), EDGE)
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
        inside = (np.abs(a[:994, x0:x1] - scene).max(axis=2) > (40 if '-ellrijord' not in path.name else 2)).mean(axis=1) > 0.3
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
    ink = known['EUI_COCOA']
    for opacity in (0.4, 0.6, 0.8, 1.0):
        strength = eval(body, {'opacity': opacity})
        back = worst(paper, ink, 0, strength)
        rows.append(('Ellrijord', 'Dialogue at %d%% opacity, black scene' % (opacity * 100), ink, code(back), ratio(rgb(ink), back), TEXT))
    # Names: the usual rose, the player's plum on lavender, and every character's own colour, made darker until it reads
    # (eui_readable in eui_dark_styles.rpy gives at least 4.6:1).
    rows.append(('Ellrijord', "Speaker's name, the usual colour", known['EUI_ROSE_DEEP'], code(worst(pixels(art / 'story/nameplate.png'), known['EUI_ROSE_DEEP'], 0)),
                 ratio(rgb(known['EUI_ROSE_DEEP']), worst(pixels(art / 'story/nameplate.png'), known['EUI_ROSE_DEEP'], 0)), TEXT))
    lavender = worst(pixels(art / 'story/nameplate_player.png'), '#55365f', 0)
    rows.append(('Ellrijord', "The player's own name", '#55365f', code(lavender), ratio(rgb('#55365f'), lavender), TEXT))
    for name, what, fore in (('choice', 'Story choice', ink), ('choice_hover', 'Story choice in focus', known['EUI_ROSE_DEEP']), ('quick_hover', 'Quick menu, in focus', ink), ('quick_on', 'Quick menu, switched on', '#ffffff')):
        for scene, value in (('white', 255), ('black', 0)):
            under = pixels(art / ('story/%s.png' % name))
            if name.startswith('quick'):
                bar = worst(pixels(art / 'story/bar.png'), fore, value)
                back = worst(under, fore, np.array(bar, float))
            else:
                back = worst(under, fore, value)
            rows.append(('Ellrijord', '%s, %s scene' % (what, scene), fore, code(back), ratio(rgb(fore), back), TEXT))
    # What shows the focus is the edge: rose and twice as thick, where the others have a thin brown one.
    focus = Image.open(art / 'story/choice_hover.png').convert('RGBA')
    edge, inside = focus.getpixel((focus.width // 2, 18))[:3], focus.getpixel((focus.width // 2, focus.height // 2))[:3]
    rows.append(('Ellrijord', 'Edge of the choice in focus, on its own surface', code(edge), code(inside), ratio(edge, inside), EDGE))
    rows.append(('Ellrijord', 'Edge of the choice in focus, beside the paper of the others', code(edge), known['EUI_PAPER'], ratio(edge, rgb(known['EUI_PAPER'])), EDGE))
    usual = Image.open(art / 'story/choice.png').convert('RGBA')
    rows.append(('Ellrijord', 'Edge of a choice, on its paper', code(usual.getpixel((usual.width // 2, 17))[:3]), known['EUI_PAPER'], ratio(usual.getpixel((usual.width // 2, 17))[:3], rgb(known['EUI_PAPER'])), EDGE))
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--shots', type=Path)
    parser.add_argument('--choices', type=Path, help='screenshots of test_ui_b3.py, to measure long choices over a bright scene')
    parser.add_argument('--stage1', type=Path, help='the pictures of capture_ui_stage1.py')
    parser.add_argument('--stage2', type=Path, help='the pictures of capture_ui_stage2.py')
    parser.add_argument('--stage3', type=Path, help='the pictures of capture_ui_stage3.py')
    parser.add_argument('--stage4', type=Path, help='the pictures of capture_ui_stage4.py')
    parser.add_argument('--stage5', type=Path, help='the pictures of capture_ui_stage5.py')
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
    for row in dark_styles() + story():
        rows.append(row)
        if row[4] < row[5]:
            failed.append('%s, %s: %.2f' % (row[0], row[1], row[4]))
    for folder, wanted in ((args.shots, SHOTS), (args.stage1, SHOTS_STAGE1), (args.stage2, SHOTS_STAGE2), (args.stage3, SHOTS_STAGE3), (args.stage4, SHOTS_STAGE4), (args.stage5, SHOTS_STAGE5)):
        for what, name, box, limit in wanted if folder else ():
            fore, back, value = measure(folder / (name + '.png'), box)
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
