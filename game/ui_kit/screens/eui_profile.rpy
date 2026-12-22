## UI Pass 2, B3: the player's name and character, in the kit style. It replaces script.rpy's mc_profile_setup (kept there
## as mc_profile_setup_legacy) and does the same work: set_mc_gender(), finalize_mc_profile(), mc_profile_done.
##
##   * The name starts empty. An empty name means the character's own, Akari or Kaito, and the screen says so.
##   * A name the story couldn't show is refused, with the reason, before it can be confirmed: no letter or digit in it, or
##     letters that the dialogue fonts don't have. Braces and square brackets, which Ren'Py reads as code, can't be typed.
##   * Choosing the other character keeps a name the player typed.
##   * Enter in the name goes to Confirm, so confirming takes a second, deliberate press. Up and Down move between the
##     controls (they used to be swallowed by the text field), Left and Right move in the name.
##   * With a controller, a button opens the game's on-screen keyboard.

define EUI_NAME_LONGEST = 20
# Tinted, not made darker with BrightnessMatrix: that takes the same amount from every colour and turns their dark clothes black.
define EUI_NAME_OTHER = TintMatrix("#a8a5b2") * SaturationMatrix(0.6)     # the character who isn't chosen
define EUI_NAME_NEAR = TintMatrix("#e2e0e8") * SaturationMatrix(0.85)     # and with the pointer on them
# Letters and signs that Cinzel, Cinzel Decorative, Lora and Nunito all have (checked by tools/test_ui_b3b.py).
define EUI_NAME_SHOWN = ("0020-007E 00A1-00AC 00AE-00B4 00B6-0107 010A-0113 0116-011B 011E-0123 0126-0127 012A-012B 012E-0132 "
    "0136-0137 0139-0148 014A-014D 0150-015B 015E-0167 016A-016B 016E-017E 0192 0218-021B 1E80-1E85 1EF2-1EF3 2018-201A 201C-201E")

init -15 python:
    import unicodedata as _eui_unicode

    def eui_name_clean(text):
        """The name as the story will show it: composed letters, single spaces, no invisible characters."""
        text = _eui_unicode.normalize("NFC", str(text or ""))
        text = "".join(" " if c.isspace() else c for c in text if c.isspace() or _eui_unicode.category(c)[0] != "C")
        return " ".join(text.split())[:EUI_NAME_LONGEST].strip()

    _eui_name_letters = set()

    def eui_name_problem(text):
        """Why this name can't be used, for the player, or None. An empty name is fine: it means the character's own."""
        name = eui_name_clean(text)
        if not name:
            return None
        if not _eui_name_letters:
            for part in EUI_NAME_SHOWN.split():
                first, _dash, last = part.partition("-")
                _eui_name_letters.update(range(int(first, 16), int(last or first, 16) + 1))
        bad = []
        for c in name:
            if (ord(c) not in _eui_name_letters or c in "{}[]") and c not in bad:
                bad.append(c)
        if bad:
            return L("name_cant_show").format(letters=" ".join(bad)).replace("[", "[[").replace("{", "{{")
        if not any(c.isalnum() for c in name):
            return L("name_need_letter")
        return None

    def eui_name_default(gender=None):
        return "Akari" if (gender or store.mc_gender) == "female" else "Kaito"

    def eui_name_start():
        """When the screen opens: nobody has typed the name that is there, so the field is empty."""
        if not store.mc_profile_done and store.mc_first_name in ("Akari", "Kaito"):
            store.mc_first_name = ""

    def eui_name_choose(gender):
        """The other character. What the player typed stays; set_mc_gender() would put the character's own name there."""
        typed = store.mc_first_name
        set_mc_gender(gender)
        store.mc_first_name = typed

    def eui_name_focus(wid):
        """Move the keyboard's focus. The engine only notes "keyboard" when it moves the focus itself."""
        renpy.display.focus.focus_type = renpy.display.focus.pending_focus_type = "keyboard"
        renpy.set_focus("mc_profile_setup", wid)

    class EuiNameValue(VariableInputValue):
        """The name field. Enter leaves it for Confirm, or lets a button that was reached with the keys take the press."""

        def __init__(self, variable):
            super(EuiNameValue, self).__init__(variable, returnable=False)

        def enter(self):
            focused = renpy.display.focus.get_focused()
            if isinstance(focused, renpy.display.behavior.Button) and renpy.display.focus.focus_type == "keyboard":
                return None
            if not eui_name_problem(store.mc_first_name):
                eui_name_focus("name_confirm")
            raise renpy.IgnoreEvent()

    def eui_name_move(step):
        """Up and Down: the character on the left, the one on the right, the on-screen keyboard, Confirm."""
        shown = []
        for wid in ("name_akari", "name_kaito", "name_keyboard", "name_confirm"):
            w = renpy.get_widget("mc_profile_setup", wid)
            if w is not None and not (wid == "name_confirm" and eui_name_problem(store.mc_first_name)):
                shown.append(wid)
        focused = renpy.display.focus.get_focused()
        now = [i for i, wid in enumerate(shown) if renpy.get_widget("mc_profile_setup", wid) is focused]
        if now and renpy.display.focus.focus_type == "keyboard":
            at = (now[0] + step) % len(shown)
        else:
            at = len(shown) - 1 if step > 0 else 0
        eui_name_focus(shown[at])

    def eui_name_keyboard():
        """The game's own on-screen keyboard, for a controller. Its Done only closes it."""
        return ShowOnscreenInput(prompt=L("name_first"), value=VariableInputValue("mc_first_name", returnable=False),
                                 length=EUI_NAME_LONGEST, exclude="{}[]", done_action=None)

    def eui_controller_there():
        """A controller is connected, or was the last thing used."""
        try:
            return bool(pad_config.is_using_controller()) or bool(getattr(store, "renpy_controllers", None))
        except Exception:
            return False

    def finalize_mc_profile():
        """Confirm: the family name, the pronouns of the chosen character, and the name that was typed. set_mc_gender()
        also puts the character's own name in place, so a typed one goes back afterwards (bug #1). An empty name, or one
        that can't be shown, becomes the character's own."""
        name = eui_name_clean(store.mc_first_name)
        if eui_name_problem(name):
            name = ""
        store.mc_last_name = "Kuzunoha"
        set_mc_gender(store.mc_gender)
        if name:
            store.mc_first_name = name

style eui_name_field_text is eui_serif_text:
    size 46
    layout "nobreak"
    color EUI_TEXT

## The on-screen keyboard's own look (controller_input.rpy), in the kit's fonts and colours. Its first font drew small
## letters as capitals, so a name typed with a controller couldn't be read as it was.
init offset = 1

style ckeyboard_input:
    font EUI_FONT_SERIF
    color EUI_WHITE
style ckeyboard_text:
    font EUI_FONT_SANS
    color EUI_WHITE
style ckeyboard_button:
    background "#3a2e4d"
    hover_background EUI_ROSE_DEEP
    selected_background EUI_ROSE_DEEP
    selected_hover_background EUI_ROSE_DEEP
style ckeyboard_button_text:
    font EUI_FONT_SANS
    color EUI_WHITE
style ckeyboard2_button:
    background "#4d3e63"
    hover_background EUI_ROSE_DEEP
    selected_background "#4d3e63"
    selected_hover_background EUI_ROSE_DEEP

init offset = 0

## One of the two characters: the art, with a plate that says who it is and whether it is chosen.
screen eui_profile_character(gender, art, pronouns, button_id, hovered_gender=None):
    $ _on = mc_gender == gender
    $ _typed = eui_name_clean(mc_first_name)
    $ _shown = (_typed if _on and _typed and not eui_name_problem(_typed) else eui_name_default(gender)) + " " + mc_last_name
    button:
        id button_id
        style "empty"
        xysize (560, 876)
        action Function(eui_name_choose, gender)
        hovered SetScreenVariable("hovered_gender", gender)
        unhovered SetScreenVariable("hovered_gender", None)
        selected _on
        alt eui_spoken(_shown, pronouns, L("name_chosen") if _on else None)
        fixed:
            if _on:
                # The chosen one stands on a card that ends behind the name: a veil of light with a rose edge. The night sky still shows through.
                add eui_frame("round12", tint="#c9a6ff", alpha=0.20) pos (44, 40) xysize (472, 800)
                add eui_frame("focus_round") pos (44, 40) xysize (472, 800)
            if art is not None:
                if _on and not eui_reduced_motion():
                    for _x, _y in ((-3, 0), (3, 0), (0, -3), (0, 3)):
                        add Transform(art, fit="contain", xalign=0.5, yalign=1.0, xsize=560, ysize=876, xoffset=_x, yoffset=_y, matrixcolor=TintMatrix("#ba7dff")) at profile_glow_pulse
                # The other one is solid too: a little darker and less coloured, and less so under the pointer.
                add Transform(art, fit="contain", xalign=0.5, yalign=1.0, xsize=560, ysize=876, matrixcolor=(None if _on else EUI_NAME_NEAR if hovered_gender == gender else EUI_NAME_OTHER))
            frame:
                style "empty"
                align (0.5, 1.0)
                xsize 500
                padding (24, 12)
                background eui_frame("card_selected" if _on else "card_hover" if hovered_gender == gender else "card")
                if hovered_gender == gender:
                    foreground eui_frame("focus_round")
                vbox:
                    xalign 0.5
                    spacing 2
                    text _shown style "eui_lead_text" xalign 0.5 text_align 0.5 substitute False
                    hbox:
                        xalign 0.5
                        spacing 12
                        text pronouns style "eui_muted_text" yalign 0.5 yoffset eui_label_nudge(EUI_SIZE_SMALL)
                        if _on:
                            add eui_icon("check_rose", 22) yalign 0.5
                            text L("name_chosen") style "eui_accent_text" yalign 0.5 yoffset eui_label_nudge(EUI_SIZE_GROUP)

screen mc_profile_setup():
    modal True
    default nm_value = EuiNameValue("mc_first_name")
    default hovered_gender = None

    $ nm_problem = eui_name_problem(mc_first_name)
    $ nm_empty = not eui_name_clean(mc_first_name)
    $ nm_pad = eui_controller_there()

    add (im.Scale("gui/menu/protaganist.png", config.screen_width, config.screen_height) if renpy.loadable("gui/menu/protaganist.png") else Solid("#1f1f26"))
    add EuiContrast(Solid("#01061166"), Solid("#060410c8"))

    text L("name_title") style "eui_chrome_title_text" size eui_title_size(60) xalign 0.5 ypos 34 yoffset eui_title_lift(60)
    text L("name_subtitle") style "eui_on_dark_text" size EUI_SIZE_BODY xalign 0.5 ypos 112

    fixed:
        # Below the title, which can be wide.
        pos (50, 184)
        xysize (560, 876)
        use eui_profile_character("female", mc_profile_portrait("gui/characters/Akari.png"), L("name_she"), "name_akari", hovered_gender)
    fixed:
        pos (1310, 184)
        xysize (560, 876)
        use eui_profile_character("male", mc_profile_portrait("gui/characters/Kaito.png"), L("name_he"), "name_kaito", hovered_gender)

    frame:
        style "empty"
        background eui_frame("stitched_shadow")
        xalign 0.5
        # Under the title, in the middle of what is left.
        ypos 610
        yanchor 0.5
        xsize 640
        padding (44, 32, 44, 36)
        vbox:
            xfill True
            spacing 14
            hbox:
                xalign 0.5
                spacing 14
                add eui_line(EUI_LINE_STRONG) xysize (150, 1) yalign 0.5
                add eui_icon("sparkle", 26) yalign 0.5
                add eui_line(EUI_LINE_STRONG) xysize (150, 1) yalign 0.5
            text L("name_first") style "eui_accent_text"
            frame:
                style "empty"
                xysize (552, int(84 * max(1.0, _preferences.font_size)))
                padding (24, 8)
                background eui_frame("card_hover")
                fixed:
                    $ nm_size = eui_fit_size(mc_first_name.replace("[", "[[") or "W", "eui_name_field_text", 46, 480)
                    if nm_empty:
                        text eui_name_default() style "eui_name_field_text" color eui_color(EUI_TEXT_MUTED) xalign 0.5 yalign 0.5 yoffset eui_label_nudge(46)
                    input:
                        id "name_input"
                        value nm_value
                        length EUI_NAME_LONGEST
                        exclude "{}[]"
                        copypaste True
                        style "eui_name_field_text"
                        size nm_size
                        color eui_color(EUI_TEXT)
                        xalign 0.5
                        yalign 0.5
                        yoffset eui_label_nudge(nm_size)
                        if nm_empty:
                            # The cursor stands before the greyed name, not in it.
                            xoffset -(eui_text_size(eui_name_default(), "eui_name_field_text")[0] // 2 + 6)
            frame:
                # Room for two lines, so the panel doesn't move when a reason appears.
                style "empty"
                yminimum int(62 * _preferences.font_size * max(1.0, _preferences.font_line_spacing))
                hbox:
                    spacing 10
                    if nm_problem:
                        add eui_icon("close_rose", 22) yoffset 4
                        text nm_problem style "eui_accent_text" size EUI_SIZE_SMALL xmaximum 510
                    elif nm_empty:
                        text L("name_empty").format(name=eui_name_default()) style "eui_muted_text" xmaximum 540
                    else:
                        text L("name_hint").format(count=EUI_NAME_LONGEST) style "eui_muted_text" xmaximum 540
            add eui_line() xysize (552, 1)
            hbox:
                spacing 18
                box_wrap True
                text L("name_family") style "eui_muted_text" yalign 0.5
                text mc_last_name style "eui_lead_text" yalign 0.5
            null height 4
            if nm_pad:
                use eui_button(L("name_keyboard"), eui_name_keyboard(), xsize=552, button_id="name_keyboard")
            use eui_button(L("name_confirm"), [Function(finalize_mc_profile), SetVariable("mc_profile_done", True), Return(True)], kind="primary",
                           xsize=552, sensitive=(nm_problem is None), alt=eui_spoken(L("name_confirm"), nm_problem), button_id="name_confirm")

    key "focus_up" action Function(eui_name_move, -1)
    key "focus_down" action Function(eui_name_move, 1)
