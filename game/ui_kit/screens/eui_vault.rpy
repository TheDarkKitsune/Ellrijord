## Ellrijord UI kit (UI Pass 2, Phase C, C7): the Secrets Vault.
##
## After the owner's design (docs/ui_pass2/phase-C/supplied/secrets-vault.jpg, option 1). The codes and what they do are in
## custom_menus/custom_secrets_codes.rpy. A player sees a code and its reward only after redeeming it. Codes that reset something,
## and Undo, are for a developer build only. VOIDMODE does nothing yet, so it is neither accepted nor shown.

# (icon, reward, badge colour)
define EUI_VAULT_CODES = {
    "STARFALL": ("star", "sv_star_reward", "#f6e5bc"),
    "MELODYKEY": ("music", "sv_music_reward", EUI_LAVENDER_2),
}

init -2 python:

    def eui_vault_codes():
        """[(code, redeemed)] of the codes this build accepts."""
        redeemed = unlock_set("secret_codes_redeemed")
        return [(code, code in redeemed) for code in SECRET_CODE_DATA if secret_code_offered(code)]

    def eui_vault_scope():
        shown = renpy.get_screen("secret_codes")
        return shown.scope if shown else {}

    def eui_vault_submit():
        text = eui_vault_scope().get("secret_code_input", "")
        eui_vault_scope()["secret_code_input"] = ""
        redeem_secret_code(text)

    class EuiVaultValue(InputValue):
        """The code field. Enter submits it, or lets a button that was reached with the keys take the press."""
        default = True

        def __init__(self):
            self.returnable = False

        def __eq__(self, other):
            return type(self) is type(other)

        def get_text(self):
            return eui_vault_scope().get("secret_code_input", "")

        def set_text(self, text):
            eui_vault_scope()["secret_code_input"] = text
            renpy.restart_interaction()

        def enter(self):
            focused = renpy.display.focus.get_focused()
            if isinstance(focused, renpy.display.behavior.Button) and renpy.display.focus.focus_type == "keyboard":
                return None
            eui_vault_submit()
            raise renpy.IgnoreEvent()

    def eui_vault_move(step):
        """Up and Down between the buttons; the field always has the letters."""
        shown = [i for i in ("sv_back", "sv_keyboard", "sv_submit", "sv_undo") if renpy.get_widget("secret_codes", i) is not None]
        focused = renpy.display.focus.get_focused()
        now = [n for n, i in enumerate(shown) if renpy.get_widget("secret_codes", i) is focused]
        if now and renpy.display.focus.focus_type == "keyboard":
            at = (now[0] + step) % len(shown)
        else:
            at = shown.index("sv_submit") if step > 0 else 0
        renpy.display.focus.focus_type = renpy.display.focus.pending_focus_type = "keyboard"
        renpy.set_focus("secret_codes", shown[at])

    def eui_vault_keyboard():
        return ShowOnscreenInput(prompt=L("sv_field"), value=EuiVaultValue(), length=50, exclude="{}[]", done_action=None)

screen secret_codes():
    tag menu
    modal True

    default secret_code_input = ""
    default sv_value = EuiVaultValue()
    default sv_adj = ui.adjustment()
    $ sv_back = eui_extras_back()
    $ sv_large = eui_settings_large()
    $ sv_pad = eui_controller_there()
    $ sv_undo = config.developer and bool(persistent.unlock_reset_backup)
    $ sv_note = eui_vault_note["kind"] if eui_vault_note["text"] == secrets_feedback else None
    # The board's cards, or taller ones when more has to fit.
    $ sv_top, sv_high = (155, 860) if sv_large or sv_pad or sv_note or config.developer else (236, 629)

    use eui_page(L("ex_vault"), "sparkle", sv_back[0], [Function(secret_code_quiet), sv_back[1]], back_id="sv_back")

    frame:
        style "empty"
        background eui_frame("stitched_shadow")
        pos (91, sv_top)
        xysize (674, sv_high)
        padding (74, 40)
        vbox:
            xfill True
            yalign 0.5
            spacing 14
            if not (sv_large and (sv_pad or sv_note)):
                fixed:
                    xalign 0.5
                    xysize (124, 124)
                    add eui_circle(124, EUI_LAVENDER_2)
                    add eui_icon("lock_rose", 72) align (0.5, 0.5)
                    add eui_icon("sparkle", 26) pos (110, 0)
            vbox:
                xalign 0.5
                spacing 6 - eui_line_extra(40)
                text L("sv_enter") style "eui_heading_text" size eui_word_size(L("sv_enter"), "eui_heading_text", eui_title_size(40), 526) xalign 0.5 text_align 0.5
                text L("sv_line") style "eui_muted_text" xalign 0.5 text_align 0.5
            null height (0 if sv_large else 10)
            text L("sv_field") style "eui_accent_text"
            frame:
                style "empty"
                xysize (526, int(72 * max(1.0, _preferences.font_size)))
                padding (24, 6)
                background eui_frame("card_hover")
                fixed:
                    $ sv_size = eui_fit_size(eui_plain(secret_code_input) or "W", "eui_body_text", 26, 470)
                    if not secret_code_input:
                        text L("sv_hint") style "eui_body_text" color eui_color(EUI_TEXT_MUTED) size eui_fit_size(L("sv_hint"), "eui_body_text", 26, 460) xpos 6 yalign 0.5 yoffset eui_label_nudge(26)
                    input:
                        id "secret_code_field"
                        value sv_value
                        length 50
                        exclude "{}[]"
                        copypaste True
                        style "eui_body_text"
                        layout "nobreak"
                        size sv_size
                        color eui_color(EUI_TEXT)
                        yalign 0.5
                        yoffset eui_label_nudge(sv_size)
            if sv_pad:
                use eui_button(L("name_keyboard"), eui_vault_keyboard(), xsize=526, button_id="sv_keyboard")
            use eui_button(L("sv_submit"), Function(eui_vault_submit), kind="primary", size="menu", xsize=526, button_id="sv_submit")
            if sv_note:
                hbox:
                    spacing 10
                    add eui_icon({"done": "check_rose", "wrong": "close_rose"}.get(sv_note, "note"), 24) yoffset 3
                    text eui_plain(secrets_feedback) style ("eui_accent_text" if sv_note == "wrong" else "eui_body_text") size EUI_SIZE_LABEL xmaximum 488
            if sv_undo:
                use eui_button("Developer: undo last reset", Function(secret_code_undo), size="sm", button_id="sv_undo")

    frame:
        style "eui_frame"
        pos (791, sv_top)
        xysize (1039, sv_high)
        padding (36, 34, 26, 26)
        side "t c":
            spacing 20
            vbox:
                spacing 8 - eui_line_extra(40)
                text L("sv_known") style "eui_heading_text" size eui_title_size(40)
                text L("sv_known_line") style "eui_muted_text"
                null height 10 + eui_line_extra(40)
                add eui_line() xysize (948, 1)
            use eui_details("secret_codes", "sv_list", sv_adj):
                vbox:
                    spacing 18
                    for _code, _redeemed in eui_vault_codes():
                        $ _icon, _reward, _fill = EUI_VAULT_CODES.get(_code, ("gear", None, EUI_PINK_2))
                        # The developer sees every code.
                        $ _known = _redeemed or config.developer
                        frame:
                            style "empty"
                            background eui_frame("card")
                            xsize 948
                            yminimum 122
                            padding (22, 16)
                            side "l c r":
                                spacing 20
                                xfill True
                                yalign 0.5
                                fixed:
                                    xysize (86, 86)
                                    yalign 0.5
                                    use eui_badge(_icon if _known else "lock", 86, _fill if _known else EUI_PAPER_2)
                                vbox:
                                    yalign 0.5
                                    yoffset eui_label_nudge(EUI_SIZE_SMALL)
                                    spacing 4 - eui_line_extra(EUI_SIZE_BODY)
                                    text (_code if _known else L("sv_unknown")) style "eui_label_text" size EUI_SIZE_BODY
                                    text (L(_reward) if _known and _reward else SECRET_CODE_DATA[_code]["list"] if _known else L("sv_unknown_line")) style "eui_muted_text"
                                hbox:
                                    yalign 0.5
                                    spacing 8
                                    if _redeemed:
                                        add eui_icon("check_rose", 24) yalign 0.5
                                        text L("sv_redeemed") style "eui_accent_text" size EUI_SIZE_CAPTION yalign 0.5 yoffset eui_label_nudge(EUI_SIZE_CAPTION)
                                    elif _known:
                                        text ("Developer" if SECRET_CODE_DATA[_code]["type"] == "reset" else L("sv_not_redeemed")) style "eui_muted_text" size EUI_SIZE_CAPTION yalign 0.5 yoffset eui_label_nudge(EUI_SIZE_CAPTION)

    key "focus_up" action Function(eui_vault_move, -1)
    key "focus_down" action Function(eui_vault_move, 1)
