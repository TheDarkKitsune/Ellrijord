"""UI Pass 2 B1 checks and "after" screenshots: main menu, confirmation prompts, toasts and the pause menu.

python -B tools/test_ui_b1.py --sdk ../renpy-8.5.1-sdk --output output/ui-pass2/b1

One run of the real game in an isolated copy (scripts, saves and persistent data are temporary; the project,
real saves and preferences are never touched). It checks behaviour and captures screenshots:
- Main menu without a save (New game is the main action) and with saves (Continue), in light, dark and
  twilight mode and in all five languages; keyboard focus; 1280x720; text at 150 % with 150 % line
  spacing; OpenDyslexic; high contrast; menu animations off (no petals or logo bob).
- Every main-menu entry runs its original action; Continue loads the newest valid save (a corrupt newer
  file is skipped), checked end to end by loading it.
- Confirmation prompts for the engine messages in five languages, the single-button form, answering yes at
  once when prompts are turned off, Esc = no.
- Toasts for renpy.notify() and each pm_notify() kind; the pause menu over a story scene, in five languages
  and at 720p.
"""
import argparse
import json
import os
from pathlib import Path
import shutil
import tempfile

from engine import Command, snapshot, tool
from test_ui_pass2 import ROOT, failure_details, patch_start, run_game

HARNESS = r'''
define config.default_fullscreen = False
define config.sound = False
define config.autosave_on_choice = False
define config.autosave_on_quit = False

# Registered first, so an error while the game starts ends the run at once instead of waiting on the
# (hidden) error screen until the timeout.
init -1000 python:
    def _eb1_early_exception(short, full, traceback_fn):
        import os
        with open(os.path.join(config.basedir, 'test-error.txt'), 'w') as stream:
            stream.write('while starting\n' + full)
        os._exit(3)
    config.exception_handler = _eb1_early_exception
define config.physical_width = 1920
define config.physical_height = 1080

init 999 python:
    import json as eb1_json
    import os as eb1_os
    import time as eb1_time
    eb1_current = ['start']
    eb1_shots = []
    eb1_checks = []
    eb1_base = config.basedir

    def eb1_exception(short, full, traceback_fn):
        with open(eb1_os.path.join(eb1_base, 'test-error.txt'), 'w') as stream:
            stream.write('while running ' + eb1_current[0] + '\n' + full)
        eb1_os._exit(3)
    config.exception_handler = eb1_exception

    def eb1_log(message):
        with open(eb1_os.path.join(eb1_base, 'progress.txt'), 'a') as stream:
            stream.write(message + '\n')

    def eb1_check(name, ok, detail=''):
        eb1_checks.append(dict(name=name, ok=bool(ok), detail=str(detail)))
        eb1_log(('ok   ' if ok else 'FAIL ') + name + ('  ' + str(detail) if detail else ''))

    def eb1_take(name):
        renpy.screenshot(eb1_os.path.join(eb1_base, 'shots', name + '.png'))
        eb1_shots.append(name)

    def eb1_describe(action):
        """A short, comparable description of a screen action."""
        if isinstance(action, (list, tuple)):
            return ' + '.join(eb1_describe(a) for a in action)
        kind = type(action).__name__
        if kind == 'ShowMenu':
            return 'ShowMenu(%s)' % action.screen
        if kind == 'FileLoad':
            return 'FileLoad(%s, slot=%s, confirm=%s)' % (action.name, action.slot, action.confirm)
        if kind == 'OpenURL':
            return 'OpenURL(%s)' % action.url
        if kind == 'Function':
            return 'Function(%s)' % getattr(action.callable, '__name__', action.callable)
        if kind in ('Quit', 'MainMenu'):
            return '%s(confirm=%s)' % (kind, action.confirm)
        return kind

    def eb1_buttons(screen_name):
        """(description, alt text, has default focus) for each button of a showing screen, in order."""
        shown = renpy.get_screen(screen_name)
        if shown is None:
            raise AssertionError(screen_name + ' is not showing')
        out = []
        def visit(d):
            if isinstance(d, renpy.display.behavior.Button) and getattr(d, 'action', None) is not None:
                # The name self-voicing reads: the alt text, or else the button's own text.
                name = d.style.alt
                if not name:
                    try:
                        name = d._tts_all(False)
                    except Exception:
                        name = ''
                out.append((eb1_describe(d.action), str(name or '').strip(), bool(getattr(d, 'default', False))))
        shown.visit_all(visit)
        return out

    def eb1_focus_down(times):
        for _i in range(times):
            renpy.queue_event('focus_down')

    def eb1_focused():
        d = renpy.display.focus.get_focused()
        return (renpy.display.focus.focus_type, eb1_describe(getattr(d, 'action', None)) if d is not None else None)

# A timer on a screen above modal screens still runs; the screenshot is taken inside the interaction.
screen eb1_wait(delay=1.2, shot=None, check=None, prepare=None):
    zorder 1000
    if prepare is not None:
        timer 0.2 action Function(prepare)
    if check is not None:
        timer max(0.3, delay - 0.3) action Function(check)
    # Return(None) opens the main menu while store.main_menu is True, so return a value.
    timer delay action [Function(eb1_take, shot), Return(True)]

init 999 python:
    def eb1_capture(name, screen=None, delay=1.2, check=None, prepare=None, **kwargs):
        eb1_current[0] = name
        eb1_log('capture ' + name)
        # Ren'Py hides overlay screens (the quick menu) in the main menu and game menu; these screens are
        # shown there, so the captures hide them too.
        store.suppress_overlay = screen in ('main_menu', 'showmenu', 'confirm')
        if screen:
            renpy.show_screen(screen, **kwargs)
        renpy.call_screen('eb1_wait', delay=delay, shot=name, check=check, prepare=prepare)
        if screen:
            renpy.scene(layer='screens')
        store.suppress_overlay = False

    def eb1_lang(code):
        persistent.ui_lang = code

    def eb1_mode(mode):
        persistent.mm_mode = mode
        persistent.mm_alt = (mode != 'light')

    EB1_LANGS = ('en_gb', 'de_de', 'fr_fr', 'es_es', 'pt_br')
    EB1_MODES = ('light', 'dark', 'twilight')
    EB1_MENU_ENTRIES = [
        'ShowMenu(preferences)', 'ShowMenu(news_updates)', 'ShowMenu(extra_menu)', 'Quit(confirm=True)',
        'OpenURL(' + SOCIAL_URL_ITCH + ')', 'OpenURL(' + SOCIAL_URL_WEBSITE + ')',
        'OpenURL(' + SOCIAL_URL_DISCORD + ')', 'Function(cycle_main_menu_mode)', 'ShowMenu(extra_credits_board)',
    ]

    import functools as eb1_functools

    def eb1_check_menu(expect_slot):
        return eb1_functools.partial(eb1_check_menu_now, expect_slot)

    def eb1_check_menu_now(expect_slot):
            buttons = eb1_buttons('main_menu')
            actions = [b[0] for b in buttons]
            missing = [e for e in EB1_MENU_ENTRIES + ['Start', 'ShowMenu(load)'] if e not in actions]
            eb1_check('main menu keeps every entry (%s)' % ('save' if expect_slot else 'no save'), not missing,
                      missing or len(actions))
            loads = [a for a in actions if a.startswith('FileLoad')]
            if expect_slot:
                eb1_check('Continue loads the newest valid save', loads == ['FileLoad(%s, slot=True, confirm=False)' % expect_slot], loads)
                eb1_check('Continue comes first', actions[0].startswith('FileLoad'), actions[0])
            else:
                eb1_check('no Continue without a save', not loads, loads)
                eb1_check('New game is the main action without a save', actions[0] == 'Start', actions[0])
            unnamed = [b[0] for b in buttons if not b[1]]
            eb1_check('every main-menu button has an accessible name', not unnamed, unnamed)
            np = renpy.get_screen('eui_now_playing')
            eb1_check('now playing note shows', np is not None)

    def eb1_check_toast(kind):
        shown = renpy.get_screen('notify')
        got = shown.scope.get('nt_kind') if shown else None
        eb1_check('pm_notify %s gives the %s toast' % (kind, EUI_NOTIFY_KINDS[kind][0]), got == EUI_NOTIFY_KINDS[kind], got)

    def eb1_toast_texts():
        shown = renpy.get_screen('notify')
        texts = []
        def visit(d):
            if isinstance(d, renpy.text.text.Text):
                texts.append(''.join(str(t) for t in d.text).replace('[[', '[').replace('{{', '{'))
        if shown:
            shown.visit_all(visit)
        return texts

    def eb1_check_inventory_toast(kind, want):
        eb1_check_toast(kind)
        texts = eb1_toast_texts()
        if isinstance(want, tuple):
            # Phase C: what happened, the item and how many stand on the card on their own; self-voicing reads the sentence.
            eb1_check('inventory card says what happened: ' + ' '.join(want[1:]), all(w in texts for w in want[1:]), texts)
            eb1_check('and the whole sentence is there for self-voicing', renpy.get_screen('notify').scope.get('message') == want[0], want[0])
            return
        eb1_check('inventory toast says what happened: ' + want, want in texts, texts)

    def eb1_check_plain_toast():
        shown = renpy.get_screen('notify')
        eb1_check('renpy.notify gives the default toast', shown and shown.scope.get('nt_kind') == EUI_NOTIFY_KINDS['default'])
        texts = []
        def visit(d):
            if isinstance(d, renpy.text.text.Text):
                texts.append(''.join(str(t) for t in d.text))
        shown.visit_all(visit)
        want = 'A plain notification [with brackets] and {braces}.'
        eb1_check('a toast shows its message as written', any(t.replace('[[', '[').replace('{{', '{') == want for t in texts), texts)

    def eb1_check_pause():
        buttons = eb1_buttons('showmenu')
        actions = [b[0] for b in buttons]
        # History since B3 (decision D-B2).
        want = ['Return', 'ShowMenu(save)', 'ShowMenu(load)', 'ShowMenu(history)', 'ShowMenu(inventory_menu)',
                'ShowMenu(preferences)', 'MainMenu(confirm=True)', 'Quit(confirm=True)']
        if renpy.has_screen('codex'):
            want.insert(4, 'ShowMenu(codex)')
        eb1_check('pause menu keeps every entry in order', actions == want, actions)
        eb1_check('Return to game has the default focus', bool(buttons) and buttons[0][2], buttons[:1])

    def eb1_check_confirm_focus():
        buttons = eb1_buttons('confirm')
        eb1_check('confirm: the safe answer has the default focus', [b[2] for b in buttons] == [False, True], buttons)

    def eb1_check_confirm_danger():
        # Destructive prompts: the rose outline first, the filled Cancel second with the default focus.
        shown = renpy.get_screen('confirm')
        styles = []
        def visit(d):
            if isinstance(d, renpy.display.behavior.Button) and getattr(d, 'action', None) is not None:
                styles.append('%s|%s' % (getattr(d.style, 'name', None), getattr(d.style, 'parent', None)))
        shown.visit_all(visit)
        buttons = eb1_buttons('confirm')
        eb1_check('confirm: Delete is marked as destructive and Cancel keeps the focus',
                  [b[2] for b in buttons] == [False, True] and 'danger' in str(styles[0]) and 'soft' in str(styles[1]),
                  (styles, buttons))

    def eb1_press_escape():
        renpy.queue_event('game_menu')

    def eb1_check_focus():
        ftype, focused = eb1_focused()
        eb1_check('keyboard focus reaches the main menu', ftype == 'keyboard' and focused is not None, (ftype, focused))

    def eb1_check_reduced():
        eb1_check('reduced motion: no petals', renpy.get_screen('main_menu') is not None and eui_reduced_motion())

label _eb1_start:
    python hide:
        import faulthandler
        faulthandler.dump_traceback_later(600, exit=True, file=open(eb1_os.path.join(eb1_base, 'hang-traceback.txt'), 'w'))
        eb1_os.makedirs(eb1_os.path.join(eb1_base, 'shots'), exist_ok=True)
    $ _preferences.fullscreen = False
    $ renpy.set_physical_size((1920, 1080))
    $ set_mc_gender('female')
    $ day1_ensure_characters()
    $ day1_akari_dream_seen = True
    $ eb1_continue_started = False

    # ---------------------------------------------------------------- main menu without a save
    python:
        eb1_check('no save to continue from yet', eui_continue_slot() is None, eui_continue_slot())
        store.main_menu = True
        eb1_lang('en_gb')
        for _mode in EB1_MODES:
            eb1_mode(_mode)
            eb1_capture('menu-nosave-%s-en_gb' % _mode, 'main_menu', delay=1.6,
                        check=eb1_check_menu(None) if _mode == 'light' else None)
        store.main_menu = False

    # ---------------------------------------------------------------- a story scene, toasts, pause menu
    scene expression "scenes/arms_crossed_after.png"
    $ renpy.say(tsuki, "Good morning, sleepyhead.", interact=False)
    $ renpy.notify("Added School Uniform.")
    $ eb1_capture('toast-notify', delay=0.9)
    python:
        # The real inventory code, on a test inventory with one unlocked slot that holds two, so adds and
        # removals can be complete, partial or impossible. (The game's own inventory is not touched.)
        _inv = Inventory(slot_count=2, unlocked_slots=1, max_items_per_slot=2)
        for _shot, _kind, _op, _count, _want in (
                ('toast-pm-success', 'success', 'add', 1, ("Added Notebook x1.", 'Item added', 'Notebook', u'\u00d71')),
                ('toast-pm-error', 'error', 'add', 2, "Added Notebook x1. 1 more didn't fit."),
                ('toast-inv-no-room', 'error', 'add', 1, "No room in the inventory for Notebook."),
                ('toast-pm-remove', 'remove', 'remove', 1, ("Removed Notebook x1.", 'Item removed', 'Notebook', u'\u00d71')),
                ('toast-inv-remove-partial', 'error', 'remove', 3, "Removed Notebook x1. 2 more weren't there.")):
            if _op == 'add':
                _inv.add_item('notebook', _count)
            else:
                _inv.remove_item('notebook', _count)
            eb1_capture(_shot, delay=0.9, check=eb1_functools.partial(eb1_check_inventory_toast, _kind, _want))
        _inv = None
        renpy.notify("A plain notification [with brackets] and {braces}.")
        eb1_capture('toast-plain', delay=0.9, check=eb1_check_plain_toast)
    python:
        for _lang in EB1_LANGS:
            eb1_lang(_lang)
            eb1_capture('pause-' + _lang, 'showmenu', check=eb1_check_pause if _lang == 'en_gb' else None)
        eb1_lang('en_gb')

    # ---------------------------------------------------------------- confirmation prompts
    python:
        eb1_capture('confirm-quit-en_gb', 'confirm', check=eb1_check_confirm_focus, message=layout.QUIT, yes_action=NullAction(), no_action=NullAction())
        for _lang in EB1_LANGS:
            eb1_lang(_lang)
            eb1_capture('confirm-main-menu-' + _lang, 'confirm', message=layout.MAIN_MENU, yes_action=NullAction(), no_action=NullAction())
            if _lang in ('de_de', 'fr_fr'):
                eb1_capture('confirm-quit-' + _lang, 'confirm', message=layout.QUIT, yes_action=NullAction(), no_action=NullAction())
        eb1_lang('en_gb')
        eb1_capture('confirm-delete-en_gb', 'confirm', check=eb1_check_confirm_danger, message=layout.DELETE_SAVE, yes_action=NullAction(), no_action=NullAction())
        eb1_capture('confirm-overwrite-en_gb', 'confirm', message=layout.OVERWRITE_SAVE, yes_action=NullAction(), no_action=NullAction())
        eb1_capture('confirm-custom-single', 'confirm', message='Controller layout reset to defaults.', yes_action=NullAction(), no_action=None)
        eb1_capture('confirm-starlit-paws', 'confirm', message='Start the Starlit Paws bonus story?', yes_action=NullAction(), no_action=NullAction())
    python:
        # Answers: Esc is "no"; with prompts turned off the prompt answers "yes" by itself.
        eb1_current[0] = 'confirm escape'
        renpy.show_screen('eb1_wait', delay=3.0, shot='confirm-escape', prepare=eb1_press_escape)
        _answer = renpy.call_screen('confirm', message=layout.QUIT, yes_action=Return('yes'), no_action=Return('no'))
        renpy.hide_screen('eb1_wait')
        eb1_check('confirm: Esc answers no', _answer == 'no', _answer)
        _old = pref_visual_value('pref_confirm_prompts', True)
        pref_set_visual_value('pref_confirm_prompts', False)
        renpy.show_screen('eb1_wait', delay=3.0, shot='confirm-off')
        _answer = renpy.call_screen('confirm', message=layout.QUIT, yes_action=Return('yes'), no_action=Return('no'))
        renpy.hide_screen('eb1_wait')
        eb1_check('confirm: prompts turned off answer yes at once', _answer == 'yes', _answer)
        pref_set_visual_value('pref_confirm_prompts', _old)

    # ---------------------------------------------------------------- saves for Continue
    # A save holds the game as of the last interaction, so each marker is followed by a short pause.
    $ eb1_marker = 'older'
    $ renpy.pause(0.3, hard=True, checkpoint=True)
    $ renpy.take_screenshot()
    $ renpy.save('1-1', extra_info='B1 older save')
    $ eb1_time.sleep(1.2)
    $ eb1_marker = 'autosave'
    $ renpy.pause(0.3, hard=True, checkpoint=True)
    $ renpy.save('auto-1', extra_info='B1 autosave')
    $ eb1_time.sleep(1.2)
    $ eb1_marker = 'newest'
    $ renpy.pause(0.3, hard=True, checkpoint=True)
    $ renpy.save('1-2', extra_info='B1 newest save')
    python hide:
        eb1_time.sleep(1.2)
        # A newer slot file that isn't a valid save: Continue must skip it.
        bad = eb1_os.path.join(config.savedir, '1-3-LT1.save')
        with open(bad, 'wb') as f:
            f.write(b'not a save')
        renpy.loadsave.location.scan()
        eb1_check('Continue picks the newest valid save, skipping a damaged newer file', eui_continue_slot() == '1-2', eui_continue_slot())

    # ---------------------------------------------------------------- main menu with saves
    python:
        store.main_menu = True
        for _lang in EB1_LANGS:
            eb1_lang(_lang)
            for _mode in EB1_MODES:
                eb1_mode(_mode)
                eb1_capture('menu-%s-%s' % (_mode, _lang), 'main_menu', delay=1.6,
                            check=eb1_check_menu('1-2') if (_lang, _mode) == ('en_gb', 'dark') else None)
        eb1_lang('en_gb')
        eb1_mode('dark')

        # Keyboard / controller focus: the first focus_down lands on Continue.
        eb1_capture('menu-focus-keyboard', 'main_menu', delay=2.0, prepare=eb1_functools.partial(eb1_focus_down, 1), check=eb1_check_focus)
        eb1_capture('menu-focus-keyboard-strip', 'main_menu', delay=2.4, prepare=eb1_functools.partial(eb1_focus_down, 3))

        # The mode toggle cycles light -> dark -> twilight and changes the track.
        eb1_mode('light')
        _tracks = []
        for _i in range(3):
            cycle_main_menu_mode()
            _tracks.append((get_main_menu_mode(), get_main_menu_track()))
        eb1_check('mode toggle cycles light, dark, twilight', [t[0] for t in _tracks] == ['dark', 'twilight', 'light'], _tracks)
        eb1_mode('dark')

        # Menu animations off: no petals in light mode, no logo bob.
        _old_anim = pref_visual_value('pref_menu_animations', True)
        pref_set_visual_value('pref_menu_animations', False)
        eb1_mode('light')
        eb1_capture('menu-light-reduced-motion', 'main_menu', delay=1.6, check=eb1_check_reduced)
        pref_set_visual_value('pref_menu_animations', _old_anim)
        eb1_mode('dark')

        # Accessibility: high contrast, the largest text size and line spacing, OpenDyslexic.
        pref_set_visual_value('pref_custom_high_contrast', True)
        eb1_capture('menu-dark-high-contrast', 'main_menu', delay=1.6)
        store.main_menu = False
        eb1_capture('confirm-main-menu-high-contrast', 'confirm', message=layout.MAIN_MENU, yes_action=NullAction(), no_action=NullAction())
        store.main_menu = True
        pref_set_visual_value('pref_custom_high_contrast', False)
        renpy.run(Preference('font size', 1.5))
        renpy.run(Preference('font line spacing', 1.5))
        eb1_capture('menu-dark-text-150', 'main_menu', delay=1.6)
        store.main_menu = False
        eb1_capture('pause-text-150', 'showmenu')
        eb1_capture('confirm-main-menu-text-150', 'confirm', message=layout.MAIN_MENU, yes_action=NullAction(), no_action=NullAction())
        store.main_menu = True
        renpy.run(Preference('font size', 1.0))
        renpy.run(Preference('font line spacing', 1.0))
        renpy.run(Preference('font transform', 'opendyslexic'))
        eb1_lang('de_de')
        eb1_capture('menu-dark-opendyslexic-de_de', 'main_menu', delay=1.6)
        eb1_lang('en_gb')
        renpy.run(Preference('font transform', None))

        # 1280 x 720.
        renpy.set_physical_size((1280, 720))
        for _lang in ('en_gb', 'de_de'):
            eb1_lang(_lang)
            eb1_capture('menu-dark-720p-' + _lang, 'main_menu', delay=1.8)
        store.main_menu = False
        eb1_lang('en_gb')
        eb1_capture('pause-720p-en_gb', 'showmenu', delay=1.6)
        eb1_capture('confirm-main-menu-720p-en_gb', 'confirm', delay=1.6, message=layout.MAIN_MENU, yes_action=NullAction(), no_action=NullAction())
        pm_notify('Added School Uniform x1.', sound_type='success')
        eb1_capture('toast-720p', delay=0.9)
        renpy.set_physical_size((1920, 1080))

        with open(eb1_os.path.join(eb1_base, 'results.json'), 'w') as _f:
            _f.write(eb1_json.dumps(dict(screenshots=eb1_shots, checks=eb1_checks), indent=2))

    # ---------------------------------------------------------------- Continue, end to end
    python:
        # Record the slot the engine is asked to load, then that the loaded game resumed.
        eb1_real_load = renpy.load
        def eb1_load(filename):
            with open(eb1_os.path.join(eb1_base, 'load-slot.txt'), 'w') as _f:
                _f.write(filename)
            return eb1_real_load(filename)
        renpy.load = eb1_load
        def eb1_after_load():
            with open(eb1_os.path.join(eb1_base, 'continue.json'), 'w') as _f:
                _f.write(eb1_json.dumps(dict(resumed=True)))
            eb1_os._exit(0)
        config.after_load_callbacks.append(eb1_after_load)
        store.main_menu = True
        renpy.show_screen('main_menu')
        def _continue():
            shown = renpy.get_screen('main_menu')
            found = []
            def visit(d):
                if isinstance(d, renpy.display.behavior.Button) and type(getattr(d, 'action', None)).__name__ == 'FileLoad':
                    found.append(d.action)
            shown.visit_all(visit)
            eb1_log('continue: running ' + eb1_describe(found[0]))
            renpy.run(found[0])
        renpy.call_screen('eb1_wait', delay=2.0, shot='menu-before-continue', prepare=None, check=_continue)
        eb1_log('continue: the save did not load')
        renpy.quit(status=0, save=False)
'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sdk', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    out = args.output.resolve()
    command = Command(args.sdk)
    shots_out = out / 'screenshots'
    if shots_out.exists():
        shutil.rmtree(shots_out)
    shots_out.mkdir(parents=True)
    env = dict(os.environ, PYTHONFAULTHANDLER='1', SDL_VIDEODRIVER='windows', SDL_AUDIODRIVER='dummy',
               RENPY_RENDERER='gl2', RENPY_DISABLE_SOUND='1', RENPY_SKIP_SPLASHSCREEN='1', RENPY_SKIP_MAIN_MENU='1')
    with tempfile.TemporaryDirectory(prefix='ell-ui-b1-') as temp:
        project = Path(temp) / 'game-copy'
        snapshot(ROOT / 'game', project / 'game')
        patch_start(project, '_eb1_start')
        (project / 'game/zz_eb1_test.rpy').write_text(HARNESS, encoding='utf-8')
        completed = run_game(command, project, env, 'b1', timeout=900)
        results = project / 'results.json'
        if completed.returncode or not results.exists():
            failure_details(project, 'b1')
            # Keep what was captured, to help find the problem.
            for shot in (project / 'shots').glob('*.png') if (project / 'shots').exists() else []:
                shutil.copy2(shot, shots_out / shot.name)
            raise SystemExit('B1 run failed (exit {})'.format(completed.returncode))
        data = json.loads(results.read_text())
        slot_file, cont = project / 'load-slot.txt', project / 'continue.json'
        slot = slot_file.read_text() if slot_file.exists() else None
        resumed = cont.exists() and json.loads(cont.read_text()).get('resumed') is True
        data['checks'].append(dict(name='Continue loads the newest save end to end and the game resumes',
                                   ok=(slot == '1-2' and resumed), detail='slot {}, resumed {}'.format(slot, resumed)))
        for name in data['screenshots']:
            shutil.copy2(project / 'shots' / (name + '.png'), shots_out / (name + '.png'))
    (out / 'report.json').write_text(json.dumps(data, indent=2), encoding='utf-8')
    failed = [c for c in data['checks'] if not c['ok']]
    for c in data['checks']:
        print(('ok   ' if c['ok'] else 'FAIL ') + c['name'] + ('  ' + c['detail'] if c['detail'] and not c['ok'] else ''))
    print('{} screenshots in {}'.format(len(data['screenshots']), shots_out))
    if failed:
        raise SystemExit('{} check(s) failed'.format(len(failed)))
    print('All B1 checks passed.')


if __name__ == '__main__':
    tool(main)
