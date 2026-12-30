"""UI Pass 2 Phase C, Stage 5: the controller's screens, the on-screen keyboard, the start, and the way back out of every menu.

    python -B tools/test_ui_c5.py --sdk ../renpy-8.5.1-sdk --output output/ui-pass2/c5/now                     every part
    python -B tools/test_ui_c5.py --sdk ... --output ... --part work:keyboard --part fit:de_de                  only these

work:connection  A controller is unplugged and connected again: in the story, in a menu, at a game of Memory, at the lake. The game waits, and goes on where it was.
work:calibrate   The engine's whole routine with a controller that only exists in the test, up to the file it writes (in the throwaway copy). Skip, back and cancel, also with the controller alone.
work:keyboard    A name and a code typed with a controller alone; every key; shift, symbols, the cursor, Done.
work:start       Any key, any button and a click go on from the title picture. Esc, full screen and the like don't.
work:back        Bug #83: Esc and the controller's back button work while two pages still fade into each other. A double click presses nothing on the next page.
work:words       Ren'Py's own words are in the chosen language.
work:namesake    Bug #23: a player with the name of somebody in the story. That one keeps the portrait.
signs:<style>    One Auto-forward and one Skipping sign, readable and clear of the words.
reach:1          Every control of these screens is reached with the arrow keys and with a controller.
fit:<language>   Nothing leaves its card, its button or the screen in this language, at normal and at the largest text; high contrast too.
"""
from engine import tool
import test_ui_c1 as c1
import test_ui_c4 as c4

PARTS = ['work:connection', 'work:calibrate', 'work:keyboard', 'work:start', 'work:back', 'work:words', 'work:namesake', 'signs:classic', 'signs:komic', 'signs:ellrijord', 'reach:1'] + ['fit:' + code for code in c1.LANGUAGES]

HARNESS = c4.HARNESS
for _name in ('work', 'reach', 'fit'):
    HARNESS = HARNESS.replace('label _eb2_part_{}:'.format(_name), 'label _ec4_part_{}:'.format(_name), 1)

HARNESS += r'''
init 1000 python:
    EC5_LOST, EC5_AGAIN, EC5_CHOOSE, EC5_STEP, EC5_KEYS, EC5_START = 'controller_disconnected_prompt', 'controller_reconnected_prompt', '_gamepad_select', '_gamepad_control', 'onscreen_keyboard', 'intro_press_any_to_continue'
    EC5_SCREENS = (EC5_LOST, EC5_AGAIN, EC5_CHOOSE, EC5_STEP, EC5_KEYS, EC5_START)
    EC3_SCREENS = EC3_SCREENS + EC5_SCREENS
    ec5 = eb3_types.SimpleNamespace(result='nothing yet', heard=None, typed='', base='')
    store.ec5_typed = ''

    def ec5_unplug():
        """As the engine tells it: the controller is gone, then the callbacks run."""
        eb2_plug(False)
        for cb in pad_config.CONTROLLER_DISCONNECT_CALLBACKS:
            cb(0)

    def ec5_connect():
        eb2_plug(True)
        for cb in pad_config.CONTROLLER_CONNECT_CALLBACKS:
            if cb is not pad_config.choose_icon_set:
                cb(0)

    def ec5_leave(way, screen, wid):
        if way == 'mouse':
            yield from ec3_click(screen, wid, 0.6)
        else:
            {'Enter': lambda: eb4_key(13), 'Esc': lambda: eb4_key(EB4_ESC), 'A': lambda: eb2_pad('pad_a_press'), 'B': lambda: eb2_pad('pad_b_press')}[way]()
            yield 0.6

    def ec5_open():
        return bool(renpy.get_screen((EC5_LOST, EC5_AGAIN)))

    # ------------------------------------------------------------ connection
    def ec5_connection():
        yield 0.6
        config.developer = False
        eb2_plug(True)
        # In the story, with auto-forward at its fastest: the line stays, and the choice of auto-forward too.
        for way in ('Enter', 'Esc', 'A', 'B', 'mouse'):
            line = store.eb4_line
            ec5_unplug()
            yield 0.5
            eb2_check('story: the prompt opens, and its button has the focus (%s)' % way, renpy.get_screen(EC5_LOST) and ec3_focused(EC5_LOST) == 'pad_lost_ok', ec3_focused(EC5_LOST) if ec5_open() else None)
            preferences.afm_enable, preferences.afm_time = True, 1
            yield 2.0
            eb2_check('story: the game waits behind it, also with auto-forward (%s)' % way, store.eb4_line == line and ec5_open(), (line, store.eb4_line))
            preferences.afm_enable = False
            yield from ec5_leave(way, EC5_LOST, 'pad_lost_ok')
            eb2_check('story: %s goes on, at the same line and not in a menu' % way, not ec5_open() and store.eb4_line == line and not renpy.get_screen('showmenu'), (line, store.eb4_line))
            eb2_plug(True)
        # What was held down doesn't stay down.
        pe = renpy.display.controller.pad_events['dpdown'] = renpy.display.controller.PadEvent('dpdown')
        pe.state = 'press'
        ec5_unplug()
        yield 0.4
        eb2_check('a button held while the controller was unplugged is let go', pe.state is None, pe.state)
        # Connected again.
        ec5_connect()
        yield 0.5
        eb2_check('story: connected again, the prompt says so', renpy.get_screen(EC5_AGAIN) and not renpy.get_screen(EC5_LOST), None)
        yield 2.4
        eb2_check('story: and goes by itself', not ec5_open(), None)
        ec5_unplug()
        yield 0.4
        ec5_connect()
        yield 0.4
        eb2_pad('pad_a_press')
        yield 0.5
        eb2_check('story: or with a button', not ec5_open(), None)
        # A controller that is connected without one having been lost.
        eui_pad_wait.ready = 0
        ec5_connect()
        yield 0.4
        eb2_check('a controller that is connected later is only noted', not ec5_open() and L('st_pad_connected') in ec1_text('notify'), ec1_text('notify'))
        # In a menu.
        for screen, main in (('showmenu', False), ('preferences', False), ('main_menu', True)):
            store.main_menu = main
            yield ec1_open(screen, 1.0)
            ec5_unplug()
            yield 0.5
            yield eb4_key(EB4_ESC, 0.7)
            eb2_check('%s: Esc closes only the prompt' % screen, not ec5_open() and bool(renpy.get_screen(screen)), sorted(renpy.get_showing_tags('screens')))
            eb2_plug(True)
        # Back to the story: in a menu the engine counts no play time.
        store.main_menu = False
        yield ec1_open('showmenu', 1.0)
        eb4.do = Return()
        yield 1.2
        store.main_menu = False
        # Memory: the time doesn't count.
        ec4_new()
        yield ec4_run('ellrijord_memory', 1.2)
        if ec4_top() == 'ell_memory_setup':
            eb4_key(13, 0)
            yield 1.0
        g, at = ell_memory_game, ell_memory_game.elapsed
        ec5_unplug()
        yield 3.2
        yield eb4_key(13, 0.6)
        eb2_check('memory: the clock doesn\'t count the time without a controller', not ec5_open() and g is ell_memory_game and g.elapsed - at <= 2 and not g.opened, (at, g.elapsed, g.opened))
        yield 1.6
        eb2_check('memory: and it runs on', g.elapsed > at, (at, g.elapsed, g.started_runtime, renpy.get_game_runtime(), eui_pad_wait.board))
        eb2_plug(True)
        # The lake.
        ec4_new(735, 'forest_lake')
        store.ell_fishing_tutorial_seen = True
        yield ec4_run('ellrijord_fishing', 1.2)
        eb4_key(13, 0)
        yield 1.2
        lake = renpy.get_screen(EC4_LAKE).scope['lake'] if renpy.get_screen(EC4_LAKE) else None
        eb2_check('fishing: on the lake', lake is not None, ec4_top())
        if lake is not None:
            ec5_unplug()
            yield 0.4
            t = lake.model.elapsed
            yield 1.5
            eb2_check('fishing: the lake stands still', lake.model.paused and lake.model.elapsed == t and ec5_open(), (t, lake.model.elapsed))
            yield eb4_key(13, 0.6)
            eb2_check('fishing: then the pause card is open, on the way on', not ec5_open() and lake.model.paused and ec3_focused(EC4_LAKE) == 'fishing_resume', ec3_focused(EC4_LAKE))
            yield eb4_key(13, 0.8)
            eb2_check('fishing: and it goes on', not lake.model.paused and lake.model.elapsed > t, (t, lake.model.elapsed))
        eb3.goto = '_eb2_done'
        yield 0.3

    # ------------------------------------------------------------ calibration
    import pygame_sdl2 as ec5_pygame
    import os as eub_os

    class Ec5Joystick(object):
        def __init__(self, *args): pass
        def init(self): pass
        def quit(self): pass
        def get_name(self): return 'Test controller'
        def get_guid_string(self): return '0' * 32

    def ec5_patch():
        """The engine's routine gets a controller that only exists here, and writes into the throwaway copy."""
        ec5.log = []
        ec5_pygame.joystick.Joystick = ec5_pygame.controller.Controller = Ec5Joystick
        renpy.display.joystick.count = lambda: 1
        renpy.display.joystick.get = lambda i: Ec5Joystick()
        renpy.display.controller.quit = lambda i: ec5.log.append('quit')
        renpy.display.controller.start = lambda i: ec5.log.append('start')
        renpy.display.controller.load_mappings = lambda: ec5.log.append('load')
        ec5.base = config.renpy_base = eub_os.path.join(config.basedir, 'ec5-base')
        eub_os.makedirs(ec5.base, exist_ok=True)

    def ec5_hear(what):
        """A button, a stick or a direction of a controller that is not set up."""
        kind, number = what[0], what[1:]
        if kind == 'b':
            ev = ec5_pygame.event.Event(ec5_pygame.JOYBUTTONDOWN, joy=0, instance_id=0, button=int(number))
        elif kind == 'a':
            ev = ec5_pygame.event.Event(ec5_pygame.JOYAXISMOTION, joy=0, instance_id=0, axis=int(number), value=1.0)
        else:
            hat, value = number.split('.')
            ev = ec5_pygame.event.Event(ec5_pygame.JOYHATMOTION, joy=0, instance_id=0, hat=int(hat), value=int(value))
        ec5_pygame.event.post(ev)
        return 0.25

    def ec5_step():
        s = renpy.get_screen(EC5_STEP)
        return (s.scope['control'], s.scope['i'], dict(s.scope['mappings'])) if s else None

    def ec5_file():
        path = eub_os.path.join(ec5.base, 'gamecontrollerdb.txt')
        return open(path).read() if eub_os.path.exists(path) else ''

    def ec5_begin(way='keyboard'):
        store.main_menu = False
        yield ec1_open('preferences', 0.9)
        eb4.do = GamepadCalibrate()
        yield 0.9
        if ec3_focused(EC5_CHOOSE) is None:
            eb2_send_key('down')        # after the mouse, as on every screen, the first press of a direction brings the focus
            yield 0.3
        eb2_check('calibrate: the choice of the controller opens', renpy.get_screen(EC5_CHOOSE) and ec3_focused(EC5_CHOOSE) == 'pad_choose_0' and 'Test controller' in ec1_text(EC5_CHOOSE), ec1_text(EC5_CHOOSE))
        eb4_key(13, 0)
        yield 0.9
        eb2_check('calibrate: the first step asks for the lower button, by its place', bool(ec5_step()) and ec5_step()[:2] == ('a', 1) and L('cp_low') in ec1_text(EC5_STEP), (ec5_step(), ec1_text(EC5_STEP)))

    EC5_PARTS = ['b0', 'b1', 'b2', 'b3', 'b6', 'b8', 'b7', 'b9', 'b10', 'b4', 'b5', 'h0.1', 'h0.4', 'h0.8', 'h0.2', 'a0', 'a1', 'a3', 'a4', 'a2', 'a5']

    def ec5_calibrate():
        yield 0.5
        config.developer = False
        eb2_plug(True)
        ec5_patch()
        pad_config.set_controller_layout('xbox') if hasattr(pad_config, 'set_controller_layout') else None
        # Leaving at the choice, and with nothing chosen.
        for way in ('its button', 'Esc', 'controller'):
            yield ec1_open('preferences', 0.9)
            eb4.do = GamepadCalibrate()
            yield 0.9
            if way == 'its button':
                yield from ec3_click(EC5_CHOOSE, 'pad_choose_cancel', 0.8)
            elif way == 'Esc':
                yield eb4_key(EB4_ESC, 0.8)
            else:
                eb2_pad('pad_b_press')
                yield 0.8
            eb2_check('calibrate: %s leads back to Settings' % way, not renpy.get_screen(EC5_CHOOSE) and bool(renpy.get_screen('preferences')) and not store.pad_is_calibrating and not ec5.log, (sorted(renpy.get_showing_tags('screens')), ec5.log))
        # Everything, with the controller alone.
        yield from ec5_begin()
        for n, heard in enumerate(EC5_PARTS):
            step = ec5_step()
            eb2_check('calibrate: step %d asks for %s' % (n + 1, EUI_PAD_STEPS[n]), step and step[0] == EUI_PAD_STEPS[n] and step[1] == n + 1 and eui_pad_words(EUI_PAD_STEPS[n])[0] in ec1_text(EC5_STEP) and L('cp_step').format(name='Test controller', number=n + 1, total=21) in ec1_text(EC5_STEP), (step, ec1_text(EC5_STEP) if step else None))
            yield ec5_hear(heard)
            yield 0.15
        yield 0.6
        text = ec5_file()
        eb2_check('calibrate: the setup is written, with every part as it was pressed', text.count('\n') >= 1 and all('%s:%s' % (c, h) in text for c, h in zip(EUI_PAD_STEPS, EC5_PARTS)), text)
        eb2_check('calibrate: then the controller works again, back in Settings', ec5.log[-1:] == ['start'] and not config.pass_joystick_events and not store.pad_is_calibrating and bool(renpy.get_screen('preferences')), (ec5.log, config.pass_joystick_events))
        # Skip, back and cancel, each with the buttons on the screen, the keys and the controller.
        for way in ('controller', 'mouse', 'Esc'):
            before = ec5_file()
            yield from ec5_begin()
            if not ec5_step():
                eb2_check('calibrate, %s: begins' % way, False, sorted(renpy.get_showing_tags('screens')))
                continue
            ids = ec1_ids(EC5_STEP)
            sensitive = lambda i: renpy.get_widget(EC5_STEP, i).is_sensitive()
            eb2_check('calibrate, %s: at first there is nothing to skip or to go back to' % way, not sensitive('pad_step_back') and not sensitive('pad_step_skip') and sensitive('pad_step_cancel'), ids)
            for heard in ('b0', 'b1', 'b2', 'b3'):
                yield ec5_hear(heard)
            eb2_check('calibrate, %s: after four buttons the fifth' % way, ec5_step()[0] == 'back', ec5_step())
            yield ec5_hear('b3')
            eb2_check('calibrate, %s: a button that is known already is not taken twice' % way, ec5_step()[0] == 'back', ec5_step())
            if way == 'mouse':
                yield from ec3_click(EC5_STEP, 'pad_step_skip', 0.5)
            else:
                yield ec5_hear('b0')
            eb2_check('calibrate, %s: skip' % way, ec5_step()[0] == 'guide' and 'back' not in ec5_step()[2], ec5_step())
            if way == 'mouse':
                yield from ec3_click(EC5_STEP, 'pad_step_back', 0.5)
            else:
                yield ec5_hear('b1')
            eb2_check('calibrate, %s: back' % way, ec5_step()[0] == 'back', ec5_step())
            eb2_check('calibrate, %s: the way out has the focus' % way, ec3_focused(EC5_STEP) == 'pad_step_cancel' or way == 'mouse', ec3_focused(EC5_STEP))
            if way == 'mouse':
                yield from ec3_click(EC5_STEP, 'pad_step_cancel', 0.8)
            elif way == 'Esc':
                yield eb4_key(EB4_ESC, 0.8)
            else:
                yield ec5_hear('b2')
                yield 0.6
            eb2_check('calibrate, %s: cancel leaves everything as it was' % way, not ec5_step() and ec5_file() == before and not config.pass_joystick_events and not store.pad_is_calibrating and bool(renpy.get_screen('preferences')), (ec5_step(), sorted(renpy.get_showing_tags('screens'))))
        # The words follow the controller's layout.
        was, persistent.controller_layout = persistent.controller_layout, 'nintendo'
        eb2_check('calibrate: with the Nintendo layout, A is the right button', eui_pad_words('a')[0] == L('cp_right') and eui_pad_words('b')[0] == L('cp_low'), eui_pad_words('a'))
        persistent.controller_layout = was
        # A folder that can't be written to.
        config.renpy_base = eub_os.path.join(config.basedir, 'options.txt', 'nowhere')
        yield from ec5_begin()
        for heard in EC5_PARTS:
            yield ec5_hear(heard)
        yield 0.7
        eb2_check('calibrate: a folder that can\'t be written to is said, and the game goes on', L('cp_not_saved') in ec1_text('notify') and not config.pass_joystick_events and not store.pad_is_calibrating and bool(renpy.get_screen('preferences')), ec1_text('notify'))
        eb3.goto = '_eb2_done'
        yield 0.3

    # ------------------------------------------------------------ keyboard
    def ec5_show_keys(typed='', **kwargs):
        store.ec5_typed = typed
        eb4.do = ShowOnscreenInput(**dict(dict(prompt=L('name_first'), value=VariableInputValue('ec5_typed', returnable=False), length=24, exclude='{}[]', done_action=None), **kwargs))
        return 0.8

    def ec5_key_of(label):
        """The key of the on-screen keyboard with these words on it."""
        for f in renpy.display.focus.focus_list:
            if f.x is None or not isinstance(f.widget, renpy.display.behavior.Button):
                continue
            words = []
            f.widget.visit_all(lambda d: words.append(''.join(t for t in d.text if isinstance(t, str))) if isinstance(d, renpy.text.text.Text) else None)
            if ''.join(words).replace('[[', '[').replace('{{', '{') == label:
                return f
        return None

    def ec5_click(what):
        """What a click on this key does."""
        widget = ec5_key_of(what).widget if isinstance(what, str) else what
        renpy.display.screen.push_current_screen(renpy.get_screen(EC5_KEYS))
        try:
            widget.clicked()
        finally:
            renpy.display.screen.pop_current_screen()

    def ec5_to(label, press=True):
        """The directional buttons lead to a key; A presses it."""
        for _i in range(16):
            want = ec5_key_of(label)
            now = renpy.display.focus.get_focused()
            if want is None or now is want.widget:
                break
            here = eb3_rect(now) if now is not None else None
            if here is None:
                eb2_send_pad('down')
            else:
                x, y = here[0] + here[2] / 2, here[1] + here[3] / 2
                if y < want.y or y > want.y + want.h:
                    eb2_send_pad('down' if want.y > y else 'up')
                else:
                    eb2_send_pad('right' if want.x > x else 'left')
            yield 0.13
        eb2_check('keyboard: %s is reached' % label, want is not None and renpy.display.focus.get_focused() is want.widget, label)
        if press:
            eb2_pad('pad_a_press')
            yield 0.2

    def ec5_keyboard():
        yield 0.5
        config.developer = False
        eb2_plug(True)
        # Over the page for the name, where players open it.
        store.mc_first_name, store.mc_profile_done = 'Sora', False
        eb3.goto = '_eb4_name_again'
        yield 1.0
        eb2_pad('pad_dpdown_press')
        yield 0.3
        yield ec5_show_keys()
        eb2_check('keyboard: opens with q in focus', renpy.get_screen(EC5_KEYS) and ec5_key_of('q') and renpy.display.focus.get_focused() is ec5_key_of('q').widget, (sorted(renpy.get_showing_tags('screens')), pad_config.is_using_controller(), eb2_name(renpy.display.focus.get_focused()) if renpy.display.focus.get_focused() else None, ec1_text(EC5_KEYS)))
        eb2_pad('pad_lefttrigger_pos')
        yield 0.3
        eb2_check('keyboard: LT held gives capitals', ec5_key_of('Q') is not None and ec5_key_of('q') is None, (pad_config.get_event('input_shift', kind='press'), ec1_text(EC5_KEYS)))
        yield from ec5_to('M')
        pygame_up = ec5_pygame.event.Event(renpy.display.core.EVENTNAME, {'eventnames': ['pad_lefttrigger_zero'] + list(config.pad_bindings.get('pad_lefttrigger_zero', [])), 'controller': 'lefttrigger', 'up': False})
        ec5_pygame.event.post(pygame_up)
        yield 0.3
        eb2_check('keyboard: let go, small letters again', ec5_key_of('m') is not None and ec5_key_of('M') is None, None)
        for letter in 'iraf':
            yield from ec5_to(letter)
        eb2_check('keyboard: a word is typed', store.ec5_typed == 'Miraf', store.ec5_typed)
        eb2_pad('pad_x_press')
        yield 0.3
        eb2_check('keyboard: X deletes', store.ec5_typed == 'Mira', store.ec5_typed)
        eb2_pad('pad_leftshoulder_press')
        yield 0.3
        yield from ec5_to('w')
        eb2_check('keyboard: LB moves the cursor back', store.ec5_typed == 'Mirwa', store.ec5_typed)
        eb2_pad('pad_x_press')
        yield 0.3
        eb2_pad('pad_rightshoulder_press')
        yield 0.3
        eb2_pad('pad_y_press')
        yield 0.3
        yield from ec5_to('2')
        eb2_check('keyboard: RB moves it on, Y is a space', store.ec5_typed == 'Mira 2', store.ec5_typed)
        eb2_pad('pad_righttrigger_pos')
        yield 0.6
        eb2_check('keyboard: RT is done, and the text stays', not renpy.get_screen(EC5_KEYS) and store.ec5_typed == 'Mira 2', store.ec5_typed)
        # Somebody who goes over to the real keyboard.
        yield ec5_show_keys()
        for char in 'Ab':
            yield eb4_key(ord(char.lower()), 0.2, char=char)
        yield eb4_key(13, 0.6)
        eb2_check('keyboard: a real keyboard types too, and Enter is done', store.ec5_typed == 'Ab' and not renpy.get_screen(EC5_KEYS), store.ec5_typed)
        # Each key with the mouse: what is on it is what it types.
        for tab, shift in ((0, False), (0, True), (1, False)):
            yield ec5_show_keys(length=60)
            if tab:
                yield ec1_scope(EC5_KEYS, which_tab=1)
            if shift:
                yield ec1_scope(EC5_KEYS, holding_shift=True)
            yield 0.3
            labels = []
            for f in renpy.display.focus.focus_list:
                if f.x is not None and f.w and abs(f.w - 112) < 3 and isinstance(f.widget, renpy.display.behavior.Button):
                    words = []
                    f.widget.visit_all(lambda d: words.append(''.join(t for t in d.text if isinstance(t, str))) if isinstance(d, renpy.text.text.Text) else None)
                    labels.append((''.join(words).replace('[[', '[').replace('{{', '{'), f.widget))
            for label, widget in labels:
                ec5_click(widget)
            yield 0.4
            want = ''.join(l for l, _w in labels)
            eb2_check('keyboard: page %d%s, every key types what it shows' % (tab + 1, ', shift' if shift else ''), len(labels) >= 38 and all(len(l) == 1 for l, _w in labels) and store.ec5_typed == want, (want, store.ec5_typed))
            if tab:
                eb2_check('keyboard: the backslash is there once (bug #21)', want.count(chr(92)) == 1 and '|' in want, want)
            yield eb4_key(13, 0.6)
            eb2_check('keyboard: Enter is done too', not renpy.get_screen(EC5_KEYS), None)
        # Buttons at the bottom, with the mouse.
        yield ec5_show_keys('ab')
        for label, want in ((L('kb_space'), 'ab '), (L('kb_delete'), 'ab')):
            ec5_click(label)
            yield 0.3
            eb2_check('keyboard: %s works' % label, store.ec5_typed == want, store.ec5_typed)
        ec5_click('@#:')
        yield 0.3
        eb2_check('keyboard: the symbols open', ec5_key_of('#') is not None and ec5_key_of('abc') is not None, None)
        ec5_click('abc')
        yield 0.3
        ec5_click(L('kb_shift'))
        yield 0.3
        eb2_check('keyboard: Shift can be switched on', ec5_key_of('Q') is not None, None)
        ec5_click(L('kb_done'))
        yield 0.6
        eb2_check('keyboard: Done closes it', not renpy.get_screen(EC5_KEYS), None)
        # A length, and letters that aren't allowed.
        yield ec5_show_keys(length=3)
        for letter in 'qwer':
            ec5_click(letter)
            yield 0.15
        eb2_check('keyboard: no longer than allowed', store.ec5_typed == 'qwe', store.ec5_typed)
        yield eb4_key(13, 0.6)
        yield ec5_show_keys(allow='abc123')
        eb2_check('keyboard: letters that aren\'t allowed are not offered', ec5_key_of('a') is not None and ec5_key_of('q') is None, None)
        yield eb4_key(13, 0.6)
        # The two places in the game that open it.
        for screen, wid, field in (('secret_codes', 'sv_keyboard', 'sv_field'),):
            store.main_menu = True
            eb2_plug(True)
            yield ec1_open(screen, 1.0)
            yield from eb4_press_id(screen, wid, 0.8)
            eb2_check('keyboard: %s opens it, with its heading' % screen, renpy.get_screen(EC5_KEYS) and L(field) in ec1_text(EC5_KEYS), ec1_text(EC5_KEYS))
            for letter in 'star':
                if ec5_key_of(letter):
                    ec5_click(letter)
                yield 0.15
            eb2_pad('pad_righttrigger_pos')
            yield 0.6
            eb2_check('keyboard: and gets what was typed', renpy.get_screen(screen).scope['secret_code_input'] == 'star' and not renpy.get_screen(EC5_KEYS), renpy.get_screen(screen).scope['secret_code_input'])
        eb3.goto = '_eb2_done'
        yield 0.3

    # ------------------------------------------------------------ start
    def ec5_start():
        yield 0.5
        config.developer = False
        pg = ec5_pygame
        def go():
            ec5.result = 'nothing yet'
            eb3.goto = '_ec5_run'
            return 0.7
        def key(k, mod=0):
            return lambda: eb4_key(k, 0, mod=mod)
        ways = [('Return', key(13)), ('Space', key(32)), ('a letter', key(pg.K_k)), ('a number', key(pg.K_7)), ('Tab', key(9)), ('an arrow', key(pg.K_LEFT)), ('Backspace', key(8)), ('F5', key(pg.K_F5)),
                ('controller A', lambda: eb2_pad('pad_a_press')), ('controller B', lambda: eb2_pad('pad_b_press')), ('controller Y', lambda: eb2_pad('pad_y_press')), ('a directional button', lambda: eb2_pad('pad_dpup_press')),
                ('a trigger', lambda: eb2_pad('pad_righttrigger_pos')), ('a stick', lambda: eb2_pad('pad_leftx_pos'))]
        for name, press in ways:
            yield go()
            if name == 'Return':
                eb2_check('start: the picture says how to go on', renpy.get_screen(EC5_START) and L('start_any') in ec1_text(EC5_START), ec1_text(EC5_START))
                yield 1.0
                eb2_check('start: it waits', ec5.result == 'nothing yet', ec5.result)
            press()
            yield 0.5
            eb2_check('start: %s goes on' % name, ec5.result != 'nothing yet' and not renpy.get_screen(EC5_START), ec5.result)
        yield go()
        for k in ('move', 'down', 'up'):
            eb3_mouse(k, 600, 500)
        yield 0.5
        eb2_check('start: a click goes on', ec5.result != 'nothing yet', ec5.result)
        yield go()
        for name, press in (('Shift', key(pg.K_LSHIFT, pg.KMOD_LSHIFT)), ('Ctrl', key(pg.K_LCTRL, pg.KMOD_LCTRL)), ('Alt', key(pg.K_LALT, pg.KMOD_LALT)), ('Caps Lock', key(pg.K_CAPSLOCK))):
            press()
            yield 0.4
            eb2_check('start: %s alone doesn\'t go on' % name, ec5.result == 'nothing yet' and renpy.get_screen(EC5_START), ec5.result)
        for name in ('toggle_fullscreen', 'screenshot', 'self_voicing', 'game_menu'):
            keys = [k for k in config.keymap[name] if k.startswith(('K_', 'noshift_K', 'shift_K')) or len(k) == 1]
            ev = [pg.event.Event(pg.KEYDOWN, key=getattr(pg, 'K_' + k.split('K_')[-1]) if 'K_' in k else ord(k), mod=0, unicode='', scancode=0, repeat=False) for k in keys[:1]]
            eb2_check('start: %s isn\'t taken for "any button"' % name, bool(ev) and EuiAnyButton().event(ev[0], 0, 0, 0) is None, keys)
        yield eb4_key(EB4_ESC, 0.9)
        eb2_check('start: Esc opens the pause menu, as elsewhere', bool(renpy.get_screen('showmenu')), sorted(renpy.get_showing_tags('screens')))
        yield eb4_key(EB4_ESC, 0.9)
        eb2_check('start: and leads back to the picture', ec5.result == 'nothing yet' and bool(renpy.get_screen(EC5_START)), ec5.result)
        yield eb4_key(13, 0.5)
        eb3.goto = '_eb2_done'
        yield 0.3

    # ------------------------------------------------------------ Ren'Py's own words, and the Auto-forward and Skipping signs
    import re as ec5_re

    def ec5_words():
        yield 0.5
        config.developer = False
        before = persistent.ui_lang
        def fields(text):
            return sorted(ec5_re.findall(r'%s|\[[^\]]*\]|\{[^}]*\}', text))
        eb2_check('words: every message has all its fields in every language', all(fields(w) == fields(row[0]) for row in EUI_ENGINE_TEXT for w in row), [row[0] for row in EUI_ENGINE_TEXT if any(fields(w) != fields(row[0]) for w in row)])
        eb2_check('words: every message is there once, in five languages', len(set(r[0] for r in EUI_ENGINE_TEXT)) == len(EUI_ENGINE_TEXT) and all(len(r) == 5 and all(r) for r in EUI_ENGINE_TEXT))
        for lang in EUI_ENGINE_LANGS + ('en_gb', 'fr_fr', 'en_gb'):
            persistent.ui_lang = lang
            renpy.restart_interaction()
            yield 0.4
            column = EUI_ENGINE_LANGS.index(lang) + 1 if lang in EUI_ENGINE_LANGS else 0
            bad = [(row[0], renpy.translate_string(row[0])) for row in EUI_ENGINE_TEXT if renpy.translate_string(row[0]) != row[column]]
            eb2_check('words: Ren\'Py speaks ' + lang, not bad, bad)
            renpy.show_screen('_accessibility')
            yield 0.4
            text = ' '.join(eb4_words('_accessibility'))
            eb2_check('words: the accessibility menu too (%s)' % lang, all(r[column] in text for r in EUI_ENGINE_TEXT if r[0] in ('Self-Voicing and Audio', 'Mono Audio', 'Voice Volume')), text[:300])
            renpy.hide_screen('_accessibility')
        persistent.ui_lang = before
        eb3.goto = '_eb2_done'
        yield 0.3

    def ec5_namesake():
        """Bug #23: the player has the name of somebody in the story. That one keeps the portrait, and only the player's own lines look like the player's."""
        for name in ('Aria', 'Mirae'):
            store.mc_first_name = name
            for style in ('classic', 'komic', 'ellrijord'):
                persistent.pref_dialogue_window_style = style
                seen = {}
                for who in ('aria', 'mc', 'aria'):
                    eb3.goto = '_ec5_line_' + who
                    yield 0.5
                    shown = 'Aria' if who == 'aria' else name
                    seen.setdefault(who, []).append((eui_is_player(shown), pref_dialogue_speaker_portrait(shown) is not None, eb4_said()))
                eb2_check('namesake: %s, %s: Aria keeps her portrait, the player has none' % (name, style),
                          [s[:2] for s in seen['aria']] == [(False, True)] * 2 and [s[:2] for s in seen['mc']] == [(True, False)]
                          and all('lanterns' in s[2] for s in seen['aria']) and 'coming' in seen['mc'][0][2], seen)
        eb3.goto = '_eb2_done'
        yield 0.1

    def ec5_signs(style):
        yield 0.5
        config.developer = False
        before = persistent.ui_lang
        # While the story skips there is one sign, not two.
        eb3_look('100', style, False)
        yield eb3_say('long')
        signs = []
        def count():
            # The lines go by without time for a step of the test, so this looks before each one.
            if config.skipping:
                signs.append(sum(' '.join(eb4_words(s)).count(L('qm_skipping')) for s in ('quick_menu', 'skip_indicator') if renpy.get_screen(s)))
                if len(signs) > 12:
                    config.skipping = None
        config.interact_callbacks.append(count)
        config.allow_skipping = _preferences.skip_unseen = True
        eb3.goto = '_ec5_skip'
        yield 1.5
        config.interact_callbacks.remove(count)
        config.skipping = None
        eb2_check('signs: one Skipping sign while the story skips', len(signs) > 4 and max(signs[2:]) == 1, signs)
        # The signs are shown here by hand; the game would take them away again, as it neither reads nor skips by itself now.
        config.overlay_functions[:] = [f for f in config.overlay_functions if f not in (auto_indicator, _skip_indicator)]
        for lang in ('en_gb',) + EUI_ENGINE_LANGS:
            persistent.ui_lang = lang
            bad, drawn = [], []
            for size in ('100', '150', 'max'):
                for hc in (False, True):
                    eb3_look(size, style, hc)
                    for line in ('short', 'long', 'extreme'):
                        yield eb3_say(line, wait=0.2)
                        words = eb3_rect(renpy.get_widget('say', 'what_view')) or eb3_rect(renpy.get_widget('say', 'what'))
                        for kind, key in (('auto', 'qm_auto'), ('skip', 'qm_skipping')):
                            renpy.show_screen(kind + '_indicator')
                            renpy.restart_interaction()
                            yield 0.12
                            box = eb3_rect(renpy.get_widget(kind + '_indicator', kind + '_sign'))
                            text = ' '.join(eb4_words(kind + '_indicator'))
                            hit = [b[1] for b in eb3_quick() if box and eb3_overlap(box, b[3])]
                            drawn.append(box)
                            if not box or box[0] < 900 or box[0] + box[2] > 1920 or box[1] < 0 or text != L(key) or hit or not words or eb3_overlap(box, words):
                                bad.append((size, hc, line, kind, box, words, text, hit))
                            renpy.hide_screen(kind + '_indicator')
                    if lang != 'de_de':
                        break
            eb2_check('signs: %s, %s: on the screen, in the language, clear of the words and buttons' % (lang, style), drawn and not bad, bad[:4])
        eb3_look('100', 'classic', False)
        persistent.ui_lang = before
        eb3.goto = '_eb2_done'
        yield 0.3

    # ------------------------------------------------------------ back (bug #83)
    def ec5_back():
        yield 0.5
        config.developer = False
        ec4_new()
        preferences.transitions = 2
        eb2_check('back: the menus still fade', config.intra_transition is not None and not renpy.game.less_updates, config.intra_transition)
        def back(way):
            if way == 'Esc':
                eb4_key(EB4_ESC, 0)
            else:
                eb2_pad('pad_b_press')
        def on():
            return sorted(renpy.get_showing_tags('screens'))
        # From a page to the one before, while it is still fading in.
        for parent, pages, main in (('extra_menu', ['extra_image_gallery', 'achievement_gallery', 'extra_dlc_menu', 'secret_codes', 'extra_credits_board', 'music_room3'], True),
                                    ('main_menu', ['extra_menu', 'news_updates', 'preferences', 'load'], True), ('news_updates', ['roadmap_updates_detail'], True)):
            for page in pages:
                for way in ('Esc', 'B'):
                    store.main_menu = main
                    yield ec1_open(parent, 1.0)
                    args = dict(mr=music_room) if page == 'music_room3' else dict(back='extra_menu') if page == 'extra_credits_board' else {}
                    yield ec1_open(page, 0.12, **args)
                    fading = renpy.display.interface.ongoing_transition.get(None) is not None
                    here = bool(renpy.get_screen(page))
                    back(way)
                    yield 0.3
                    eb2_check('back: %s leaves %s while it still fades in' % (way, page), here and fading and not renpy.get_screen(page), (here, fading, on()))
                    yield 0.6
                    eb2_check('back: and only one page back (%s, %s)' % (page, way), bool(renpy.get_screen('main_menu' if page in ('preferences', 'load', 'extra_menu', 'news_updates') else parent)), on())
        # The pause menu: opened and closed at once.
        store.main_menu = False
        yield ec1_open('showmenu', 1.0)
        eb4.do = Return()
        yield 1.2
        store.main_menu = False
        eb2_check('back: the story is on', not renpy.context()._menu, on())
        for way in ('Esc', 'B'):
            line = store.eb4_line
            eb4_key(EB4_ESC, 0)
            yield 0.15
            opened = bool(renpy.get_screen('showmenu'))
            back(way)
            yield 0.35
            eb2_check('back: %s closes the pause menu while it still fades in' % way, opened and not renpy.get_screen('showmenu'), (opened, on()))
            closed = on()
            yield 0.8
            eb2_check('back: and the story is where it was', store.eb4_line == line and not renpy.context()._menu, (line, store.eb4_line, renpy.context()._menu, store.main_menu, closed, on()))
        # Only one step per press, and nothing else gets through.
        yield ec1_open('showmenu', 1.0)
        eb4.do = ShowMenu('preferences')
        yield 0.12
        eb4_key(13, 0)
        yield 0.2
        eb2_check('back: Enter still waits for the page', bool(renpy.get_screen('preferences')) and not renpy.get_screen('confirm'), on())
        yield 0.8
        store.main_menu = True
        yield ec1_open('main_menu', 1.0)
        ids = [i for i in ec1_ids('main_menu') if renpy.get_widget('main_menu', i) is not None and isinstance(renpy.get_widget('main_menu', i), renpy.display.behavior.Button)]
        for wid in [i for i in ids if any(w in i for w in ('extra', 'news', 'settings', 'preferences', 'load'))]:
            yield ec1_open('main_menu', 1.0)
            r = eb3_rect(renpy.get_widget('main_menu', wid))
            for _double in range(2):
                for k in ('move', 'down', 'up'):
                    eb3_mouse(k, r[0] + r[2] / 2.0, r[1] + r[3] / 2.0)
                yield 0.12
            yield 0.9
            pages = [s for s in ('extra_menu', 'news_updates', 'preferences', 'load') if renpy.get_screen(s)]
            eb2_check('back: a double click on %s opens its page and presses nothing on it' % wid, len(pages) == 1 and not renpy.get_screen('confirm'), on())
        store.main_menu = False
        eb3.goto = '_eb2_done'
        yield 0.3

    # ------------------------------------------------------------ reach and fit
    EC5_PADS = [(0, 'Example controller'), (1, 'A second controller with a rather long name'), (2, 'Third'), (3, 'Fourth'), (4, 'Fifth'), (5, 'Sixth')]

    def ec5_mapped(n):
        return {c: EC5_PARTS[k] for k, c in enumerate(EUI_PAD_STEPS[:n])}

    def ec5_reach():
        yield 0.4
        config.developer = False
        for size in ('100', 'max'):
            eb3_look(size)
            for screen, args in ((EC5_CHOOSE, dict(joysticks=EC5_PADS)), (EC5_KEYS, dict(prompt=L('name_first'), done_action=NullAction()))):
                eb2_plug(True)
                yield ec1_open(screen, 0.9, **args)
                for way, send in (('keys', eb2_send_key), ('controller', eb2_send_pad)):
                    if screen == EC5_KEYS and way == 'keys':
                        continue        # with a real keyboard, letters and arrows go to the field
                    yield from ec1_walk('%s, text %s, %s' % (screen, size, way), screen, EuiScrollKeys(screen, ['pad_choose_list']) if screen == EC5_CHOOSE else None, send)
        eb3.goto = '_eb2_done'
        yield 0.3

    # The step has a parameter called name, which ShowMenu can't pass on.
    ec5_open_menu = ec1_open
    def ec1_open(screen, wait=0.7, **kwargs):
        if screen == EC5_STEP:
            for s in EC3_SCREENS:
                renpy.hide_screen(s)
            eb4.do = Function(lambda: renpy.show_screen(EC5_STEP, 'Example controller with a long name', _transient=True, **kwargs))
            return wait
        return ec5_open_menu(screen, wait, **kwargs)

    def ec5_views():
        store.quick_menu = False
        yield 'lost', EC5_LOST, {}, {}
        yield 'again', EC5_AGAIN, {}, {}
        yield 'choose', EC5_CHOOSE, dict(joysticks=EC5_PADS[:2]), {}
        yield 'choose-many', EC5_CHOOSE, dict(joysticks=EC5_PADS), {}
        yield 'choose-none', EC5_CHOOSE, dict(joysticks=[]), {}
        for n, c in enumerate(EUI_PAD_STEPS):
            yield 'step-%02d' % (n + 1), EC5_STEP, dict(control=c, kind='button' if n < 15 else 'axis', mappings=ec5_mapped(n), back='back' if n else None, i=n + 1, total=21), {}
        renpy.hide_screen(EC5_STEP)
        store.ec5_typed = 'W' * 50
        for name, scope in (('letters', {}), ('shift', dict(holding_shift=True)), ('symbols', dict(which_tab=1))):
            yield 'keys-' + name, EC5_KEYS, dict(prompt=L('name_first') if name == 'letters' else L('sv_field'), value=VariableInputValue('ec5_typed', returnable=False), done_action=NullAction()), scope
        yield 'start', EC5_START, {}, {}

    def ec5_close_up(look, bad):
        eb2_check('any button: the words are in the language%s' % look, bool(L('start_any')), L('start_any'))
        yield 0.1

label _ec5_run:
    $ renpy.set_return_stack([])
    scene eb3_scene
    call screen intro_press_any_to_continue
    $ ec5.result = _return
    jump _eb4_talk

label _eb2_part_work:
    python:
        store.main_menu = False
        store.mc_first_name = 'Mirae'
        eb3_start({'connection': ec5_connection, 'calibrate': ec5_calibrate, 'keyboard': ec5_keyboard, 'start': ec5_start, 'back': ec5_back, 'words': ec5_words, 'namesake': ec5_namesake}[eb2_part.split(':')[1]]())
    jump _eb4_talk

label _ec5_line_aria:
    $ renpy.set_return_stack([])
    $ day1_ensure_characters()
    scene eb3_scene
    aria "The lanterns are lit again."
    jump _ec5_line_aria

label _ec5_line_mc:
    $ renpy.set_return_stack([])
    $ day1_ensure_characters()
    scene eb3_scene
    mc "I'm coming."
    jump _ec5_line_mc

label _ec5_skip:
    $ config.skipping = 'slow'
    jump _eb3_talk

label _eb2_part_signs:
    python:
        store.main_menu = False
        eb3.line, eb3.who, eb3.back, eb3.items = '...', None, 'scene', None
        eb3_start(ec5_signs(eb2_part.split(':')[1]))
    jump _eb3_talk

label _eb2_part_reach:
    python:
        store.main_menu = False
        eb3_start(ec5_reach())
    jump _eb4_talk

label _eb2_part_fit:
    python:
        store.main_menu = False
        eb3_start(ec1_fit(eb2_part.split(':')[1], ec5_views, ec5_close_up, ('cp_', 'kb_', 'start_'), 35))
    jump _eb4_talk
'''


if __name__ == '__main__':
    tool(lambda: c1.main(HARNESS, PARTS, 'c5', 'Stage 5', __doc__))
