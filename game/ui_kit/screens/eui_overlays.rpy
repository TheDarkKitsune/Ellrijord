## UI Pass 2, B1: confirmation prompt, notification toast and pause menu, in the kit style.
##
## They replace screens.rpy's confirm and notify and showmenu.rpy's showmenu; those are kept as
## confirm_legacy, notify_legacy and showmenu_legacy. Behaviour is unchanged:
##   * confirm: modal at zorder 200, the exit / Starlit Paws art behind it, answered at once with yes when the
##     player turned confirmation prompts off, a single button when there is no "no" action, Esc = no.
##     Overwriting, deleting and loading over a running story always ask (B3.2.1).
##   * notify: zorder 205, hides itself after its timer. pm_notify() now also passes its kind (error ->
##     warning toast, success -> tick), so the toast matches the sound it already played.
##   * showmenu: every entry kept, in the same order, with the same actions and keys.
##
## Phase C, Stage 0: all three follow the owner's designs (docs/ui_pass2/phase-C/supplied). Prompts asked during the
## story show it behind them; the safe answer is always the filled one; notifications are small cards at the top left.

init -15 python:

    # Engine prompts (renpy/common/00layout.rpy) -> (title, body, yes label, no label) language keys.
    # Messages from game code that are not listed here are shown as written, with Yes and No.
    # Prompts in EUI_CONFIRM_DANGER destroy something. They and the prompts that lose unsaved progress (EUI_CONFIRM_LOSES)
    # get the warning badge, a rose outline for the answer that does it and a filled Cancel with the default focus.
    EUI_CONFIRM_TEXT = {
        layout.QUIT: ("confirm_quit_title", "confirm_quit_body", "confirm_quit_yes", "confirm_quit_no"),
        layout.MAIN_MENU: ("confirm_main_menu_title", "confirm_unsaved_body", "confirm_main_menu_yes", "confirm_cancel"),
        layout.LOADING: ("confirm_load_title", "confirm_unsaved_body", "confirm_load_yes", "confirm_cancel"),
        layout.DELETE_SAVE: ("confirm_delete_title", "confirm_delete_body", "confirm_delete_yes", "confirm_cancel"),
        layout.OVERWRITE_SAVE: ("confirm_overwrite_title", "confirm_overwrite_body", "confirm_overwrite_yes", "confirm_cancel"),
        layout.END_REPLAY: ("confirm_end_replay_title", None, "confirm_end_replay_yes", "confirm_cancel"),
        layout.SLOW_SKIP: ("confirm_skip_title", None, "confirm_skip_yes", "confirm_cancel"),
        layout.FAST_SKIP_SEEN: ("confirm_skip_seen_title", None, "confirm_skip_yes", "confirm_cancel"),
        layout.FAST_SKIP_UNSEEN: ("confirm_skip_unseen_title", None, "confirm_skip_yes", "confirm_cancel"),
        layout.ARE_YOU_SURE: ("confirm_sure_title", None, "confirm_yes", "confirm_no"),
    }

    EUI_CONFIRM_DANGER = set([layout.DELETE_SAVE, layout.OVERWRITE_SAVE])

    EUI_CONFIRM_LOSES = set([layout.QUIT, layout.MAIN_MENU, layout.LOADING])

    # A second, quieter paragraph: what stays as it is. {message: language key}
    EUI_CONFIRM_NOTE = {}

    # Prompts asked over the screen that opened them (dimmed, in the middle), not over the exit art.
    EUI_CONFIRM_IN_PLACE = set()

    # Prompts that are asked even when the player turned prompts off: what they lose can't be brought back.
    EUI_CONFIRM_ALWAYS = set()

    # What a prompt's text names: {message: {word in the text: value}}.
    EUI_CONFIRM_FILL = {}

    def eui_confirm_danger(message):
        return message in EUI_CONFIRM_DANGER

    def eui_confirm_loses(message):
        return message in EUI_CONFIRM_DANGER or message in EUI_CONFIRM_LOSES

    def eui_confirm_note(message):
        return L(EUI_CONFIRM_NOTE[message]) if message in EUI_CONFIRM_NOTE else None

    def eui_confirm_over_story(message):
        """Asked while a story is running: it stays visible behind the prompt. Starlit Paws' prompts keep their own art."""
        return not main_menu and "starlit paws" not in (message or "").lower()

    def eui_confirm_text(message):
        """(title, body, yes label, no label) for a confirm message, in the player's language."""
        keys = EUI_CONFIRM_TEXT.get(message)
        if keys is None:
            return (message or "", None, L("confirm_yes"), L("confirm_no"))
        title, body, yes, no = keys
        if message == layout.QUIT and main_menu:
            # Nothing is being played, so nothing can be lost.
            body = None
        body = L(body).format(**EUI_CONFIRM_FILL.get(message, {})) if body else None
        if body and message in EUI_CONFIRM_IN_PLACE and _eui_sv.about and (renpy.get_screen("save") or renpy.get_screen("load")):
            # Asked from the save or load screen: say which save.
            body = _eui_sv.about + "\n" + body
        return (L(title), body, L(yes), L(no))

    def eui_confirm_art(message):
        """The art behind the prompt, as before: Starlit Paws for its own prompts, otherwise the exit art."""
        return "gui/menu/starlit_paws.png" if "starlit paws" in (message or "").lower() else "gui/menu/exit.jpg"

    # Notification kinds: pm_notify() sets the next one's kind; renpy.notify() alone gives "default".
    EUI_NOTIFY_KINDS = {
        # pm_notify sound_type: (card kind, sign)
        "default": ("default", "diamond"),
        "success": ("done", "check"),
        "remove": ("default", "minus"),
        "error": ("warn", "!"),
    }
    _eui_notify_next = [None, None]

    def eui_set_notify_kind(sound_type, item=None):
        """item: (language key of what happened, the item's name, how many), for a card of its own."""
        _eui_notify_next[:] = [sound_type, item]

    def eui_notify_text(message):
        """The notification as plain text, as the old screen's [message!tq] gave it: translated, with its
        square brackets and braces shown as written rather than read as substitutions or text tags."""
        text = renpy.translate_string(message or "")
        return text.replace("[", "[[").replace("{", "{{")

    def eui_take_notify_kind():
        kind = EUI_NOTIFY_KINDS.get(_eui_notify_next[0], EUI_NOTIFY_KINDS["default"])
        _eui_notify_next[0] = None
        return kind

    def eui_take_notify_item():
        item, _eui_notify_next[1] = _eui_notify_next[1], None
        return item

    def eui_pause_entries():
        """The pause menu's two groups: [(label, action, sign)]. Every entry it had before, in the same order."""
        story = [(L("pause_save"), ShowMenu("save"), "story/icon_save"), (L("pause_load"), ShowMenu("load"), "story/icon_load"),
                 (L("qm_history"), ShowMenu("history"), "story/icon_history")]
        if renpy.has_screen("codex"):
            story.append((L("pause_codex"), ShowMenu("codex"), "story/icon_menu"))
        story.append((L("pause_inventory"), ShowMenu("inventory_menu"), "bag"))
        game = [(L("pause_settings"), ShowMenu("preferences"), "story/icon_settings"), (L("pause_main_menu"), MainMenu(confirm=True), "home")]
        if renpy.variant("pc"):
            game.append((L("pause_quit"), Quit(confirm=True), "!"))
        return story, game

    def eui_pause_mark(sign):
        if sign == "!":
            return eui_sign("warn", 32, EUI_ROSE_DEEP)
        return eui_sign(sign, 32)

## Confirmation prompt (Phase C, after the owner's designs): a stitched panel with a round badge, over the scene or the
## screen that asked. Asked from the main menu, the game's own exit art stays behind it.
screen confirm(message, yes_action, no_action=None):
    if message not in EUI_CONFIRM_ALWAYS and not pref_visual_bool("pref_confirm_prompts", True):
        timer 0.01 action yes_action

    modal True
    zorder 200

    $ cf_title, cf_body, cf_yes, cf_no = eui_confirm_text(message)
    $ cf_note = eui_confirm_note(message)
    $ cf_loses = eui_confirm_loses(message) and no_action is not None
    $ cf_in_place = message in EUI_CONFIRM_IN_PLACE or eui_confirm_over_story(message)

    # A longer prompt and larger text get a wider panel; answers that don't fit side by side go one above the other.
    $ cf_large = _preferences.font_size > 1.2
    $ cf_long = len(cf_body or "") > 150
    $ cf_w = (1500 if cf_long else 1240) if cf_large else 1090 if cf_note or cf_long else 928
    $ cf_pad = 62 if cf_w == 928 else 86
    $ cf_gap = 60 if cf_w == 928 else 82
    $ cf_answers = [cf_yes, cf_no] if no_action is not None else [L("confirm_ok")]
    $ cf_btn = (cf_w - 2 * cf_pad - cf_gap) // 2
    $ cf_stack = max(eui_pill_width(a, "prompt", 0) for a in cf_answers) > cf_btn
    if cf_stack:
        $ cf_btn = min(cf_w - 2 * cf_pad, max([cf_btn] + [eui_pill_width(a, "prompt", 0) for a in cf_answers]))
    # The answer that has the focus also reads the question aloud.
    $ cf_say = eui_spoken(cf_title, cf_body, cf_note)

    if cf_in_place:
        add EuiContrast(Solid("#1c1428b8"), Solid("#120c1ce0")) at eui_backdrop_fade
    else:
        add Solid("#000000")
        add Transform(eui_confirm_art(message), xalign=0.5, yalign=0.5, fit="cover")
        add Solid("#21192f8c") at eui_backdrop_fade

    frame:
        background eui_frame("stitched_shadow")
        xalign 0.5
        yalign (0.5 if cf_in_place or cf_large else 0.78)
        xsize cf_w
        padding (cf_pad, (28 if cf_large else 46), cf_pad, (32 if cf_large else 48))
        at eui_pop_in
        vbox:
            xfill True
            use eui_top_badge("!" if cf_loses or no_action is None else "?", size=(64 if cf_large else 80))
            null height (4 if cf_large else 14)
            text cf_title style "eui_title_text" size eui_word_size(cf_title, "eui_title_text", eui_title_size(EUI_SIZE_TITLE), cf_w - 2 * cf_pad) xalign 0.5 text_align 0.5
            if cf_body:
                null height max(4, 16 - eui_line_extra(EUI_SIZE_TITLE))
                text cf_body style "eui_text" size EUI_SIZE_PROMPT color eui_color(EUI_TEXT if cf_note else EUI_TEXT_MUTED) xalign 0.5 text_align 0.5
            if cf_note:
                null height max(6, 22 - eui_line_extra(EUI_SIZE_PROMPT))
                text cf_note style "eui_muted_text" size 24 xalign 0.5 text_align 0.5
            null height max(16, 46 - eui_line_extra(EUI_SIZE_PROMPT))
            hbox:
                box_layout ("vertical" if cf_stack else "horizontal")
                xalign 0.5
                spacing (18 if cf_stack else cf_gap)
                if no_action is None:
                    use eui_button(L("confirm_ok"), yes_action, kind="soft", size="prompt", xsize=cf_btn, default_focus=True, alt=cf_say + " " + L("confirm_ok"))
                else:
                    # What loses something is a rose outline. The safe answer is the filled one and has keyboard and
                    # controller focus, so a stray Enter never quits or deletes.
                    use eui_button(cf_yes, yes_action, kind=("danger" if cf_loses else "normal"), size="prompt", xsize=cf_btn)
                    use eui_button(cf_no, no_action, kind="soft", size="prompt", xsize=cf_btn, default_focus=True, alt=cf_say + " " + cf_no)

    key "game_menu" action (no_action if no_action is not None else yes_action)
    # The controller's B (Circle) button answers no as well.
    if no_action is not None:
        key pad_config.get_event("cancel") action no_action

## Notification: a small stitched card in the top left corner (Phase C, after the owner's design). An inventory message
## shows what happened, the item and how many; any other message is written out as it is.
screen notify(message, timer=3.25):
    zorder 205
    default nt_kind = eui_take_notify_kind()
    default nt_item = eui_take_notify_item()
    fixed:
        pos (48, 41)
        fit_first True
        at eui_toast_motion
        use eui_notice_card(eui_notify_text(message), nt_kind[0], nt_kind[1], nt_item, timer)
    timer timer action Hide("notify")

## The Auto-forward and Skipping signs: small, at the right, clear of the words and the quick menu.
screen eui_reading_sign(sign, label, frame_id):
    frame:
        id frame_id
        background eui_frame("stitched_shadow")
        xalign 1.0
        xoffset -36
        yanchor 1.0
        ypos 1020
        yoffset eui_sign_lift()
        yminimum 60
        padding (16, 5, 24, 9)
        hbox:
            spacing 10
            yalign 0.5
            fixed:
                xysize (34, 34)
                yalign 0.5
                at (Transform() if eui_reduced_motion() else eui_sign_pulse)
                add eui_circle(34, eui_color(EUI_LAVENDER_2), ring=eui_high_contrast())
                add eui_sign(sign, 24, eui_color(EUI_PLUM_2)) align (0.5, 0.5)
            text label style "eui_label_text" yalign 0.5 yoffset eui_label_nudge(EUI_SIZE_LABEL)

## Pause menu (the game menu): the scene stays visible behind a plum dim. Two groups, as in the owner's design.
screen showmenu():
    tag menu
    modal True
    on "hide" action Function(renpy.restart_interaction)

    $ pm_large = _preferences.font_size > 1.2
    $ pm_w = 1240 if pm_large else 960
    $ pm_col = (pm_w - 2 * 66 - 28) // 2
    $ pm_gap = max(6, 14 - eui_line_extra(25)) if pm_large else 14
    $ pm_story, pm_game = eui_pause_entries()

    add EuiContrast(Solid("#1c1428a6"), Solid("#120c1ce0")) at eui_backdrop_fade

    frame:
        background eui_frame("stitched_shadow")
        align (0.5, 0.5)
        xsize pm_w
        padding (66, (20 if pm_large else 34), 66, (24 if pm_large else 38))
        at eui_pop_in
        vbox:
            xfill True
            if not pm_large:
                use eui_top_badge("pause")
            text L("pause_title") style "eui_title_text" size eui_title_size(EUI_SIZE_TITLE) xalign 0.5
            text L("pause_subtitle") style "eui_muted_text" size 24 xalign 0.5 text_align 0.5
            null height max(2, 6 - eui_line_extra(24))
            add eui_line(EUI_LINE) xysize (pm_w - 132, 1)
            null height (18 if pm_large else 30)
            use eui_button(L("pause_return"), Return(), kind="primary", size="hero", xsize=pm_w - 132, default_focus=True, mark=eui_sign("play", 32, EUI_WHITE if eui_high_contrast() else EUI_COCOA))
            null height (16 if pm_large else 28)
            hbox:
                spacing 28
                for pm_label, pm_entries in ((L("pause_group_story"), pm_story), (L("pause_group_game"), pm_game)):
                    vbox:
                        xsize pm_col
                        spacing pm_gap
                        use eui_group_label(pm_label)
                        for pm_text, pm_action, pm_sign in pm_entries:
                            $ pm_kind = "danger" if pm_sign == "!" else "normal"
                            use eui_button(pm_text, pm_action, kind=pm_kind, size="menu", xsize=pm_col, mark=eui_pause_mark(pm_sign))
            null height (10 if pm_large else 22)
            hbox:
                xalign 1.0
                spacing 12
                text "Esc" style "eui_muted_text" instance "extrabold" alt ""
                text L("pause_return") style "eui_muted_text" alt ""

    key "game_menu" action Return()
    key pad_config.get_event("cancel") action Return()
