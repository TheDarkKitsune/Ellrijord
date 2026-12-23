"""UI Pass 2 B2 / B2.1 checks and screenshots: the Settings screen.

    python -B tools/test_ui_b2.py --sdk ../renpy-8.5.1-sdk --output output/ui-pass2/b2.1            every part
    python -B tools/test_ui_b2.py --sdk ... --output ... --part remap --part layout:de_de:1080p            only these
    python -B tools/test_ui_b2.py --list

Each part is one short run of the real game in an isolated copy: scripts, saves and persistent data are temporary, and
the project, real saves and preferences are never touched. Parts run one after another, never two games at once, and
don't depend on each other (only "restart" needs "persist" before it, and gets it). Screenshots and results of the parts
that ran are replaced; the others are kept, so a fix needs only its own parts again. report.json has them all.

    pages       every page: real controls, accessible names, shortcuts from config.keymap, focus, dropdown, input test
    flow        the shortcut to the text controls, focus after lists and prompts, one way out, spoken names (B2R-10, 11)
    audio       Voice, levels, mute, sound check, gain model, background; styles, numbers per language (B2R-01, 05-08)
    remap       the two-step remap prompt with controller events only: fresh press, cancel, timeout, unplug, conflicts,
                drafts, every button on every action (B2R-04, 09)
    contrast    high contrast on every page, prompt, list, toast and story choice, switched live (B2R-02)
    reset       what Reset changes and what it must not (B2R-11)
    persist, restart    every kind of value over a restart, and values older versions saved
    layout:<language>:<1080p or 720p>   all eight views x default / text size 150 / line spacing 150 / both, with their
                scrolled ends, prompts and remap prompt; every control fits and can be scrolled into view (B2R-03, 13)
    fonts       OpenDyslexic in English and German at 100 and 150 %, the other fonts
    reach:<language>:<kind>     every control reached with arrow keys or the d-pad alone, always fully in view (B2R-03)
    probe       the previews against the real say screen, for every window style, high contrast and the largest text

Physical controllers, real sound and spoken output can't be checked here; see HUMAN_TESTS.md in the phase folder.
"""
import argparse
import json
import os
from pathlib import Path
import shutil
import tempfile
import time

from engine import Command, snapshot, tool
from test_ui_pass2 import ROOT, failure_details, patch_start, run_game

PARTS = ['pages', 'flow', 'audio', 'remap', 'contrast', 'reset', 'persist', 'restart',
         'layout:en_gb:1080p', 'layout:de_de:1080p', 'layout:fr_fr:1080p', 'layout:es_es:1080p', 'layout:pt_br:1080p',
         'layout:en_gb:720p', 'layout:de_de:720p', 'layout:fr_fr:720p', 'layout:es_es:720p', 'layout:pt_br:720p', 'fonts',
         'reach:en_gb:normal', 'reach:en_gb:normalpad', 'reach:en_gb:max', 'reach:de_de:maxpad', 'reach:de_de:maxod', 'probe']

HARNESS = r'''
define config.default_fullscreen = False
# Sound stays on, through SDL's dummy output: turning it off also turns config.has_voice off, which hid the Voice
# slider from every B2 capture (B2R-01).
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

screen eb2_sample_probe():
    zorder 100
    use eui_settings_say_preview(1920, eui_say_preview_line(L('st_preview_line')), vx=0, vw=1920, vh=1080)

screen eb2_wait(delay=0.45, shot=None, check=None, prepare=None):
    zorder 1000
    if prepare is not None:
        timer 0.12 action Function(prepare)
    if check is not None:
        timer max(0.3, delay - 0.1) action Function(check)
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

    def eb2_capture(name, tab=None, sub=None, delay=0.45, check=None, prepare=None, screen=None, remap=None, **kwargs):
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
        # The Ellrijord preview has a picture of its quick menu: ten buttons that must not take the focus or a press.
        pictured = [b for b in buttons if b[0] == 'NoneType' and pref_dialogue_window_style_key() == 'ellrijord' and b[1] in [L('qm_' + q) for q in EUI_STORY_QUICK]]
        eb2_check('%s: the quick menu in the preview is a picture only' % where, len(pictured) in (0, 10) and not [b for b in pictured if b[3].focusable], [(b[1], b[3].focusable) for b in pictured])
        dead = [b[1] for b in buttons if b[0] in ('NoneType', 'NullAction') and b not in pictured]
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
        eb2_pad('pad_a_press')

    def eb2_check_input_pad():
        s = eui_input_test_state
        eb2_check('input test names a controller button and its actions', bool(s['input']) and L('st_act_dismiss') in s['actions'], dict(s))

    # ------------------------------------------------------------ progress that a reset must not touch

    EB2_PROGRESS = ['plushies_found', 'picture_frames_found', 'achievement_timestamp', 'achievement_sets',
                    'gallery_unlocked_images', 'music_room_unlocked_keys', 'dlc_owned_ids', 'ell_memory_bests',
                    'ell_fishing_best', 'starlit_paws_completed', 'mc_profile_seen']

    def eb2_progress():
        import copy
        return dict((k, copy.deepcopy(getattr(persistent, k))) for k in EB2_PROGRESS)


init 999 python:
    def eb2_send_pad_button(name):
        eb2_pad(name)

    # ------------------------------------------------------------ B2.1: controller, steps, reachability

    def eb2_pad(name, held=False):
        """A controller event as renpy.display.controller.post_event makes it (held: a repeat of a held button)."""
        import pygame_sdl2 as pygame
        keysym = ('repeat_' if held else '') + name
        names = [keysym] + list(config.pad_bindings.get(keysym, []))
        pygame.event.post(pygame.event.Event(renpy.display.core.EVENTNAME, {'eventnames': names, 'controller': name.split('_')[1], 'up': False}))

    class Eb2Pad(object):
        """Stands in for a connected controller where the game only counts them."""
        def get_guid_string(self):
            return 'eb2'

    def eb2_plug(on=True):
        pads = getattr(renpy.store, 'renpy_controllers', None)
        if pads is None:
            pads = renpy.store.renpy_controllers = {}
        if on:
            pads['eb2'] = Eb2Pad()
        else:
            pads.pop('eb2', None)
        renpy.restart_interaction()

    eb2_running = [None, 0]

    def eb2_advance():
        import time
        if time.time() < eb2_running[1]:
            return None
        try:
            wait = next(eb2_running[0])
        except StopIteration:
            return True
        eb2_running[1] = time.time() + (0.12 if wait is None else wait)
        return None

    def eb2_steps(name, gen, tab=None, sub=None, remap=None):
        """Run a generator of steps against the live screen; it yields how long to wait after each."""
        eb2_current[0] = name
        eb2_log('steps ' + name)
        store.suppress_overlay = True
        if tab:
            eb2_open(tab, sub, remap)
        eb2_running[0], eb2_running[1] = gen, 0
        renpy.call_screen('eb2_stepper')
        renpy.scene(layer='screens')
        store.suppress_overlay = False

    def eb2_scope():
        return renpy.get_screen('preferences').scope

    def eb2_views():
        return eui_settings_keys.views()

    def eb2_name(widget):
        try:
            return str(widget._tts_all(False) or '').strip()
        except Exception:
            return type(widget).__name__

    def eb2_press(name, wait=0.12):
        renpy.queue_event(name)
        return wait

    def eb2_focus(widget_or_prefix):
        """Put keyboard focus on a control of the page, seen or not."""
        for _n, vp in eb2_views():
            for f in eui_settings_keys.content(vp):
                if f.widget is widget_or_prefix or (isinstance(widget_or_prefix, str) and eb2_name(f.widget).startswith(widget_or_prefix)):
                    eui_settings_keys.go(f)
                    eui_settings_keys.show(vp, f)
                    return True
        for f in eui_settings_keys.on_screen():
            if f.widget is widget_or_prefix:
                eui_settings_keys.go(f)
                return True
        return eb2_focus_named(widget_or_prefix) if isinstance(widget_or_prefix, str) else False

    def eb2_geometry(where):
        """Every control of the page can be scrolled fully into view, is inside the page's width, and holds its label."""
        bad = []
        for vid, vp in eb2_views():
            items = eui_settings_keys.content(vp)
            keep = vp.yadjustment.value
            for f in items:
                eui_settings_keys.show(vp, f)
                now = vp.yadjustment.value
                if f.h <= vp.height and not (f.y >= now - 1 and f.y + f.h <= now + vp.height + 1):
                    bad.append(('not fully reachable', vid, eb2_name(f.widget)[:40], f.y, f.h, now, vp.height))
                if f.x < -1 or f.x + f.w > vp.width + 1:
                    bad.append(('wider than the page', vid, eb2_name(f.widget)[:40], f.x, f.w, vp.width))
            vp.yadjustment.change(keep)
        shown = renpy.get_screen('preferences')
        def visit(d):
            if isinstance(d, renpy.display.behavior.Button) and getattr(d, 'child', None) is not None:
                size = getattr(d, 'window_size', None)
                if not size or not size[0]:
                    return
                style = d.style
                room = size[0] - (style.left_padding or 0) - (style.right_padding or 0)
                child = renpy.display.render.render(d.child, max(1, room), max(1, size[1]), 0, 0)
                over = child.get_size()[0] - room
                # A label may use the capsule's own side room, but never leave the button.
                if over > (style.left_padding or 0) + (style.right_padding or 0):
                    bad.append(('label wider than its button', eb2_name(d)[:40], child.get_size(), size))
        shown.visit_all(visit)
        # The footer's exit and Reset are on the screen and inside it.
        for wid in ('st_exit', 'st_reset_button'):
            f = next((f for f in renpy.display.focus.focus_list if f.widget is renpy.get_widget('preferences', wid)), None)
            if f is None or f.x < 0 or f.y < 0 or f.x + f.w > config.screen_width or f.y + f.h > config.screen_height:
                bad.append(('off the screen', wid, f and (f.x, f.y, f.w, f.h)))
        rail = [f for f in renpy.display.focus.focus_list if f.x == 65 and f.widget is not renpy.get_widget('preferences', 'st_reset_button')]
        reset = next((f for f in renpy.display.focus.focus_list if f.widget is renpy.get_widget('preferences', 'st_reset_button')), None)
        if rail and reset and max(f.y + f.h for f in rail) > reset.y:
            bad.append(('Reset overlaps the page list', max(f.y + f.h for f in rail), reset.y))
        return bad

    eb2_geo_bad = {}
    def eb2_geo_check(where):
        bad = eb2_geometry(where)
        if bad:
            eb2_geo_bad[where] = bad

    # Counts the direction presses the Settings page has handled.
    eb2_presses = [0]
    _eb2_scroll_event = EuiScrollKeys.event
    def _eb2_counted_event(self, ev, x, y, st):
        try:
            return _eb2_scroll_event(self, ev, x, y, st)
        finally:
            if any(renpy.map_event(ev, 'focus_' + d) for d in ('up', 'down', 'left', 'right')):
                eb2_presses[0] += 1
    EuiScrollKeys.event = _eb2_counted_event

    def eb2_reach(where, send):
        """Walk the page with direction presses only and report every control that never got focus. From each control
        found, all four directions are tried, so this is what a player without a mouse can really reach. Every focused
        control must also be fully in view."""
        def controls():
            """Everything on the page: the scrolling areas (seen or not), page list, subpages, Reset and the way out.
            Known by name and place, because the engine may swap a control's object when the screen is redrawn."""
            found, inside = {}, []
            for n, vp in eb2_views():
                for f in eui_settings_keys.content(vp):
                    inside.append(f.widget)
                    found[(eb2_name(f.widget), n, int(f.x), int(f.y))] = (f, vp)
            for f in eui_settings_keys.on_screen():
                if f.widget not in inside and f.arg is None and f.widget.style.keyboard_focus:
                    found[(eb2_name(f.widget), None, int(f.x), int(f.y))] = (f, None)
            return found
        def focused():
            now = renpy.display.focus.get_focused()
            return next((k for k, (f, vp) in controls().items() if f.widget is now), None)
        def put(key):
            f, vp = controls()[key]
            eui_settings_keys.go(f)
            if vp is not None:
                eui_settings_keys.show(vp, f)
        first = [k for k in controls() if k[1]]
        if not first:
            return
        put(first[0])
        yield 0.1
        seen, queue, hidden, late = [first[0]], [first[0]], [], []
        while queue and [k for k in controls() if k not in seen]:
            here = queue.pop(0)
            for direction in ('down', 'right', 'up', 'left'):
                if focused() != here:
                    if here not in controls():
                        break
                    put(here)
                yield 0.05
                # A press may first scroll over text that is left in the area; a player then presses again.
                for again in range(12):
                    before = [vp.yadjustment.value for n, vp in eb2_views()]
                    handled = eb2_presses[0]
                    send(direction)
                    # Wait until the game has handled this press: a late one would move the next control's focus.
                    for tick in range(100):
                        yield 0.03
                        if eb2_presses[0] != handled:
                            break
                    else:
                        late.append((here[0][:30], direction))
                    yield 0.09
                    now = focused()
                    if now != here or before == [vp.yadjustment.value for n, vp in eb2_views()]:
                        break
                eb2_log('  %s from %s: %s' % (direction, here[0][:30], now and now[0][:30]))
                if now is None:
                    continue
                f, vp = controls()[now]
                if vp is not None:
                    top = vp.yadjustment.value
                    if f.h <= vp.height and not (f.y >= top - 1 and f.y + f.h <= top + vp.height + 1):
                        hidden.append(now[0][:40])
                if now not in seen:
                    seen.append(now)
                    queue.append(now)
        missed = [k[0][:50] for k in controls() if k not in seen]
        eb2_check('%s: every control is reached with direction presses alone' % where, not missed and not late, (missed, late))
        eb2_check('%s: the focused control is always fully in view' % where, not hidden, hidden)

    def eb2_send_key(direction):
        import pygame_sdl2 as pygame
        eb2_post_key(dict(up=pygame.K_UP, down=pygame.K_DOWN, left=pygame.K_LEFT, right=pygame.K_RIGHT)[direction])

    def eb2_send_pad(direction):
        eb2_pad('pad_dp%s_press' % direction)

    EB2_VIEWS = [('display', None), ('audio', None), ('text', None), ('gameplay', None), ('controls', 'keyboard'),
                 ('controls', 'buttons'), ('controls', 'setup'), ('access', None)]

    def eb2_scrolls():
        return any(vp.yadjustment.range > 1 for _n, vp in eb2_views())

    def eb2_view_set(suffix, ends=True, views=EB2_VIEWS):
        """Capture each view, check its geometry, and capture its end when it scrolls."""
        for tab, sub in views:
            name = 'settings-%s-%s' % (tab + ('-' + sub if sub else ''), suffix)
            state = {}
            def check(name=name, state=state):
                eb2_geo_check(name)
                state['scrolls'] = eb2_scrolls()
            eb2_capture(name, tab, sub, check=check)
            if ends and state.get('scrolls'):
                eb2_capture(name + '-end', tab, sub, prepare=eb2_scroll_to_end, delay=0.5)

    def eb2_text(size=1.0, spacing=1.0, font=None):
        renpy.run(Preference('font size', size))
        renpy.run(Preference('font line spacing', spacing))
        renpy.run(Preference('font transform', font))

    def eb2_geo_report(name):
        eb2_check(name + ': every control fits, holds its label and can be scrolled fully into view', not eb2_geo_bad, eb2_json.dumps(eb2_geo_bad)[:3000])
        eb2_geo_bad.clear()

screen eb2_stepper():
    zorder 1000
    timer 0.03 repeat True action Function(eb2_advance)

label _eb2_start:
    python hide:
        import faulthandler
        faulthandler.dump_traceback_later(400, exit=True, file=open(eb2_os.path.join(eb2_base, 'hang-traceback.txt'), 'w'))
        eb2_os.makedirs(eb2_os.path.join(eb2_base, 'shots'), exist_ok=True)
    $ _preferences.fullscreen = False
    $ renpy.set_physical_size((1920, 1080))
    $ set_mc_gender('female')
    $ day1_ensure_characters()
    $ store.main_menu = True
    $ store.eb2_part = open(eb2_os.path.join(eb2_base, 'part.txt')).read().strip()
    if not eb2_part.startswith('restart'):
        $ persistent.ui_lang = 'en_gb'
    # Animations are checked in the "pages" part; the others skip them so captures don't have to wait.
    $ eui_set_reduced_motion(eb2_part not in ('pages', 'reset') and not eb2_part.startswith('restart'))
    $ renpy.jump('_eb2_part_' + eb2_part.split(':')[0])

label _eb2_done:
    python:
        with open(eb2_os.path.join(eb2_base, 'results.json'), 'w') as _f:
            _f.write(eb2_json.dumps(dict(screenshots=eb2_shots, checks=eb2_checks), indent=2))
        renpy.save_persistent()
        renpy.quit(status=0, save=False)

label _eb2_part_pages:
    python:
        for _tab in EB2_TABS:
            if _tab == 'controls':
                for _sub in EB2_SUBS:
                    eb2_capture('settings-controls-%s-en_gb' % _sub, 'controls', _sub,
                                delay=0.7, check=eb2_functools.partial(eb2_check_page, 'controls', _sub))
            else:
                eb2_capture('settings-%s-en_gb' % _tab, _tab, delay=0.7, check=eb2_functools.partial(eb2_check_page, _tab))
    python:
        eb2_check('Advance dialogue lists Enter, Space and Left click', eui_keys_for('dismiss') == [L('st_kn_enter'), L('st_kn_space'), L('st_kn_click_left')], eui_keys_for('dismiss'))
        eb2_check('Game menu lists Esc and Right click', L('st_kn_esc') in eui_keys_for('game_menu') and L('st_kn_click_right') in eui_keys_for('game_menu'), eui_keys_for('game_menu'))
        eb2_check('Roll forward lists Page Down and Wheel down', eui_keys_for('rollforward') == [L('st_kn_pagedown'), L('st_kn_wheel_down')], eui_keys_for('rollforward'))
        eb2_check('Skip on or off lists Tab', eui_keys_for('toggle_skip') == [L('st_kn_tab')], eui_keys_for('toggle_skip'))
        _story_sys = [k for _g in ('story', 'system') for _r in eui_key_rows(_g) for k in _r[1]]
        eb2_check('no made-up shortcuts (F5, F9, M for the menu, WASD, Backspace)',
                  not [k for k in _story_sys if k in ('F5', 'F9', 'M', 'W', 'A', 'D', 'Backspace')], _story_sys)
        eb2_check('auto-forward has no key, so it has no row', L('st_key_auto') not in [_r[0] for _r in eui_key_rows('story')])
    python:
        eb2_capture('settings-display-focus', 'display', prepare=eb2_prepare_focus, check=eb2_check_focus, delay=0.8)
        eb2_capture('settings-display-dropdown', 'display', prepare=eb2_prepare_dropdown, check=eb2_check_dropdown, delay=0.9)
        renpy.hide_screen('eui_dropdown_menu')
        eb2_capture('settings-display-focus-walk', 'display', prepare=eb2_prepare_focus_walk, check=eb2_check_focus_walk, delay=0.8)
        eb2_capture('settings-gameplay-language', 'gameplay')
        renpy.run(eui_language_options()[2][1])
        eb2_check('the language list changes the interface language', get_ui_lang() == 'fr_fr' and L('st_title') == 'Paramètres', get_ui_lang())
        persistent.ui_lang = 'en_gb'
    python:
        eb2_capture('settings-controls-setup-input-key', 'controls', 'setup', prepare=eb2_prepare_input_key, check=eb2_check_input_key, delay=0.8)
        eb2_capture('settings-controls-setup-input-pad', 'controls', 'setup', prepare=eb2_prepare_input_pad, check=eb2_check_input_pad, delay=0.8)
    scene expression "scenes/arms_crossed_after.png"
    python:
        store.main_menu = False
        eb2_capture('settings-ingame-display-en_gb', 'display',
                    check=eb2_functools.partial(eb2_check_texts, 'from the story, the way out returns to the game', [L('st_back_game')]))
        store.main_menu = True

label _eb2_probe:
    jump _eb2_done

label _eb2_part_flow:

    # ---------------------------------------------------------------- B2R-10, B2R-11: getting around, prompts, leaving
    python:
        def _flow_steps():
            yield 0.3
            # The shortcut to the text controls lands on Text size, in view.
            eb2_focus(L('st_access_text_open'))
            yield 0.1
            renpy.queue_event('button_select')
            yield 0.4
            eb2_check('Accessibility opens the text controls with Text size focused', eb2_scope()['st_tab'] == 'text' and renpy.display.focus.get_focused() is renpy.get_widget('preferences', 'st_text_size'), eb2_focused_name())
            eb2_take('settings-text-from-accessibility')
            # Changing the size keeps the slider in view and focused.
            eb2_pad('pad_a_press')
            yield 0.15
            for _i in range(12):
                eb2_pad('pad_dpright_press')
                yield 0.05
            eb2_pad('pad_a_press')
            yield 0.3
            bar = renpy.get_widget('preferences', 'st_text_size')
            _n, vp = eb2_views()[0]
            f = [f for f in eui_settings_keys.content(vp) if f.widget is bar][0]
            eb2_check('Text size keeps focus and stays in view while it changes', _preferences.font_size > 1.0 and renpy.display.focus.get_focused() is bar and vp.yadjustment.value <= f.y and f.y + f.h <= vp.yadjustment.value + vp.height, (_preferences.font_size, eb2_focused_name(), f.y, f.h, vp.yadjustment.value))
            _preferences.font_size = 1.0
            renpy.restart_interaction()
            yield 0.2
            # A dropdown gives focus back to its field.
            eb2_focus(L('st_font'))
            yield 0.15
            renpy.queue_event('button_select')
            yield 0.4
            eb2_take('settings-text-font-dropdown')
            eb2_check('the font list opens', renpy.get_screen('eui_dropdown_menu') is not None)
            eb2_pad('pad_b_press')
            yield 0.4
            eb2_check('B closes the list, not Settings, and focus returns to the field', renpy.get_screen('eui_dropdown_menu') is None and renpy.get_screen('preferences') is not None and eb2_focused_name().startswith(L('st_font')), eb2_focused_name())
            # Reset asks over the page, starts on Cancel, and gives focus back.
            before = (_preferences.text_cps, _preferences.font_size)
            renpy.set_focus('preferences', 'st_reset_button')
            yield 0.2
            renpy.display.focus.focus_type = renpy.display.focus.pending_focus_type = 'keyboard'
            yield 0.15
            renpy.queue_event('button_select')
            yield 0.5
            eb2_check('Reset asks over the Settings page', renpy.get_screen('confirm') is not None and renpy.get_screen('preferences') is not None and EUI_PROMPT_RESET_SETTINGS in EUI_CONFIRM_IN_PLACE)
            eb2_check('Cancel has the focus, and its spoken name reads the question', L('confirm_cancel') in eb2_focused_name() and L('st_reset_title') in eb2_focused_name(), eb2_focused_name())
            eb2_take('confirm-reset-in-place-en_gb')
            tab = eb2_scope()['st_tab']
            eb2_post_key(101)
            yield 0.2
            eb2_check('page shortcuts do not reach Settings through the prompt', eb2_scope()['st_tab'] == tab)
            eb2_pad('pad_b_press')
            yield 0.4
            eb2_check('B answers Cancel: nothing changed and Settings stays open', renpy.get_screen('confirm') is None and renpy.get_screen('preferences') is not None and before == (_preferences.text_cps, _preferences.font_size))
            eb2_check('focus returns to Reset', renpy.display.focus.get_focused() is renpy.get_widget('preferences', 'st_reset_button'), eb2_focused_name())
        eb2_steps('flow', _flow_steps(), 'access')
        def _exits():
            buttons = eb2_walk()[0]
            outs = [b for b in buttons if b[0] in ('ShowMenu', 'Return')]
            # Phase C: the same button is at the top and at the bottom of the page, as in the owner's design.
            eb2_check('there is one way out, named for where it goes', [b[1] for b in outs] == [L('st_back_main_menu') if main_menu else L('st_back_game')] * 2, [b[:2] for b in outs])
        eb2_capture('settings-exit-main-menu', 'display', check=_exits)
        store.main_menu = False
        eb2_capture('settings-exit-story', 'display', check=_exits)
        def _story_reset():
            renpy.show_screen('confirm', message=EUI_PROMPT_RESET_SETTINGS, yes_action=NullAction(), no_action=NullAction())
            renpy.restart_interaction()
        eb2_capture('confirm-reset-from-story-en_gb', 'display', prepare=_story_reset, delay=0.6)
        store.main_menu = True
        # Lists at the largest text: near the top, and at the bottom of the scrolled page.
        def _open_list(prefix):
            eb2_focus(prefix)
            renpy.queue_event('button_select')
        def _list_fits():
            sc = renpy.get_screen('eui_dropdown_menu')
            rects = [f for f in renpy.display.focus.focus_list if f.screen is sc and f.x is not None and f.x is not False] if sc else []
            eb2_check('the open list is on the screen at the largest text', rects and all(f.x >= 0 and f.y >= 0 and f.x + f.w <= 1920 and f.y + f.h <= 1080 for f in rects), [(f.x, f.y, f.w, f.h) for f in rects])
        eb2_text(1.5, 1.5)
        for _l in EB2_LANGS:
            persistent.ui_lang = _l
            eb2_capture('settings-text-font-dropdown-text-150-' + _l, 'text', prepare=eb2_functools.partial(_open_list, L('st_font')), check=_list_fits, delay=0.9)
            eb2_capture('settings-setup-icons-dropdown-text-150-' + _l, 'controls', 'setup', prepare=eb2_functools.partial(_open_list, L('st_prompt_style')), check=_list_fits, delay=0.9)
        persistent.ui_lang = 'en_gb'
        eb2_text()

        # Self-voicing: every control names itself, with its value or state.
        for _tab, _sub in EB2_VIEWS:
            def _names(tab=_tab, sub=_sub):
                bad = []
                for b in eb2_walk()[0]:
                    if b[3].style.keyboard_focus and not b[1]:
                        bad.append(b[0])
                rows = [b[1] for b in eb2_walk()[0] if b[0].startswith(('ToggleField', 'Function(eui_set_', 'Function(pref_set_custom'))]
                rows = [r for r in rows if not (': ' + L('eui_on') in r or ': ' + L('eui_off') in r)]
                eb2_check('%s: controls say their name and state' % (tab + ('/' + sub if sub else '')), not bad and (tab in ('display', 'text') or not rows), (bad, rows))
            eb2_capture('settings-names-%s' % (_sub or _tab), _tab, _sub, check=_names)
    jump _eb2_done

label _eb2_part_audio:

    $ eui_set_reduced_motion(False)
    python:
        renpy.run(Preference('main volume', 0.4))
        eb2_capture('settings-audio-master-40', 'audio', check=eb2_functools.partial(eb2_check_audio_sync, 0.4))
        renpy.run(Preference('main volume', 0.7))
        eb2_capture('settings-audio-master-70', 'audio', check=eb2_functools.partial(eb2_check_audio_sync, 0.7))
        renpy.run(Preference('main volume', 1.0))
        # Different levels, so a mixer that lost its own would show (B3: the setting is now called Mute game audio).
        _mixers = _preferences.get_all_mixers() + ['main']
        for _i, _m in enumerate(_mixers):
            _preferences.set_volume(_m, 0.35 + 0.1 * _i)
        _levels = dict((_m, _preferences.get_volume(_m)) for _m in _mixers)
        renpy.run(Preference('all mute', 'toggle'))
        eb2_check('Mute game audio keeps every level', _levels == dict((_m, _preferences.get_volume(_m)) for _m in _mixers), _levels)
        eb2_check('Mute game audio mutes every mixer, sound effects included', all(_preferences.get_mute(m) for m in _mixers), dict((m, _preferences.get_mute(m)) for m in _mixers))
        eb2_capture('settings-audio-muted', 'audio', check=eb2_functools.partial(eb2_check_texts, 'the muted page says Mute game audio and that levels are kept', [L('st_mute_all'), L('st_muted_note')]))
        renpy.run(Preference('all mute', 'toggle'))
        eb2_check('Mute game audio turns off again, with every level as it was', not any(_preferences.get_mute(m) for m in _mixers)
                  and _levels == dict((_m, _preferences.get_volume(_m)) for _m in _mixers), _levels)
        for _m in _mixers:
            _preferences.set_volume(_m, 1.0)
        _names = {'en_gb': 'Mute game audio', 'de_de': 'Spielton stummschalten', 'fr_fr': 'Couper le son du jeu',
                  'es_es': 'Silenciar el audio del juego', 'pt_br': 'Silenciar o áudio do jogo'}
        for _lang, _name in _names.items():
            persistent.ui_lang = _lang
            eb2_check('the mute switch is called "%s", and the note about muted mixers quotes it' % _name,
                      L('st_mute_all') == _name and _name in L('st_muted_some'), (L('st_mute_all'), L('st_muted_some')))
        persistent.ui_lang = 'en_gb'
        set_all_mute(True)
        eb2_check('the old screen\'s set_all_mute now mutes sfx too (bug #14)', _preferences.get_mute('sfx') and is_all_muted())
        set_all_mute(False)
        eb2_check('set_all_mute(False) unmutes everything', not any(_preferences.get_mute(m) for m in _mixers))
        eb2_check('reading-aloud ducking starts at the engine default 50%', abs(_preferences.self_voicing_volume_drop - 0.5) < 0.001, _preferences.self_voicing_volume_drop)
        eb2_capture('settings-access-ducking', 'access', check=eb2_functools.partial(eb2_check_texts, 'ducking shows its real value', ['50%']))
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

    # ---------------------------------------------------------------- B2R-01, B2R-06: Voice, mute and the sound check
    python:
        def _bars():
            return dict((b[1].split(':')[0], b) for b in eb2_walk()[1])
        def _five():
            bars = _bars()
            want = [L(k) for k in ('st_vol_master', 'st_vol_music', 'st_vol_ambience', 'st_vol_effects', 'st_vol_voice')]
            eb2_check('Audio has Master, Music, Ambience, Effects and Voice sliders', list(bars) == want, list(bars))
            voice = bars.get(L('st_vol_voice'))
            eb2_check('Voice is the engine\'s own voice mixer, the one self-voicing uses', voice and voice[2].value.mixer == 'voice')
        eb2_check('the game declares a voice mixer', config.has_voice)
        eb2_capture('settings-audio-five', 'audio', check=_five)

        def _voice_steps():
            yield 0.3
            eb2_focus(L('st_vol_voice'))
            yield 0.1
            before = _preferences.get_mixer('voice')
            eb2_send_pad_button('pad_a_press')
            yield 0.15
            for _i in range(3):
                eb2_pad('pad_dpdown_press')
                yield 0.1
            eb2_send_pad_button('pad_a_press')
            yield 0.15
            after = _preferences.get_mixer('voice')
            eb2_check('Voice is adjusted with the controller alone', after < before and abs(renpy.get_screen('preferences') is not None), (before, after))
            bar = _bars()[L('st_vol_voice')]
            eb2_check('its spoken name gives the new value', eui_percent(after) in bar[1], bar[1])
        eb2_steps('voice-by-controller', _voice_steps(), 'audio')
        _preferences.set_mixer('voice', 1.0)

        _levels = {'main': 0.8, 'music': 0.6, 'sfx': 0.7, 'voice': 0.5}
        for _m, _v in _levels.items():
            _preferences.set_mixer(_m, _v)
        persistent.pref_ambient_volume = 0.4
        apply_ambient_volume()
        renpy.run(Preference('all mute', 'toggle'))
        def _muted_check():
            _b, bars, texts = eb2_walk()
            eb2_check('muted: the page says so and that the levels are kept', L('st_muted_note') in texts, texts)
            eb2_check('muted: every slider still shows its own level', all(eui_percent(v) in texts for v in (0.8, 0.6, 0.4, 0.7, 0.5)), texts)
            test = [b for b in _b if b[1].startswith(L('st_test_play'))]
            eb2_check('muted: the test sound is off and says why', test and not test[0][2] and L('st_test_muted') in texts and L('st_test_muted') in test[0][1], test and test[0][:3])
        eb2_capture('settings-audio-muted-levels', 'audio', check=_muted_check)
        eb2_check('muting keeps the stored levels', all(abs(_preferences.get_mixer(m) - v) < 0.001 for m, v in _levels.items()), dict((m, _preferences.get_mixer(m)) for m in _levels))
        eb2_check('muting does not touch self-voicing\'s own level', abs(_preferences.get_mixer('voice') - 0.5) < 0.001)
        renpy.run(Preference('all mute', 'toggle'))
        eb2_check('unmuting restores the same mix', all(abs(_preferences.get_mixer(m) - v) < 0.001 for m, v in _levels.items()) and abs(pref_ambient_volume() - 0.4) < 0.001 and eui_mute_text() is None)
        for _m in ('music', 'voice'):
            _preferences.set_mute(_m, True)
        eb2_check('a mute left over from the old Settings is explained', eui_mute_text() and L('st_vol_music') in eui_mute_text() and L('st_vol_voice') in eui_mute_text(), eui_mute_text())
        for _m in ('music', 'voice'):
            _preferences.set_mute(_m, False)
        _preferences.set_mixer('sfx', 0.0)
        eb2_check('Effects at zero: the test sound says to raise it', eui_test_sound_problem() == L('st_test_zero'))
        eb2_capture('settings-audio-effects-zero', 'audio')
        _preferences.set_mixer('sfx', 0.7)
        _preferences.set_mixer('main', 0.0)
        eb2_check('Master at zero: the test sound says to raise it', eui_test_sound_problem() == L('st_test_zero'))
        _preferences.set_mixer('main', 0.8)
        eb2_check('otherwise the test sound is on', eui_test_sound_problem() is None)
        for _i in range(4):
            renpy.run(Play('sound', EUI_TEST_SOUND, selected=False))
        eb2_check('pressing the test sound again never queues or layers it', len(renpy.audio.audio.get_channel('sound').queue) <= 1, len(renpy.audio.audio.get_channel('sound').queue))
        renpy.music.stop(channel='sound')

        # The gain model: channel = its own level x mixer x Master, once each.
        _amb = renpy.audio.audio.get_channel('ambient')
        eb2_check('Ambience is its own level on the Effects mixer', _amb.mixer == 'sfx')
        persistent.pref_ambient_volume = 0.37
        apply_ambient_volume()
        eb2_check('an Ambience level from an older version reads as what is heard', abs(pref_ambient_volume() - 0.4) < 0.001 and abs(_amb.context.secondary_volume - 0.4) < 0.001, (pref_ambient_volume(), _amb.context.secondary_volume))
        _card = [c for c in eui_volume_cards() if c[0] == 'st_vol_ambience'][0]
        eb2_check('the Ambience slider moves in the 10% steps the game plays', _card[1] and _card[2].force_step and abs(_card[2].step - 0.1) < 0.001)

        # Reading aloud lowers other audio by its own setting and nothing else.
        _was = dict((m, _preferences.get_mixer(m)) for m in _levels)
        _preferences.self_voicing_volume_drop = 0.2
        eb2_check('lowering other audio while reading aloud leaves the stored mix alone', _was == dict((m, _preferences.get_mixer(m)) for m in _levels) and 'voice' in config.voice_mixers)
        _preferences.self_voicing_volume_drop = 0.5

        for _bg, _min, _want in ((True, True, 'st_pause_minimised_desc'), (False, True, 'st_pause_minimised_covered'), (False, False, 'st_pause_minimised_covered')):
            _preferences.audio_when_unfocused, _preferences.audio_when_minimized = _bg, _min
            eb2_capture('settings-audio-background-%s-%s' % (_bg, _min), 'audio', check=eb2_functools.partial(eb2_check_texts, 'the minimised row explains itself (background %s, minimised %s)' % (_bg, _min), [L(_want)]))
        _preferences.audio_when_unfocused, _preferences.audio_when_minimized = True, True

        # Focus loss and return, through the engine's own window event: playback pauses and resumes, levels stay.
        def _focus_steps():
            import pygame_sdl2 as pygame
            yield 0.2
            calls = []
            real = (renpy.audio.audio.pause_all, renpy.audio.audio.unpause_all)
            renpy.audio.audio.pause_all = lambda: (calls.append(1), real[0]())[1]
            renpy.audio.audio.unpause_all = lambda: (calls.append(0), real[1]())[1]
            for on, want in ((True, []), (False, [1, 0])):
                del calls[:]
                _preferences.audio_when_unfocused = on
                for gain in (0, 1):
                    # Handed over directly: the engine drops this event when code posts it, and builds it itself from Windows' own.
                    renpy.display.interface.pushed_event = pygame.event.Event(pygame.ACTIVEEVENT, gain=gain, state=2)
                    yield 0.25
                eb2_check('losing and regaining the window, background audio %s' % ('on' if on else 'paused'), calls == want, (calls, renpy.audio.audio.pcm_ok))
            renpy.audio.audio.pause_all, renpy.audio.audio.unpause_all = real
            _preferences.audio_when_unfocused = True
        _before = dict((m, _preferences.get_mixer(m)) for m in _levels)
        eb2_steps('window-focus', _focus_steps(), 'audio')
        eb2_check('pausing in the background and coming back keeps the mix', _before == dict((m, _preferences.get_mixer(m)) for m in _levels))

    # ---------------------------------------------------------------- B2R-05: opacity only where it works, pointer at once
    python:
        for _style in ('classic', 'bright', 'fantasy', 'minimal'):
            persistent.pref_dialogue_window_style = _style
            def _fixed_check(style=_style):
                _b, bars, texts = eb2_walk()
                eb2_check('%s has no opacity slider and says its opacity is built in' % style, not bars and L('st_opacity_builtin') in texts and any('KOMIC' in t for t in texts), [b[1] for b in bars])
            eb2_capture('settings-display-style-%s' % _style, 'display', check=_fixed_check)
        persistent.pref_textbox_opacity = 0.55
        eui_set_window_style('classic')
        eui_set_window_style('komic')
        eb2_check('KOMIC gets its saved opacity back', abs(eui_textbox_opacity() - 0.55) < 0.001)
        persistent.pref_textbox_opacity = 0.8
        eui_set_window_style('classic')
        if eui_has_feather_pointer():
            eui_set_pointer('feather')
            _f = default_mouse
            eui_set_pointer('arrow')
            eb2_check('the pointer changes at once', _f == 'feather' and default_mouse != 'feather', (_f, default_mouse))
        eui_set_scene_transitions(False)
        eui_set_reduced_motion(True)
        eb2_check('Reduce motion keeps the saved Scene transitions choice', _preferences.transitions == 0)
        eui_set_reduced_motion(False)
        eb2_check('and turning it off does not turn transitions on', _preferences.transitions == 0 and not eui_scene_transitions_on())
        eui_set_scene_transitions(True)

    # ---------------------------------------------------------------- B2R-07, B2R-13: numbers as each language writes them
    python:
        _preferences.afm_time = 15
        for _lang, _pc, _s in (('en_gb', '80%', '~5.1 s'), ('de_de', '80\u00a0%', '~5,1 s'), ('fr_fr', '80\u00a0%', '~5,1 s'), ('es_es', '80\u00a0%', '~5,1 s'), ('pt_br', '80%', '~5,1 s')):
            persistent.ui_lang = _lang
            eb2_check('%s writes percentages and decimals its own way' % _lang, eui_percent(0.8) == _pc and eui_afm_text() == _s, (eui_percent(0.8), eui_afm_text()))
        persistent.ui_lang = 'en_gb'
        _a = eui_say_preview_line(L('st_preview_line'), 1)
        eb2_check('the preview types again only on Replay', eui_say_preview_line(L('st_preview_line'), 1) is _a and eui_say_preview_line(L('st_preview_line'), 2) is not _a)
        _preferences.text_cps = 0
        eb2_check('Instant shows the preview line at once', not eui_say_preview_line(L('st_preview_line'), 3).slow)
        eb2_check('auto-forward is the same switch the quick menu uses', type(Preference('auto-forward', 'toggle')) is type(Preference('auto-forward', 'toggle')) and Preference('auto-forward', 'toggle').field == 'afm_enable')

        # Skipping, remembered page and Controls subpage.
        persistent.pref_remember_last_tab = True
        renpy.run(eui_settings_go_controls('setup')[1])
        renpy.run(eui_settings_go('controls')[1])
        eb2_check('Settings reopens on the last page and its last subpage', (eui_settings_initial_tab(), eui_settings_initial_controls()) == ('controls', 'setup'))
        persistent.pref_remember_last_tab = False
        eb2_check('with that off it opens on Display', (eui_settings_initial_tab(), eui_settings_initial_controls()) == ('display', 'keyboard'))
        persistent.pref_remember_last_tab = True
        _preferences.skip_unseen, _preferences.skip_after_choices = True, True
        eb2_capture('settings-gameplay-skip-all', 'gameplay', check=eb2_functools.partial(eb2_check_texts, 'All text says it skips unread story text', [L('st_skip_all_desc'), L('st_skip_after_on')]))
        _preferences.skip_unseen, _preferences.skip_after_choices = False, False
    jump _eb2_done

label _eb2_part_remap:

    # ---------------------------------------------------------------- controller buttons
    python:
        eb2_plug(True)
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
        eui_remap_restore_all(_rm)

        def _keys(action):
            return eui_action_keysyms(action, eb2_scope()['st_remapper'], None)
        def _dialog():
            return renpy.get_screen('eui_remap_listen') is not None
        def _said():
            t = renpy.get_screen('notify')
            return eb2_walk('notify')[2] if t is not None else []
        def _open_dialog(action, slot):
            """Open the prompt the way a controller player does: focus Change button, press Confirm (A)."""
            eb2_scope()['st_remap_action'], eb2_scope()['st_remap_slot'] = action, slot
            renpy.restart_interaction()
            yield 0.15
            eb2_focus(renpy.get_widget('preferences', 'st_ctl_change'))
            yield 0.1
            eb2_pad('pad_a_press')
            yield 0.15
            eb2_pad('pad_a_press', held=True)
            yield 0.1

        def _remap_steps():
            yield 0.3
            # 1. Opening with A does not capture that A, or its repeats while held.
            old = _keys('screenshot')
            for w in _open_dialog('screenshot', 0): yield w
            eb2_check('the button that opened the prompt is not taken as the answer', _dialog() and eui_remap_now['stage'] == 'listen', dict(stage=eui_remap_now['stage']))
            texts = eb2_walk('eui_remap_listen')[2]
            eb2_check('the prompt names the action and the slot', any(eui_remap_title('screenshot') in t and eui_remap_slot_label(0) in t for t in texts), texts)
            eb2_take('settings-remap-listen-en_gb')
            yield 0.35
            # 2. A fresh press is shown, not applied. B is allowed: nothing is reserved.
            eb2_pad('pad_b_press')
            yield 0.2
            eb2_check('a pressed button is shown first; the old one is kept', eui_remap_now['stage'] == 'check' and eui_remap_now['keysym'] == 'pad_b_press' and _keys('screenshot') == old, (eui_remap_now['stage'], _keys('screenshot')))
            texts = eb2_walk('eui_remap_listen')[2]
            eb2_check('taking the only Back button is explained before it happens', any(eui_remap_title('cancel') in t for t in texts), texts)
            eb2_take('settings-remap-conflict-en_gb')
            # 3. B now works as Back again and cancels.
            eb2_pad('pad_b_press')
            yield 0.25
            eb2_check('B (Circle) then cancels with the controller alone, changing nothing', not _dialog() and _keys('screenshot') == old and _keys('cancel') == ['pad_b_press'], (_dialog(), _keys('screenshot'), _keys('cancel')))
            yield 0.15
            eb2_check('focus returns to Change button', renpy.display.focus.get_focused() is renpy.get_widget('preferences', 'st_ctl_change'), eb2_focused_name())
            # 4. A legitimate shared button: Y has no other menu use, X is Hide the interface. Confirm it.
            for w in _open_dialog('screenshot', 0): yield w
            yield 0.35
            eb2_pad('pad_guide_press')
            yield 0.2
            eb2_take('settings-remap-captured-en_gb')
            # Phase C: the focus starts on Cancel, so the button pressed twice by accident isn't assigned.
            eb2_check('after a press, focus is on Cancel', eb2_focused_name().endswith(L('confirm_cancel') + '.') or eb2_focused_name().endswith(L('confirm_cancel')), eb2_focused_name())
            eb2_pad('pad_dpright_press')
            yield 0.2
            eb2_check('Right goes to Confirm binding', L('st_listen_use') in eb2_focused_name(), eb2_focused_name())
            eb2_pad('pad_a_press')
            yield 0.25
            eb2_check('Confirm binding puts it in the slot', _keys('screenshot')[:1] == ['pad_guide_press'] and old[0] not in _keys('screenshot') and not _dialog(), (old, _keys('screenshot')))
            eb2_check('a message confirms it', any(eui_remap_title('screenshot') in t for t in _said()), _said())
            eb2_take('settings-remap-done-en_gb')
            # 5. Slot order is kept, and an empty slot can be filled.
            for w in _open_dialog('screenshot', 1): yield w
            yield 0.35
            eb2_pad('pad_back_press')
            yield 0.2
            eui_remap_commit()
            yield 0.2
            for w in _open_dialog('screenshot', 0): yield w
            yield 0.35
            eb2_pad('pad_rightstick_press')
            yield 0.2
            eui_remap_commit()
            yield 0.2
            eb2_check('changing slot 1 keeps the button in slot 2 where it was', _keys('screenshot')[:2] == ['pad_rightstick_press', 'pad_back_press'], _keys('screenshot'))
            # 6. The same button again is refused with a reason.
            for w in _open_dialog('screenshot', 2): yield w
            yield 0.35
            eb2_pad('pad_back_press')
            yield 0.2
            texts = eb2_walk('eui_remap_listen')[2]
            eb2_check('a button the action already has says so and offers another', not eui_remap_allowed() and L('st_listen_same').format(button=eui_pad_glyph('pad_back_press')[1], slot=eui_remap_slot_label(1)) in texts, texts)
            # 7. Choose another, then Esc.
            eui_remap_again()
            yield 0.15
            eb2_check('Choose another listens again', eui_remap_now['stage'] == 'listen')
            renpy.queue_event('game_menu')
            yield 0.2
            eb2_check('Esc closes the prompt and only the prompt', not _dialog() and renpy.get_screen('preferences') is not None)
            # 8. Timing out.
            keep = _keys('dismiss')
            for w in _open_dialog('dismiss', 0): yield w
            eui_remap_capture.began -= EUI_REMAP_WAIT
            yield 0.5
            eb2_check('without a press the prompt closes by itself and says nothing changed', not _dialog() and _keys('dismiss') == keep and L('st_listen_timeout') in _said(), (_dialog(), _said()))
            eb2_take('settings-remap-timeout-en_gb')
            # 9. Unplugging.
            for w in _open_dialog('dismiss', 0): yield w
            eb2_plug(False)
            yield 0.4
            eb2_check('unplugging closes the prompt and says nothing changed', not _dialog() and _keys('dismiss') == keep and L('st_listen_unplugged') in _said(), (_dialog(), _said()))
            eb2_plug(True)
            yield 0.2
            # 10. A real conflict moves the button and says so; a shared one is left alone.
            rm = eb2_scope()['st_remapper']
            e = eui_remap_effects('dismiss', 0, 'pad_x_press', rm)
            eb2_check('X for Advance dialogue is reported as taken from Hide the interface', e['moved'] == ['hide_windows'] and not e['empty'], e)
            e = eui_remap_effects('button_select', 1, _keys('dismiss')[0], rm)
            eb2_check('Confirm and Advance dialogue may share a button', 'dismiss' not in e['moved'], e)
            e = eui_remap_effects('button_select', 1, 'pad_leftshoulder_press', rm)
            eb2_check('a button menus need for Previous page is refused with the reason', e['fixed'] == ['page_left'], e)
            yield 0.05
            # 11. An incomplete layout is a draft: the last working one stays live, and it is dropped on leaving.
            live = dict((k, list(v)) for k, v in config.pad_bindings.items())
            eui_remap_assign('screenshot', 0, 'pad_b_press', rm)
            yield 0.2
            eb2_check('taking the last Back button leaves the working layout live', live == config.pad_bindings and 'pad_b_press' in persistent.pad_bindings['cancel'] and 'pad_b_press' not in persistent.pad_bindings['screenshot'] and bool(rm.temporary_bindings), (live == config.pad_bindings, persistent.pad_bindings['cancel']))
            texts = eb2_walk()[2]
            eb2_check('the page says which action has no button', L('st_ctl_missing').format(actions=eui_remap_title('cancel')) in texts, eui_remap_missing(rm))
            eb2_take('settings-remap-incomplete-en_gb')
            eui_remap_leave(rm)
            yield 0.3
            eb2_check('leaving drops the draft and says so', not rm.temporary_bindings and any(eui_remap_title('cancel') in t for t in _said()) and 'pad_b_press' in persistent.pad_bindings['cancel'], _said())
            eui_remap_restore_all(rm)
            yield 0.2
            # 12. Double press on Use this button applies once.
            for w in _open_dialog('screenshot', 1): yield w
            yield 0.35
            eb2_pad('pad_guide_press')
            yield 0.2
            # Phase C: the focus is on Cancel first.
            eb2_pad('pad_dpright_press')
            yield 0.2
            eb2_pad('pad_a_press'); eb2_pad('pad_a_press')
            yield 0.3
            eb2_check('a double press on Confirm binding applies it once', _keys('screenshot').count('pad_guide_press') == 1 and not _dialog(), _keys('screenshot'))
            eui_remap_restore_all(rm)
        eb2_steps('remap', _remap_steps(), 'controls', 'buttons', 'screenshot')

        eui_remap_restore_all(_rm)
        eb2_check('Restore all default buttons', not [a for a in eui_remap_actions() if eui_remap_edited(a, _rm)])

        # All three slots of every action take any button that isn't refused for a reason, and nothing required is lost silently.
        _bad = []
        for _act in eui_remap_actions():
            for _key in pad_remap.RemapKey.POSSIBLE_KEYS:
                _r = pad_remap.ControllerRemap()
                _e = eui_remap_effects(_act, 2, _key, _r)
                if _e['same'] is not None or _e['fixed']:
                    continue
                eui_remap_assign(_act, 2, _key, _r)
                _got = eui_action_keysyms(_act, _r, None)
                _miss = [a for a in (_r.missing_events or [])]
                _named = [a for a in _miss if a in eui_remap_actions()]
                if _key not in _got or sorted(_named) != sorted(_e['empty']) or (_miss and not _named):
                    _bad.append((_act, _key, _got, _miss, _e))
                for _o in pad_remap.REQUIRED_EVENTS:
                    if not persistent.pad_bindings.get(_o):
                        _bad.append((_act, _key, 'saved layout lost', _o))
                pad_remap.reset_to_default(_r)
        eb2_check('every action takes every button it can, and what the prompt says is what happens', not _bad, _bad[:3])

        # Enabled and disabled commands, with and without a controller.
        eb2_check('Clear is off for the only Confirm button and says why', not eui_remap_can_clear('button_select', 0, _rm) and L('st_ctl_need_one') in eui_remap_hint('button_select', 0, _rm))
        eb2_plug(False)
        eb2_check('without a controller the page says so', L('st_ctl_no_pad') in eui_remap_hint('button_select', 0, _rm))
        def _nopad():
            _b = [b for b in eb2_walk()[0] if b[1].startswith(L('st_ctl_change'))]
            eb2_check('Change button needs a controller', _b and not _b[0][2], _b and _b[0][:3])
        eb2_capture('settings-controls-buttons-no-controller', 'controls', 'buttons', check=_nopad)
        eui_input_test_state.update(input='x', glyph=None, actions=[], lang='en_gb', pad='pad_a_press')
        eui_input_test_unplugged(0)
        eb2_check('unplugging clears the last controller press from the input test', eui_input_test_state['input'] is None)

        eui_set_hold_to_skip(True)
        _acts = [a for v in config.pad_bindings.values() for a in v]
        eb2_check('Hold to skip takes effect at once (bug #35)', 'skip' in _acts and 'stop_skipping' in _acts and 'toggle_skip' not in _acts, sorted(set(_acts)))
        eb2_check('with Hold to skip on, the action is called what it does', eui_remap_title('toggle_skip') == L('st_key_skip_hold'))
        eui_set_hold_to_skip(False)
        _acts = [a for v in config.pad_bindings.values() for a in v]
        eb2_check('Hold to skip off restores press to toggle', 'toggle_skip' in _acts and 'skip' not in _acts, sorted(set(_acts)))
        for _name in EUI_PAD_LAYOUTS:
            pref_controls_set_layout(_name)
            eb2_capture('settings-controls-buttons-icons-' + _name, 'controls', 'buttons')
        pref_controls_set_layout('generic')
        for _lang in EB2_LANGS[1:]:
            persistent.ui_lang = _lang
            _names = [eui_pad_glyph(k)[1] for k in pad_remap.RemapKey.POSSIBLE_KEYS]
            eb2_check('%s: controller button names are translated' % _lang, not [n for n in _names if 'Button' in n or 'Bumper' in n or 'Shoulder' in n] and eui_layout_label() != 'Generic', _names)
        persistent.ui_lang = 'en_gb'
        pad_remap.reset_to_default()
        eui_set_hold_to_skip(True)
        eui_restore_pad_setup()
        eb2_check('restoring the controller setup leaves the buttons alone', not persistent.hold_to_skip)

    # ---------------------------------------------------------------- the input test holds back what would leave it
    python:
        def _held_steps():
            yield 0.3
            shots = []
            keep = config.screenshot_callback
            config.screenshot_callback = lambda fn: shots.append(fn)
            import pygame_sdl2 as pygame
            eb2_post_key(pygame.K_s)
            yield 0.2
            eb2_check('the input test names Screenshot without taking one', L('st_act_screenshot') in eui_input_test_state['actions'] and not shots, (dict(eui_input_test_state), shots))
            config.screenshot_callback = keep
        eb2_steps('input-test-held-back', _held_steps(), 'controls', 'setup')
    jump _eb2_done

label _eb2_part_contrast:

    # ---------------------------------------------------------------- B2R-02: high contrast everywhere, at once
    python:
        eb2_plug(True)
        def _live_steps():
            yield 0.3
            eb2_take('contrast-normal-access')
            ink = str(style.eui_button_text.color)
            eb2_focus(L('st_high_contrast'))
            yield 0.1
            renpy.queue_event('button_select')
            yield 0.4
            eb2_check('High contrast changes the open page at once, without a restart', eui_high_contrast() and str(style.eui_button_text.color) != ink, (ink, str(style.eui_button_text.color)))
            eb2_check('focus stays on the switch', eb2_focused_name().startswith(L('st_high_contrast')), eb2_focused_name())
            eb2_take('contrast-high-access')
        eb2_steps('contrast-live', _live_steps(), 'access')
        eb2_view_set('high-contrast')
        eb2_capture('settings-display-high-contrast-focus', 'display', prepare=eb2_prepare_focus, delay=0.6)
        eb2_capture('settings-display-high-contrast-dropdown', 'display', prepare=eb2_prepare_dropdown, delay=0.8)
        renpy.hide_screen('eui_dropdown_menu')
        def _confirm_over(message):
            renpy.show_screen('confirm', message=message, yes_action=NullAction(), no_action=NullAction())
            renpy.restart_interaction()
        eb2_capture('confirm-reset-settings-high-contrast', 'display', prepare=eb2_functools.partial(_confirm_over, EUI_PROMPT_RESET_SETTINGS), delay=0.6)
        eb2_capture('toast-high-contrast', 'gameplay', prepare=eb2_functools.partial(renpy.notify, L('st_reset_done')), delay=0.8)
        _rm = pad_remap.ControllerRemap()
        def _listen_hc():
            _eui_remap_closed[0] = 0
            eui_remap_change('screenshot', 0, _rm)
        eb2_capture('settings-remap-listen-high-contrast', 'controls', 'buttons', prepare=_listen_hc, delay=0.6)
        def _check_hc():
            _eui_remap_closed[0] = 0
            eui_remap_change('screenshot', 0, _rm)
            eui_remap_captured('pad_b_press')
        eb2_capture('settings-remap-conflict-high-contrast', 'controls', 'buttons', prepare=_check_hc, delay=0.7)
        eui_remap_close()
        renpy.run(Preference('all mute', 'toggle'))
        eb2_capture('settings-audio-muted-high-contrast', 'audio')
        renpy.run(Preference('all mute', 'toggle'))
        eb2_text(1.5, 1.5)
        eb2_view_set('text-150-high-contrast')
        eb2_capture('confirm-reset-settings-text-150-high-contrast', 'display', prepare=eb2_functools.partial(_confirm_over, EUI_PROMPT_RESET_SETTINGS), delay=0.6)
        eb2_text()
        renpy.set_physical_size((1280, 720))
        eb2_view_set('high-contrast-720p', views=[('display', None), ('audio', None), ('controls', 'buttons'), ('access', None)])
        renpy.set_physical_size((1920, 1080))
        eb2_geo_report('high contrast')

        class _Item(object):
            def __init__(self, caption):
                self.caption = caption
                self.action = NullAction()
        _items = [_Item('Follow the melody'), _Item('Wait and listen a little longer'), _Item('Go back to the house')]
        def _focus_choice():
            eb2_focus_named('Wait')
    python:
        store.main_menu = False
        store.eb2_items = _items
    scene expression EUI_PREVIEW_SCENE
    python:
        for _hc in (False, True):
            pref_set_custom_high_contrast(_hc)
            for _style in ('classic', 'komic'):
                eui_set_window_style(_style)
                eb2_capture('choice-%s%s' % (_style, '-high-contrast' if _hc else ''), screen='choice', items=eb2_items, prepare=_focus_choice, delay=0.6)
        eui_set_window_style('classic')
        pref_set_custom_high_contrast(False)
        store.main_menu = True
    jump _eb2_done

label _eb2_part_reset:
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
        eb2_check('reset: Ellrijord window, animations on', pref_dialogue_window_style_key() == 'ellrijord' and not eui_reduced_motion())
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
    jump _eb2_done

label _eb2_part_persist:

    # ---------------------------------------------------------------- save non-default values; the next part reads them after a restart
    python:
        for _f, _v in (('text speed', 45), ('auto-forward time', 7), ('main volume', 0.5), ('music volume', 0.4), ('sound volume', 0.6), ('voice volume', 0.3),
                       ('font size', 1.3), ('font line spacing', 1.2), ('self voicing volume drop', 0.25)):
            renpy.run(Preference(_f, _v))
        renpy.run(Preference('font transform', 'opendyslexic'))
        persistent.pref_ambient_volume = 0.6
        _preferences.audio_when_unfocused = False
        _preferences.skip_unseen = True
        _preferences.skip_after_choices = True
        _preferences.set_mute('main', False)
        persistent.pref_dialogue_window_style = 'fantasy'
        persistent.pref_textbox_opacity = 0.55
        persistent.pref_cursor_style = 'feather'
        pref_set_custom_high_contrast(True)
        persistent.pref_menu_animations = False
        persistent.pref_last_settings_tab = 'controls'
        persistent.pref_last_controls_page = 'buttons'
        persistent.hold_to_skip = True
        persistent.controller_layout = 'nintendo'
        persistent.ui_lang = 'fr_fr'
        _r = pad_remap.ControllerRemap()
        eui_remap_assign('screenshot', 0, 'pad_guide_press', _r)
        renpy.save_persistent()
        eb2_check('values saved for the restart check', True)
    jump _eb2_done

label _eb2_part_restart:

    # ---------------------------------------------------------------- after a restart
    python:
        _p = _preferences
        _g = dict(speed=_p.text_cps, afm=_p.afm_time, main=round(_p.get_volume('main'), 2), music=round(_p.get_volume('music'), 2), sfx=round(_p.get_volume('sfx'), 2),
                  voice=round(_p.get_volume('voice'), 2), size=_p.font_size, spacing=_p.font_line_spacing, drop=_p.self_voicing_volume_drop, font=_p.font_transform,
                  ambient=pref_ambient_volume(), bg=_p.audio_when_unfocused, skip=_p.skip_unseen, after=_p.skip_after_choices, style=persistent.pref_dialogue_window_style,
                  opacity=persistent.pref_textbox_opacity, pointer=default_mouse, hc=eui_high_contrast(), tab=eui_settings_initial_tab(), sub=eui_settings_initial_controls(),
                  hold=persistent.hold_to_skip, icons=persistent.controller_layout, lang=get_ui_lang(), pad=persistent.pad_bindings['screenshot'][0])
        _w = dict(speed=45, afm=7, main=0.5, music=0.4, sfx=0.6, voice=0.3, size=1.3, spacing=1.2, drop=0.25, font='opendyslexic', ambient=0.6, bg=False, skip=True, after=True,
                  style='fantasy', opacity=0.55, pointer='feather', hc=True, tab='controls', sub='buttons', hold=True, icons='nintendo', lang='fr_fr', pad='pad_guide_press')
        for _k in _w:
            _same = _g[_k] == _w[_k] if not isinstance(_w[_k], float) else abs(_g[_k] - _w[_k]) < 0.011
            eb2_check('kept over a restart: %s' % _k, _same, (_g[_k], _w[_k]))
        eb2_check('a retired window style is kept until the player picks another', pref_dialogue_window_style_key() == 'fantasy')
        eb2_check('the live controller layout has the saved button and Hold to skip', 'screenshot' in config.pad_bindings.get('pad_guide_press', []) and any('stop_skipping' in v for v in config.pad_bindings.values()))
        eb2_capture('settings-after-restart-fr_fr', 'controls', 'buttons', delay=0.8)
        eb2_check('High contrast text colours are applied from the start', str(style.eui_text.color) != str(None) and _eui_contrast_state[0])
        # The state an older version could have saved.
        # None is only there before the first start: the game then fills it in, for a known player with Classic (test_ui_compat.py, players).
        for _old, _now in (('soft', 'komic'), ('dark_glass', 'komic'), ('bright', 'bright'), ('minimal', 'minimal'), (None, 'ellrijord')):
            persistent.pref_dialogue_window_style = _old
            eb2_check('window style saved as %r still works' % (_old,), pref_dialogue_window_style_key() == _now, pref_dialogue_window_style_key())
        persistent.pref_last_settings_tab = 'visuals'
        eb2_check('the retired Interface page opens Display', eui_settings_initial_tab() == 'display')
        for _c in ('classic', 'glow', 'star', 'paw', None):
            persistent.pref_cursor_style = _c
            apply_visual_preferences()
            eb2_check('pointer saved as %r still works' % (_c,), default_mouse in config.mouse)
    jump _eb2_done

label _eb2_part_layout:

    # ---------------------------------------------------------------- one language: every view, four text settings, two sizes
    python:
        _lang, _out = eb2_part.split(':')[1:3]
        persistent.ui_lang = _lang
        eb2_plug(True)
        for _res, _tag in ([((1920, 1080), '')] if _out == '1080p' else [((1280, 720), '-720p')]):
            renpy.set_physical_size(_res)
            for _size, _space, _kind in ((1.0, 1.0, ''), (1.5, 1.0, 'size-150-'), (1.0, 1.5, 'spacing-150-'), (1.5, 1.5, 'text-150-')):
                eb2_text(_size, _space)
                eb2_view_set(_kind + _lang + _tag, ends=True)
        renpy.set_physical_size((1920, 1080))
        eb2_geo_report(_lang + ' ' + _out)
    if _out == '720p':
        jump _eb2_done
    python:
        eb2_text(1.5, 1.5)
        def _confirm_over(message):
            renpy.show_screen('confirm', message=message, yes_action=NullAction(), no_action=NullAction())
            renpy.restart_interaction()
        def _dialog_fits(name):
            def check():
                sc = renpy.get_screen('confirm')
                frames = []
                def visit(d):
                    size = getattr(d, 'window_size', None)
                    if isinstance(d, renpy.display.layout.Window) and size:
                        frames.append(size)
                sc.visit_all(visit)
                eb2_check('%s fits the screen at the largest text' % name, max(f[1] for f in frames if f[0] > 400) <= 1080, frames)
            return check
        for _p, _n in ((EUI_PROMPT_RESET_SETTINGS, 'reset-settings'), (EUI_PROMPT_RESET_BUTTONS, 'reset-buttons'), (EUI_PROMPT_RESET_PAD_SETUP, 'reset-setup')):
            eb2_capture('confirm-%s-text-150-%s' % (_n, _lang), 'display', prepare=eb2_functools.partial(_confirm_over, _p), check=_dialog_fits('%s: %s' % (_lang, _n)), delay=0.6)
        eb2_text()
        eb2_capture('confirm-reset-settings-' + _lang, 'display', prepare=eb2_functools.partial(_confirm_over, EUI_PROMPT_RESET_SETTINGS), delay=0.6)
        _rm = pad_remap.ControllerRemap()
        def _remap_shown(keysym=None):
            _eui_remap_closed[0] = 0
            eui_remap_change('screenshot', 0, _rm)
            if keysym:
                eui_remap_captured(keysym)
        for _k, _n in ((None, 'listen'), ('pad_b_press', 'conflict')):
            for _size in (1.0, 1.5):
                eb2_text(_size, _size)
                eb2_capture('settings-remap-%s-%s%s' % (_n, 'text-150-' if _size > 1 else '', _lang), 'controls', 'buttons', prepare=eb2_functools.partial(_remap_shown, _k), delay=0.7)
        eui_remap_close()
        eb2_text()
    jump _eb2_done

label _eb2_part_fonts:

    # ---------------------------------------------------------------- OpenDyslexic (the widest font), and the other fonts
    python:
        eb2_plug(True)
        for _lang in ('en_gb', 'de_de'):
            persistent.ui_lang = _lang
            eb2_text(1.0, 1.0, 'opendyslexic')
            eb2_view_set('opendyslexic-' + _lang)
            eb2_text(1.5, 1.5, 'opendyslexic')
            eb2_view_set('text-150-opendyslexic-' + _lang)
        eb2_geo_report('OpenDyslexic')
        renpy.set_physical_size((1280, 720))
        eb2_view_set('text-150-opendyslexic-de_de-720p')
        renpy.set_physical_size((1920, 1080))
        eb2_geo_report('OpenDyslexic, German, 720p')
        persistent.ui_lang = 'en_gb'
        for _font in ('dejavusans', 'cinzel', 'water_lemon'):
            eb2_text(1.0, 1.0, _font)
            eb2_view_set(_font, ends=False, views=[('text', None)])
        eb2_geo_report('other fonts')
        eb2_text()
    jump _eb2_done

label _eb2_part_reach:

    # ---------------------------------------------------------------- every control by keyboard and by controller alone
    python:
        _lang, _kind = eb2_part.split(':')[1:3]
        persistent.ui_lang = _lang
        eb2_plug(True)
        _pages = EB2_VIEWS
        if _kind.startswith('max'):
            eb2_text(1.5, 1.5, 'opendyslexic' if _kind == 'maxod' else None)
        for _tab, _sub in _pages:
            _send = eb2_send_pad if _kind in ('normalpad', 'maxpad') else eb2_send_key
            eb2_steps('reach', eb2_reach('%s %s, %s' % (_kind, _lang, _tab + ('/' + _sub if _sub else '')), _send), _tab, _sub)
        def _keyboard_page():
            yield 0.3
            _n, vp = eb2_views()[0]
            renpy.display.focus.pending_focus_type = 'keyboard'
            eb2_focus_named(L('st_ctl_keyboard'))
            yield 0.1
            for _i in range(30):
                if vp.yadjustment.value >= vp.yadjustment.range:
                    break
                eb2_send_key('down')
                yield 0.08
            eb2_check('%s: the shortcut list scrolls to its end from the buttons above it' % eb2_part, vp.yadjustment.value >= vp.yadjustment.range - 1, (vp.yadjustment.value, vp.yadjustment.range))
            for _i in range(30):
                if vp.yadjustment.value <= 0:
                    break
                eb2_send_key('up')
                yield 0.08
            eb2_check('%s: and back to its start' % eb2_part, vp.yadjustment.value <= 1)
        eb2_steps('keyboard-page', _keyboard_page(), 'controls', 'keyboard')
        eb2_text()
    jump _eb2_done

label _eb2_part_probe:

    # The real dialogue (a say statement) and the Settings preview drawn at full size with the same name and line,
    # for Classic and KOMIC; main() compares the name and text area of each pair.
    python:
        store.main_menu = False
        store.eb2_probe_who = Character(L('st_preview_speaker'))
        _preferences.text_cps = 0
    scene expression EUI_PREVIEW_SCENE
    $ eui_set_window_style('classic')
    $ renpy.show_screen('eb2_wait', delay=0.8, shot='probe-say-classic', check=eb2_log_say)
    $ eb2_probe_who(L('st_window_preview_line'), interact=True)
    $ renpy.hide_screen('eb2_wait')
    $ eb2_capture('probe-preview-classic', screen='eb2_say_probe')
    $ eui_set_window_style('komic')
    $ renpy.show_screen('eb2_wait', delay=0.8, shot='probe-say-komic', check=eb2_log_say)
    $ eb2_probe_who(L('st_window_preview_line'), interact=True)
    $ renpy.hide_screen('eb2_wait')
    $ eb2_capture('probe-preview-komic', screen='eb2_say_probe')
    $ eui_set_window_style('classic')
    scene black
    $ store.main_menu = True

    # ---------------------------------------------------------------- the same comparison for the other states that matter
    python:
        store.main_menu = False
        store.eb2_pairs = []
    $ store.eb2_todo = [('classic', True, 1.0, 1.0), ('komic', True, 1.0, 1.0), ('classic', False, 1.5, 1.5), ('komic', False, 1.5, 1.5), ('bright', False, 1.0, 1.0), ('fantasy', False, 1.0, 1.0), ('minimal', False, 1.0, 1.0),
                        ('ellrijord', False, 1.0, 1.0), ('ellrijord', True, 1.0, 1.0), ('ellrijord', False, 1.5, 1.5)]
    scene expression EUI_PREVIEW_SCENE
label _eb2_pair:
    if eb2_todo:
        $ store.eb2_now = eb2_todo.pop(0)
        $ store.eb2_tag = '%s%s%s' % (eb2_now[0], '-high-contrast' if eb2_now[1] else '', '-text-150' if eb2_now[2] > 1 else '')
        $ pref_set_custom_high_contrast(eb2_now[1])
        $ eb2_text(eb2_now[2], eb2_now[3])
        $ persistent.pref_dialogue_window_style = eb2_now[0]
        $ renpy.show_screen('eb2_wait', delay=0.8, shot='probe-say-' + eb2_tag)
        $ eb2_probe_who(L('st_preview_line'), interact=True)
        $ renpy.hide_screen('eb2_wait')
        $ eb2_capture('probe-preview-' + eb2_tag, screen='eb2_sample_probe')
        jump _eb2_pair
    python:
        pref_set_custom_high_contrast(False)
        eb2_text()
        persistent.pref_dialogue_window_style = 'komic'
    # Real dialogue over a bright and a dark scene, at the lowest and highest opacity.
    $ store.eb2_todo = [(o, s, n, w) for w in ('komic', 'ellrijord') for o in (0.4, 1.0) for s, n in (('#f6efe2', 'bright'), ('#0b0a12', 'dark'))]
label _eb2_grounds:
    if eb2_todo:
        $ store.eb2_now = eb2_todo.pop(0)
        $ persistent.pref_textbox_opacity = eb2_now[0]
        $ persistent.pref_dialogue_window_style = eb2_now[3]
        scene expression Solid(eb2_now[1])
        $ renpy.show_screen('eb2_wait', delay=0.7, shot='say-%s-%d-on-%s' % (eb2_now[3], eb2_now[0] * 100, eb2_now[2]))
        $ eb2_probe_who(L('st_preview_line'), interact=True)
        $ renpy.hide_screen('eb2_wait')
        jump _eb2_grounds
    $ persistent.pref_textbox_opacity = 0.8
    $ eui_set_window_style('classic')
    scene black
    $ store.main_menu = True
    jump _eb2_done
'''


# The name and text area of the dialogue window: no quick buttons (right), arrow or bottom edge.
PROBE_BOX = (300, 1080 - 300, 1620, 1080 - 70)
PROBE_LIMIT = 2.5
PROBE_PAIRS = ['classic', 'komic', 'classic-high-contrast', 'komic-high-contrast', 'classic-text-150', 'komic-text-150', 'bright', 'fantasy', 'minimal',
               'ellrijord', 'ellrijord-high-contrast', 'ellrijord-text-150']


def compare_preview(shots, style):
    from PIL import Image, ImageChops, ImageStat
    real = Image.open(shots / ('probe-say-%s.png' % style)).convert('RGB').crop(PROBE_BOX)
    preview = Image.open(shots / ('probe-preview-%s.png' % style)).convert('RGB').crop(PROBE_BOX)
    diff = ImageChops.difference(real, preview)
    mean = sum(ImageStat.Stat(diff).mean) / 3
    diff.point(lambda v: min(255, v * 4)).save(shots / ('probe-diff-%s.png' % style))
    return dict(name='the %s preview matches the real dialogue window (mean difference %.2f / 255)' % (style, mean),
                ok=mean <= PROBE_LIMIT, detail='%.2f' % mean)


# Rows whose switch must end exactly where the row's hairline ends, at 100 % text: (capture, column's last pixel).
# The switches are found by their edges below the group label, so it doesn't matter whether they are on or off.
ROW_SWITCHES = [('settings-audio-en_gb', 1790, 3), ('settings-access-en_gb', 1152, 2), ('settings-display-en_gb', 1152, 1),
                ('settings-gameplay-en_gb', 1790, 2)]
PAPER = (255, 250, 244)
SWITCH = (60, 35)


def switch_boxes(image, end):
    '''The switches in the column that ends at `end`: runs of rows about one switch tall whose ink starts 60 px
    before the column's end.'''
    strip = image.crop((end - 90, 300, end + 8, 900))
    rows = []
    for y in range(strip.height):
        xs = [x for x in range(strip.width) if max(abs(a - b) for a, b in zip(strip.getpixel((x, y)), PAPER)) >= 24]
        rows.append((min(xs), max(xs)) if xs else None)
    boxes, start = [], None
    for y, r in enumerate(rows + [None]):
        if r is not None and start is None:
            start = y
        elif r is None and start is not None:
            run = rows[start:y]
            if abs((y - start) - SWITCH[1]) <= 2:
                boxes.append((end - 90 + min(a for a, b in run), end - 90 + max(b for a, b in run)))
            start = None
    return boxes


def check_row_edges(shots):
    from PIL import Image
    wrong = []
    for name, end, count in ROW_SWITCHES:
        boxes = switch_boxes(Image.open(shots / (name + '.png')).convert('RGB'), end)
        if len(boxes) != count or any(abs(b[1] - end) > 1 or abs(b[1] - b[0] + 1 - SWITCH[0]) > 1 for b in boxes):
            wrong.append((name, boxes, end, count))
    return dict(name='row switches end exactly at the right end of their rows', ok=not wrong, detail=str(wrong))


def check_size(shots, names):
    from PIL import Image
    wrong = []
    for n in names:
        size = Image.open(shots / (n + '.png')).size
        if size != ((1280, 720) if n.replace('-end', '').endswith('720p') else (1920, 1080)):
            wrong.append((n, size))
    return dict(name='every screenshot has its real output size (1920x1080 or 1280x720)', ok=not wrong, detail=str(wrong[:8]))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--sdk', type=Path)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--part', action='append', help='run only this part (can be repeated)')
    parser.add_argument('--list', action='store_true')
    args = parser.parse_args()
    if args.list:
        print('\n'.join(PARTS))
        return
    if not args.sdk or not args.output:
        parser.error('--sdk and --output are needed')
    parts = args.part or list(PARTS)
    if 'restart' in parts and 'persist' not in parts:
        parts.insert(parts.index('restart'), 'persist')
    out = args.output.resolve()
    command = Command(args.sdk)
    shots_out = out / 'screenshots'
    shots_out.mkdir(parents=True, exist_ok=True)
    report_path = out / 'report.json'
    report = json.loads(report_path.read_text(encoding='utf-8')) if report_path.exists() and args.part else {}
    if not args.part:
        for old in shots_out.glob('*.png'):
            old.unlink()
    # Sound is on, into SDL's dummy output, so audio settings behave as in the real game.
    env = dict(os.environ, PYTHONFAULTHANDLER='1', SDL_VIDEODRIVER='windows', SDL_AUDIODRIVER='dummy',
               RENPY_RENDERER='gl2', RENPY_SKIP_SPLASHSCREEN='1', RENPY_SKIP_MAIN_MENU='1')
    env.pop('RENPY_DISABLE_SOUND', None)
    failed = []
    with tempfile.TemporaryDirectory(prefix='ell-ui-b2-') as temp:
        project = Path(temp) / 'game-copy'
        snapshot(ROOT / 'game', project / 'game')
        patch_start(project, '_eb2_start')
        (project / 'game/zz_eb2_test.rpy').write_text(HARNESS, encoding='utf-8')
        for part in parts:
            began = time.time()
            if part != 'restart':
                # Ren'Py keeps a second copy of the persistent data in game/saves; a part must not see another's.
                for saved in (project / 'isolated-saves', project / 'game/saves'):
                    shutil.rmtree(saved, ignore_errors=True)
            for name in ('results.json', 'progress.txt', 'test-error.txt', 'hang-traceback.txt'):
                if (project / name).exists():
                    (project / name).unlink()
            shutil.rmtree(project / 'shots', ignore_errors=True)
            (project / 'part.txt').write_text(part)
            for old in report.get(part, {}).get('screenshots', []):
                if (shots_out / (old + '.png')).exists():
                    (shots_out / (old + '.png')).unlink()
            completed = run_game(command, project, env, 'b2', timeout=500)
            if (project / 'progress.txt').exists():
                (out / 'logs').mkdir(exist_ok=True)
                shutil.copy2(project / 'progress.txt', out / 'logs' / (part.replace(':', '-') + '.txt'))
            for shot in (project / 'shots').glob('*.png') if (project / 'shots').exists() else []:
                shutil.copy2(shot, shots_out / shot.name)
            if completed.returncode or not (project / 'results.json').exists():
                failure_details(project, 'b2')
                report[part] = dict(screenshots=[], checks=[dict(name=part + ' runs to its end', ok=False, detail='the run stopped (exit {})'.format(completed.returncode))])
            else:
                data = json.loads((project / 'results.json').read_text())
                if part == 'probe':
                    data['checks'] += [compare_preview(shots_out, style) for style in PROBE_PAIRS]
                if part in ('pages', 'audio'):
                    needed = [n for n, _e, _c in ROW_SWITCHES]
                    if part == 'pages' and all((shots_out / (n + '.png')).exists() for n in needed):
                        data['checks'].append(check_row_edges(shots_out))
                if data['screenshots']:
                    data['checks'].append(check_size(shots_out, data['screenshots']))
                report[part] = data
            checks = report[part]['checks']
            bad = [c for c in checks if not c['ok']]
            failed += [(part, c['name']) for c in bad]
            for c in bad:
                print('FAIL [{}] {}  {}'.format(part, c['name'], c['detail'][:1500]))
            print('{:<22} {:>3} of {:>3} checks passed, {:>3} screenshots, {:.0f} s'.format(
                part, len(checks) - len(bad), len(checks), len(report[part]['screenshots']), time.time() - began), flush=True)
            report_path.write_text(json.dumps(report, indent=1), encoding='utf-8')
    total = sum(len(report[p]['checks']) for p in parts)
    print('{} of {} checks passed; {} screenshots in {}'.format(
        total - len(failed), total, sum(len(report[p]['screenshots']) for p in parts), shots_out))
    if failed:
        raise SystemExit('{} check(s) failed'.format(len(failed)))
    print('All B2 checks passed.')


if __name__ == '__main__':
    tool(main)
