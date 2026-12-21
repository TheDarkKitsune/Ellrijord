"""UI Pass 2 B2 checks and "after" screenshots: the Settings screen.

python -B tools/test_ui_b2.py --sdk ../renpy-8.5.1-sdk --output output/ui-pass2/b2

One run of the real game in an isolated copy (scripts, saves and persistent data are temporary; the project,
real saves and preferences are never touched). It captures every Settings page and Controls subpage at 1920x1080
and 1280x720, in five languages, with the largest text and line spacing, OpenDyslexic, high contrast and reduced
motion, and checks:
- Every control is a real one: each button has an action and an accessible name, each slider a real value.
- Master volume is the engine's main mixer; every volume slider follows changes made elsewhere.
- Mute all mutes every mixer (bug #14); reading-aloud ducking shows its real value (bug #15).
- Reset to defaults asks first (warning prompt), restores the defaults (bug #13: text speed 0, auto-forward 15;
  ducking 0.5; controller buttons, bug #36) and leaves saves, progress, unlocks, DLC data and the language alone.
- Keyboard shortcuts come from config.keymap (bug #16).
- Controller buttons: changing a button through the listening prompt, cancelling it with Esc, restoring one
  action (bug #30) and all of them; Hold to skip takes effect at once (bug #35).
- The one input test names what a key does; keyboard focus reaches page controls and a dropdown opens with it.
- Scene transitions and Reduce motion each change only their own setting.
Physical controllers and spoken output can't be checked here; see the phase notes.
"""
import argparse
import json
import os
from pathlib import Path
import shutil
import tempfile

from test_day2_exploration import snapshot
from test_ui_pass2 import ROOT, failure_details, patch_start, run_game

HARNESS = r'''
define config.default_fullscreen = False
define config.sound = False
define config.autosave_on_choice = False
define config.autosave_on_quit = False

init -1000 python:
    def _eb2_early_exception(short, full, traceback_fn):
        import os
        with open(os.path.join(config.basedir, 'test-error.txt'), 'w') as stream:
            stream.write('while starting\n' + full)
        os._exit(3)
    config.exception_handler = _eb2_early_exception
define config.physical_width = 1920
define config.physical_height = 1080

init 999 python:
    import json as eb2_json
    import os as eb2_os
    import functools as eb2_functools
    eb2_current = ['start']
    eb2_shots = []
    eb2_checks = []
    eb2_base = config.basedir

    def eb2_exception(short, full, traceback_fn):
        with open(eb2_os.path.join(eb2_base, 'test-error.txt'), 'w') as stream:
            stream.write('while running ' + eb2_current[0] + '\n' + full)
        eb2_os._exit(3)
    config.exception_handler = eb2_exception

    def eb2_log(message):
        with open(eb2_os.path.join(eb2_base, 'progress.txt'), 'a', encoding='utf-8') as stream:
            stream.write(message + '\n')

    def eb2_check(name, ok, detail=''):
        eb2_checks.append(dict(name=name, ok=bool(ok), detail=str(detail)))
        eb2_log(('ok   ' if ok else 'FAIL ') + name + ('  ' + str(detail) if detail else ''))

    def eb2_take(name):
        renpy.screenshot(eb2_os.path.join(eb2_base, 'shots', name + '.png'))
        eb2_shots.append(name)

    def eb2_describe(action):
        if isinstance(action, (list, tuple)):
            return ' + '.join(eb2_describe(a) for a in action)
        kind = type(action).__name__
        if kind == 'Confirm':
            return 'Confirm(%s)' % action.prompt
        if kind == 'Function':
            return 'Function(%s)' % getattr(action.callable, '__name__', action.callable)
        if kind in ('SetScreenVariable', 'SetField', 'SetVariable'):
            return '%s(%s)' % (kind, getattr(action, 'name', getattr(action, 'field', '')))
        return kind

    def eb2_walk(screen_name='preferences'):
        """(buttons, bars, texts) of a showing screen: buttons as (action, accessible name, sensitive)."""
        shown = renpy.get_screen(screen_name)
        if shown is None:
            raise AssertionError(screen_name + ' is not showing')
        buttons, bars, texts = [], [], []
        def visit(d):
            if isinstance(d, renpy.display.behavior.Button):
                try:
                    name = d._tts_all(False)
                except Exception:
                    name = ''
                buttons.append((eb2_describe(d.action), str(name or '').strip(), d.is_sensitive() if hasattr(d, 'is_sensitive') else True, d))
            elif isinstance(d, renpy.display.behavior.Bar):
                if getattr(d, 'value', None) is None:
                    return    # a viewport scrollbar: it moves an adjustment, not a preference
                try:
                    name = d._tts_all(False)
                except Exception:
                    name = ''
                bars.append((type(getattr(d, 'value', None)).__name__, str(name or '').strip(), d))
            elif isinstance(d, renpy.text.text.Text):
                texts.append(''.join(str(t) for t in d.text))
        shown.visit_all(visit)
        return buttons, bars, texts

init 999 python:
    def eb2_log_say():
        props = ('xpos', 'ypos', 'xanchor', 'yanchor', 'xoffset', 'yoffset', 'xsize', 'xmaximum', 'xminimum',
                 'text_align', 'layout', 'size', 'font', 'line_spacing', 'top_padding', 'left_padding')
        for wid in ('window', 'who', 'what'):
            w = renpy.get_widget('say', wid)
            if w is None:
                eb2_log('say %s: none' % wid)
                continue
            st = w.style
            eb2_log('say %s %s %s: %s' % (wid, type(w).__name__, getattr(st, 'name', None) or st,
                    ', '.join('%s=%r' % (k, getattr(st, k, None)) for k in props)))

screen eb2_say_probe():
    zorder 100
    use eui_settings_say_preview(1920, eui_say_preview_line(L('st_window_preview_line')), vx=0, vw=1920, vh=1080)

screen eb2_wait(delay=1.2, shot=None, check=None, prepare=None):
    zorder 1000
    if prepare is not None:
        timer 0.25 action Function(prepare)
    if check is not None:
        timer max(0.4, delay - 0.3) action Function(check)
    timer delay action [Function(eb2_take, shot), Return(True)]

init 999 python:
    EB2_TABS = ('display', 'audio', 'text', 'gameplay', 'controls', 'access')
    EB2_SUBS = ('keyboard', 'buttons', 'setup')
    EB2_LANGS = ('en_gb', 'de_de', 'fr_fr', 'es_es', 'pt_br')
    EB2_REAL_BARS = set(['MixerValue', 'FieldValue'])

    def eb2_open(tab, sub=None, remap=None):
        persistent.pref_remember_last_tab = True
        persistent.pref_last_settings_tab = tab
        renpy.show_screen('preferences')
        scope = renpy.get_screen('preferences').scope
        if sub:
            scope['st_controls'] = sub
        if remap:
            scope['st_remap_action'] = remap

    def eb2_capture(name, tab=None, sub=None, delay=1.2, check=None, prepare=None, screen=None, remap=None, **kwargs):
        eb2_current[0] = name
        eb2_log('capture ' + name)
        store.suppress_overlay = True
        if tab:
            eb2_open(tab, sub, remap)
        if screen:
            renpy.show_screen(screen, **kwargs)
        renpy.call_screen('eb2_wait', delay=delay, shot=name, check=check, prepare=prepare)
        renpy.scene(layer='screens')
        store.suppress_overlay = False

    def eb2_scroll_to_end():
        def visit(d):
            if isinstance(d, renpy.display.viewport.Viewport):
                d.yadjustment.change(d.yadjustment.range)
        renpy.get_screen('preferences').visit_all(visit)
        renpy.restart_interaction()

    def eb2_settings(**values):
        for k, v in values.items():
            setattr(_preferences, k, v)
        renpy.restart_interaction()

    # ------------------------------------------------------------ page checks

    def eb2_check_page(tab, sub=None):
        where = tab + ('/' + sub if sub else '')
        buttons, bars, texts = eb2_walk()
        nameless = [b[0] for b in buttons if not b[1]]
        eb2_check('%s: every button has an accessible name' % where, not nameless, nameless)
        dead = [b[1] for b in buttons if b[0] in ('NoneType', 'NullAction')]
        eb2_check('%s: every button does something' % where, not dead, dead)
        fake = [b for b in bars if b[0] not in EB2_REAL_BARS]
        eb2_check('%s: every slider changes a real preference' % where, not fake, [(b[0], b[1]) for b in fake])
        unnamed_bars = [b[0] for b in bars if not b[1]]
        eb2_check('%s: every slider has an accessible name' % where, not unnamed_bars, unnamed_bars)
        titles = [L(k) for _i, _icon, k in EUI_SETTINGS_TABS]
        tab_buttons = [b[1] for b in buttons if b[0].startswith('SetScreenVariable(st_tab)')]
        rail = [t for t in titles if any(n == t or n.startswith(t + ' ') for n in tab_buttons)]
        eb2_check('%s: the rail has the six pages' % where, rail == titles, tab_buttons)
        resets = [b[0] for b in buttons if b[0] == 'Confirm(%s)' % EUI_PROMPT_RESET_SETTINGS]
        eb2_check('%s: Reset to defaults asks first' % where, len(resets) == 1, resets)

    def eb2_check_audio_sync(want_volume):
        # Ren'Py's volume sliders are scaled in decibels (config.volume_db_range): a volume of 0.4 sits at 80 %.
        # The card's number and its slider must both show that position.
        _buttons, bars, texts = eb2_walk()
        master = [b for b in bars if b[1].startswith(L('st_vol_master'))]
        position = _preferences.get_mixer('main')
        adj = master[0][2].adjustment if master else None
        slider = adj.value / adj.range if adj else None
        eb2_check('Master slider and number follow the engine main mixer (volume %.1f)' % want_volume,
                  master and abs(_preferences.get_volume('main') - want_volume) < 0.001 and abs(slider - position) < 0.01
                  and ('%d%%' % round(position * 100)) in texts,
                  (_preferences.get_volume('main'), slider, position, [t for t in texts if t.endswith('%')]))
        eb2_check('Master is the engine main mixer', master and master[0][0] == 'MixerValue' and master[0][2].value.mixer == 'main',
                  master and master[0][2].value.__dict__)

    def eb2_check_texts(where, want):
        _b, _bars, texts = eb2_walk()
        missing = [w for w in want if not any(w in t for t in texts)]
        eb2_check(where, not missing, missing)

    def eb2_check_no_texts(where, unwanted):
        _b, _bars, texts = eb2_walk()
        found = [w for w in unwanted if any(w == t for t in texts)]
        eb2_check(where, not found, found)

    # ------------------------------------------------------------ keyboard focus

    def eb2_focus_named(prefix):
        for f in renpy.display.focus.focus_list:
            try:
                name = f.widget._tts_all(False)
            except Exception:
                continue
            if str(name or '').strip().startswith(prefix):
                renpy.display.focus.focus_type = 'keyboard'
                renpy.display.focus.force_focus(f.widget)
                renpy.restart_interaction()
                return True
        return False

    def eb2_focused_name():
        d = renpy.display.focus.get_focused()
        try:
            return str(d._tts_all(False) or '').strip() if d is not None else None
        except Exception:
            return '?'

    eb2_state = {}

    def eb2_prepare_focus():
        eb2_state['focused'] = eb2_focus_named(L('st_screen_mode'))

    def eb2_check_focus():
        eb2_check('keyboard focus reaches the Screen mode field', eb2_state.get('focused') and
                  eb2_focused_name().startswith(L('st_screen_mode')), eb2_focused_name())

    def eb2_prepare_dropdown():
        eb2_focus_named(L('st_screen_mode'))
        renpy.queue_event('button_select')

    def eb2_check_dropdown():
        menu = renpy.get_screen('eui_dropdown_menu')
        eb2_check('the Screen mode list opens from the keyboard', menu is not None)
        # The spoken name of an option also carries the engine's own words ("selected" and the action's alt).
        eb2_check('focus starts on the chosen option', L('st_mode_window') in (eb2_focused_name() or '') and
                  L('st_mode_fullscreen') not in (eb2_focused_name() or ''), eb2_focused_name())

    def eb2_prepare_focus_walk():
        eb2_focus_named(L('st_screen_mode'))
        eb2_state['walk'] = [eb2_focused_name()]
        renpy.queue_event('focus_down')

    def eb2_check_focus_walk():
        now = eb2_focused_name()
        eb2_check('focus_down moves from the field to the next control', now and now != eb2_state['walk'][0],
                  eb2_state['walk'] + [now])

    # ------------------------------------------------------------ input test

    def eb2_post_key(key):
        import pygame_sdl2 as pygame
        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=key, mod=0, unicode='', scancode=0, repeat=False))

    def eb2_prepare_input_key():
        import pygame_sdl2 as pygame
        eui_input_test_state.update(input=None, glyph=None, actions=[])
        # Page Down (roll forward) has nothing to roll forward to here. Page Up would roll this test back,
        # because the harness runs in the main context; the real Settings screen is a menu, with no rollback.
        eb2_post_key(pygame.K_PAGEDOWN)

    def eb2_check_input_key():
        s = eui_input_test_state
        eb2_check('input test names a key and what it does', s['input'] == L('st_kn_pagedown') and L('st_act_rollforward') in s['actions'], dict(s))

    def eb2_prepare_input_pad():
        eui_input_test_state.update(input=None, glyph=None, actions=[])
        renpy.queue_event('pad_a_press')

    def eb2_check_input_pad():
        s = eui_input_test_state
        eb2_check('input test names a controller button and its actions', bool(s['input']) and L('st_act_dismiss') in s['actions'], dict(s))

    # ------------------------------------------------------------ remap prompt (runs in its own context)

    eb2_remap = {'mode': None, 'seen': 0, 'shot': None, 'event': None}

    def eb2_remap_tick():
        if eb2_remap['mode'] is None or not renpy.get_screen('eui_remap_listen'):
            return
        eb2_remap['seen'] += 1
        if eb2_remap['seen'] == 25 and eb2_remap['shot']:
            eb2_take(eb2_remap['shot'])
        if eb2_remap['seen'] == 30:
            renpy.queue_event(eb2_remap['event'])
            eb2_remap['mode'] = None
    config.periodic_callbacks.append(eb2_remap_tick)

    def eb2_listen(event, shot=None):
        eb2_remap.update(mode='listen', seen=0, shot=shot, event=event)

    # ------------------------------------------------------------ progress that a reset must not touch

    EB2_PROGRESS = ['plushies_found', 'picture_frames_found', 'achievement_timestamp', 'achievement_sets',
                    'gallery_unlocked_images', 'music_room_unlocked_keys', 'dlc_owned_ids', 'ell_memory_bests',
                    'ell_fishing_best', 'starlit_paws_completed', 'mc_profile_seen']

    def eb2_progress():
        import copy
        return dict((k, copy.deepcopy(getattr(persistent, k))) for k in EB2_PROGRESS)

label _eb2_start:
    python hide:
        import faulthandler
        faulthandler.dump_traceback_later(840, exit=True, file=open(eb2_os.path.join(eb2_base, 'hang-traceback.txt'), 'w'))
        eb2_os.makedirs(eb2_os.path.join(eb2_base, 'shots'), exist_ok=True)
    $ _preferences.fullscreen = False
    $ renpy.set_physical_size((1920, 1080))
    $ set_mc_gender('female')
    $ day1_ensure_characters()
    $ persistent.ui_lang = 'en_gb'
    $ store.main_menu = True
    if eb2_os.path.exists(eb2_os.path.join(eb2_base, 'only-probe')):
        jump _eb2_probe

    # ---------------------------------------------------------------- every page, English, 1920x1080
    python:
        for _tab in EB2_TABS:
            if _tab == 'controls':
                for _sub in EB2_SUBS:
                    eb2_capture('settings-controls-%s-en_gb' % _sub, 'controls', _sub,
                                check=eb2_functools.partial(eb2_check_page, 'controls', _sub))
            else:
                eb2_capture('settings-%s-en_gb' % _tab, _tab, check=eb2_functools.partial(eb2_check_page, _tab))

    # ---------------------------------------------------------------- keyboard shortcuts come from config.keymap
    python:
        eb2_check('Advance dialogue lists Enter, Space and Left click', eui_keys_for('dismiss') == [L('st_kn_enter'), L('st_kn_space'), L('st_kn_click_left')], eui_keys_for('dismiss'))
        eb2_check('Game menu lists Esc and Right click', L('st_kn_esc') in eui_keys_for('game_menu') and L('st_kn_click_right') in eui_keys_for('game_menu'), eui_keys_for('game_menu'))
        eb2_check('Roll forward lists Page Down and Wheel down', eui_keys_for('rollforward') == [L('st_kn_pagedown'), L('st_kn_wheel_down')], eui_keys_for('rollforward'))
        eb2_check('Skip on or off lists Tab', eui_keys_for('toggle_skip') == [L('st_kn_tab')], eui_keys_for('toggle_skip'))
        _story_sys = [k for _g in ('story', 'system') for _r in eui_key_rows(_g) for k in _r[1]]
        eb2_check('no made-up shortcuts (F5, F9, M for the menu, WASD, Backspace)',
                  not [k for k in _story_sys if k in ('F5', 'F9', 'M', 'W', 'A', 'D', 'Backspace')], _story_sys)
        eb2_check('auto-forward has no key, so it has no row', L('st_key_auto') not in [_r[0] for _r in eui_key_rows('story')])

    # ---------------------------------------------------------------- audio: master, sync, mute, ducking
    python:
        renpy.run(Preference('main volume', 0.4))
        eb2_capture('settings-audio-master-40', 'audio', check=eb2_functools.partial(eb2_check_audio_sync, 0.4))
        renpy.run(Preference('main volume', 0.7))
        eb2_capture('settings-audio-master-70', 'audio', check=eb2_functools.partial(eb2_check_audio_sync, 0.7))
        renpy.run(Preference('main volume', 1.0))
        renpy.run(Preference('all mute', 'toggle'))
        _mixers = _preferences.get_all_mixers() + ['main']
        eb2_check('Mute all mutes every mixer, sound effects included', all(_preferences.get_mute(m) for m in _mixers), dict((m, _preferences.get_mute(m)) for m in _mixers))
        eb2_capture('settings-audio-muted', 'audio')
        renpy.run(Preference('all mute', 'toggle'))
        eb2_check('Mute all turns off again', not any(_preferences.get_mute(m) for m in _mixers))
        set_all_mute(True)
        eb2_check('the old screen\'s set_all_mute now mutes sfx too (bug #14)', _preferences.get_mute('sfx') and is_all_muted())
        set_all_mute(False)
        eb2_check('set_all_mute(False) unmutes everything', not any(_preferences.get_mute(m) for m in _mixers))
        eb2_check('reading-aloud ducking starts at the engine default 50%', abs(_preferences.self_voicing_volume_drop - 0.5) < 0.001, _preferences.self_voicing_volume_drop)
        eb2_capture('settings-access-ducking', 'access', check=eb2_functools.partial(eb2_check_texts, 'ducking shows its real value', ['50%']))

    # ---------------------------------------------------------------- display: transitions, motion, styles
    python:
        eui_set_scene_transitions(False)
        eb2_check('Scene transitions off: engine transitions 0, dialogue window fade off',
                  _preferences.transitions == 0 and config.window_show_transition is None and not eui_reduced_motion(),
                  (_preferences.transitions, config.window_show_transition, eui_reduced_motion()))
        eui_set_scene_transitions(True)
        eb2_check('Scene transitions on again', _preferences.transitions == 2 and config.window_show_transition is not None)
        eui_set_reduced_motion(True)
        eb2_check('Reduce motion turns kit animations off and leaves scene transitions alone',
                  eui_reduced_motion() and _preferences.transitions == 2, (eui_reduced_motion(), _preferences.transitions))
        eb2_capture('settings-access-reduced-motion-en_gb', 'access')
        eui_set_reduced_motion(False)
        eui_set_window_style('komic')
        eb2_check('KOMIC is applied to the dialogue window', pref_uses_komic_ui())
        eb2_capture('settings-display-komic-en_gb', 'display', check=eb2_functools.partial(eb2_check_texts, 'KOMIC shows the opacity slider value', ['80%']))
        persistent.pref_dialogue_window_style = 'bright'
        eb2_capture('settings-display-retired-style', 'display', check=eb2_functools.partial(eb2_check_texts, 'a player on a retired style still sees it', [L('st_window_bright')]))
        eui_set_window_style('classic')
        eb2_check('a retired style is offered only while it is in use', 'bright' not in [s for s, k in eui_window_style_options()])

    # ---------------------------------------------------------------- keyboard focus and a dropdown
    python:
        eb2_capture('settings-display-focus', 'display', prepare=eb2_prepare_focus, check=eb2_check_focus, delay=1.4)
        eb2_capture('settings-display-dropdown', 'display', prepare=eb2_prepare_dropdown, check=eb2_check_dropdown, delay=1.6)
        renpy.hide_screen('eui_dropdown_menu')
        eb2_capture('settings-display-focus-walk', 'display', prepare=eb2_prepare_focus_walk, check=eb2_check_focus_walk, delay=1.4)
        eb2_capture('settings-gameplay-language', 'gameplay', delay=1.2)
        renpy.run(eui_language_options()[2][1])
        eb2_check('the language list changes the interface language', get_ui_lang() == 'fr_fr' and L('st_title') == 'Paramètres', get_ui_lang())
        persistent.ui_lang = 'en_gb'

    # ---------------------------------------------------------------- input test
    python:
        eb2_capture('settings-controls-setup-input-key', 'controls', 'setup', prepare=eb2_prepare_input_key, check=eb2_check_input_key, delay=1.4)
        eb2_capture('settings-controls-setup-input-pad', 'controls', 'setup', prepare=eb2_prepare_input_pad, check=eb2_check_input_pad, delay=1.4)

    # ---------------------------------------------------------------- controller buttons
    python:
        _rm = pad_remap.ControllerRemap()
        eb2_check('a fresh game has the default controller buttons', not [a for a in eui_remap_actions() if eui_remap_edited(a, _rm)],
                  [a for a in eui_remap_actions() if eui_remap_edited(a, _rm)])
        _before = eui_action_keysyms('rollback', _rm, None)
        _extra = [k for k in pad_remap.RemapKey.POSSIBLE_KEYS if k not in _before][0]
        _rm.add_button(_extra, 'rollback')
        eb2_check('a changed action is marked as changed', eui_remap_edited('rollback', _rm), eui_action_keysyms('rollback', _rm, None))
        eb2_capture('settings-controls-buttons-edited', 'controls', 'buttons', remap='rollback')
        eui_remap_restore('rollback', _rm)
        eb2_check('Restore default puts back the action\'s own buttons (bug #30)',
                  set(eui_action_keysyms('rollback', _rm, None)) == set(eui_remap_defaults('rollback')) and eui_remap_defaults('rollback'),
                  (eui_action_keysyms('rollback', _rm, None), eui_remap_defaults('rollback')))

        # Changing a button: the prompt opens, a controller button arrives, and it replaces the slot.
        _target = 'screenshot'
        _old = eui_action_keysyms(_target, _rm, None)
        _new = [k for k in pad_remap.RemapKey.POSSIBLE_KEYS if k not in _old][-1]
        eb2_listen(_new, shot='settings-remap-listen-en_gb')
        eui_remap_change(_target, 0, _rm)
        _now = eui_action_keysyms(_target, _rm, None)
        eb2_check('Change button puts the pressed button in the slot', _new in _now and (not _old or _old[0] not in _now), (_old, _now))
        eb2_shots_seen = 'settings-remap-listen-en_gb' in eb2_shots
        eb2_check('the listening prompt was on screen', eb2_shots_seen)

        # Esc cancels the prompt without changing anything.
        _keep = eui_action_keysyms('dismiss', _rm, None)
        eb2_listen('game_menu')
        eui_remap_change('dismiss', 0, _rm)
        eb2_check('Esc cancels the listening prompt and changes nothing', eui_action_keysyms('dismiss', _rm, None) == _keep,
                  (eui_action_keysyms('dismiss', _rm, None), _keep))

        eui_remap_restore_all(_rm)
        eb2_check('Restore all default buttons', not [a for a in eui_remap_actions() if eui_remap_edited(a, _rm)])

        eui_set_hold_to_skip(True)
        _acts = [a for v in config.pad_bindings.values() for a in v]
        eb2_check('Hold to skip takes effect at once (bug #35)', 'skip' in _acts and 'stop_skipping' in _acts and 'toggle_skip' not in _acts, sorted(set(_acts)))
        eui_set_hold_to_skip(False)
        _acts = [a for v in config.pad_bindings.values() for a in v]
        eb2_check('Hold to skip off restores press to toggle', 'toggle_skip' in _acts and 'skip' not in _acts, sorted(set(_acts)))

    # ---------------------------------------------------------------- prompts
    python:
        def _danger_check():
            buttons, _bars, _texts = eb2_walk('confirm')
            eb2_check('reset prompt: warning treatment, Cancel keeps the focus',
                      eui_confirm_danger(EUI_PROMPT_RESET_SETTINGS) and [getattr(b[3], 'default', False) for b in buttons] == [False, True],
                      [(b[1], getattr(b[3], 'default', False)) for b in buttons])
        for _lang in ('en_gb', 'de_de'):
            persistent.ui_lang = _lang
            eb2_capture('confirm-reset-settings-' + _lang, screen='confirm', message=EUI_PROMPT_RESET_SETTINGS,
                        yes_action=NullAction(), no_action=NullAction(), check=_danger_check if _lang == 'en_gb' else None)
        persistent.ui_lang = 'en_gb'
        eb2_capture('confirm-reset-buttons-en_gb', screen='confirm', message=EUI_PROMPT_RESET_BUTTONS, yes_action=NullAction(), no_action=NullAction())
        eb2_capture('confirm-reset-setup-en_gb', screen='confirm', message=EUI_PROMPT_RESET_PAD_SETUP, yes_action=NullAction(), no_action=NullAction())

    # ---------------------------------------------------------------- reset to defaults
    python:
        persistent.plushies_found = ['eb2-plushie']
        persistent.achievement_timestamp = {'eb2_achievement': 1}
        persistent.gallery_unlocked_images = ['eb2-image']
        persistent.music_room_unlocked_keys = ['eb2-track']
        persistent.dlc_owned_ids = ['eb2-dlc']
        persistent.ell_memory_bests = {'eb2': 12}
        persistent.ui_lang = 'de_de'
        _progress = eb2_progress()
        _marker = eb2_os.path.join(config.savedir, 'eb2-marker-1-1.save')
        with open(_marker, 'w') as _f:
            _f.write('a save')
        _saves = renpy.list_saved_games(fast=True)
        renpy.run(Preference('text speed', 40))
        renpy.run(Preference('auto-forward time', 5))
        renpy.run(Preference('main volume', 0.3))
        renpy.run(Preference('font size', 1.3))
        renpy.run(Preference('self voicing volume drop', 0.2))
        _preferences.set_mute('sfx', True)
        _preferences.transitions = 0
        eui_set_window_style('komic')
        eui_set_reduced_motion(True)
        _rm2 = pad_remap.ControllerRemap()
        _rm2.add_button(pad_remap.RemapKey.POSSIBLE_KEYS[0], 'rollforward')
        persistent.hold_to_skip = True
        eui_reset_settings(_rm2)
        _p = _preferences
        eb2_check('reset: text speed 0 and auto-forward 15, never None (bug #13)', _p.text_cps == 0 and _p.afm_time == 15, (_p.text_cps, _p.afm_time))
        eb2_check('reset: master volume, mutes and transitions back to default',
                  _p.get_mixer('main') == 1.0 and not _p.get_mute('sfx') and _p.transitions == 2, (_p.get_mixer('main'), _p.get_mute('sfx'), _p.transitions))
        eb2_check('reset: text size 100% and reading-aloud ducking 50% (bug #15)', _p.font_size == 1.0 and _p.self_voicing_volume_drop == 0.5, (_p.font_size, _p.self_voicing_volume_drop))
        eb2_check('reset: Classic window, animations on', pref_dialogue_window_style_key() == 'classic' and not eui_reduced_motion())
        eb2_check('reset: default controller buttons and Hold to skip off (bug #36)',
                  not [a for a in eui_remap_actions() if eui_remap_edited(a, _rm2)] and not persistent.hold_to_skip)
        eb2_check('reset leaves progress, unlocks and DLC data alone', eb2_progress() == _progress, eb2_progress())
        eb2_check('reset leaves the language alone', get_ui_lang() == 'de_de', get_ui_lang())
        eb2_check('reset leaves saves alone', eb2_os.path.exists(_marker) and renpy.list_saved_games(fast=True) == _saves)
        def _toast_check():
            toast = renpy.get_screen('notify')
            texts = eb2_walk('notify')[2] if toast is not None else []
            eb2_check('the reset toast says so', L('st_reset_done') in texts, texts)
        eb2_capture('settings-after-reset-de_de', 'display', check=_toast_check, delay=1.0)
        persistent.ui_lang = 'en_gb'

    # ---------------------------------------------------------------- four more languages
    python:
        for _lang in EB2_LANGS[1:]:
            persistent.ui_lang = _lang
            for _tab in EB2_TABS:
                if _tab == 'controls':
                    for _sub in EB2_SUBS:
                        eb2_capture('settings-controls-%s-%s' % (_sub, _lang), 'controls', _sub)
                else:
                    eb2_capture('settings-%s-%s' % (_tab, _lang), _tab)
        persistent.ui_lang = 'en_gb'

    # ---------------------------------------------------------------- accessibility captures
    python:
        renpy.run(Preference('font size', 1.5))
        renpy.run(Preference('font line spacing', 1.5))
        for _tab in EB2_TABS:
            if _tab == 'controls':
                for _sub in EB2_SUBS:
                    eb2_capture('settings-controls-%s-text-150' % _sub, 'controls', _sub, delay=1.5)
            else:
                eb2_capture('settings-%s-text-150' % _tab, _tab, delay=1.5)
        # The same pages scrolled to their end, then everything again in German (the longest labels).
        for _lang in ('en_gb', 'de_de'):
            persistent.ui_lang = _lang
            _suffix = '' if _lang == 'en_gb' else '-' + _lang
            for _tab in EB2_TABS:
                for _sub in (EB2_SUBS if _tab == 'controls' else (None,)):
                    _name = 'settings-%s-text-150%s' % (_tab + ('-' + _sub if _sub else ''), _suffix)
                    if _suffix:
                        eb2_capture(_name, _tab, _sub, delay=1.5)
                    eb2_capture(_name + '-end', _tab, _sub, delay=1.5, prepare=eb2_scroll_to_end)
        for _lang in ('fr_fr', 'es_es', 'pt_br'):
            persistent.ui_lang = _lang
            for _tab in EB2_TABS:
                for _sub in (EB2_SUBS if _tab == 'controls' else (None,)):
                    eb2_capture('settings-%s-text-150-%s' % (_tab + ('-' + _sub if _sub else ''), _lang), _tab, _sub, delay=1.5)
        persistent.ui_lang = 'en_gb'
        renpy.run(Preference('font transform', 'opendyslexic'))
        for _tab in EB2_TABS:
            for _sub in (EB2_SUBS if _tab == 'controls' else (None,)):
                _name = 'settings-%s-text-150-opendyslexic' % (_tab + ('-' + _sub if _sub else ''))
                eb2_capture(_name, _tab, _sub, delay=1.5)
        renpy.run(Preference('font size', 1.0))
        renpy.run(Preference('font line spacing', 1.0))
        for _tab in ('text', 'gameplay'):
            eb2_capture('settings-%s-opendyslexic' % _tab, _tab, delay=1.5)
        renpy.run(Preference('font transform', None))
        pref_set_custom_high_contrast(True)
        for _tab in ('display', 'audio', 'access'):
            eb2_capture('settings-%s-high-contrast' % _tab, _tab, delay=1.5)
        pref_set_custom_high_contrast(False)

    # ---------------------------------------------------------------- 1280x720
    python:
        renpy.set_physical_size((1280, 720))
        for _tab in EB2_TABS:
            if _tab == 'controls':
                for _sub in EB2_SUBS:
                    eb2_capture('settings-controls-%s-720p' % _sub, 'controls', _sub, delay=1.6)
            else:
                eb2_capture('settings-%s-720p' % _tab, _tab, delay=1.6)
        persistent.ui_lang = 'de_de'
        eb2_capture('settings-text-720p-de_de', 'text', delay=1.6)
        persistent.ui_lang = 'en_gb'
        renpy.set_physical_size((1920, 1080))

    # ---------------------------------------------------------------- from the story
    scene expression "scenes/arms_crossed_after.png"
    python:
        store.main_menu = False
        eb2_capture('settings-ingame-display-en_gb', 'display',
                    check=eb2_functools.partial(eb2_check_texts, 'from the story, the top button returns to the game', [L('st_back_game')]))
        store.main_menu = True

label _eb2_probe:
    # ---------------------------------------------------------------- the previews against the real say screen
    # The real dialogue (a say statement) and the Settings preview drawn at full size with the same name and line,
    # for Classic and KOMIC; main() compares the name and text area of each pair.
    python:
        store.main_menu = False
        store.eb2_probe_who = Character(L('st_preview_speaker'))
        _preferences.text_cps = 0
    scene expression "scenes/Hallway.png"
    $ eui_set_window_style('classic')
    $ renpy.show_screen('eb2_wait', delay=1.0, shot='probe-say-classic', check=eb2_log_say)
    $ eb2_probe_who(L('st_window_preview_line'), interact=True)
    $ renpy.hide_screen('eb2_wait')
    $ eb2_capture('probe-preview-classic', screen='eb2_say_probe')
    $ eui_set_window_style('komic')
    $ renpy.show_screen('eb2_wait', delay=1.0, shot='probe-say-komic', check=eb2_log_say)
    $ eb2_probe_who(L('st_window_preview_line'), interact=True)
    $ renpy.hide_screen('eb2_wait')
    $ eb2_capture('probe-preview-komic', screen='eb2_say_probe')
    $ eui_set_window_style('classic')
    scene black
    $ store.main_menu = True

    python:
        with open(eb2_os.path.join(eb2_base, 'results.json'), 'w') as _f:
            _f.write(eb2_json.dumps(dict(screenshots=eb2_shots, checks=eb2_checks), indent=2))
        renpy.quit(status=0, save=False)
'''


# The name and text area of the dialogue window: no quick buttons (right), arrow or bottom edge.
PROBE_BOX = (300, 1080 - 300, 1620, 1080 - 70)
PROBE_LIMIT = 2.5


def compare_preview(shots, style):
    from PIL import Image, ImageChops, ImageStat
    real = Image.open(shots / ('probe-say-%s.png' % style)).convert('RGB').crop(PROBE_BOX)
    preview = Image.open(shots / ('probe-preview-%s.png' % style)).convert('RGB').crop(PROBE_BOX)
    diff = ImageChops.difference(real, preview)
    mean = sum(ImageStat.Stat(diff).mean) / 3
    diff.point(lambda v: min(255, v * 4)).save(shots / ('probe-diff-%s.png' % style))
    return dict(name='the %s preview matches the real dialogue window (mean difference %.2f / 255)' % (style, mean),
                ok=mean <= PROBE_LIMIT, detail='%.2f' % mean)


# Rows whose switch must end exactly where the row's hairline ends, at 100 % text: (capture, name, a box from
# left of the switch to past the column's end and from above the switch to just above its row's hairline or
# description, the column's last pixel). Edges are measured, so it doesn't matter whether the switch is on or off.
ROW_SWITCHES = [('settings-audio-en_gb', 'Mute all', (1600, 322, 1797, 366), 1790),
                ('settings-audio-en_gb', 'Pause in the background', (1600, 378, 1797, 422), 1790),
                ('settings-audio-en_gb', 'Pause when minimised', (1600, 506, 1797, 550), 1790),
                ('settings-access-en_gb', 'Reduce motion', (960, 322, 1177, 366), 1152),
                ('settings-display-en_gb', 'Scene transitions', (960, 747, 1177, 791), 1152)]
PAPER = (255, 250, 244)
SWITCH_WIDTH = 60


def switch_edges(image, box):
    """First and last x in the box that isn't bare paper."""
    crop = image.crop(box)
    xs = [x for x in range(crop.width) for y in range(crop.height)
          if max(abs(a - b) for a, b in zip(crop.getpixel((x, y)), PAPER)) >= 6]
    return (box[0] + min(xs), box[0] + max(xs)) if xs else None


def check_row_edges(shots):
    from PIL import Image
    wrong = []
    for name, row, box, end in ROW_SWITCHES:
        edges = switch_edges(Image.open(shots / (name + '.png')).convert('RGB'), box)
        if edges is None or abs(edges[1] - end) > 1 or abs(edges[1] - edges[0] + 1 - SWITCH_WIDTH) > 1:
            wrong.append((row, edges, end))
    return dict(name='row switches end exactly at the right end of their rows', ok=not wrong, detail=str(wrong))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sdk', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--only-probe', action='store_true', help='only the preview-against-say-screen check')
    args = parser.parse_args()
    out = args.output.resolve()
    sdk = args.sdk.resolve()
    command = [str(sdk / 'lib/py3-windows-x86_64/python.exe'), str(sdk / 'renpy.py')]
    shots_out = out / 'screenshots'
    if shots_out.exists():
        shutil.rmtree(shots_out)
    shots_out.mkdir(parents=True)
    env = dict(os.environ, PYTHONFAULTHANDLER='1', SDL_VIDEODRIVER='windows', SDL_AUDIODRIVER='dummy',
               RENPY_RENDERER='gl2', RENPY_DISABLE_SOUND='1', RENPY_SKIP_SPLASHSCREEN='1', RENPY_SKIP_MAIN_MENU='1')
    with tempfile.TemporaryDirectory(prefix='ell-ui-b2-') as temp:
        project = Path(temp) / 'game-copy'
        snapshot(ROOT / 'game', project / 'game')
        patch_start(project, '_eb2_start')
        (project / 'game/zz_eb2_test.rpy').write_text(HARNESS, encoding='utf-8')
        if args.only_probe:
            (project / 'only-probe').write_text('1')
        completed = run_game(command, project, env, 'b2', timeout=1500)
        if (project / 'progress.txt').exists():
            shutil.copy2(project / 'progress.txt', out / 'progress.txt')
        results = project / 'results.json'
        if completed.returncode or not results.exists():
            failure_details(project, 'b2')
            for shot in (project / 'shots').glob('*.png') if (project / 'shots').exists() else []:
                shutil.copy2(shot, shots_out / shot.name)
            raise SystemExit('B2 run failed (exit {})'.format(completed.returncode))
        data = json.loads(results.read_text())
        for name in data['screenshots']:
            shutil.copy2(project / 'shots' / (name + '.png'), shots_out / (name + '.png'))
        for style in ('classic', 'komic'):
            data['checks'].append(compare_preview(shots_out, style))
        data['checks'].append(check_row_edges(shots_out))
    (out / 'report.json').write_text(json.dumps(data, indent=2), encoding='utf-8')
    failed = [c for c in data['checks'] if not c['ok']]
    for c in data['checks']:
        print(('ok   ' if c['ok'] else 'FAIL ') + c['name'] + ('  ' + c['detail'] if c['detail'] and not c['ok'] else ''))
    print('{} screenshots in {}'.format(len(data['screenshots']), shots_out))
    if failed:
        raise SystemExit('{} check(s) failed'.format(len(failed)))
    print('All B2 checks passed.')


if __name__ == '__main__':
    main()
