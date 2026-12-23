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

init -15 python:

    # Engine prompts (renpy/common/00layout.rpy) -> (title, body, yes label, no label) language keys.
    # Messages from game code that are not listed here are shown as written, with Yes and No.
    # Prompts in EUI_CONFIRM_DANGER destroy something: they get the warning badge and title, a danger
    # capsule for the destructive answer and a primary Cancel, which keeps the default focus.
    EUI_CONFIRM_TEXT = {
        layout.QUIT: ("confirm_quit_title", None, "confirm_quit_yes", "confirm_cancel"),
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

    # Prompts asked over the screen that opened them (dimmed, in the middle), not over the exit art.
    EUI_CONFIRM_IN_PLACE = set()

    # Prompts that are asked even when the player turned prompts off: what they lose can't be brought back.
    EUI_CONFIRM_ALWAYS = set()

    # What a prompt's text names: {message: {word in the text: value}}.
    EUI_CONFIRM_FILL = {}

    def eui_confirm_danger(message):
        return message in EUI_CONFIRM_DANGER

    def eui_confirm_text(message):
        """(title, body, yes label, no label) for a confirm message, in the player's language."""
        keys = EUI_CONFIRM_TEXT.get(message)
        if keys is None:
            return (message or "", None, L("confirm_yes"), L("confirm_no"))
        title, body, yes, no = keys
        body = L(body).format(**EUI_CONFIRM_FILL.get(message, {})) if body else None
        if body and message in EUI_CONFIRM_IN_PLACE and _eui_sv.about and (renpy.get_screen("save") or renpy.get_screen("load")):
            # Asked from the save or load screen: say which save.
            body = _eui_sv.about + "\n" + body
        return (L(title), body, L(yes), L(no))

    def eui_confirm_art(message):
        """The art behind the prompt, as before: Starlit Paws for its own prompts, otherwise the exit art."""
        return "gui/menu/starlit_paws.png" if "starlit paws" in (message or "").lower() else "gui/menu/exit.jpg"

    # Notification kinds: pm_notify() sets the next toast's kind; renpy.notify() alone gives "default".
    EUI_NOTIFY_KINDS = {
        # pm_notify sound_type: (toast kind, icon)
        "default": ("default", "sparkle"),
        "success": ("default", "check"),
        "remove": ("default", "sparkle"),
        "error": ("warn", "close_rose"),
    }
    _eui_notify_next = [None]

    def eui_set_notify_kind(sound_type):
        _eui_notify_next[0] = sound_type

    def eui_notify_text(message):
        """The notification as plain text, as the old screen's [message!tq] gave it: translated, with its
        square brackets and braces shown as written rather than read as substitutions or text tags."""
        text = renpy.translate_string(message or "")
        return text.replace("[", "[[").replace("{", "{{")

    def eui_take_notify_kind():
        kind = EUI_NOTIFY_KINDS.get(_eui_notify_next[0], EUI_NOTIFY_KINDS["default"])
        _eui_notify_next[0] = None
        return kind

## Confirmation prompt (kit .panel.stitched.confirm, over the game's own exit art).
screen confirm(message, yes_action, no_action=None):
    if message not in EUI_CONFIRM_ALWAYS and not pref_visual_bool("pref_confirm_prompts", True):
        timer 0.01 action yes_action

    modal True
    zorder 200

    $ cf_title, cf_body, cf_yes, cf_no = eui_confirm_text(message)
    $ cf_danger = eui_confirm_danger(message) and no_action is not None

    $ cf_in_place = message in EUI_CONFIRM_IN_PLACE
    # Larger text gets a wider prompt; answers that don't fit side by side go one above the other.
    $ cf_w = 760 if _preferences.font_size <= 1.2 else 1120
    $ cf_answers = [cf_yes, cf_no] if no_action is not None else [L("confirm_ok")]
    $ cf_btn = max([240] + [eui_pill_width(a, "md", 240) + 40 for a in cf_answers])
    $ cf_stack = len(cf_answers) * (cf_btn + EUI_SPACE_MD) > cf_w - 96
    $ cf_btn = min(cf_btn, cf_w - 96)
    # The answer that has the focus also reads the question aloud.
    $ cf_say = eui_spoken(cf_title, cf_body)

    if cf_in_place:
        add EuiContrast(Solid("#21192fb3"), Solid("#120c1ce0")) at eui_backdrop_fade
    else:
        add Solid("#000000")
        add Transform(eui_confirm_art(message), xalign=0.5, yalign=0.5, fit="cover")
        add Solid("#21192f8c") at eui_backdrop_fade

    frame:
        background eui_frame("stitched_shadow")
        xalign 0.5
        yalign (0.5 if cf_in_place or _preferences.font_size > 1.2 else 0.78)
        xsize cf_w
        padding (48, 36, 48, 36)
        at eui_pop_in
        vbox:
            xfill True
            spacing EUI_SPACE_LG
            vbox:
                xfill True
                spacing EUI_SPACE_SM
                if cf_danger:
                    # Warning badge: a rose-deep disc with a cream "!", so the warning never relies on
                    # colour alone. Self-voicing reads the title and body.
                    fixed:
                        xysize (56, 56)
                        xalign 0.5
                        add eui_circle(56, eui_color(EUI_ROSE_DEEP))
                        # Part of the badge's picture: it doesn't grow or move with the player's text settings.
                        add Transform(Text("!", style="eui_title_text", size=int(round(38 / _preferences.font_size)), color=EUI_CREAM), subpixel=True):
                            xalign 0.5
                            ypos 28
                            yanchor 0.48
                            yoffset int(eui_label_nudge(38 / _preferences.font_size))
                text cf_title style "eui_subheading_text" xalign 0.5 text_align 0.5:
                    if cf_danger:
                        color eui_color(EUI_ROSE_DEEP)
                if cf_body:
                    text cf_body style "eui_muted_text" size EUI_SIZE_BODY xalign 0.5 text_align 0.5
            hbox:
                box_layout ("vertical" if cf_stack else "horizontal")
                xalign 0.5
                spacing EUI_SPACE_MD
                if no_action is None:
                    use eui_button(L("confirm_ok"), yes_action, kind="primary", xsize=cf_btn, default_focus=True, alt=cf_say + " " + L("confirm_ok"))
                elif cf_danger:
                    # Destructive: the danger capsule is marked with an icon as well as colour; Cancel is the
                    # main (primary) button and keeps keyboard and controller focus.
                    use eui_button(cf_yes, yes_action, kind="danger", icon="close_rose", xsize=cf_btn)
                    use eui_button(cf_no, no_action, kind="primary", xsize=cf_btn, default_focus=True, alt=cf_say + " " + cf_no)
                else:
                    use eui_button(cf_yes, yes_action, kind="primary", xsize=cf_btn)
                    # The safe answer has keyboard and controller focus, so a stray Enter never quits or deletes.
                    use eui_button(cf_no, no_action, xsize=cf_btn, default_focus=True, alt=cf_say + " " + cf_no)

    key "game_menu" action (no_action if no_action is not None else yes_action)
    # The controller's B (Circle) button answers no as well.
    if no_action is not None:
        key pad_config.get_event("cancel") action no_action

## Notification toast (kit .toast, top centre).
screen notify(message, timer=3.25):
    zorder 205
    default nt_kind = eui_take_notify_kind()
    fixed:
        xalign 0.5
        ypos 28
        fit_first True
        at eui_toast_motion
        use eui_toast(eui_notify_text(message), nt_kind[0], nt_kind[1])
    timer timer action Hide("notify")

## Pause menu (the game menu): the scene stays visible behind a plum dim.
screen showmenu():
    tag menu
    modal True
    on "hide" action Function(renpy.restart_interaction)

    add Solid("#21192fb3") at eui_backdrop_fade

    frame:
        background eui_frame("stitched_shadow")
        align (0.5, 0.5)
        xsize 560
        padding (56, 44, 56, 48)
        at eui_pop_in
        vbox:
            xfill True
            # Nine or ten entries: closer together when the text is large, so they stay on the screen.
            spacing (4 if _preferences.font_size > 1.2 else 10)
            text L("pause_title") style "eui_title_text" size EUI_SIZE_HEADING xalign 0.5
            text L("pause_subtitle") style "eui_muted_text" xalign 0.5 text_align 0.5
            null height 14
            use eui_button(L("pause_return"), Return(), kind="primary", xsize=448, default_focus=True)
            use eui_button(L("pause_save"), ShowMenu("save"), icon="pin", xsize=448)
            use eui_button(L("pause_load"), ShowMenu("load"), icon="journal", xsize=448)
            use eui_button(L("qm_history"), ShowMenu("history"), icon="note", xsize=448)
            if renpy.has_screen("codex"):
                use eui_button(L("pause_codex"), ShowMenu("codex"), icon="note", xsize=448)
            use eui_button(L("pause_inventory"), ShowMenu("inventory_menu"), icon="book", xsize=448)
            use eui_button(L("pause_settings"), ShowMenu("preferences"), icon="gear", xsize=448)
            use eui_button(L("pause_main_menu"), MainMenu(confirm=True), icon="blossom", xsize=448)
            if renpy.variant("pc"):
                use eui_button(L("pause_quit"), Quit(confirm=True), icon="close", xsize=448)

    key "game_menu" action Return()
