"""Builds the evidence for UI Pass 2 B3.2.1, in docs/ui_pass2/phase-B3-2-1, and the archive with every screenshot.

    python -B tools/make_b321_review.py --run output/ui-pass2/b321-final --before output/ui-pass2/b3f/b3b --zip output/ui-pass2/phase-B3-2-1.zip

--run is the folder of the final run: b3b/ (history, name, credits, saves), b3/ (dialogue), settings/ (test_ui_b2) and one
text file for each other suite. isolation/ and compat/ hold the results of
test_isolation.py and test_ui_compat.py. --before is the final run of the phase before.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import io
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import zipfile

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_b2_1_review import LANGS, ROOT, Sheets  # noqa: E402

DOCS = ROOT / 'docs/ui_pass2/phase-B3-2-1'
LAST = 'ui-pass2-phase-B3-part2'
LOOKS = (('', 'text 100%'), ('-max', 'text and spacing 150%'), ('-high-contrast', 'text 100% · high contrast'), ('-high-contrast-max', 'text and spacing 150% · high contrast'))
SCREENS = (('history', 'History'), ('name', "Player's name"), ('credits', 'Credits'), ('save', 'Save'), ('load', 'Load'))


def texts(source):
    return dict(re.findall(r'^\s*"(\w+)": "((?:[^"\\]|\\.)*)",?\s*$', source, re.M))


def translations():
    new, tables = [], {}
    for lang in LANGS:
        path = 'game/lang/%s.rpy' % lang
        now = texts((ROOT / path).read_text(encoding='utf-8'))
        then = texts(subprocess.run(['git', 'show', '%s:%s' % (LAST, path)], cwd=ROOT, capture_output=True, check=True).stdout.decode('utf-8').replace('\r\n', '\n'))
        tables[lang] = now
        new += [k for k in now if now[k] != then.get(k) and k not in new]
    out = ['# Texts for a native speaker to review', '',
           'New or changed since the second part of B3: %d texts. They were checked for fit and missing letters, not by a native speaker.' % len(new),
           'Keep anything in `{braces}`. The lists of B2.1 and B3 still wait for the same review.', '']
    for lang, name in LANGS.items():
        if lang != 'en_gb':
            out += ['## ' + name, '', '| Key | English | %s |' % name, '|---|---|---|']
            out += ['| `%s` | %s | %s |' % (k, tables['en_gb'].get(k, ''), tables[lang].get(k, '')) for k in new] + ['']
    (DOCS / 'TRANSLATIONS_TO_REVIEW.md').write_text('\n'.join(out), encoding='utf-8', newline='\n')
    return len(new)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--run', type=Path, required=True)
    parser.add_argument('--before', type=Path, required=True)
    parser.add_argument('--zip', type=Path)
    args = parser.parse_args()
    old, new = args.before / 'screenshots', args.run / 'b3b/screenshots'
    sheets = Sheets(new)
    for name in ('before-after', 'sheets', 'screens', 'reports'):
        shutil.rmtree(DOCS / name, ignore_errors=True)
    jobs, full = [], []
    add = lambda name, items, **k: jobs.append((DOCS / (name + '.jpg'), items, k))

    for key, title in SCREENS:
        items = []
        for look, says in LOOKS:
            items += [(old / ('%s%s.png' % (key, look)), '%s · %s · before' % (title, says)), (key + look, '%s · %s · after' % (title, says))]
            full.append(new / (key + look + '.png'))
        add('before-after/' + key, items, cols=2, width=960)
    more = [('load-quick', 'Load · quick saves'), ('load-damaged', 'Load · a damaged save'), ('save-overwrite', 'Save · overwriting asks first'), ('credits-end', 'Credits · the end'),
            ('name-empty', 'Name · empty'), ('name-long', 'Name · the longest'), ('name-refused', 'Name · refused'), ('pause', 'Pause menu, with History')]
    for look, says in LOOKS:
        add('sheets/states' + (look or '-normal'), [(k + look, '%s · %s' % (t, says)) for k, t in more], cols=4, width=640)
        full += [new / (k + look + '.png') for k, _t in more]
    add('sheets/in-use', [('history-long', 'History · 250 long lines'), ('history-empty', 'History · nothing read yet'), ('name-controller', 'Name · with a controller'),
                          ('name-keyboard', 'Name · on-screen keyboard'), ('save-done', 'Save · just saved'), ('save-delete', 'Save · deleting asks first'), ('load-confirm', 'Load · over a running story'),
                          ('load-older-saves', 'Load · a save of the previous version'), ('credits-from-extra_menu', 'Credits · opened from Extras')], cols=3, width=800)
    for size, says in (('', 'text 100%'), ('-max', 'text and spacing 150%')):
        add('sheets/languages' + (size or '-normal'), [('%s-%s%s' % (k, lang, size), '%s · %s · %s' % (t, name, says)) for lang, name in LANGS.items()
                                                       for k, t in (('history', 'History'), ('save', 'Save'), ('load', 'Load'), ('credits', 'Credits'), ('name-refused', 'Name'))], cols=5, width=560)

    small = lambda look: look + '-720p'
    add('sheets/720p', [(k + small(look), '%s · 1280×720 · %s' % (t, says)) for look, says in LOOKS for k, t in SCREENS], cols=5, width=560)
    add('sheets/new-in-this-phase', [('save-more-room', 'Save · all twelve slots used: one more page'), ('save-failed', 'Save · it could not be saved'), ('delete-failed', 'Save · it could not be deleted'),
                                     ('save-damaged', 'Save · a damaged slot'), ('details-load-en_gb', 'Load · details at 150%, scrolled to the end'), ('details-save-de_de', 'Save · the same in German'),
                                     ('history-older', 'History · Back to latest'), ('history-names', 'History · long names'), ('name-start', 'Name · nothing typed'),
                                     ('load-other-computer', 'Load · a save from another computer')], cols=3, width=800)

    with ThreadPoolExecutor(4) as pool:
        list(pool.map(lambda j: sheets.grid(j[0], j[1], **j[2]), jobs))
    (DOCS / 'screens').mkdir()
    for p in full:
        Image.open(p).convert('RGB').save(DOCS / 'screens' / (p.stem + '.jpg'), quality=90)
    (DOCS / 'reports').mkdir()
    for part in ('b3b', 'b3', 'settings', 'compat', 'isolation'):
        words = (args.run / part / 'report.json').read_text(encoding='utf-8')
        words = re.sub(r'[A-Za-z]:(?:\\\\|\\|/)+Users(?:\\\\|\\|/)+[^\\/\s"\']+', '~', words)
        json.loads(words)
        (DOCS / 'reports' / (part + '.json')).write_text(words, encoding='utf-8', newline='\n')
    for p in sorted(args.run.glob('*.txt')):
        # The commit and each suite's own words, without this computer's folders.
        words = p.read_text(encoding='utf-8', errors='replace').replace(str(ROOT), '.').replace(ROOT.as_posix(), '.')
        words = re.sub(r'[A-Za-z]:[\\/]+Users[\\/]+[^\\/\s"\']+', '~', words)
        (DOCS / 'reports' / p.name).write_text(words, encoding='utf-8', newline='\n')
    count = translations()
    print('%d sheets, %d full-size screens, %d texts to review in %s' % (len(jobs), len(full), count, DOCS))

    if args.zip:
        shots = [(kind, p) for kind, folder in (('screens', new), ('before', old)) for p in sorted(folder.glob('*.png'))]

        def jpg(item):
            b = io.BytesIO()
            Image.open(item[1]).convert('RGB').save(b, 'JPEG', quality=88)
            return item, b.getvalue()
        with zipfile.ZipFile(args.zip, 'w', zipfile.ZIP_STORED) as z:
            for p in sorted(DOCS.rglob('*')):
                if p.is_file():
                    z.write(p, 'phase-B3-2-1/' + p.relative_to(DOCS).as_posix())
            with ThreadPoolExecutor(4) as pool:
                for (kind, p), data in pool.map(jpg, shots):
                    z.writestr('phase-B3-2-1/all-screenshots/%s/%s.jpg' % (kind, p.stem), data)
        print('%s: %d single screenshots, %.0f MB' % (args.zip, len(shots), args.zip.stat().st_size / 1e6))


if __name__ == '__main__':
    main()
