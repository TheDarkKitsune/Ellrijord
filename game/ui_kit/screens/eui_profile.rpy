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

##   * Phase C, after the owner's fourth concept: two small cards on the left, the chosen character large on the right.
##     They glide in and out when the choice changes, and the scene moves a little with the pointer. With Reduce motion
##     they only fade, and nothing else moves.

define EUI_NAME_LONGEST = 20
# (art, how much larger than the file, the point of the art that goes to the middle of the right side, its top row,
#  the head and shoulders for the card, the light behind them)
define EUI_NAME_ART = {
    "female": ("gui/characters/Akari.png", 1.39, 955, 227, (853, 216, 240, 301), "#ffb3d2"),
    "male": ("gui/characters/Kaito.png", 1.26, 961, 99, (806, 90, 264, 331), "#a9c4ff"),
}
define EUI_NAME_STAGE = (1475, 88)          # where that point goes
define EUI_NAME_LIGHTS = ((820, 180, 16), (960, 360, 11), (1090, 130, 13), (1130, 560, 10), (1240, 250, 9), (1730, 190, 14), (1790, 420, 10),
                          (1840, 640, 13), (890, 640, 9), (1010, 780, 12), (1690, 820, 9))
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
        """Up and Down: Back, the two characters, the on-screen keyboard, Confirm."""
        shown = []
        for wid in ("name_back", "name_akari", "name_kaito", "name_keyboard", "name_confirm"):
            w = renpy.get_widget("mc_profile_setup", wid)
            if w is not None and not (wid == "name_confirm" and eui_name_problem(store.mc_first_name)):
                shown.append(wid)
        focused = renpy.display.focus.get_focused()
        now = [i for i, wid in enumerate(shown) if renpy.get_widget("mc_profile_setup", wid) is focused]
        if now and renpy.display.focus.focus_type == "keyboard":
            at = (now[0] + step) % len(shown)
        else:
            at = len(shown) - 1 if step > 0 else shown.index("name_akari")
        eui_name_focus(shown[at])

    def eui_name_keyboard():
        """The game's own on-screen keyboard, for a controller. Its Done only closes it."""
        return ShowOnscreenInput(prompt=L("name_first"), value=VariableInputValue("mc_first_name", returnable=False),
                                 length=EUI_NAME_LONGEST, exclude="{}[]", done_action=None)

    # ------------------------------------------------------------------ depth

    import types as _eui_name_types
    _eui_depth = _eui_name_types.SimpleNamespace(x=0.0, y=0.0, st=None)

    class EuiDepth(renpy.Displayable):
        """Moves `child` by up to `depth` pixels against the pointer, so near things move more than far ones. It draws again
        only while something moves, and never moves with Reduce motion."""

        def __init__(self, child, depth, **properties):
            super(EuiDepth, self).__init__(**properties)
            self.child, self.depth = renpy.displayable(child), depth

        def render(self, width, height, st, at):
            import time
            now, depth = time.time(), _eui_depth
            goal = (0.0, 0.0)
            if not eui_reduced_motion():
                x, y = renpy.get_mouse_pos()
                goal = (max(-1.0, min(1.0, x / 960.0 - 1)), max(-1.0, min(1.0, y / 540.0 - 1)))
            # Several of these share one place, which moves once a frame.
            passed = min(0.05, max(0.0, now - (depth.st or now)))
            depth.st = now
            step = 1.0 if eui_reduced_motion() else min(1.0, passed * 5)
            depth.x += (goal[0] - depth.x) * step
            depth.y += (goal[1] - depth.y) * step
            child = renpy.render(self.child, width, height, st, at)
            rv = renpy.Render(*child.get_size())
            rv.subpixel_blit(child, (-depth.x * self.depth, -depth.y * self.depth * 0.6))
            if abs(goal[0] - depth.x) + abs(goal[1] - depth.y) > 0.004:
                renpy.redraw(self, 0)
            return rv

        def event(self, ev, x, y, st):
            import pygame
            if ev.type == pygame.MOUSEMOTION and not eui_reduced_motion():
                renpy.redraw(self, 0)
            return None

        def visit(self):
            return [self.child]

    def eui_name_portrait(gender):
        """A character's head and shoulders over the night sky, for their card."""
        art, _zoom, _x, _y, crop, _light = EUI_NAME_ART[gender]
        size = (126, 158)
        if not renpy.loadable(art):
            return Null(*size)
        sky = Transform(EUI_ROOT + "derived/backdrop_observatory.jpg", crop=((380, 20, 200, 250) if gender == "female" else (1130, 150, 200, 250)), xysize=size,
                        matrixcolor=TintMatrix("#8a78b8" if gender == "female" else "#7f97c9"))
        picture = Fixed(sky, Transform(art, crop=crop, xysize=size), xysize=size)
        return AlphaMask(picture, Transform(eui_frame("round12", tint="#ffffff"), xysize=size))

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
    size 40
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

## The chosen character comes in from the right while the other one leaves to the left. Without `moving` they only fade.
transform eui_name_swoop(moving=True):
    subpixel True
    on appear:
        alpha 1.0 xoffset 0 yoffset 0
    on show:
        alpha 0.0 xoffset (260 if moving else 0) yoffset (36 if moving else 0)
        parallel:
            easeout_cubic (0.55 if moving else 0.2) xoffset 0 yoffset 0
        parallel:
            linear (0.3 if moving else 0.2) alpha 1.0
    on hide:
        parallel:
            easein_cubic (0.32 if moving else 0.2) xoffset (-200 if moving else 0)
        parallel:
            linear (0.28 if moving else 0.2) alpha 0.0

transform eui_name_light(wait=0.0, moving=True):
    subpixel True
    alpha (0.15 if moving else 0.55) yoffset 0
    pause wait
    block:
        parallel:
            ease 2.6 alpha (0.85 if moving else 0.55)
            ease 2.6 alpha (0.15 if moving else 0.55)
        parallel:
            ease 5.2 yoffset (-16 if moving else 0)
        yoffset 0
        repeat

## A character's card: portrait, name, pronouns, and whether they are chosen.
screen eui_profile_card(gender, pronouns, button_id):
    $ _on = mc_gender == gender
    $ _name = eui_name_default(gender)
    button:
        id button_id
        style "empty"
        xysize (342, 200 if eui_settings_large() else 184)
        padding (13, 13)
        action Function(eui_name_choose, gender)
        selected _on
        alt eui_spoken(_name + " " + mc_last_name, pronouns, L("name_chosen") if _on else None)
        background eui_frame("card_selected" if _on else "card")
        hover_background eui_frame("card_selected" if _on else "card_hover")
        hover_foreground eui_frame("focus_round")
        hbox:
            spacing 16
            add eui_name_portrait(gender) yalign 0.5
            vbox:
                yalign 0.5
                spacing (-6 - eui_line_extra(28) if eui_settings_large() else 6)
                text _name style "eui_lead_text" size eui_fit_size(_name, "eui_lead_text", 34, 168)
                text pronouns style "eui_muted_text" size eui_fit_size(pronouns, "eui_muted_text", EUI_SIZE_LABEL, 168) layout "nobreak"
                hbox:
                    spacing 8
                    if _on:
                        add eui_icon("check_rose", 22) yalign 0.5
                        text L("name_chosen") style "eui_accent_text" size eui_fit_size(L("name_chosen"), "eui_accent_text", EUI_SIZE_LABEL, 138) layout "nobreak" yalign 0.5 yoffset eui_label_nudge(EUI_SIZE_LABEL)
                    else:
                        # Room for the word, so nothing moves when the choice changes.
                        null height eui_text_size(L("name_chosen"), "eui_accent_text")[1]

screen mc_profile_setup():
    modal True
    default nm_value = EuiNameValue("mc_first_name")

    $ nm_problem = eui_name_problem(mc_first_name)
    $ nm_typed = eui_name_clean(mc_first_name)
    $ nm_empty = not nm_typed
    $ nm_pad = eui_controller_there()
    $ nm_large = eui_settings_large()
    $ nm_moving = not eui_reduced_motion()
    $ nm_full = (nm_typed if nm_typed and not nm_problem else eui_name_default()) + " " + mc_last_name
    $ nm_who = L("name_she") if mc_gender == "female" else L("name_he")

    # The scene, a little larger than the screen, so that no edge shows when it moves.
    add EuiDepth(Transform(EUI_ROOT + "derived/backdrop_observatory.jpg", zoom=1.02), 12) pos (-19, -11)
    add EuiContrast(Solid("#0d061a30"), Solid("#060410c8"))

    for _x, (_g, (_art, _zoom, _ax, _ay, _crop, _light)) in enumerate(sorted(EUI_NAME_ART.items())):
        showif mc_gender == _g:
            fixed:
                at eui_name_swoop(nm_moving)
                if not eui_high_contrast():
                    add Transform(eui_image("derived/glow"), xysize=(1000, 1160), matrixcolor=TintMatrix(_light), alpha=0.5) pos (EUI_NAME_STAGE[0], 520) anchor (0.5, 0.5)
                if renpy.loadable(_art):
                    add EuiDepth(Transform(_art, zoom=_zoom, subpixel=True), 22) pos (EUI_NAME_STAGE[0] - int(_ax * _zoom), EUI_NAME_STAGE[1] - int(_ay * _zoom))
    if not eui_high_contrast():
        for _i, (_x, _y, _d) in enumerate(EUI_NAME_LIGHTS):
            add Transform(eui_image("derived/glow"), xysize=(_d * 2, _d * 2), matrixcolor=TintMatrix("#fff0cf" if _i % 2 else "#e9d3ff")) at eui_name_light(_i * 0.47 % 2.6, nm_moving) pos (_x, _y)

    # Who that is, under them.
    frame:
        style "empty"
        background eui_frame("card_selected")
        pos (1400, 1037)
        anchor (0.5, 1.0)
        xsize 640
        yminimum 113
        padding (24, 12)
        vbox:
            align (0.5, 0.5)
            spacing 4 - eui_line_extra(34)
            text nm_full style "eui_lead_text" size 34 xalign 0.5 text_align 0.5 substitute False
            hbox:
                xalign 0.5
                spacing 12
                text nm_who style "eui_muted_text" size EUI_SIZE_LABEL yalign 0.5 yoffset eui_label_nudge(EUI_SIZE_LABEL)
                add eui_icon("check_rose", 22) yalign 0.5
                text L("name_chosen") style "eui_accent_text" size EUI_SIZE_LABEL yalign 0.5 yoffset eui_label_nudge(EUI_SIZE_LABEL)

    # Back goes to the main menu, after asking. There is nothing before this but the opening.
    $ nm_back_w = eui_pill_width("‹  " + L("qm_back"), "md", 166)
    fixed:
        pos (62, 43)
        xysize (nm_back_w, 56)
        use eui_button("‹  " + L("qm_back"), MainMenu(confirm=True), size="md", xsize=nm_back_w, button_id="name_back", alt=L("st_back_main_menu"))

    # Large text: the title goes beside Back, and the panel gets the room.
    if nm_large:
        text L("name_title") style "eui_chrome_title_text" size eui_word_size(L("name_title"), "eui_chrome_title_text", eui_title_size(50), 700) pos (62 + nm_back_w + 34, 70) yanchor 0.5 yoffset eui_label_nudge(50)
    else:
        text L("name_title") style "eui_chrome_title_text" size eui_title_size(68) pos (121, 126) yoffset eui_title_lift(68)
        text L("name_subtitle") style "eui_on_dark_text" size 26 pos (122, 222)
        fixed:
            pos (121, 266)
            xysize (270, 30)
            add Solid(eui_color(EUI_GOLD_LINE)) xysize (270, 2) yalign 0.5
            add eui_frame("round12", tint="#120c1c") xysize (42, 30) align (0.5, 0.5)
            add eui_icon("sparkle", 22) align (0.5, 0.5)

    hbox:
        pos (121, 134 if nm_large else 329)
        spacing 28
        use eui_profile_card("female", L("name_she"), "name_akari")
        use eui_profile_card("male", L("name_he"), "name_kaito")

    frame:
        style "empty"
        background eui_frame("stitched_shadow")
        pos (121, 354 if nm_large else 543)
        xsize 712
        padding (42, 20 if nm_large else 24, 42, 26)
        vbox:
            xfill True
            spacing (8 if nm_large else 10)
            if not nm_large:
                text L("name_panel") style "eui_subheading_text" size 38 xalign 0.5
            text L("name_first") style "eui_accent_text" size EUI_SIZE_BODY
            frame:
                style "empty"
                xysize (628, int(71 * max(1.0, _preferences.font_size)))
                padding (24, 6)
                background eui_frame("card_hover")
                fixed:
                    $ nm_size = eui_fit_size(mc_first_name.replace("[", "[[") or "W", "eui_name_field_text", 40, 560)
                    if nm_empty:
                        text eui_name_default() style "eui_name_field_text" color eui_color(EUI_TEXT_MUTED) xalign 0.5 yalign 0.5 yoffset eui_label_nudge(40)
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
                # Room for the longest reason, so the panel doesn't move when it appears.
                style "empty"
                yminimum (int(56 * _preferences.font_size * max(1.0, _preferences.font_line_spacing)) if nm_large else 32)
                hbox:
                    spacing 10
                    if nm_problem:
                        add eui_icon("close_rose", 22) yoffset 4
                        text nm_problem style "eui_accent_text" size EUI_SIZE_SMALL xmaximum 590
                    elif nm_empty:
                        text L("name_empty").format(name=eui_name_default()) style "eui_muted_text" xmaximum 624
                    else:
                        text L("name_hint").format(count=EUI_NAME_LONGEST) style "eui_muted_text" xmaximum 624
            add eui_line() xysize (628, 1)
            side "l r":
                xfill True
                text L("name_family") style "eui_muted_text" size EUI_SIZE_LABEL yalign 0.5 yoffset eui_label_nudge(EUI_SIZE_LABEL)
                text mc_last_name style "eui_lead_text" size 32 yalign 0.5
            null height (0 if nm_large else 2)
            if nm_pad:
                use eui_button(L("name_keyboard"), eui_name_keyboard(), xsize=628, button_id="name_keyboard")
            use eui_button(L("name_confirm"), [Function(finalize_mc_profile), SetVariable("mc_profile_done", True), Return(True)], kind="primary", size="menu",
                           xsize=628, sensitive=(nm_problem is None), alt=eui_spoken(L("name_confirm"), nm_problem), button_id="name_confirm")

    key "focus_up" action Function(eui_name_move, -1)
    key "focus_down" action Function(eui_name_move, 1)
