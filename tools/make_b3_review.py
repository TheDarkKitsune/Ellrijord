"""Builds the B3 dialogue evidence in docs/ui_pass2/phase-B3 from the last test run, and the archive with every screenshot.

    python -B tools/make_b3_review.py --shots output/ui-pass2/b3 --before output/ui-pass2/b3-before \
        --classic-before output/ui-pass2/b3-classic-before --settings output/ui-pass2/b3-settings --zip output/ui-pass2/phase-B3.zip

--classic-before is the run before Classic's art was darkened (bug #60); it also shows that KOMIC and high contrast stayed
the same, pixel for pixel. --before is the same test run against the B2.1 checkpoint (tools/test_ui_b3.py --game). Sheets and the main full-size screens
go to the docs folder with the raw test report; the archive also holds each screenshot at full size.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import io
import json
from pathlib import Path
import re
import shutil
import sys
import zipfile

from PIL import Image, ImageChops

sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_b2_1_review import LANGS, ROOT, Sheets  # noqa: E402

DOCS = ROOT / 'docs/ui_pass2/phase-B3'
STYLES = dict(komic='KOMIC', classic='Classic')
SIZES = {'100': 'text 100%', 'max': 'text and spacing 150%'}
LINES = dict(short='short', story="the story's longest line", long='long', verylong='very long', extreme='scrolls')
FONTS = (('dejavusans', 'DejaVu Sans'), ('opendyslexic', 'OpenDyslexic'), ('cinzel', 'Cinzel'), ('water_lemon', 'Water Lemon'))
KEYS = ['st_mute_all', 'st_muted_note', 'st_muted_some', 'st_mute_all_desc', 'st_test_muted', 'say_more', 'qm_back', 'qm_auto', 'qm_skip',
        'qm_save', 'qm_load', 'qm_quick_save', 'qm_quick_load', 'qm_menu', 'qm_settings']


def translations():
    texts = {}
    for lang in LANGS:
        source = (ROOT / ('game/lang/%s.rpy' % lang)).read_text(encoding='utf-8')
        texts[lang] = {k: re.search(r'"%s": "((?:[^"\\]|\\.)*)"' % k, source).group(1) for k in KEYS}
    out = ['# Texts for a native speaker to review', '',
           'New or changed since B2.1: %d texts. They were checked for fit and missing letters, not by a native speaker.' % len(KEYS),
           'Keep anything in `{braces}`. The B2.1 list still waits for the same review.', '']
    for lang, name in LANGS.items():
        if lang != 'en_gb':
            out += ['## ' + name, '', '| Key | English | %s |' % name, '|---|---|---|']
            out += ['| `%s` | %s | %s |' % (k, texts['en_gb'][k], texts[lang][k]) for k in KEYS] + ['']
    (DOCS / 'TRANSLATIONS_TO_REVIEW.md').write_text('\n'.join(out), encoding='utf-8', newline='\n')


def unchanged(before, after):
    """Every still picture of KOMIC and of high contrast must be the same as before Classic's art changed."""
    def same(name):
        a, b = [Image.open(d / name).convert('RGB') for d in (before, after)]
        if 'choice' not in name:
            for im in (a, b):
                im.paste((0, 0, 0), (940, 1000, 980, 1040))      # the arrow under the words moves all the time
        return name, a.size == b.size and ImageChops.difference(a, b).getbbox() is None
    names = sorted(p.name for p in before.glob('*.png') if (p.name.startswith(('say-komic', 'choice-komic')) or p.name.startswith(('say-', 'choice-')) and 'high-contrast' in p.name)
                   and (after / p.name).exists())
    with ThreadPoolExecutor(4) as pool:
        results = list(pool.map(same, names))
    different = [n for n, ok in results if not ok]
    print('KOMIC and high contrast: %d of %d pictures identical to before (the moving arrow left out)' % (len(names) - len(different), len(names)), different)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--shots', type=Path, required=True)
    parser.add_argument('--before', type=Path, required=True)
    parser.add_argument('--classic-before', type=Path, required=True)
    parser.add_argument('--settings', type=Path, required=True)
    parser.add_argument('--zip', type=Path)
    args = parser.parse_args()
    shots, old, probe = [d / 'screenshots' for d in (args.shots, args.before, args.settings)]
    sheets = Sheets(shots)
    for name in ('before-after', 'sheets', 'screens'):
        shutil.rmtree(DOCS / name, ignore_errors=True)
    DOCS.mkdir(parents=True, exist_ok=True)
    jobs = []
    add = lambda name, items, **k: jobs.append((DOCS / (name + '.jpg'), items, k))

    # Before (B2.1) and after, two to a row.
    def pairs(name, rows):
        items = []
        for shot, title in rows:
            items += [(old / (shot + '.png'), title + ' · before (B2.1)'), (shot, title + ' · after (B3)')]
        add('before-after/' + name, items, cols=2, width=960)
    pairs('quick-menu', [('story-komic-dresser-dialogue', 'KOMIC, story'), ('story-komic-breakfast-dialogue', 'KOMIC, story')])
    pairs('komic-dialogue', [('say-komic-100-story-name', "KOMIC · the story's longest line"), ('say-komic-max-story-name', 'KOMIC · the same · text and spacing 150%'),
                             ('say-komic-max-verylong-name', 'KOMIC · very long · text and spacing 150%'), ('say-komic-on-bright', 'KOMIC · bright scene')])
    pairs('komic-choices', [('story-komic-breakfast-choices', 'KOMIC, story'), ('choice-komic-100-long', 'KOMIC · long choices'),
                            ('choice-komic-max-long', 'KOMIC · long choices · text and spacing 150%'), ('choice-komic-100-twelve', 'KOMIC · twelve choices')])
    pairs('classic', [('story-classic-breakfast-choices', 'Classic, story'), ('say-classic-100-story-name', "Classic · the story's longest line"),
                      ('say-classic-max-verylong-name', 'Classic · very long · text and spacing 150%'), ('choice-classic-max-long', 'Classic · long choices · text and spacing 150%'),
                      ('choice-classic-100-twelve', 'Classic · twelve choices')])

    light = args.classic_before / 'screenshots'
    for what, shots_, names in (('dialogue', 'say-classic-on-%s', 'Classic · dialogue'), ('focused-choice', 'choice-classic-long-on-%s', 'Classic · long choice in focus')):
        items = []
        for scene in ('bright', 'dark', 'busy', 'food'):
            n, t = shots_ % scene, '%s · %s scene' % (names, dict(busy='complex', food='story').get(scene, scene))
            items += [(light / (n + '.png'), t + ' · before'), (n, t + ' · after')]
        add('before-after/classic-contrast-' + what, items, cols=2, width=960)

    for style, title in STYLES.items():
        def say(kind, small=''):
            return [('say-%s-%s-%s%s' % (style, kind, line, small), '%s · %s · %s' % (title, SIZES[kind], text)) for line, text in (
                ('short-name', 'short'), ('story-name', "the story's longest line"), ('story-none', 'narration'), ('story-longname', 'long speaker name'),
                ('long-name', 'long'), ('verylong-name', 'very long'), ('extreme-name', 'too long for the screen'))]
        add('sheets/%s-dialogue' % style, say('100') + say('max'), cols=4, width=640)
        rest = [('say-%s-%s-%s-720p' % (style, k, n), '%s · %s · %s · 1280×720' % (title, SIZES[k], LINES[n])) for k in SIZES for n in ('story', 'long')]
        rest += [('say-%s-%s-%s-story' % (style, f, k), '%s · %s · %s' % (title, name, SIZES[k])) for f, name in FONTS for k in SIZES]
        rest += [('choice-%s-%s-%s-long' % (style, f, k), '%s · long choices · %s · %s' % (title, name, SIZES[k])) for f, name in FONTS for k in SIZES]
        add('sheets/%s-720p-and-fonts' % style, rest, cols=4, width=640)
        scenes = []
        for hc in ('', 'high-contrast-'):
            for scene in ('bright', 'dark', 'busy', 'food'):
                for what, label in (('say', 'dialogue'), ('choice', 'choices')):
                    scenes.append(('%s-%s-%son-%s' % (what, style, hc, scene), '%s · %s · %s scene%s' % (title, label, scene, ' · high contrast' if hc else '')))
        add('sheets/%s-scenes-and-contrast' % style, scenes, cols=4, width=640)
        items = [('choice-%s-%s-%s' % (style, k, n), '%s · %s · %s' % (title, n.replace('-', ' '), SIZES[k])) for k in SIZES
                 for n in ('short', 'long', 'seven', 'twelve', 'short-question', 'long-question')]
        items += [('choice-%s-high-contrast-%s-%s' % (style, k, n), '%s · %s · %s · high contrast' % (title, n, SIZES[k])) for k in SIZES for n in ('short', 'long', 'seven', 'twelve')]
        items += [('choice-%s-%s-%s-720p' % (style, k, n), '%s · %s · %s · 1280×720' % (title, n, SIZES[k])) for k in SIZES for n in ('short', 'long', 'seven')]
        add('sheets/%s-choices' % style, items, cols=4, width=640)
        add('sheets/%s-in-use' % style, [(n % style, title + ' · ' + c) for n, c in (
            ('paging-%s-middle', 'a long line, two pages on'), ('paging-%s-end', 'its end'), ('paging-%s-choices-end', 'the last of twelve choices, by keyboard'),
            ('paging-%s-question-end', 'a long question over choices, read to its end'), ('quick-%s', 'quick menu'), ('quick-%s-focus', 'quick menu, keyboard focus'),
            ('quick-%s-auto', 'auto-forward on'), ('quick-%s-hidden', 'interface hidden (H)'), ('auto-%s-100-story', "auto-forward, the story's longest line"),
            ('auto-%s-max-story', 'auto-forward, text and spacing 150%%'.replace('%%', '%')), ('quick-%s-settings-1', 'back from Settings with the other style, 150%'),
            ('quick-%s-settings-2', 'back from Settings with this style, high contrast, 150%'))], cols=3, width=800)
    items = []
    for style in ('classic', 'komic', 'classic-high-contrast', 'komic-high-contrast', 'classic-text-150', 'komic-text-150'):
        items += [(probe / ('probe-say-%s.png' % style), 'Story line · ' + style), (probe / ('probe-preview-%s.png' % style), 'Settings preview at full size · ' + style)]
    add('sheets/settings-preview', items, cols=4, width=640)

    unchanged(light, shots)

    with ThreadPoolExecutor(4) as pool:
        list(pool.map(lambda j: sheets.grid(j[0], j[1], **j[2]), jobs))

    # The main screens at full size.
    screens = DOCS / 'screens'
    screens.mkdir()
    full = []
    for style in STYLES:
        full += ['story-%s-%s-%s' % (style, s, w) for s in ('dresser', 'breakfast') for w in ('dialogue', 'choices')]
        full += [n % style for n in ('say-%s-100-story-name', 'say-%s-max-story-name', 'say-%s-max-extreme-name', 'say-%s-on-bright', 'say-%s-on-dark',
                 'say-%s-high-contrast-on-bright', 'say-%s-high-contrast-on-dark', 'choice-%s-100-short', 'choice-%s-max-long', 'choice-%s-100-twelve', 'choice-%s-on-bright',
                 'choice-%s-on-dark', 'choice-%s-high-contrast-on-bright', 'paging-%s-choices-end', 'quick-%s', 'quick-%s-focus', 'say-%s-max-story-720p')]
    for n in full:
        Image.open(shots / (n + '.png')).convert('RGB').save(screens / (n + '.jpg'), quality=90)
    shutil.copyfile(args.shots / 'report.json', DOCS / 'test-report.json')
    translations()
    print('%d sheets and %d full-size screens in %s' % (len(jobs), len(full), DOCS))

    if args.zip:
        report = json.loads((args.shots / 'report.json').read_text(encoding='utf-8'))
        names = sorted({n for part in report.values() for n in part['screenshots']})

        def jpg(n):
            b = io.BytesIO()
            Image.open(shots / (n + '.png')).convert('RGB').save(b, 'JPEG', quality=88)
            return n, b.getvalue()
        with zipfile.ZipFile(args.zip, 'w', zipfile.ZIP_STORED) as z:
            for p in sorted(DOCS.rglob('*')):
                if p.is_file():
                    z.write(p, 'phase-B3/' + p.relative_to(DOCS).as_posix())
            z.write(args.settings / 'report.json', 'phase-B3/test-report-settings.json')
            z.write(args.before / 'report.json', 'phase-B3/test-report-before.json')
            with ThreadPoolExecutor(4) as pool:
                for n, data in pool.map(jpg, names):
                    z.writestr('phase-B3/all-screenshots/%s.jpg' % n, data)
        print('%s: %d single screenshots, %.0f MB' % (args.zip, len(names), args.zip.stat().st_size / 1e6))


if __name__ == '__main__':
    main()
