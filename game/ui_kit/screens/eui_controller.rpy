## Ellrijord UI kit (UI Pass 2, Phase C, Stage 5): the controller's own screens, the on-screen keyboard and the start.
##
##   controller_disconnected_prompt, controller_reconnected_prompt   opened by controller_support/controller_callbacks.rpy
##   _gamepad_select, _gamepad_control   Settings > Controls > Calibrate; the engine opens them (common/00gamepad.rpy)
##   onscreen_keyboard                   opened by ShowOnscreenInput and by renpy.input while a controller is used
##   intro_press_any_to_continue         after the opening film
##
## They keep their old names, parameters and results. The old versions end in _legacy.

init python:
    import types as _eui_pad_types
    import time as _eui_pad_time
    import pygame_sdl2 as _eui_pad_pygame

    # board: (the game of Memory, the time on its clock) when a controller was unplugged. go_on: that clock may run again.
    # ready: when the game was first shown.
    eui_pad_wait = _eui_pad_types.SimpleNamespace(board=None, go_on=False, ready=None)

    def eui_pad_lost():
        """A controller was unplugged. Dialogue, auto-forward and skipping wait behind the prompt by themselves. The clock of Memory
        and the lake don't, so they are told."""
        if not renpy.get_screen(("controller_disconnected_prompt", "controller_reconnected_prompt")):
            board = renpy.get_screen("ellrijord_memory_screen")
            board = board.scope["game"] if board is not None else None
            eui_pad_wait.board = (board, renpy.get_game_runtime() - board.started_runtime) if board is not None and not board.complete else None
            eui_pad_wait.go_on = False
        # What was held down when it was unplugged would be repeated for ever.
        if not renpy_controllers:
            for held in renpy.display.controller.pad_events.values():
                held.state = None
        lake = renpy.get_screen("ell_fishing_play")
        if lake is not None and not lake.scope["lake"].model.paused:
            lake.scope["lake"].set_pause(True)
            lake.scope["overlay"] = "pause"
        renpy.show_screen("controller_disconnected_prompt")

    def eui_pad_go_on():
        """The prompt closes. The time it was open doesn't count for the board of Memory."""
        renpy.hide_screen("controller_disconnected_prompt")
        renpy.hide_screen("controller_reconnected_prompt")
        eui_pad_wait.go_on = True
        if renpy.get_screen("ell_fishing_play"):
            eui_fish_focus("pause")
        renpy.restart_interaction()

    def eui_pad_found():
        """A controller was connected: after the prompt, the other prompt. Else a short note, but not for one that was there from the start."""
        if renpy.get_screen("controller_disconnected_prompt"):
            renpy.show_screen("controller_reconnected_prompt")
            # The button of the other prompt had the focus, and it is gone.
            renpy.set_focus("controller_reconnected_prompt", "pad_again_ok")
        elif eui_pad_wait.ready is not None and _eui_pad_time.time() - eui_pad_wait.ready > 5:
            renpy.notify(L("st_pad_connected"))

    def _eui_pad_each_time():
        if eui_pad_wait.ready is None:
            eui_pad_wait.ready = _eui_pad_time.time()
        if eui_pad_wait.go_on and eui_pad_wait.board:
            # Here, and not when the prompt closes: the engine adds up its play time only between two interactions.
            board, clock = eui_pad_wait.board
            board.started_runtime = renpy.get_game_runtime() - clock
            eui_pad_wait.board = None
            eui_pad_wait.go_on = False

    config.interact_callbacks.append(_eui_pad_each_time)

    # The four buttons on the right by where they are: what is written on them depends on the controller.
    EUI_PAD_PLACES = dict(a="low", b="right", x="left", y="high")
    EUI_PAD_PLACES_NINTENDO = dict(a="right", b="low", x="high", y="left")
    # In the order in which the engine asks for them.
    EUI_PAD_STEPS = ("a", "b", "x", "y", "back", "guide", "start", "leftstick", "rightstick", "leftshoulder", "rightshoulder",
                     "dpup", "dpdown", "dpleft", "dpright", "leftx", "lefty", "rightx", "righty", "lefttrigger", "righttrigger")

    def eui_pad_sign(control):
        """(image or None, name) of a part of the controller, in the chosen button style."""
        if control in ("leftx", "lefty", "rightx", "righty"):
            stick = control[:-1] + "_stick"
            return ("pad_" + stick if renpy.has_image("pad_" + stick) else None), L("st_pad_stick_" + control[:-1])
        return eui_pad_glyph("pad_" + control + ("_pos" if control.endswith("trigger") else "_press"))

    def eui_pad_words(control):
        """(what to do, more about it) for a step of the calibration."""
        name = eui_pad_sign(control)[1]
        if control in EUI_PAD_PLACES:
            places = EUI_PAD_PLACES_NINTENDO if persistent.controller_layout == "nintendo" else EUI_PAD_PLACES
            return L("cp_" + places[control]), L("cp_face").format(button=name)
        if control in ("back", "guide", "start", "leftshoulder", "rightshoulder", "lefttrigger", "righttrigger"):
            return L("cp_press").format(button=name), L("cp_missing")
        return L("cp_" + control), L("cp_missing")

    class EuiPadWatcher(renpy.Displayable):
        """Hears the controller that is being set up and gives the engine its answer. As the engine's own (_gamepad.EventWatcher),
        with one thing more: X cancels once it is known, as the old screen said. Without that a controller alone couldn't."""

        def __init__(self, mappings, back, **properties):
            super(EuiPadWatcher, self).__init__(**properties)
            self.mappings, self.back = mappings, back

        def render(self, width, height, st, at):
            return renpy.Render(0, 0)

        def event(self, ev, x, y, st):
            pg = _eui_pad_pygame
            if ev.type == pg.JOYBUTTONDOWN:
                heard = "b{}".format(ev.button)
            elif ev.type == pg.JOYAXISMOTION and abs(ev.value) > 0.6:
                heard = "a{}".format(ev.axis)
            elif ev.type == pg.JOYHATMOTION and ev.value != 0:
                heard = "h{}.{}".format(ev.hat, ev.value)
            else:
                return None
            known = self.mappings
            if heard not in known.values():
                return heard
            if len(known) >= 3:
                if heard == known.get("a"):
                    return "skip"
                if heard == known.get("b") and self.back:
                    return self.back
                if heard == known.get("x"):
                    return "cancel"
            return None

    class EuiAnyButton(renpy.Displayable):
        """Ends the interaction with any key, any button of a controller, or a click. Esc, the keys for the whole game (full screen, screenshot,
        self-voicing and so on) and keys that only change others keep their meaning."""

        KEEP = ("game_menu", "toggle_fullscreen", "screenshot", "self_voicing", "clipboard_voicing", "debug_voicing", "accessibility", "choose_renderer",
                "progress_screen", "quit", "iconify", "help", "rollback", "rollforward", "console", "developer", "reload_game", "inspector",
                "full_inspector", "launch_editor", "director", "performance", "image_load_log", "profile_once")

        def render(self, width, height, st, at):
            return renpy.Render(0, 0)

        def event(self, ev, x, y, st):
            pg = _eui_pad_pygame
            if ev.type == pg.KEYDOWN:
                if getattr(ev, "repeat", False) or ev.mod & (pg.KMOD_ALT | pg.KMOD_CTRL | pg.KMOD_META):
                    return None
                if ev.key in (pg.K_LSHIFT, pg.K_RSHIFT, pg.K_LCTRL, pg.K_RCTRL, pg.K_LALT, pg.K_RALT, pg.K_LMETA, pg.K_RMETA, pg.K_CAPSLOCK, pg.K_NUMLOCKCLEAR, pg.K_PRINTSCREEN, pg.K_MODE):
                    return None
            elif ev.type == pg.MOUSEBUTTONUP:
                if ev.button not in (1, 2):
                    return None         # the right button opens the menu, the wheel turns
                return True
            elif ev.type == renpy.display.core.EVENTNAME:
                if ev.up or not any(n.startswith("pad_") and n.endswith(("_press", "_pos", "_neg")) for n in ev.eventnames):
                    return None
            else:
                return None
            if any(n in config.keymap and renpy.map_event(ev, n) for n in self.KEEP):
                return None
            return True

    def eui_kb_text(value):
        """What the field of the on-screen keyboard holds, to choose a size at which it fits."""
        try:
            if value is not None:
                return str(value.get_text() or "")
            field = renpy.get_widget("onscreen_keyboard", "tinput")
            return str(field.content or "") if field is not None else ""
        except Exception:
            return ""

    def eui_kb_sign(event):
        """The sign of the controller's button for an action of the on-screen keyboard."""
        found = pad_config.get_icons(event, "small")
        return found[0] if found else None

define EUI_KB_KEY = (112, 72)

## ---------------------------------------------------------------- connection

screen controller_disconnected_prompt():
    zorder 300
    tag controller_connection
    modal True
    add EuiContrast(Solid("#1c1428b8"), Solid("#120c1ce0")) at eui_backdrop_fade
    use eui_pad_prompt("controller", L("cp_lost"), L("cp_lost_body"), L("pp_continue"), Function(eui_pad_go_on), "pad_lost_ok")
    key "game_menu" action Function(eui_pad_go_on)
    key pad_config.get_event("cancel") action Function(eui_pad_go_on)

screen controller_reconnected_prompt():
    zorder 300
    tag controller_connection
    modal True
    add EuiContrast(Solid("#1c1428b8"), Solid("#120c1ce0"))
    use eui_pad_prompt("check", L("cp_again"), L("cp_again_body"), L("pp_continue"), Function(eui_pad_go_on), "pad_again_ok", fill=EUI_BADGE_MINT, color=EUI_GREEN_TEXT, pop=False)
    # It closes by itself, but not while a screen reader reads it.
    if not _preferences.self_voicing:
        timer 2.0 action Function(eui_pad_go_on) modal False
    key "game_menu" action Function(eui_pad_go_on)
    key pad_config.get_event("cancel") action Function(eui_pad_go_on)

screen eui_pad_prompt(sign, title, words, label, action, button_id, fill=EUI_BADGE_ROSE, color=EUI_ROSE_DEEP, pop=True):
    $ _large = _preferences.font_size > 1.2
    $ _w = 1240 if _large else 960
    $ _in = _w - 2 * 62
    frame:
        background eui_frame("stitched_shadow")
        align (0.5, 0.5)
        xsize _w
        padding (62, (28 if _large else 42), 62, (32 if _large else 46))
        if pop:
            at eui_pop_in
        vbox:
            xfill True
            use eui_top_badge(sign, fill, color, size=(64 if _large else 80))
            null height (4 if _large else 12)
            text title style "eui_title_text" size eui_word_size(title, "eui_title_text", eui_title_size(EUI_SIZE_TITLE), _in) xalign 0.5 text_align 0.5
            null height max(4, 14 - eui_line_extra(EUI_SIZE_TITLE))
            text words style "eui_muted_text" size EUI_SIZE_PROMPT xalign 0.5 text_align 0.5
            null height max(16, 38 - eui_line_extra(EUI_SIZE_PROMPT))
            hbox:
                xalign 0.5
                use eui_button(label, action, kind="soft", size="prompt", xsize=eui_pill_width(label, "prompt", 320), default_focus=True, alt=eui_spoken(title, words) + " " + label, button_id=button_id)

## ---------------------------------------------------------------- calibration

## Each of these is opened in a context of its own, with nothing behind it.
screen eui_pad_stage():
    use eui_backdrop()
    add EuiContrast(Solid("#1c142866"), Solid("#120c1ce0"))

screen _gamepad_select(joysticks):
    modal True
    zorder 210
    $ _large = _preferences.font_size > 1.2
    $ _w = 1240 if _large else 1018
    $ _in = _w - 2 * 62
    $ _title = L("cp_choose") if joysticks else L("cp_none")
    $ _words = L("cp_choose_body") if joysticks else L("cp_none_body")
    $ _row = int(76 * max(1.0, _preferences.font_size))
    default _adj = ui.adjustment()
    use eui_pad_stage()
    frame:
        background eui_frame("stitched_shadow")
        align (0.5, 0.5)
        xsize _w
        padding (62, (28 if _large else 42), 62, (32 if _large else 46))
        vbox:
            xfill True
            use eui_top_badge("controller", size=(64 if _large else 80))
            null height (4 if _large else 12)
            text _title style "eui_title_text" size eui_word_size(_title, "eui_title_text", eui_title_size(EUI_SIZE_TITLE), _in) xalign 0.5 text_align 0.5
            null height max(4, 14 - eui_line_extra(EUI_SIZE_TITLE))
            text _words style "eui_muted_text" size EUI_SIZE_PROMPT xalign 0.5 text_align 0.5
            null height max(16, 30 - eui_line_extra(EUI_SIZE_PROMPT))
            if joysticks:
                viewport:
                    id "pad_choose_list"
                    yadjustment _adj
                    mousewheel True
                    xsize _in
                    ysize min(420, len(joysticks) * (_row + 14) - 14)
                    vbox:
                        xfill True
                        spacing 14
                        for _n, (_i, _name) in enumerate(joysticks):
                            button:
                                id "pad_choose_{}".format(_n)
                                style "eui_card_button"
                                xfill True
                                yminimum _row
                                padding (26, 12)
                                action Return(_i)
                                default_focus (_n == 0)
                                alt (eui_spoken(_title, _words, _name) if _n == 0 else _name)
                                hbox:
                                    yalign 0.5
                                    spacing 20
                                    add eui_sign("controller", 34, EUI_ROSE_DEEP) yalign 0.5
                                    text eui_plain(_name) style "eui_card_button_text" yalign 0.5 yoffset eui_label_nudge(EUI_SIZE_BODY) xmaximum (_in - 130)
                null height 26
            hbox:
                xalign 0.5
                use eui_button(L("confirm_cancel"), Return("cancel"), kind=("normal" if joysticks else "soft"), size="prompt", xsize=eui_pill_width(L("confirm_cancel"), "prompt", 300), default_focus=(not joysticks), button_id="pad_choose_cancel")
    add EuiScrollKeys("_gamepad_select", ["pad_choose_list"])
    key "game_menu" action Return("cancel")
    key pad_config.get_event("cancel") action Return("cancel")

## name: the controller. control, kind: what is asked for. mappings: what is known. back: "back", or None at the first step. i, total: the step.
screen _gamepad_control(name, control, kind, mappings, back, i, total):
    modal True
    zorder 210
    $ _large = _preferences.font_size > 1.2
    $ _w = 1400 if _large else 1090
    $ _in = _w - 2 * 62
    $ _title, _more = eui_pad_words(control)
    $ _step = L("cp_step").format(name=eui_plain(name), number=i, total=total)
    $ _art = eui_pad_sign(control)[0]
    $ _all = len(mappings) >= 3 and all(c in mappings for c in "abx")
    $ _keys = L("cp_keys").format(skip=eui_pad_sign("a")[1], back=eui_pad_sign("b")[1], cancel=eui_pad_sign("x")[1])
    $ _labels = (L("qm_back"), L("cp_skip"), L("confirm_cancel"))
    $ _btn = max(eui_pill_width(l, "prompt", 200) for l in _labels)
    use eui_pad_stage()
    frame:
        background eui_frame("stitched_shadow")
        align (0.5, 0.5)
        xsize _w
        padding (62, (24 if _large else 38), 62, (28 if _large else 42))
        vbox:
            xfill True
            # The sign of what is asked for, as the game shows it.
            fixed:
                xalign 0.5
                xysize (104, 104)
                add eui_circle(104, eui_color(EUI_BADGE_ROSE), ring=eui_high_contrast())
                if _art:
                    add eui_circle(78, "#2a2036") align (0.5, 0.5)
                    add Transform(_art, fit="contain", xysize=(58, 58)) align (0.5, 0.5)
                else:
                    add eui_sign("controller", 60, EUI_ROSE_DEEP) align (0.5, 0.5)
            null height (6 if _large else 14)
            text _title style "eui_title_text" size eui_word_size(_title, "eui_title_text", eui_title_size(44), _in) xalign 0.5 text_align 0.5
            null height max(2, 10 - eui_line_extra(44))
            text _step style "eui_accent_text" xalign 0.5 text_align 0.5
            null height max(2, 10 - eui_line_extra(EUI_SIZE_BODY))
            text _more style "eui_muted_text" size 24 xalign 0.5 text_align 0.5
            null height max(10, 26 - eui_line_extra(24))
            fixed:
                xalign 0.5
                xysize (_in, 12)
                use eui_progress(i - 1, total, _in, kind="loading")
            null height 18
            # What is known already, what comes now, and what is still to come.
            hbox:
                xalign 0.5
                spacing 6
                for _n, _c in enumerate(EUI_PAD_STEPS):
                    $ _sign = eui_pad_sign(_c)[0]
                    fixed:
                        xysize (38, 38)
                        if _n == i - 1:
                            add eui_circle(48, eui_color(EUI_ROSE_DEEP), ring=False) align (0.5, 0.5)
                            add eui_circle(42, "#ffffff", ring=False) align (0.5, 0.5)
                        add eui_circle(36, "#2a2036" if _n < i else "#8d8297", ring=False) align (0.5, 0.5)
                        if _sign:
                            add Transform(_sign, fit="contain", xysize=(26, 26), alpha=(1.0 if _n < i else 0.55)) align (0.5, 0.5)
            null height 26
            hbox:
                xalign 0.5
                spacing 24
                use eui_button(_labels[0], Return(back), size="prompt", xsize=_btn, sensitive=bool(back), button_id="pad_step_back")
                use eui_button(_labels[1], Return("skip"), size="prompt", xsize=_btn, sensitive=(len(mappings) >= 3), button_id="pad_step_skip")
                use eui_button(_labels[2], Return("cancel"), kind="soft", size="prompt", xsize=_btn, default_focus=True, alt=eui_spoken(_title, _step, _more, _labels[2]), button_id="pad_step_cancel")
            if _all:
                null height 18
                text _keys style "eui_muted_text" xalign 0.5 text_align 0.5
    # Another controller must not press the buttons here, except to leave.
    key pad_remap.ALL_EVENTS action NullAction()
    key pad_config.get_event("cancel") action Return("cancel")
    key "game_menu" action Return("cancel")
    add EuiPadWatcher(mappings, back)

## ---------------------------------------------------------------- on-screen keyboard

screen onscreen_keyboard(prompt=None, value=None, has_numbers=True, has_symbols=True, done_action=Return(), dim=True, **input_properties):
    modal True
    zorder 100

    # The screen that asked for the words, for example the one for the save sync, stands behind.
    default original_screen = input_properties.pop("original_screen", None)
    if original_screen:
        use expression original_screen pass (prompt=prompt)
    if dim:
        add EuiContrast(Solid("#1c1428c8"), Solid("#120c1cf0"))

    default holding_shift = False
    default which_tab = 0
    if value is not None:
        on "show" action value.Enable()

    $ _large = _preferences.font_size > 1.2
    $ _w = 10 * EUI_KB_KEY[0] + 9 * 10
    $ _text = eui_kb_text(value)
    $ _size = eui_fit_size(_text.replace("[", "[[").replace("{", "{{") or "W", "eui_name_field_text", 38, _w - 80)
    if which_tab == 0:
        $ _rows = [input_check(__(r), holding_shift, input_properties) for r in (pad_config.KEYBOARD_ROW1, pad_config.KEYBOARD_ROW2, pad_config.KEYBOARD_ROW3)]
    else:
        $ _rows = [input_check(r, False, input_properties) for r in ("!@#$%^&*()", "`~_-+=:;'\"", r"<>,.?/\|")]
    # The key the controller starts at: q, or the first there is.
    $ _start = next((c for c in "".join(_rows) if c.lower() == "q"), None) or next((c for c in "".join(_rows) if c != "\u00a0"), None)
    $ _rows = (["1234567890"] if has_numbers else []) + _rows
    if pad_config.is_using_controller():
        # Also when a button of the page behind had the focus.
        on "show" action Function(renpy.set_focus, "onscreen_keyboard", "kb_first")

    frame:
        background eui_frame("shadow")
        align (0.5, 0.5)
        padding (44, (22 if _large else 32), 44, (28 if _large else 36))
        at eui_pop_in
        vbox:
            spacing 10
            if prompt is not None:
                text prompt style "eui_heading_text" size eui_title_size(EUI_SIZE_HEADING) xalign 0.5 text_align 0.5 xmaximum _w
            frame:
                style "empty"
                background eui_frame("card_hover")
                xsize _w
                yminimum int(68 * max(1.0, min(1.3, _preferences.font_size)))
                padding (30, 6)
                controller_input id "tinput" properties input_properties:
                    style "eui_name_field_text"
                    size _size
                    color eui_color(EUI_TEXT)
                    align (0.5, 0.5)
                    yoffset eui_label_nudge(_size)
                    if value is not None:
                        value value
            null height 6
            for _r, _row in enumerate(_rows):
                hbox:
                    spacing 10
                    for _n, let in enumerate(_row):
                        if let == "\u00a0":
                            null width EUI_KB_KEY[0] height EUI_KB_KEY[1]
                        else:
                            use eui_kb_key(let, InputLetter("tinput", let), first=(let == _start))
            hbox:
                xalign 0.5
                spacing 10
                use eui_kb_key(L("kb_shift"), ToggleScreenVariable("holding_shift"), "input_shift", 186, selected=holding_shift)
                if has_symbols:
                    use eui_kb_key("@#:" if which_tab == 0 else "abc", ToggleScreenVariable("which_tab", 1, 0), "input_page", 156, alt=L("kb_symbols" if which_tab == 0 else "kb_letters"))
                use eui_kb_key("‹", QueueEvent("input_left"), "input_left", 104, alt=L("kb_left"))
                use eui_kb_key("›", QueueEvent("input_right"), "input_right", 104, alt=L("kb_right"))
                if "\u00a0" not in input_check(" ", False, input_properties, 1):
                    use eui_kb_key(L("kb_space"), InputLetter("tinput", " "), "input_space", 200)
                use eui_kb_key(L("kb_delete"), QueueEvent("input_backspace"), "input_backspace", 200)
                use eui_kb_key(L("kb_done"), done_action, "input_enter", 200, primary=True)
            if original_screen == "sync_prompt":
                hbox:
                    xalign 0.5
                    use eui_button(L("confirm_cancel"), Return(False), button_id="kb_cancel")

    # Shift as long as the controller's button is held; the button on the screen switches it on and off.
    key pad_config.get_event("input_shift", kind="press") action SetScreenVariable("holding_shift", True)
    key pad_config.get_event("input_shift", kind="release_replace") action SetScreenVariable("holding_shift", False)
    key pad_config.get_event("input_space") action InputLetter("tinput", " ")
    key pad_config.get_event("input_backspace") action QueueEvent("input_backspace")
    key pad_config.get_event("input_enter") action done_action
    if has_symbols:
        key pad_config.get_event("input_page") action ToggleScreenVariable("which_tab", 0, 1)
    # Enter finishes too, for somebody who has gone over to the keyboard.
    key ["K_RETURN", "K_KP_ENTER"] action done_action

## A key. event: the controller's button that does the same.
screen eui_kb_key(label, action, event=None, xsize=EUI_KB_KEY[0], selected=False, primary=False, alt=None, first=False):
    $ _sign = eui_kb_sign(event) if event else None
    $ _size = int(round(28 * min(1.0, 1.25 / _preferences.font_size)))
    $ _room = xsize - 28 - (44 if _sign else 0)
    $ _name = "eui_card_button_text"
    $ _shown = eui_plain(label)
    $ _size = eui_fit_size(_shown, _name, _size, _room)
    button:
        id ("kb_first" if first else None)
        style "eui_card_button"
        xysize (xsize, EUI_KB_KEY[1])
        padding (6, 4)
        if primary:
            background eui_frame("row_now")
        action action
        selected selected
        default_focus (first and pad_config.is_using_controller())
        alt (alt or label)
        hbox:
            align (0.5, 0.5)
            spacing 10
            text _shown style "eui_card_button_text" size _size yalign 0.5 yoffset eui_label_nudge(_size)
            if _sign:
                fixed:
                    xysize (34, 34)
                    yalign 0.5
                    add eui_circle(34, "#2a2036")
                    add Transform(_sign, fit="contain", xysize=(24, 24)) align (0.5, 0.5)

## ---------------------------------------------------------------- start

screen intro_press_any_to_continue():
    modal True
    add EuiAnyButton()
    if renpy.loadable("gui/menu/Start.png"):
        add Transform("gui/menu/Start.png", xysize=(1920, 1080), fit="cover")
    else:
        add Solid("#000000")
    frame:
        style "empty"
        background EuiContrast(Null(), eui_frame("card_selected"))
        align (0.5, 0.92)
        padding (40, 14)
        text L("start_any") style "eui_chrome_title_text" size eui_title_size(40) text_align 0.5 yoffset eui_label_nudge(40):
            if eui_high_contrast():
                color eui_color(EUI_TEXT)
            else:
                outlines [(2, "#0b0612c0", 0, 0), (6, "#0b061240", 0, 2)]
