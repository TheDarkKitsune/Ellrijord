"""UI Pass 2: every phase's pictures in one folder, with a page to look through them.

    python -B tools/make_screenshot_archive.py --final <folder> --dialogue <folder> --output output/ui-pass2/archive

--final      a folder with standard, max, contrast and both, each from audit_ui.py (every view of the finished game)
--dialogue   the pictures of capture_ui_stage0.py, taken from the finished game (the three styles of dialogue and choices)

Pictures are stored as JPEG in full size, sheets as they are. Nothing of the sources is changed. Writes <output>/index.html, one folder for each phase, and
docs/ui_pass2/SCREENSHOTS.md with the counts. Contact sheets of the finished game go to docs/ui_pass2/phase-C/stage5/final.
"""
import argparse
import html
import shutil
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
DOCS, SHOTS = ROOT / 'docs/ui_pass2', ROOT / 'output/ui-pass2'
LOOKS = {'standard': 'normal text', 'max': 'maximum text', 'contrast': 'high contrast', 'both': 'maximum text and high contrast', 'largest': 'maximum text'}
STAGES = ['the finished screens follow your designs', 'News and Extras', 'Player Hub', 'free roam, map, Day 1, popups, PC', 'minigames', 'controller, start, whole game']
# (folder, title, [(part, source folder)])
PHASES = [
    ('00-before', 'Before the redesign', [('all', SHOTS / 'before/screenshots')]),
    ('01-phase-A', 'Phase A: foundations', [('all', DOCS / 'phase-A')]),
    ('02-phase-B1', 'Phase B1: main menu, pause menu, questions, notifications', [('all', DOCS / 'phase-B1')]),
    ('03-phase-B2', 'Phase B2: Settings', [('all', DOCS / 'phase-B2')]),
    ('04-phase-B2-1', 'Phase B2.1: Settings, corrections', [('all', DOCS / 'phase-B2.1')]),
    ('05-phase-B3', 'Phase B3: dialogue, choices, quick menu', [('all', DOCS / 'phase-B3')]),
    ('06-phase-B3-2', 'Phase B3.2: history, name, credits, save and load', [('all', DOCS / 'phase-B3-2')]),
    ('07-phase-B3-2-1', 'Phase B3.2.1: refinement', [('all', DOCS / 'phase-B3-2-1')]),
    ('08-serious-bugs', 'Serious bugs: DLC, codes, bag', [('before', SHOTS / 'serious/before/screenshots')] + [('after ' + n, SHOTS / 'serious' / n / 'screenshots') for n in ('s1', 's2', 's3', 's5', 's6')]),
    ('09-music-room', 'The music room\'s developer panel', [(n, SHOTS / 'music-room' / n) for n in ('today-release', 'proposed-release', 'proposed-developer')] + [('sheet', DOCS / 'music-room-panel.jpg')]),
    ('10-phase-C-plan', 'Phase C: the old screens, your designs, the concepts', [
        ('old screens', SHOTS / 'phase-C/before'), ('sheets', DOCS / 'phase-C'), ('your designs', DOCS / 'phase-C/supplied'), ('concepts', DOCS / 'phase-C/concepts')]),
] + [('%d-phase-C-stage%d' % (11 + n, n), 'Phase C, Stage %d: %s' % (n, what), [
        ('sheets', DOCS / ('phase-C/stage%d' % n)), ('before', SHOTS / ('phase-C/stage%d/before' % n)), ('after', SHOTS / ('phase-C/stage%d/after' % n))]) for n, what in enumerate(STAGES)]
FLAT = {DOCS / 'phase-C'} | {DOCS / ('phase-C/stage%d' % n) for n in range(6)}        # their subfolders are parts of their own


def pictures(folder):
    if folder.is_file():
        return [(folder, folder.name)]
    found = folder.glob('*') if folder in FLAT else folder.rglob('*')
    return sorted(((p, p.relative_to(folder).as_posix()) for p in found if p.suffix.lower() in ('.png', '.jpg')), key=lambda f: f[1])


def store(job):
    source, target = job
    target.parent.mkdir(parents=True, exist_ok=True)
    if source.suffix.lower() == '.jpg':
        shutil.copyfile(source, target)
        art = Image.open(source)
    else:
        art = Image.open(source).convert('RGB')
        art.save(target, quality=90, subsampling=0)
    small = target.parent / 'small' / target.name
    small.parent.mkdir(exist_ok=True)
    art = art.convert('RGB')
    art.thumbnail((384, 384), Image.BILINEAR)
    art.save(small, quality=80)
    return str(target)


def sheets(views, out, look, name):
    """24 views on a sheet, with their names."""
    out.mkdir(parents=True, exist_ok=True)
    label = ImageFont.truetype(str(ROOT / 'game/fonts/nunito/Nunito-VariableFont_wght.ttf'), 17)
    for k in range(0, len(views), 24):
        some = views[k:k + 24]
        sheet = Image.new('RGB', (1944, 12 + (len(some) + 3) // 4 * 306), '#1e152b')
        draw = ImageDraw.Draw(sheet)
        for i, (path, view) in enumerate(some):
            x, y = 12 + i % 4 * 483, 8 + i // 4 * 306
            draw.text((x, y), view, font=label, fill='#fffaf4')
            sheet.paste(Image.open(path).convert('RGB').resize((471, 265), Image.LANCZOS), (x, y + 28))
        sheet.save(out / ('%s-%02d.jpg' % (name, k // 24 + 1)), quality=86)
    return (len(views) + 23) // 24


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--final', type=Path, required=True)
    parser.add_argument('--dialogue', type=Path, required=True)
    parser.add_argument('--output', type=Path, default=SHOTS / 'archive')
    parser.add_argument('--only', help='only the phase with this folder name')
    parser.add_argument('--workers', type=int, default=6)
    args = parser.parse_args()
    out, jobs, listed = args.output, [], []
    phases = [(f, t, [(p, pictures(s)) for p, s in parts]) for f, t, parts in PHASES]
    finished = []
    for look in ('standard', 'max', 'contrast', 'both'):
        # In the order in which the views were opened, so that what belongs together stands together.
        found = sorted((args.final / look).rglob('*.png'), key=lambda p: p.stat().st_mtime)
        views = [(p, p.stem[len(look) + 1:] if p.stem.startswith(look + '-') else p.stem) for p in found]
        views += [(p, 'dialogue-' + p.stem) for p in sorted((args.dialogue / look).glob('*.png'))]
        finished.append((LOOKS[look], [(p, '%s/%03d-%s.png' % (look, i + 1, v)) for i, (p, v) in enumerate(views)]))
        if not args.only and look in ('standard', 'both'):
            sheets(views, DOCS / 'phase-C/stage5/final', look, look)
    phases.append(('17-finished-game', 'The finished game: every screen', finished))
    for folder, title, parts in phases:
        if args.only and folder != args.only:
            continue
        rows = []
        for part, found in parts:
            for source, name in found:
                name = Path(name).with_suffix('.jpg').as_posix()
                where = Path(folder) / part.replace(' ', '-') / name
                jobs.append((source, out / where))
                rows.append((part, name[:-4], where))
        listed.append((folder, title, rows))
    twice = len(jobs) - len({t for _s, t in jobs})
    if twice:
        raise SystemExit('%d pictures would overwrite another' % twice)
    with ProcessPoolExecutor(args.workers) as pool:
        for _done in pool.map(store, jobs, chunksize=8):
            pass
    page(out, listed)
    missing = [str(t) for _s, t in jobs if not t.exists()]
    print('%d pictures in %d phases, %d missing' % (len(jobs), len(listed), len(missing)))
    for folder, title, rows in listed:
        print('%5d  %s' % (len(rows), title))
    if not args.only:
        lines = ['# Every picture of the redesign', '', 'The full archive is on your computer in `output/ui-pass2/archive` (not in git, because of its size). Open `index.html` there. Made by',
                 '`tools/make_screenshot_archive.py` from the pictures each phase left; nothing was taken again or changed for it, except the finished game.', '',
                 '| Phase | Pictures | What is there |', '|---|---|---|']
        for folder, title, rows in listed:
            count = {}
            for part, _n, _w in rows:
                count[part] = count.get(part, 0) + 1
            lines.append('| %s | %d | %s |' % (title, len(rows), 'the pictures of its review' if list(count) == ['all'] else ', '.join('%s: %d' % c for c in count.items())))
        lines += ['| **Together** | **%d** | |' % len(jobs), '', 'The finished game at a glance, 24 screens on a sheet: [phase-C/stage5/final](phase-C/stage5/final), at normal text (`standard-*.jpg`) and at maximum text',
                  'with high contrast (`both-*.jpg`).']
        (DOCS / 'SCREENSHOTS.md').write_text('\n'.join(lines) + '\n', encoding='utf-8', newline='\n')


def page(out, listed):
    """One page for the list of phases, one for each phase."""
    style = ('<meta charset="utf-8"><meta name="viewport" content="width=device-width"><style>body{margin:0;padding:32px;background:#1e152b;color:#fffaf4;font:17px/1.5 Segoe UI,sans-serif}'
             'a{color:#f7b2d0}h1,h2{font-family:Georgia,serif;font-weight:400}.g{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:16px}'
             '.g a{text-decoration:none;color:#fffaf4;overflow-wrap:anywhere;font-size:14px}.g img{display:block;width:100%;border-radius:6px}</style>')
    links = []
    for folder, title, rows in listed:
        body, last = [], None
        for part, name, where in rows:
            if part != last:
                body.append(('</div>' if last is not None else '') + '<h2>%s</h2><div class="g">' % html.escape(part[0].upper() + part[1:]))
                last = part
            inside = where.relative_to(folder)
            body.append('<a href="%s"><img loading="lazy" src="%s" alt="">%s</a>' % (inside.as_posix(), (inside.parent / 'small' / inside.name).as_posix(), html.escape(name)))
        (out / folder / 'index.html').write_text('<!DOCTYPE html><html lang="en"><title>%s</title>%s<p><a href="../index.html">All phases</a></p><h1>%s</h1>%s</div></html>' % (
            html.escape(title), style, html.escape(title), '\n'.join(body)), encoding='utf-8')
        links.append('<li><a href="%s/index.html">%s</a>: %d pictures</li>' % (folder, html.escape(title), len(rows)))
    (out / 'index.html').write_text('<!DOCTYPE html><html lang="en"><title>Ellrijord: pictures of the redesign</title>%s<h1>Ellrijord: every picture of the redesign</h1><ul>%s</ul></html>' % (
        style, '\n'.join(links)), encoding='utf-8')


if __name__ == '__main__':
    main()
