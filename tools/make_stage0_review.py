"""UI Pass 2, Phase C, Stage 0: one sheet for each supplied design, with the design, the screen before and the screen now.

    python -B tools/make_stage0_review.py --before output/ui-pass2/phase-C/stage0/before --after output/ui-pass2/phase-C/stage0/after

Both folders come from capture_ui_stage0.py. Writes docs/ui_pass2/phase-C/stage0/<screen>.jpg and overview.jpg.
"""
import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
DESIGNS = ROOT / 'docs/ui_pass2/phase-C/supplied'
OUT = ROOT / 'docs/ui_pass2/phase-C/stage0'
FONTS = ROOT / 'game/fonts'
LOOKS = [('standard', 'Normal text'), ('max', 'Maximum text (150 %, spacing 150 %)'), ('contrast', 'High contrast'), ('both', 'Maximum text and high contrast')]
# (sheet and picture, title, the design or None, the look that the design shows)
SHEETS = [
    ('pause-menu', 'Pause menu', 'pause-menu', 'standard'),
    ('quit-confirmation', 'Quit, while a story runs', 'quit-confirmation', 'standard'),
    ('reset-confirmation', 'Reset settings', 'reset-confirmation', 'standard'),
    ('notification', 'Notification', 'notification', 'standard'),
    ('settings-from-story', 'Settings, opened from the story', 'settings-from-story', 'standard'),
    ('large-text-high-contrast', 'Settings: Story & text', 'large-text-high-contrast', 'both'),
    ('remap-waiting', 'Changing a controller button: waiting', 'remap-waiting', 'standard'),
    ('remap-confirm', 'Changing a controller button: confirming', 'remap-confirm', 'standard'),
    ('history', 'History', 'history', 'standard'),
    ('classic-dialogue', 'Classic: dialogue', 'classic-dialogue', 'standard'),
    ('classic-choices', 'Classic: choices', 'classic-choices', 'standard'),
    ('komic-dialogue', 'KOMIC: dialogue', 'komic-dialogue', 'standard'),
    ('komic-choices', 'KOMIC: choices', 'komic-choices', 'standard'),
    ('protagonist-dialogue', "Ellrijord: the player's character", 'protagonist-dialogue', 'standard'),
    ('narration', 'Ellrijord: narration', 'narration', 'standard'),
    ('ellrijord-choices', 'Ellrijord: choices', 'ellrijord-choices', 'standard'),
    ('character-selection', 'Character selection', 'character-selection', 'standard'),
    # States without a design of their own.
    ('ellrijord-dialogue', 'Ellrijord: another character', None, 'standard'),
    ('character-selection-kaito', 'Character selection: Kaito', None, 'standard'),
    ('classic-narration', 'Classic: narration', None, 'standard'),
    ('komic-long', 'KOMIC: the longest line in the story', None, 'standard'),
    ('remap-taken', 'Changing a controller button: one that is already used', None, 'standard'),
    ('main-menu-confirmation', 'Return to the main menu', None, 'standard'),
    ('notification-plain', 'Notification: plain message', None, 'standard'),
    ('notification-warning', 'Notification: warning', None, 'standard'),
]
# The capture tool presses X for 'remap-confirm' (already in use) and B for 'remap-taken' (free); the design shows the free one.
PICTURE = {'remap-confirm': 'remap-taken', 'remap-taken': 'remap-confirm'}
PLUM, CREAM, MUTED, PINK = '#1e152b', '#fffaf4', '#d9c9d6', '#f7b2d0'


def font(name, size, weight=None):
    rv = ImageFont.truetype(str(FONTS / name), size)
    if weight:
        rv.set_variation_by_axes([weight])
    return rv


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--before', type=Path, required=True)
    parser.add_argument('--after', type=Path, required=True)
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    title, label = font('lora/Lora-VariableFont_wght.ttf', 40), font('nunito/Nunito-VariableFont_wght.ttf', 22, 700)
    small = font('nunito/Nunito-VariableFont_wght.ttf', 18, 600)
    pad, tiles = 24, []

    def picture(path, width):
        return Image.open(path).convert('RGB').resize((width, round(width * 9 / 16)), Image.LANCZOS)

    for sheet_name, heading, design, look in SHEETS:
        name = PICTURE.get(sheet_name, sheet_name)
        big = 948
        width = pad * 2 + 2 * big + 12
        small_w = (width - pad * 2 - 36) // 4
        rows = [106, big * 9 // 16, 44, small_w * 9 // 16, 44, small_w * 9 // 16, pad]
        sheet = Image.new('RGB', (width, sum(rows) + 6), PLUM)
        d = ImageDraw.Draw(sheet)
        d.text((pad, 12), heading, font=title, fill=CREAM)
        extra = '' if look == 'standard' else ' (' + dict(LOOKS)[look].lower() + ')'
        d.text((pad, 72), ("Your design" if design else 'Before') + extra, font=label, fill=PINK)
        d.text((pad + big + 12, 72), 'Now' + extra, font=label, fill=PINK)
        y = rows[0]
        sheet.paste(picture(DESIGNS / (design + '.jpg') if design else args.before / look / (name + '.png'), big), (pad, y))
        now = picture(args.after / look / (name + '.png'), big)
        sheet.paste(now, (pad + big + 12, y))
        y += rows[1]
        for what, folder in (('Before', args.before), ('Now', args.after)):
            for i, (key, text) in enumerate(LOOKS):
                x = pad + i * (small_w + 12)
                d.text((x, y + 14), what + ': ' + text[0].lower() + text[1:], font=small, fill=MUTED if what == 'Before' else CREAM)
                sheet.paste(picture(folder / key / (name + '.png'), small_w), (x, y + 44))
            y += 44 + rows[3]
        sheet.save(OUT / (sheet_name + '.jpg'), quality=88, optimize=True)
        if design:
            tiles.append((heading, picture(DESIGNS / (design + '.jpg'), 474), picture(args.after / look / (name + '.png'), 474)))
    cols, w, h = 2, 474, 474 * 9 // 16
    count = -(-len(tiles) // cols)
    sheet = Image.new('RGB', (cols * (2 * w + 6) + 3 * pad, 60 + count * (h + 42) + pad), PLUM)
    d = ImageDraw.Draw(sheet)
    d.text((pad, 10), 'Stage 0: your design on the left, the game on the right', font=font('lora/Lora-VariableFont_wght.ttf', 32), fill=CREAM)
    for i, (heading, a, b) in enumerate(tiles):
        x, y = pad + i % cols * (2 * w + 6 + pad), 60 + i // cols * (h + 42)
        d.text((x, y + 8), heading, font=small, fill=PINK)
        sheet.paste(a, (x, y + 36))
        sheet.paste(b, (x + w + 6, y + 36))
    sheet.save(OUT / 'overview.jpg', quality=88, optimize=True)
    print('%d sheets in %s' % (len(SHEETS) + 1, OUT.relative_to(ROOT)))


if __name__ == '__main__':
    main()
