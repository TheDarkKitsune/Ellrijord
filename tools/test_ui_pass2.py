"""UI Pass 2 checks: the Ellrijord UI kit layer in real, isolated Ren'Py sessions.

python -B tools/test_ui_pass2.py --sdk ../renpy-8.5.1-sdk --output output/ui-pass2/phase-A

1. Lint a snapshot of the game and compare it with docs/ui_pass2/baseline_lint.txt: no added warnings.
2. Run the game with a harness that renders kit components offscreen and captures every page of the
   developer showcase at 1920x1080 (and a selection at 1280x720), the language page in all five
   languages, and keyboard focus on the live page.
3. Compare the engine renders with the kit's own PNG_1x files (the original components).
4. Check that Lora and Nunito contain every character of every interface string in all five languages.
5. Release simulation: with script_version.txt present (as in a built game) developer mode is off, the
   showcase can't be opened and its shortcut isn't registered; with game/ui_kit/dev removed (as the build
   rules do) the game still compiles and lints with no added warnings.

Everything runs in temporary copies; the project, saves and persistent data are never touched.
"""
import argparse
import collections
import json
import os
from pathlib import Path
import re
import shutil
import tempfile

import numpy as np
from PIL import Image

import subprocess
import threading

from test_day2_exploration import snapshot
from test_memory_minigame import lint

ROOT = Path(__file__).resolve().parents[1]
KIT = ROOT / 'Ellrijord_UI_Redesign_Pass2_Claude_Kit' / 'ui_src' / 'Ellrijord_UI_Kit'
LANGS = ['en_gb', 'de_de', 'fr_fr', 'es_es', 'pt_br']
PAGES = ['states_a', 'states_b', 'type', 'panels', 'journal', 'story', 'icons', 'live']
SMALL_PAGES = ['states_a', 'panels', 'lang']
MEAN_LIMIT = 1.5

HARNESS = r'''
define config.default_fullscreen = False
define config.sound = False
define config.autosave_on_choice = False
define config.autosave_on_quit = False
define config.physical_width = 1920
define config.physical_height = 1080

init 999 python:
    import json as eut_json
    import os as eut_os
    import pygame_sdl2 as eut_pygame

    def eut_exception(short, full, traceback_fn):
        with open(eut_os.path.join(config.basedir, 'test-error.txt'), 'w') as stream:
            stream.write(full)
        eut_os._exit(3)
    config.exception_handler = eut_exception

    eut_checks = []
    eut_shots = []

    def eut_check(name, condition):
        if not condition:
            raise AssertionError(name)
        eut_checks.append(name)

    def eut_log(message):
        with open(eut_os.path.join(config.basedir, 'progress.txt'), 'a') as stream:
            stream.write(message + '\n')

    def eut_shot(name):
        renpy.screenshot(eut_os.path.join(config.basedir, 'shots', name + '.png'))
        eut_shots.append(name)
        eut_log('shot ' + name)

    def eut_key(key):
        eut_pygame.event.post(eut_pygame.event.Event(eut_pygame.KEYDOWN, key=key, mod=0, unicode='', repeat=False))
        eut_pygame.event.post(eut_pygame.event.Event(eut_pygame.KEYUP, key=key, mod=0, unicode='', repeat=False))

    def eut_raw_frame(name):
        asset, borders, outset, tile = EUI_FRAMES[name]
        return Frame(eui_image(asset), *borders, tile=tile)

    def eut_renders():
        """(name, displayable, width, height, kit reference) for the pixel comparison."""
        rv = []
        for name, (asset, borders, outset, tile) in sorted(EUI_FRAMES.items()):
            if asset.startswith('derived/'):
                continue
            w, h = renpy.image_size(EUI_ROOT + asset + '.png')
            rv.append(('native_' + name, eut_raw_frame(name), w // 2, h // 2, asset))
        rv += [
            ('stretch_button_normal', eut_raw_frame('cap_normal'), 240, 50, 'Buttons/normal'),
            ('stretch_button_hover', eut_raw_frame('cap_hover'), 240, 50, 'Buttons/hover'),
            ('stretch_button_primary', eut_raw_frame('cap_primary'), 240, 50, 'Buttons/primary'),
            ('tiled_stitched', eut_raw_frame('stitched'), 128, 96, 'Nine_Slice/stitched'),
            ('tiled_stitched_shadow', eut_raw_frame('stitched_shadow'), 556, 316, 'Panels/stitched'),
            ('tiled_dialogue_box', eut_raw_frame('dialogue_box'), 1200, 258, 'Dialogue/dialogue_box'),
            ('tiled_hint', eut_raw_frame('hint'), 420, 60, 'Journal/hint'),
            ('scaled_button_1.2', eui_frame('cap_normal', scale=1.2), 288, 60, 'Buttons/normal@2x*0.6'),
            ('scaled_tab_4_3', eui_frame('tab', scale=4.0 / 3.0), 200, 59, 'Tabs/normal@2x*0.6667'),
        ]
        core_w, core_h = 740, 420
        book = Fixed(
            Transform(eui_frame('journal_left'), xpos=48, ypos=48, xsize=core_w // 2, ysize=core_h),
            Transform(eui_frame('journal_right'), xpos=48 + core_w // 2, ypos=48, xsize=core_w - core_w // 2, ysize=core_h),
            Transform(Frame(eui_image('derived/journal_spine'), 0, 12, 0, 12), xpos=48 + int(round(core_w * 0.48)),
                      ypos=48, xsize=int(round(core_w * 0.04)), ysize=core_h),
            xysize=(836, 516))
        rv.append(('journal_book', book, 836, 516, 'Panels/journal'))
        return rv

# The showcase is modal, so it blocks the timer that ends renpy.pause(); wait with a screen above it.
screen eut_wait(delay=0.9):
    zorder 1000
    timer delay action Return()

init 999 python:
    def eut_wait(delay, hard=True):
        renpy.call_screen('eut_wait', delay=delay)

label _eui_test_start:
    $ eut_log('harness started')
    $ quick_menu = False
    python:
        import faulthandler as eut_faulthandler
        eut_hang_file = open(eut_os.path.join(config.basedir, 'hang-traceback.txt'), 'w')
        eut_faulthandler.dump_traceback_later(150, exit=True, file=eut_hang_file)
    $ _preferences.fullscreen = False
    $ renpy.set_physical_size((1920, 1080))
    $ renpy.pause(0.6, hard=True)
    $ eut_size = renpy.get_physical_size()
    $ eut_check('window is 1920x1080: ' + repr(eut_size), tuple(eut_size) == (1920, 1080))
    $ eut_check('developer mode is on when run from the SDK', config.developer is True)
    $ eut_check('showcase shortcut registered in developer mode', 'eui_showcase' in config.keymap)
    $ eut_check('build rules exclude game/ui_kit/dev', any(p == 'game/ui_kit/dev/**' and not lists for p, lists in build.base_patterns))
    python:
        eut_os.makedirs(eut_os.path.join(config.basedir, 'renders'), exist_ok=True)
        eut_os.makedirs(eut_os.path.join(config.basedir, 'shots'), exist_ok=True)
        eut_render_list = []
        eut_log('rendering components')
        for _n, _d, _w, _h, _ref in eut_renders():
            eut_log('render ' + _n)
            renpy.render_to_file(_d, eut_os.path.join('renders', _n + '.png'), _w, _h)
            eut_render_list.append(dict(name=_n, width=_w, height=_h, reference=_ref))
        eut_log('render loop finished')
        eut_check('rendered {} components offscreen'.format(len(eut_render_list)), len(eut_render_list) > 40)
        for _code in EUI_LANGS:
            eut_check('language table present: ' + _code, _code in UI_TEXT)
        eut_missing = {c: eui_lang_missing(c) for c in EUI_LANGS}
    python:
        eut_log('renders done')
        for _page in eut_pages:
            eut_log('show ' + _page)
            renpy.show_screen('eui_showcase', page=_page)
            eut_wait(0.9, hard=True)
            eut_shot('1080p-' + _page)
            renpy.hide_screen('eui_showcase')
        for _code in EUI_LANGS:
            renpy.show_screen('eui_showcase', page='lang', lang=_code)
            eut_wait(0.9, hard=True)
            eut_shot('1080p-lang-' + _code)
            renpy.hide_screen('eui_showcase')
        # Keyboard focus on the live page: arrow keys move focus and the rose ring follows.
        renpy.show_screen('eui_showcase', page='live')
        eut_wait(0.6, hard=True)
        for _key in (eut_pygame.K_DOWN, eut_pygame.K_DOWN, eut_pygame.K_DOWN, eut_pygame.K_DOWN):
            eut_key(_key)
            eut_wait(0.25, hard=True)
        eut_wait(0.4, hard=True)
        eut_check('keyboard focus mode after arrow keys', renpy.display.focus.focus_type == 'keyboard')
        eut_focused = renpy.display.focus.get_focused()
        eut_in_showcase = []
        renpy.get_screen('eui_showcase').visit_all(lambda d: eut_in_showcase.append(d) if d is eut_focused else None)
        eut_check('a showcase widget has keyboard focus', eut_focused is not None and bool(eut_in_showcase))
        eut_shot('1080p-live-keyboard-focus')
        renpy.hide_screen('eui_showcase')
        renpy.set_physical_size((1280, 720))
        eut_wait(0.8, hard=True)
        for _page in eut_small_pages:
            renpy.show_screen('eui_showcase', page=_page, lang='de_de')
            eut_wait(0.9, hard=True)
            eut_shot('720p-' + _page + ('-de_de' if _page == 'lang' else ''))
            renpy.hide_screen('eui_showcase')
    python:
        with open(eut_os.path.join(config.basedir, 'results.json'), 'w') as _f:
            _f.write(eut_json.dumps(dict(checks=eut_checks, screenshots=eut_shots, renders=eut_render_list,
                                         missing=eut_missing), indent=2))
        renpy.quit(status=0, save=False)
'''

RELEASE_HARNESS = r'''
init 999 python:
    import json as eur_json
    import os as eur_os

    def eur_exception(short, full, traceback_fn):
        with open(eur_os.path.join(config.basedir, 'test-error.txt'), 'w') as stream:
            stream.write(full)
        eur_os._exit(3)
    config.exception_handler = eur_exception

label _eui_release_start:
    python:
        eur_result = dict(
            developer=config.developer,
            shortcut='eui_showcase' in config.keymap,
        )
        eui_showcase_open()
        eur_result['screen_after_open'] = bool(renpy.get_screen('eui_showcase'))
    call eui_showcase
    python:
        eur_result['label_returned'] = True
        open(eur_os.path.join(config.basedir, 'release-results.json'), 'w').write(eur_json.dumps(eur_result))
        renpy.quit(status=0, save=False)
'''


def baseline_counter(path):
    """The saved baseline lint report, normalised as test_memory_minigame.lint() normalises a live run."""
    text = path.read_text(encoding='utf-8-sig')
    warnings = re.split(r'\nStatistics:', text)[0]
    warnings = re.sub(r'^.*(?:Ren.Py|lint report).*\n', '', warnings, flags=re.MULTILINE)
    warnings = re.sub(r'(\.rpy):\d+', r'\1:<line>', warnings)
    return collections.Counter(block.strip() for block in warnings.split('\n\n') if block.strip())


def compare_lint(command, project, env, baseline):
    warnings = lint(command, project, env)
    added = list((warnings - baseline).elements())
    removed = list((baseline - warnings).elements())
    return added, removed


def patch_start(project, label):
    start = project / 'game/scripts/script.rpy'
    text = start.read_text(encoding='utf-8-sig')
    assert 'label start:\n' in text
    start.write_text(text.replace('label start:\n', 'label start:\n    jump {}\n'.format(label), 1), encoding='utf-8')


def run_hidden(command, env, timeout):
    """test_day2_exploration.run_hidden with a configurable timeout: one hidden game window, always stopped."""
    kwargs = {}
    if os.name == 'nt':
        info = subprocess.STARTUPINFO()
        info.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        info.wShowWindow = 0
        kwargs.update(startupinfo=info, creationflags=subprocess.CREATE_NO_WINDOW)
    process = subprocess.Popen(command, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, **kwargs)
    if os.name == 'nt':
        def hide_windows():
            import ctypes
            from ctypes import wintypes
            user32 = ctypes.windll.user32
            callback_type = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

            def visit(window, unused):
                owner = wintypes.DWORD()
                user32.GetWindowThreadProcessId(window, ctypes.byref(owner))
                if owner.value == process.pid:
                    user32.ShowWindow(window, 0)
                return True
            callback = callback_type(visit)
            while process.poll() is None:
                user32.EnumWindows(callback, 0)
                threading.Event().wait(0.1)
        threading.Thread(target=hide_windows, daemon=True).start()
    try:
        stdout, stderr = process.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        process.kill()
        stdout, stderr = process.communicate()
        return subprocess.CompletedProcess(command, 'timeout', stdout, stderr)
    return subprocess.CompletedProcess(command, process.returncode, stdout, stderr)


def run_game(command, project, env, name, timeout=180):
    completed = run_hidden(command + [str(project), '--savedir', str(project / 'isolated-saves'), 'run'], env, timeout)
    (project / (name + '-process.txt')).write_text(
        'exit: {}\n'.format(completed.returncode) + completed.stdout + completed.stderr, encoding='utf-8')
    return completed


def failure_details(project, name):
    for log in ('progress.txt', 'hang-traceback.txt', 'test-error.txt', 'errors.txt', 'traceback.txt', name + '-process.txt'):
        path = project / log
        if path.exists():
            print(path.read_text(encoding='utf-8-sig')[-9000:])


def composite(a):
    """Flatten RGBA over the mid-tone used by the asset build checks."""
    a = a.astype(float)
    alpha = a[..., 3:4] / 255.0
    return a[..., :3] * alpha + np.array([120, 90, 96], float) * (1 - alpha)


def reference_image(spec):
    if spec.endswith('@crop7'):
        return Image.open(KIT / 'PNG_1x' / (spec[:-6] + '.png')).convert('RGBA').crop((0, 7, 128, 64))
    if '@2x*' in spec:
        rel, factor = spec.split('@2x*')
        src = Image.open(KIT / 'PNG_2x' / (rel + '.png')).convert('RGBA')
        f = float(factor)
        return src.resize((round(src.width * f), round(src.height * f)), Image.LANCZOS)
    return Image.open(KIT / 'PNG_1x' / (spec + '.png')).convert('RGBA')


def compare_renders(project, renders):
    rows = []
    for item in renders:
        got = Image.open(project / 'renders' / (item['name'] + '.png')).convert('RGBA')
        ref = reference_image(item['reference'])
        if got.size != ref.size:
            w, h = min(got.width, ref.width), min(got.height, ref.height)
            note = 'sizes differ {} vs {}; compared {}x{}'.format(got.size, ref.size, w, h)
            got, ref = got.crop((0, 0, w, h)), ref.crop((0, 0, w, h))
        else:
            note = ''
        diff = np.abs(composite(np.asarray(got)) - composite(np.asarray(ref)))
        rows.append(dict(name=item['name'], reference=item['reference'], size=list(got.size),
                         mean=round(float(diff.mean()), 3), max=int(diff.max()), note=note))
    return rows


def font_coverage():
    from fontTools.ttLib import TTFont
    fonts = {
        'Nunito': ROOT / 'game/fonts/nunito/Nunito-VariableFont_wght.ttf',
        'Lora': ROOT / 'game/fonts/lora/Lora-VariableFont_wght.ttf',
    }
    cmaps = {name: set(TTFont(str(path)).getBestCmap()) for name, path in fonts.items()}
    result = {}
    for code in LANGS:
        text = (ROOT / 'game/lang' / (code + '.rpy')).read_text(encoding='utf-8-sig')
        values = re.findall(r'^\s*"[a-z0-9_]+":\s*"(.*)"\s*,?\s*$', text, re.MULTILINE)
        chars = {c for v in values for c in v if not c.isspace()}
        result[code] = dict(strings=len(values), characters=len(chars), non_ascii=sorted(c for c in chars if ord(c) > 127),
                            missing={name: sorted(c for c in chars if ord(c) not in cmap) for name, cmap in cmaps.items()})
    showcase = (ROOT / 'game/ui_kit/dev/eui_showcase.rpy').read_text(encoding='utf-8')
    samples = re.search(r'EUI_GLYPH_SAMPLES = \{(.*?)\n    \}', showcase, re.S).group(1)
    sample_chars = {c for c in samples.encode('ascii').decode('unicode_escape') if not c.isspace()}
    result['glyph_samples'] = {name: sorted(c for c in sample_chars if ord(c) not in cmap) for name, cmap in cmaps.items()}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sdk', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=True)
    sdk = args.sdk.resolve()
    command = [str(sdk / 'lib/py3-windows-x86_64/python.exe'), str(sdk / 'renpy.py')]
    env = dict(os.environ, PYTHONFAULTHANDLER='1', SDL_VIDEODRIVER='windows', SDL_AUDIODRIVER='dummy', RENPY_RENDERER='gl2',
               RENPY_DISABLE_SOUND='1', RENPY_SKIP_SPLASHSCREEN='1', RENPY_SKIP_MAIN_MENU='1')
    baseline = baseline_counter(ROOT / 'docs/ui_pass2/baseline_lint.txt')
    report = {}
    failures = []

    with tempfile.TemporaryDirectory(prefix='ell-ui-pass2-') as temp:
        project = Path(temp) / 'game-copy'
        snapshot(ROOT / 'game', project / 'game')
        added, removed = compare_lint(command, project, env, baseline)
        report['lint'] = dict(added=added, removed=removed)
        if added:
            failures.append('lint: {} added warnings'.format(len(added)))
        print('lint: {} added, {} removed against the baseline'.format(len(added), len(removed)), flush=True)

        patch_start(project, '_eui_test_start')
        harness = HARNESS.replace('eut_pages', repr(PAGES)).replace('eut_small_pages', repr(SMALL_PAGES))
        (project / 'game/zz_eui_test.rpy').write_text(harness, encoding='utf-8')
        completed = run_game(command, project, env, 'showcase')
        results = project / 'results.json'
        if completed.returncode or not results.exists():
            failure_details(project, 'showcase')
            kept = out / 'failure'
            if kept.exists():
                shutil.rmtree(kept)
            kept.mkdir()
            for item in project.iterdir():
                if item.is_file():
                    shutil.copy2(item, kept / item.name)
            raise SystemExit('showcase run failed; logs in ' + str(kept))
        result = json.loads(results.read_text())
        report['engine_checks'] = result['checks']
        report['missing_language_keys'] = result['missing']
        print('engine: {} checks passed, {} screenshots, {} renders'.format(
            len(result['checks']), len(result['screenshots']), len(result['renders'])), flush=True)

        rows = compare_renders(project, result['renders'])
        report['pixel_comparison'] = rows
        worst = [r for r in rows if r['mean'] > MEAN_LIMIT or r['note']]
        if worst:
            failures.append('pixel comparison: ' + ', '.join('{} mean {}{}'.format(r['name'], r['mean'], ' (' + r['note'] + ')' if r['note'] else '') for r in worst))
        print('pixels: {} components compared, worst mean {:.3f} ({})'.format(
            len(rows), max(r['mean'] for r in rows), max(rows, key=lambda r: r['mean'])['name']), flush=True)

        shots = out / 'screenshots'
        renders_out = out / 'renders'
        for folder in (shots, renders_out):
            if folder.exists():
                shutil.rmtree(folder)
        shutil.copytree(project / 'shots', shots)
        shutil.copytree(project / 'renders', renders_out)
        for name in ('lint.txt', 'compile.txt', 'showcase-process.txt'):
            if (project / name).exists():
                shutil.copy2(project / name, out / name)

    report['fonts'] = font_coverage()
    gaps = {k: v['missing'] for k, v in report['fonts'].items() if k in LANGS and any(v['missing'].values())}
    if gaps or any(report['fonts']['glyph_samples'].values()):
        failures.append('font coverage gaps: {} {}'.format(gaps, report['fonts']['glyph_samples']))
    print('fonts: every interface character in all five languages is in Lora and Nunito' if not gaps else 'fonts: gaps ' + repr(gaps), flush=True)

    # Release simulation 1: a built game has script_version.txt, so developer mode is off.
    with tempfile.TemporaryDirectory(prefix='ell-ui-pass2-release-') as temp:
        project = Path(temp) / 'game-copy'
        snapshot(ROOT / 'game', project / 'game')
        (project / 'game/script_version.txt').write_text('(8, 5, 3, 26051504)', encoding='utf-8')
        patch_start(project, '_eui_release_start')
        (project / 'game/zz_eui_release.rpy').write_text(RELEASE_HARNESS, encoding='utf-8')
        completed = run_game(command, project, env, 'release')
        path = project / 'release-results.json'
        if completed.returncode or not path.exists():
            failure_details(project, 'release')
            raise SystemExit('release simulation failed')
        release = json.loads(path.read_text())
        report['release_simulation'] = release
        if release != dict(developer=False, shortcut=False, screen_after_open=False, label_returned=True):
            failures.append('release simulation: ' + repr(release))
        print('release: developer={developer} shortcut={shortcut} showcase opened={screen_after_open}'.format(**release), flush=True)

    # Release simulation 2: the build rules leave game/ui_kit/dev out; the rest must not depend on it.
    with tempfile.TemporaryDirectory(prefix='ell-ui-pass2-nodev-') as temp:
        project = Path(temp) / 'game-copy'
        snapshot(ROOT / 'game', project / 'game')
        shutil.rmtree(project / 'game/ui_kit/dev')
        added, removed = compare_lint(command, project, env, baseline)
        report['without_dev_folder'] = dict(added=added)
        if added:
            failures.append('without game/ui_kit/dev: {} added lint warnings'.format(len(added)))
        print('without dev folder: lint {} added warnings'.format(len(added)), flush=True)

    report['failures'] = failures
    (out / 'report.json').write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding='utf-8')
    if failures:
        raise SystemExit('UI Pass 2 checks failed:\n  ' + '\n  '.join(failures))
    print('All UI Pass 2 Phase A checks passed. Report: ' + str(out / 'report.json'), flush=True)


if __name__ == '__main__':
    main()
