"""The main menu: every button pressed for real, and the review pictures.

python -B tools/test_main_menu.py --sdk ../renpy-8.5.1-sdk --output output/main_menu

One run of the real game in an isolated copy (test_ui_b1.py covers Continue end to end and the entries in every state).
- Each button is pressed with the keyboard, the mouse and a controller in turn, and must open its page; Esc must come back.
- Links are caught before a browser opens. Quit asks first. New game reaches the start of the story.
- Continue is there only with a save. The theme button changes the theme. The version is the game's own.
- Every label fits its button in five languages, at normal and largest text, and in the accessibility fonts.
- With Reduce motion on, two pictures taken apart are the same.
"""
import argparse
import json
import os
from pathlib import Path
import shutil
import tempfile

from PIL import Image, ImageChops

from engine import Command, snapshot, tool
from test_ui_b1 import HARNESS as B1
from test_ui_pass2 import ROOT, failure_details, patch_start, run_game

BODY = r'''
    if eb1_os.path.exists(eb1_os.path.join(eb1_base, 'expect-start')):
        # New game was pressed, and the story's start was reached.
        python:
            with open(eb1_os.path.join(eb1_base, 'started'), 'w') as _f:
                _f.write('yes')
            renpy.quit(status=0, save=False)

    python:
        mm_opened = []
        mm_browser.open = mm_browser.open_new = mm_browser.open_new_tab = lambda url, *a, **k: mm_opened.append(url) or True
        store.main_menu = True
        eb1_lang('en_gb')

        def mm_words(screen='main_menu'):
            out = []
            renpy.get_screen(screen).visit_all(lambda d: out.append(''.join(str(t) for t in d.text)) if isinstance(d, renpy.text.text.Text) else None)
            return out

        # ------------------------------------------------ labels fit
        def mm_fit(where):
            bad = []
            for lang in EB1_LANGS:
                eb1_lang(lang)
                for key in ('mm_continue', 'mm_new_game', 'mm_load_game', 'mm_settings', 'mm_exit'):
                    x, size = eui_menu_label(L(key))
                    w = eui_text_size(L(key), 'eui_menu_button_text')[0] * size / 26.0
                    if x + w > 404 - 18 or size < 17:
                        bad.append((lang, L(key), x, size, round(w)))
                # The hints at the edges of the screen and the note about the music.
                for hint in (L('mm_news') + ' \u00b7 ' + L('nw_unread').format(count=88), L('mm_credits'), L('mm_extra')):
                    if eui_text_size(hint, 'eui_on_dark_text')[0] > 604:
                        bad.append((lang, hint))
                for mode in EB1_MODES:
                    note = eui_now_playing_text(get_track_for_mode(mode))
                    size = eui_fit_size(note, 'eui_menu_note_text', EUI_SIZE_LABEL, 430)
                    if size < 14:
                        bad.append((lang, note, size))
            eb1_lang('en_gb')
            eb1_check('every label fits its button: ' + where, not bad, bad)
        for _font in (None, 'opendyslexic', 'dejavusans'):
            renpy.run(Preference('font transform', _font))
            for _size in range(50, 151, 10):
                renpy.run(Preference('font size', _size / 100.0))
                mm_fit('%s, text at %d %%' % (_font or 'own font', _size))
        renpy.run(Preference('font transform', None))
        renpy.run(Preference('font size', 1.0))

    if MM_PART == 'pictures':
        jump mm_pictures

    $ renpy.pause(0.3, hard=True, checkpoint=True)
    $ renpy.take_screenshot()
    $ renpy.save('1-1', extra_info='main menu test')

    python:
        # ------------------------------------------------ input, one step at a time, in whatever context is running
        def mm_mouse(d, press=True):
            x = y = None
            for f in renpy.display.focus.focus_list:
                if f.widget is d:
                    x, y = f.x + f.w / 2, f.y + f.h / 2
            assert x is not None, 'not on screen'
            pos = renpy.display.draw.untranslate_point(x, y)
            pos = (int(pos[0]), int(pos[1]))
            mm_pygame.event.post(mm_pygame.event.Event(mm_pygame.MOUSEMOTION, pos=pos, rel=(1, 1), buttons=(0, 0, 0), test=True))
            if press:
                for kind in (mm_pygame.MOUSEBUTTONDOWN, mm_pygame.MOUSEBUTTONUP):
                    mm_pygame.event.post(mm_pygame.event.Event(kind, pos=pos, button=1, test=True))
        def mm_button(what):
            found = []
            renpy.get_screen('main_menu').visit_all(lambda d: found.append(d) if isinstance(d, renpy.display.behavior.Button) and eb1_describe(getattr(d, 'action', None)) == what else None)
            return found[0]
        def mm_order():
            return [b[0] for b in eb1_buttons('main_menu')]

        def mm_steps():
            yield 1.6
            pages = [('ShowMenu(load)', 'load'), ('ShowMenu(preferences)', 'preferences'), ('ShowMenu(news_updates)', 'news_updates'),
                     ('ShowMenu(extra_menu)', 'extra_menu'), ('ShowMenu(extra_credits_board)', 'extra_credits_board'), ('Quit(confirm=True)', 'confirm')]
            first = mm_order()[0]
            for way in ('down', 'up', 'left', 'right'):
                renpy.display.focus.change_focus(None)
                mm_pad('dp' + way)
                yield 0.15
                eb1_check('the first press (%s) goes to the main button' % way, eb1_focused()[1] == first, eb1_focused())
            for how in ('keyboard', 'controller', 'mouse'):
                for what, page in pages:
                    d = mm_button(what)
                    if how == 'mouse':
                        mm_mouse(d)
                    else:
                        # A walk as a player would do it: the panel downwards, or right to the buttons in the corner.
                        corner = ['ShowMenu(extra_credits_board)', 'ShowMenu(extra_menu)', 'ShowMenu(news_updates)']
                        for i in range(20):
                            now = eb1_focused()[1]
                            if now == what:
                                break
                            if what in corner:
                                way = 'right' if now not in corner or corner.index(now) < corner.index(what) else 'left'
                            else:
                                way = 'left' if now in corner else 'down'
                            mm_key('focus_' + way) if how == 'keyboard' else mm_pad('dp' + way)
                            yield 0.07
                        eb1_check('%s: focus reaches %s' % (how, what), eb1_focused()[1] == what, eb1_focused())
                        mm_key('button_select') if how == 'keyboard' else mm_pad('a')
                    for i in range(20):
                        yield 0.1
                        if renpy.get_screen(page) is not None:
                            break
                    yield 0.5
                    eb1_check('%s: %s opens %s' % (how, what, page), renpy.get_screen(page) is not None)
                    if renpy.get_screen(page) is not None:
                        mm_key('game_menu')
                        yield 0.6
                        for i in range(3):
                            if renpy.get_screen('main_menu') is None or renpy.get_screen('confirm') is not None:
                                mm_key('game_menu')
                                yield 0.6
                    eb1_check('%s: back from %s' % (how, page), renpy.get_screen('main_menu') is not None and renpy.get_screen('confirm') is None)
            for name, url in (('itch.io', SOCIAL_URL_ITCH), ('website', SOCIAL_URL_WEBSITE), ('Discord', SOCIAL_URL_DISCORD)):
                del mm_opened[:]
                mm_mouse(mm_button('OpenURL(%s)' % url))
                yield 0.6
                eb1_check('link opens: ' + name, mm_opened == [url], mm_opened)
            seen = [get_main_menu_mode()]
            for i in range(3):
                mm_mouse(mm_button('Function(eui_menu_next_theme)'))
                yield 0.35              # quicker than the fade: no click may be lost
                seen.append(get_main_menu_mode())
            eb1_check('the theme button goes round', sorted(seen[:3]) == ['dark', 'light', 'twilight'] and seen[3] == seen[0], seen)
            eb1_mode('light')
            renpy.restart_interaction()
            yield 0.5
            eb1_check('the version is the game\'s own', L('mm_version').format(version=config.version) in mm_words(), mm_words())
            # The mark on News, with test posts: there while one is unread, gone when all are read.
            posts, read = store.NEWS_POSTS, persistent.news_read
            news = lambda: [b[1] for b in eb1_buttons('main_menu') if b[0] == 'ShowMenu(news_updates)'][0]
            eb1_check('no mark on News without posts', '\u00b7' not in news(), news())
            store.NEWS_POSTS = mm_posts
            renpy.restart_interaction()
            yield 0.4
            eb1_check('News says how many are unread', L('nw_unread').format(count=2) in news(), news())
            eui_news_mark_all()
            yield 0.4
            eb1_check('no mark when all are read', '\u00b7' not in news(), news())
            store.NEWS_POSTS, persistent.news_read = posts, read
            renpy.restart_interaction()
            yield 0.3
            # Everything can be reached with the arrows, the links and the theme too.
            reached = set()
            for control in ['dpdown'] * 7 + ['dpleft'] * 5 + ['dpright'] * 5 + ['dpup'] * 7 + ['dpright'] * 4 + ['dpleft'] * 4:
                mm_pad(control)
                yield 0.1
                reached.add(eb1_focused()[1])
            eb1_check('a controller reaches every button', set(mm_order()) <= reached, sorted(set(mm_order()) - reached))
            # New game, end to end: the label at the top of this file is where the story starts. (Coming back from a page
            # shows the menu in a new context, as in the real game, so the run ends from here.)
            mm_write()
            open(eb1_os.path.join(eb1_base, 'expect-start'), 'w').close()
            mm_mouse(mm_button('Start'))
            yield 20
            eb1_os._exit(0)

        mm_run = [None, 0]
        def mm_tick():
            if mm_run[0] is None or eb1_time.time() < mm_run[1]:
                return
            try:
                mm_run[1] = eb1_time.time() + next(mm_run[0])
            except StopIteration:
                mm_run[0] = None
        config.periodic_callbacks.append(mm_tick)

        eb1_mode('light')
        eb1_current[0] = 'pressing every button'
        renpy.show_screen('main_menu')
        mm_run[:] = [mm_steps(), 0]
        renpy.call_screen('eb1_wait', delay=140, shot='too-long')

label mm_pictures:
    python:
        # ------------------------------------------------ the title floats at exact heights, not from pixel to pixel
        def mm_logo_heights():
            found = []
            def look(r, y):
                for child, _x, cy, _f, _m in r.children:
                    if hasattr(child, 'children'):
                        for d in getattr(child, 'render_of', None) or ():
                            if isinstance(d, renpy.display.transform.Transform) and d.subpixel and d.child is mm_logo:
                                found.append(float(y + cy))
                        look(child, y + cy)
            mm_logo = eui_menu_art('light/logo')
            moving = eui_logo_bob(mm_logo)
            for n in range(53):
                box = Fixed(moving)
                renpy.display.render.invalidate(moving)
                look(renpy.render(box, 1920, 1080, n / 10.0, n / 10.0), 0)
            return found
        _heights = mm_logo_heights()
        _steps = [abs(a - b) for a, b in zip(_heights, _heights[1:])]
        eb1_check('the title floats smoothly', len(_heights) == 53 and min(_heights) < -5.9 and max(_steps) < 0.4 and sum(h != int(h) for h in _heights) > 45, _heights)
        # As sharp between two pixels as on one (looked at by test_main_menu.py).
        for _n, _y in enumerate((0.0, 0.25, 0.5, 0.75)):
            renpy.render_to_file(Fixed(Solid('#30204a'), Transform(eui_menu_art('light/logo'), yoffset=_y, subpixel=True), xysize=(760, 320)), eb1_os.path.join(eb1_base, 'shots', 'logo-%d.png' % _n), width=760, height=320, resize=True)

        # ------------------------------------------------ falling petals: ten minutes of frames
        mm_petals, mm_bad = MenuPetals(), []
        for _i in range(mm_petals.count):
            _was, _speed = None, None
            for _n in range(600 * 30):
                _now = mm_petals.petal(_i, _n / 30.0)
                _hidden = not -45 < _now[2] < 1125
                if _was and not _hidden and not _was_hidden:
                    _step = [_now[k] - _was[k] for k in (1, 2, 3)]
                    if _now[0] != _was[0] or max(abs(v) for v in _step) > 9 or _step[1] < 0:
                        mm_bad.append((_i, _n, 'jumps', _step))
                    if _speed and max(abs(a - b) for a, b in zip(_step, _speed)) > 0.12:
                        mm_bad.append((_i, _n, 'jerks', _step, _speed))
                    _speed = _step
                else:
                    _speed = None
                _was, _was_hidden = _now, _hidden
        eb1_check('petals fall without jumps or jerks, and change only out of sight', not mm_bad, mm_bad[:3])
        # ------------------------------------------------ pictures: no save
        for _mode in EB1_MODES:
            eb1_mode(_mode)
            eb1_capture('no-save-' + _mode, 'main_menu', delay=2.2, check=eb1_check_menu(None))

    $ renpy.pause(0.3, hard=True, checkpoint=True)
    $ renpy.take_screenshot()
    $ renpy.save('1-1', extra_info='main menu test')
    python:
        # ------------------------------------------------ pictures: focus, accessibility, languages, sizes
        def mm_pads(n):
            renpy.display.focus.change_focus(None)
            for _i in range(n):
                mm_pad('dpdown')
        for _mode in EB1_MODES:
            eb1_mode(_mode)
            eb1_capture('save-' + _mode, 'main_menu', delay=1.8, check=eb1_check_menu('1-1'))
        for _mode, _n in (('light', 3), ('dark', 1), ('twilight', 4)):
            eb1_mode(_mode)
            eb1_capture('controller-focus-' + _mode, 'main_menu', delay=1.8, prepare=eb1_functools.partial(mm_pads, _n))
        eb1_mode('light')
        # The corner: News with its mark and its hint.
        _posts = store.NEWS_POSTS
        store.NEWS_POSTS = mm_posts
        for _mode in EB1_MODES:
            eb1_mode(_mode)
            eb1_capture('news-unread-' + _mode, 'main_menu', delay=1.6, prepare=mm_right)
        eb1_mode('light')
        renpy.run(Preference('font size', 1.5))
        renpy.run(Preference('font line spacing', 1.5))
        for _lang in ('fr_fr', 'pt_br'):
            eb1_lang(_lang)
            eb1_capture('news-unread-text-150-' + _lang, 'main_menu', delay=1.6, prepare=mm_right)
        eb1_lang('en_gb')
        renpy.run(Preference('font size', 1.0))
        renpy.run(Preference('font line spacing', 1.0))
        pref_set_visual_value('pref_custom_high_contrast', True)
        eb1_capture('news-unread-high-contrast', 'main_menu', delay=1.6, prepare=mm_right)
        pref_set_visual_value('pref_custom_high_contrast', False)
        store.NEWS_POSTS = _posts
        def mm_theme():
            renpy.run(Function(eui_menu_next_theme))
        eb1_capture('theme-changing', 'main_menu', delay=0.45, prepare=mm_theme)
        eb1_mode('light')
        pref_set_visual_value('pref_menu_animations', False)
        eb1_capture('reduced-motion-a', 'main_menu', delay=0.8, check=eb1_check_reduced)
        eb1_capture('reduced-motion-b', 'main_menu', delay=2.6)
        pref_set_visual_value('pref_menu_animations', True)
        pref_set_visual_value('pref_custom_high_contrast', True)
        for _mode in ('light', 'dark'):
            eb1_mode(_mode)
            eb1_capture('high-contrast-' + _mode, 'main_menu', delay=1.8, prepare=eb1_functools.partial(mm_pads, 3))
        pref_set_visual_value('pref_custom_high_contrast', False)
        renpy.run(Preference('font size', 1.5))
        renpy.run(Preference('font line spacing', 1.5))
        for _mode, _lang in (('light', 'en_gb'), ('dark', 'de_de'), ('twilight', 'fr_fr')):
            eb1_mode(_mode)
            eb1_lang(_lang)
            eb1_capture('text-150-%s-%s' % (_mode, _lang), 'main_menu', delay=1.8)
        renpy.run(Preference('font size', 1.0))
        renpy.run(Preference('font line spacing', 1.0))
        eb1_mode('light')
        for _lang in ('de_de', 'fr_fr', 'es_es', 'pt_br'):
            eb1_lang(_lang)
            eb1_capture('language-' + _lang, 'main_menu', delay=1.6)
        eb1_lang('en_gb')
        renpy.run(Preference('font transform', 'opendyslexic'))
        eb1_capture('opendyslexic', 'main_menu', delay=1.6)
        renpy.run(Preference('font transform', None))
        for _w, _h in ((1280, 720), (1280, 960)):
            renpy.set_physical_size((_w, _h))
            eb1_capture('window-%dx%d' % (_w, _h), 'main_menu', delay=1.8)
        renpy.set_physical_size((1920, 1080))
        for _mode in EB1_MODES:
            eb1_mode(_mode)
            eb1_capture('button-states-' + _mode, 'mm_states', delay=1.0, mode=_mode)
        eb1_mode('light')

        mm_write()
        renpy.quit(status=0, save=False)

init 999 python:
    mm_posts = [dict(id='t1', date='2026-12-30', category='update', title='A test post', body='Words.'),
                dict(id='t2', date='2026-12-29', category='dev', title='Another', body='Words.')]

    def mm_right():
        renpy.display.focus.change_focus(None)
        mm_pad('dpdown')
        for _i in range(3):
            mm_pad('dpright')

    import pygame as mm_pygame
    import webbrowser as mm_browser

    def mm_write():
        with open(eb1_os.path.join(eb1_base, 'results.json'), 'w') as f:
            f.write(eb1_json.dumps(dict(screenshots=eb1_shots, checks=eb1_checks), indent=2))

    def mm_key(name):
        renpy.queue_event(name)

    def mm_pad(control):
        renpy.display.controller.controller_event(control, 'press')
        renpy.display.controller.controller_event(control, 'release')

screen mm_states(mode):
    add "#777"
    vbox:
        align (0.5, 0.5)
        spacing 20
        use mm_button("Main", "bookmark", NullAction(), mode, main=True, still=True)
        use mm_button("Normal", "play", NullAction(), mode, still=True)
        use mm_button("Not available", "folder", None, mode, still=True)
        use mm_button("Main, not available", "bookmark", None, mode, main=True, still=True)
'''


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--sdk', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--part', choices=('buttons', 'pictures'), help='only this half (about a minute each)')
    args = parser.parse_args()
    out = args.output.resolve()
    shots_out = out / 'screenshots'
    shots_out.mkdir(parents=True, exist_ok=True)
    checks, shots = [], []
    for part in [args.part] if args.part else ['buttons', 'pictures']:
        data = run(args.sdk, part, shots_out)
        checks += data['checks']
        shots += data['screenshots']
    if 'reduced-motion-a' in shots:
        a, b = (Image.open(shots_out / ('reduced-motion-%s.png' % n)).convert('RGB') for n in 'ab')
        # Apart from the note about the music, which fades away by itself.
        box = ImageChops.difference(a, b).crop((520, 0, 1920, 1080)).getbbox()
        checks.append(dict(name='nothing moves with Reduce motion on', ok=box is None, detail=str(box)))
    (out / 'report.json').write_text(json.dumps(dict(checks=checks, screenshots=shots), indent=2), encoding='utf-8')
    failed = [c for c in checks if not c['ok']]
    for c in failed:
        print('FAIL ' + c['name'] + '  ' + c['detail'])
    print('{} checks, {} failed; {} screenshots in {}'.format(len(checks), len(failed), len(shots), shots_out))
    if failed:
        raise SystemExit(1)


def run(sdk, part, shots_out):
    env = dict(os.environ, SDL_VIDEODRIVER='windows', SDL_AUDIODRIVER='dummy', RENPY_RENDERER='gl2', RENPY_DISABLE_SOUND='1',
               RENPY_SKIP_SPLASHSCREEN='1', RENPY_SKIP_MAIN_MENU='1')
    cut = B1.index('    # ---------------------------------------------------------------- main menu without a save')
    with tempfile.TemporaryDirectory(prefix='ell-main-menu-') as temp:
        project = Path(temp) / 'game-copy'
        snapshot(ROOT / 'game', project / 'game')
        patch_start(project, '_eb1_start')
        (project / 'game/zz_main_menu_test.rpy').write_text('define MM_PART = %r\n' % part + B1[:cut] + BODY, encoding='utf-8')
        completed = run_game(Command(sdk), project, env, 'main-menu', timeout=170)
        for shot in (project / 'shots').glob('*.png') if (project / 'shots').exists() else []:
            shutil.copy2(shot, shots_out / shot.name)
        if completed.returncode or not (project / 'results.json').exists():
            failure_details(project, 'main-menu')
            raise SystemExit('Main menu run failed (exit {})'.format(completed.returncode))
        data = json.loads((project / 'results.json').read_text())
        if part == 'buttons':
            data['checks'].append(dict(name='New game starts the story', ok=(project / 'started').exists(), detail=''))
    return data


if __name__ == '__main__':
    tool(main)
