"""UI Pass 2, Phase C, Stage 1: one sheet for each screen, with the design, and every state before and now.

    python -B tools/make_stage1_review.py --before output/ui-pass2/phase-C/stage1/before --after output/ui-pass2/phase-C/stage1/after

Both folders come from capture_ui_stage1.py. Writes docs/ui_pass2/phase-C/stage1/<screen>.jpg and overview.jpg.
"""
import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
BOARDS = ROOT / 'Ellrijord_UI_Redesign_Pass2_Claude_Kit/design_pass2/screens'       # the owner's kit; not in git
PHASE = ROOT / 'docs/ui_pass2/phase-C'
OUT = PHASE / 'stage1'
FONTS = ROOT / 'game/fonts'
LOOKS = [('standard', 'normal text'), ('max', 'maximum text'), ('contrast', 'high contrast'), ('both', 'maximum text and high contrast')]
# (sheet, title, the design, the state beside it, [(state, what it is)])
SHEETS = [
    ('news', 'News', BOARDS / 'news.png', 'news-posts', [
        ('news-empty', 'Empty: what players see until you send posts'), ('news-posts', 'With example posts (they are only in the capture tool, never in the game)'),
        ('news-posts-read', 'All read, a post without a picture')]),
    ('roadmap', 'Roadmap', PHASE / 'concepts/news_roadmap.jpg', 'roadmap', [('roadmap', 'Your roadmap texts, unchanged')]),
    ('extras', 'Extras', BOARDS / 'extras.png', 'extras', [('extras', 'Extras')]),
    ('collections', 'Collections', BOARDS / 'collections.png', 'collections-some', [
        ('collections-none', 'Nothing found'), ('collections-some', 'One found'), ('collections-all', 'Everything found that the game has'), ('collections-later', 'A collection without anything to find yet')]),
    ('characters', 'Characters', BOARDS / 'hub_characters.png', 'characters', [('characters', 'Characters')]),
    ('gallery', 'Gallery', BOARDS / 'gallery.png', 'gallery-all', [
        ('gallery-none', 'All locked'), ('gallery-some', 'One unlocked'), ('gallery-all', 'All unlocked'), ('gallery-characters', 'Characters: the game has no pictures here yet'),
        ('gallery-gameplay', 'Gameplay: empty'), ('gallery-extra', 'Extra: empty')]),
    ('gallery-secrets', 'Gallery: Secrets', BOARDS / 'gallery.png', 'gallery-secret-all', [
        ('gallery-secret-none', 'Locked'), ('gallery-secret-some', 'One unlocked'), ('gallery-secret-all', 'Unlocked')]),
    ('gallery-picture', 'A picture in full screen', PHASE / 'concepts/gallery_picture.jpg', 'gallery-picture', [('gallery-picture', 'Picture view')]),
    ('achievements', 'Achievements', BOARDS / 'awards.png', 'achievements-some', [
        ('achievements-none', 'All locked'), ('achievements-some', 'One unlocked'), ('achievements-all', 'All unlocked'), ('achievements-developer', 'Only in a developer build: the button to all 30 definitions')]),
    ('achievement-popup', 'An achievement was earned', PHASE / 'concepts/popup_quest.jpg', 'achievement-popup', [('achievement-popup', 'At the top left, for five seconds')]),
    ('music', 'Music room', BOARDS / 'music.png', 'music-playing', [
        ('music-none', 'All locked'), ('music-some', 'Two unlocked'), ('music-all', 'All unlocked'), ('music-playing', 'A track is playing'), ('music-some-story', 'Story tracks, locked'),
        ('music-story', 'Story tracks, unlocked'), ('music-developer', 'Only in a developer build: the button to the five old layouts')]),
    ('dlc', 'DLC library', PHASE / 'supplied/dlc-library.jpg', 'dlc-starlit', [
        ('dlc-free', 'Free: Summer Festival can be played'), ('dlc-starlit', 'Free: Starlit Paws, coming soon'), ('dlc-paid', 'Paid: coming soon'), ('dlc-supporter', 'Supporter: coming soon'),
        ('dlc-developer', 'Only in a developer build: the ownership button')]),
    ('vault', 'Secrets Vault', PHASE / 'supplied/secrets-vault.jpg', 'vault-some', [
        ('vault-none', 'No code found'), ('vault-wrong', 'A wrong code'), ('vault-right', 'A right code'), ('vault-some', 'One found'), ('vault-all', 'Both found'), ('vault-developer', 'Only in a developer build')]),
]
PLUM, CREAM, MUTED, PINK = '#1e152b', '#fffaf4', '#d9c9d6', '#f7b2d0'


def font(name, size, weight=None):
    rv = ImageFont.truetype(str(FONTS / name), size)
    if weight:
        rv.set_variation_by_axes([weight])
    return rv


def main(SHEETS=SHEETS, OUT=OUT, stage='Stage 1', doc=__doc__):
    parser = argparse.ArgumentParser(description=doc, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--before', type=Path, required=True)
    parser.add_argument('--after', type=Path, required=True)
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    lora, nunito = 'lora/Lora-VariableFont_wght.ttf', 'nunito/Nunito-VariableFont_wght.ttf'
    title, label, small = font(lora, 40), font(nunito, 22, 700), font(nunito, 18, 600)
    pad, gap, big, tiles, without = 24, 12, 948, [], []
    width = pad * 2 + 2 * big + gap
    small_w = (width - pad * 2 - 3 * gap) // 4
    small_h = small_w * 9 // 16

    def picture(path, w):
        """Fitted into 16:9; the designs have slightly different shapes."""
        h, art = w * 9 // 16, Image.open(path).convert('RGB')
        art.thumbnail((w, h), Image.LANCZOS)
        rv = Image.new('RGB', (w, h), PLUM)
        rv.paste(art, ((w - art.width) // 2, (h - art.height) // 2))
        return rv

    for name, heading, design, shown, states in SHEETS:
        rows = [[(f, s) for f in (args.before, args.after) if (f / 'standard' / (s + '.png')).exists()] for s, _what in states]
        height = 106 + big * 9 // 16 + sum(56 + len(r) * (small_h + 34) for r in rows) + pad
        sheet = Image.new('RGB', (width, height), PLUM)
        d = ImageDraw.Draw(sheet)
        d.text((pad, 12), heading, font=title, fill=CREAM)
        d.text((pad, 72), 'Concept' if 'concepts' in design.parts else 'Your design', font=label, fill=PINK)
        d.text((pad + big + gap, 72), 'Now', font=label, fill=PINK)
        sheet.paste(picture(design, big), (pad, 106))
        sheet.paste(picture(args.after / 'standard' / (shown + '.png'), big), (pad + big + gap, 106))
        y = 106 + big * 9 // 16
        for (state, what), row in zip(states, rows):
            d.text((pad, y + 20), what, font=label, fill=PINK)
            y += 56
            if len(row) == 1:
                without.append(state)
            for folder, _s in row:
                old = folder == args.before
                for i, (look, text) in enumerate(LOOKS):
                    x = pad + i * (small_w + gap)
                    d.text((x, y + 2), ('Before: ' if old else 'Now: ') + text, font=small, fill=MUTED if old else CREAM)
                    sheet.paste(picture(folder / look / (state + '.png'), small_w), (x, y + 28))
                y += small_h + 34
        sheet.save(OUT / (name + '.jpg'), quality=86, optimize=True)
        tiles.append((heading, picture(design, 474), picture(args.after / 'standard' / (shown + '.png'), 474)))
    cols, w, h = 2, 474, 474 * 9 // 16
    sheet = Image.new('RGB', (cols * (2 * w + 6) + 3 * pad, 60 + -(-len(tiles) // cols) * (h + 42) + pad), PLUM)
    d = ImageDraw.Draw(sheet)
    d.text((pad, 10), stage + ': the design on the left, the game on the right', font=font(lora, 32), fill=CREAM)
    for i, (heading, a, b) in enumerate(tiles):
        x, y = pad + i % cols * (2 * w + 6 + pad), 60 + i // cols * (h + 42)
        d.text((x, y + 8), heading, font=small, fill=PINK)
        sheet.paste(a, (x, y + 36))
        sheet.paste(b, (x + w + 6, y + 36))
    sheet.save(OUT / 'overview.jpg', quality=88, optimize=True)
    print('%d sheets in %s; states without a "before": %s' % (len(SHEETS) + 1, OUT.relative_to(ROOT), ', '.join(without)))


if __name__ == '__main__':
    main()
