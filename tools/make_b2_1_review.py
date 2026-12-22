"""Builds the B2.1 evidence in docs/ui_pass2/phase-B2.1 from the last test run, and the archive with every screenshot.

    python -B tools/make_b2_1_review.py --shots output/ui-pass2/b2.1 --before output/ui-pass2/b2/screenshots \
        --zip output/ui-pass2/phase-B2.1.zip

Every tile says page, language, output size, text settings and state. Sheets and the main full-size screens go to the
docs folder; the archive also holds each screenshot at full size and the test report.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import shutil
import zipfile

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / 'docs/ui_pass2/phase-B2.1'
FONT = ROOT / 'game/fonts/nunito/Nunito-VariableFont_wght.ttf'
BG, INK, BAR = (33, 25, 47), (251, 244, 236), 40
LANGS = dict(en_gb='English (UK)', de_de='German', fr_fr='French', es_es='Spanish', pt_br='Portuguese (Brazil)')
VIEWS = ['display', 'audio', 'text', 'gameplay', 'access', 'controls-keyboard', 'controls-buttons', 'controls-setup']
NAMES = {'display': 'Display', 'audio': 'Audio', 'text': 'Story & text', 'gameplay': 'Gameplay', 'access': 'Accessibility',
         'controls-keyboard': 'Keyboard and mouse', 'controls-buttons': 'Controller buttons', 'controls-setup': 'Controller setup'}
TEXTS = {'': '100%', 'size-150-': 'text size 150%', 'spacing-150-': 'line spacing 150%', 'text-150-': 'text and spacing 150%'}


def view_name(view, kind, lang, small, end):
    return 'settings-%s-%s%s%s%s' % (view, kind, lang, '-720p' if small else '', '-end' if end else '')


def view_caption(view, kind, lang, small, end):
    return '%s · %s · %s · %s%s' % (NAMES[view], LANGS[lang], '1280×720' if small else '1920×1080', TEXTS[kind], ' · scrolled to the end' if end else '')


class Sheets(object):
    def __init__(self, shots):
        self.shots = shots
        self.font = ImageFont.truetype(str(FONT), 19)
        self.used = set()

    def path(self, name):
        return self.shots / (name + '.png') if isinstance(name, str) else name

    def grid(self, out, items, cols=3, width=800):
        """items: [(screenshot name or path, caption)]; ones that don't exist fail loudly."""
        missing = [str(n) for n, _c in items if not self.path(n).exists()]
        if missing:
            raise SystemExit('missing for %s: %s' % (out.name, missing))
        self.used.update(n for n, _c in items if isinstance(n, str))
        height = width * 9 // 16
        rows = (len(items) + cols - 1) // cols
        sheet = Image.new('RGB', (cols * (width + 8) + 8, rows * (height + BAR + 8) + 8), BG)
        draw = ImageDraw.Draw(sheet)
        for i, (name, caption) in enumerate(items):
            x, y = 8 + (i % cols) * (width + 8), 8 + (i // cols) * (height + BAR + 8)
            sheet.paste(Image.open(self.path(name)).convert('RGB').resize((width, height), Image.LANCZOS), (x, y + BAR))
            size = 19
            font = self.font
            while draw.textlength(caption, font=font) > width - 12 and size > 11:
                size -= 1
                font = ImageFont.truetype(str(FONT), size)
            draw.text((x + 4, y + 8), caption, font=font, fill=INK)
        out.parent.mkdir(parents=True, exist_ok=True)
        sheet.save(out, quality=88)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--shots', type=Path, required=True)
    parser.add_argument('--before', type=Path, required=True)
    parser.add_argument('--zip', type=Path)
    args = parser.parse_args()
    shots = args.shots / 'screenshots'
    s = Sheets(shots)
    for old in ('before-after', 'screens', 'layout', 'states'):
        shutil.rmtree(DOCS / old, ignore_errors=True)
    jobs = []
    add = lambda name, items, **k: jobs.append((DOCS / (name + '.jpg'), items, k))

    # Before (B2) and after (B2.1).
    pairs = [('display', 'settings-display-en_gb', None, 'Display'), ('audio', 'settings-audio-en_gb', None, 'Audio'),
             ('text', 'settings-text-en_gb', None, 'Story & text'), ('gameplay', 'settings-gameplay-en_gb', None, 'Gameplay'),
             ('accessibility', 'settings-access-en_gb', None, 'Accessibility'),
             ('keyboard', 'settings-controls-keyboard-en_gb', None, 'Keyboard and mouse'),
             ('controller-buttons', 'settings-controls-buttons-en_gb', None, 'Controller buttons'),
             ('controller-setup', 'settings-controls-setup-en_gb', None, 'Controller setup'),
             ('high-contrast', 'settings-display-high-contrast', None, 'Display, high contrast'),
             ('audio-muted', 'settings-audio-muted', 'settings-audio-muted-levels', 'Audio, muted'),
             ('text-150', 'settings-text-text-150', 'settings-text-text-150-en_gb', 'Story & text at 150%'),
             ('buttons-150-german', 'settings-controls-buttons-text-150-de_de', None, 'Controller buttons at 150%, German'),
             ('reset-prompt', 'confirm-reset-settings-en_gb', None, 'Reset prompt'),
             ('change-button', 'settings-remap-listen-en_gb', None, 'Change button prompt'),
             ('from-the-story', 'settings-ingame-display-en_gb', None, 'Opened from the story')]
    for name, before, after, title in pairs:
        old = args.before / (before + '.png')
        add('before-after/' + name, [(old, title + ' · before (B2)'), (after or before, title + ' · after (B2.1)')], cols=2, width=960)

    # The layout matrix: one sheet per language, output size and text setting; and one with the scrolled ends.
    for lang in LANGS:
        for small in (False, True):
            for kind in TEXTS:
                tag = '%s-%s%s' % (lang, {'': 'default', 'size-150-': 'size-150', 'spacing-150-': 'spacing-150', 'text-150-': 'text-150'}[kind], '-720p' if small else '')
                items = [(view_name(v, kind, lang, small, False), view_caption(v, kind, lang, small, False)) for v in VIEWS]
                ends = [(view_name(v, kind, lang, small, True), view_caption(v, kind, lang, small, True)) for v in VIEWS
                        if (shots / (view_name(v, kind, lang, small, True) + '.png')).exists()]
                add('layout/' + tag, items + ends, cols=4, width=640)

    def simple(names, note):
        return [(n, c + (' · ' + note if note else '')) for n, c in names]

    fonts = []
    for lang in ('en_gb', 'de_de'):
        for kind, label in (('opendyslexic-', '100%'), ('text-150-opendyslexic-', 'text and spacing 150%')):
            items = []
            for end in ('', '-end'):
                for v in VIEWS:
                    n = 'settings-%s-%s%s%s' % (v, kind, lang, end)
                    if (shots / (n + '.png')).exists():
                        items.append((n, '%s · %s · OpenDyslexic · 1920×1080 · %s%s' % (NAMES[v], LANGS[lang], label, ' · scrolled to the end' if end else '')))
            add('layout/opendyslexic-%s-%s' % (lang, '150' if '150' in kind else 'default'), items, cols=4, width=640)
    hc = [('settings-%s-high-contrast' % v, NAMES[v] + ' · high contrast') for v in VIEWS]
    hc += [('settings-display-high-contrast-focus', 'Keyboard focus · high contrast'), ('settings-display-high-contrast-dropdown', 'Open list · high contrast'),
           ('settings-audio-muted-high-contrast', 'Muted · high contrast'), ('confirm-reset-settings-high-contrast', 'Reset prompt · high contrast'),
           ('settings-remap-listen-high-contrast', 'Waiting for a button · high contrast'), ('settings-remap-conflict-high-contrast', 'Button already used · high contrast'),
           ('toast-high-contrast', 'Notification · high contrast')]
    add('high-contrast', simple(hc, 'English · 1920×1080 · 100%'))
    add('high-contrast-text-150', [('settings-%s-text-150-high-contrast' % v, NAMES[v] + ' · high contrast · text and spacing 150% · 1920×1080') for v in VIEWS]
        + [('confirm-reset-settings-text-150-high-contrast', 'Reset prompt · high contrast · text and spacing 150%')])
    add('high-contrast-720p', [('settings-%s-high-contrast-720p' % v, NAMES[v] + ' · high contrast · 1280×720') for v in ('display', 'audio', 'controls-buttons', 'access')], cols=2)
    add('dialogue-and-choices', [
        ('probe-say-classic', 'Story · Classic'), ('probe-say-classic-high-contrast', 'Story · Classic · high contrast'),
        ('probe-say-komic', 'Story · KOMIC'), ('probe-say-komic-high-contrast', 'Story · KOMIC · high contrast'),
        ('choice-classic', 'Choice · Classic'), ('choice-classic-high-contrast', 'Choice · Classic · high contrast'),
        ('choice-komic', 'Choice · KOMIC (as before; B3)'), ('choice-komic-high-contrast', 'Choice · KOMIC · high contrast'),
        ('say-komic-40-on-bright', 'KOMIC · 40% opacity · bright scene'), ('say-komic-100-on-bright', 'KOMIC · 100% opacity · bright scene'),
        ('say-komic-40-on-dark', 'KOMIC · 40% opacity · dark scene'), ('say-komic-100-on-dark', 'KOMIC · 100% opacity · dark scene')], cols=2)
    items = []
    for style in ('classic', 'komic', 'classic-high-contrast', 'komic-high-contrast', 'classic-text-150', 'komic-text-150', 'bright', 'fantasy', 'minimal'):
        items += [('probe-say-' + style, 'Real story line · ' + style), ('probe-preview-' + style, 'Settings preview at full size · ' + style)]
    add('preview-check', items, cols=4, width=640)
    add('states/controller', simple([
        ('settings-controls-buttons-no-controller', 'No controller connected'), ('settings-remap-listen-en_gb', '1. Waiting for a button'),
        ('settings-remap-captured-en_gb', '2. Check the button'), ('settings-remap-done-en_gb', '3. Set, with a message'),
        ('settings-remap-conflict-en_gb', 'The button is the only one for Cancel'), ('settings-remap-incomplete-en_gb', 'An action without a button'),
        ('settings-remap-timeout-en_gb', 'No press for 10 seconds'), ('settings-controls-buttons-edited', 'A changed action'),
        ('settings-controls-setup-input-key', 'Input test, key'), ('settings-controls-setup-input-pad', 'Input test, synthetic controller press'),
        ('settings-controls-buttons-icons-xbox', 'Xbox icons'), ('settings-controls-buttons-icons-nintendo', 'Nintendo icons')], 'English'))
    add('states/audio', simple([
        ('settings-audio-five', 'All five sliders'), ('settings-audio-muted-levels', 'Muted'), ('settings-audio-effects-zero', 'Effects at zero'),
        ('settings-audio-background-True-True', 'Both pauses off'), ('settings-audio-background-False-True', 'Background pause on'),
        ('settings-audio-background-False-False', 'Both pauses on')], 'English'))
    add('states/prompts', simple([
        ('confirm-reset-in-place-en_gb', 'Reset, from the main menu'), ('confirm-reset-from-story-en_gb', 'Reset, from the story'),
        ('confirm-reset-buttons-en_gb', 'Restore buttons'), ('settings-display-dropdown', 'Open list'), ('settings-display-focus', 'Keyboard focus'),
        ('settings-exit-story', 'Way out, from the story')], 'English'))
    big = []
    for lang in LANGS:
        big += [('confirm-reset-settings-text-150-' + lang, 'Reset · %s · 150%%' % LANGS[lang]),
                ('settings-remap-conflict-text-150-' + lang, 'Change button · %s · 150%%' % LANGS[lang]),
                ('settings-text-font-dropdown-text-150-' + lang, 'Font list · %s · 150%%' % LANGS[lang]),
                ('settings-setup-icons-dropdown-text-150-' + lang, 'Icon list · %s · 150%%' % LANGS[lang])]
    add('states/prompts-text-150', big, cols=4, width=640)

    with ThreadPoolExecutor(4) as pool:
        list(pool.map(lambda j: s.grid(j[0], j[1], **j[2]), jobs))

    # The main screens at full size.
    screens = DOCS / 'screens'
    screens.mkdir(parents=True, exist_ok=True)
    full = ['settings-%s-en_gb' % v for v in VIEWS] + ['settings-%s-text-150-en_gb' % v for v in VIEWS]
    full += ['settings-%s-en_gb-720p' % v for v in VIEWS] + ['settings-%s-high-contrast' % v for v in VIEWS]
    full += ['confirm-reset-in-place-en_gb', 'settings-remap-listen-en_gb', 'settings-remap-conflict-en_gb', 'settings-ingame-display-en_gb']
    for n in full:
        Image.open(shots / (n + '.png')).convert('RGB').save(screens / (n + '.jpg'), quality=90)
    print('%d sheets and %d full-size screens in %s' % (len(jobs), len(full), DOCS))

    if args.zip:
        report = json.loads((args.shots / 'report.json').read_text(encoding='utf-8'))
        with zipfile.ZipFile(args.zip, 'w', zipfile.ZIP_STORED) as z:
            for p in sorted(DOCS.rglob('*')):
                if p.is_file():
                    z.write(p, 'phase-B2.1/' + p.relative_to(DOCS).as_posix())
            z.write(args.shots / 'report.json', 'phase-B2.1/test-report.json')
            names = sorted({n for part in report.values() for n in part['screenshots']})

            def jpg(n):
                import io
                b = io.BytesIO()
                Image.open(shots / (n + '.png')).convert('RGB').save(b, 'JPEG', quality=86)
                return n, b.getvalue()
            with ThreadPoolExecutor(4) as pool:
                for n, data in pool.map(jpg, names):
                    z.writestr('phase-B2.1/all-screenshots/%s.jpg' % n, data)
        print('%s: %d single screenshots, %.0f MB' % (args.zip, len(names), args.zip.stat().st_size / 1e6))


if __name__ == '__main__':
    main()
