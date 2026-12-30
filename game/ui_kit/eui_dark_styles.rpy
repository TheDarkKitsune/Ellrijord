## Ellrijord UI kit (UI Pass 2, Phase C): the two dark dialogue styles, Classic and KOMIC, after the owner's designs.
##
##   Classic   a dark window under a long curve, Lora, the speaker's portrait in a cream frame, names and choices in
##             capitals, outlined round quick buttons.
##   KOMIC     no window at all: the scene darkens evenly towards the bottom, with centred words in Nunito, pill-shaped
##             choices and cream round quick buttons.
##
## How a window grows, scrolls and turns pages is shared with the Ellrijord style (eui_dialogue.rpy). The windows below are
## the ones the story and the Settings preview both draw. Art: tools/build_ui_kit_assets.py.

define EUI_NAME_PINK = "#f7b2d0"

# Classic, in canvas pixels.
define EUI_CLASSIC_CURVE = 100              # rows of the art that don't stretch
define EUI_CLASSIC_HEIGHT = 370             # the least it is tall, at the curve's highest point
define EUI_CLASSIC_NAME_TOP = 54
define EUI_CLASSIC_WORDS_TOP = 92           # without a name
define EUI_CLASSIC_GAP = 12                 # name to words
define EUI_CLASSIC_BOTTOM = 95              # the quick menu's row
define EUI_CLASSIC_LEFT = (381, 533)        # where words start: without a portrait, with one
define EUI_CLASSIC_WIDTH = 1157
define EUI_CLASSIC_PORTRAIT = (276, 38, 226)    # left, top, size
define EUI_CLASSIC_STRIP = 80               # the band behind the quick menu when there is no window

# KOMIC.
define EUI_KOMIC_FADE = 150                 # the gradient above the window's own height
define EUI_KOMIC_HEIGHT = 340
define EUI_KOMIC_PAD_TOP = 20
define EUI_KOMIC_PAD_BOTTOM = 84
define EUI_KOMIC_WIDTH = 1400
define EUI_KOMIC_GAP = 14
define EUI_KOMIC_STRENGTH = (0.74, 0.84, 0.95)      # at 40, 80 and 100% window opacity (tools/check_ui_contrast.py)

# Where the round quick buttons are.
define EUI_ROUND_QUICK = (1237, 1008, 50, 13)       # left, top, size, gap

init -15 python:
    import re as _eui_re

    # ------------------------------------------------------------------ names

    def eui_caps(text):
        """The words in capitals; text tags stay as they are."""
        return _eui_re.sub(r"\{\{|\{[^}]*\}|[^{]+", lambda m: m.group(0) if m.group(0).startswith("{") else m.group(0).upper(), str(text))

    # Who speaks the line on the screen: True for the player's own character, False for anybody else, None if it can't be told.
    _eui_speaking = [None]

    def eui_note_speaker(who, *args, **kwargs):
        """Runs before every line. A player may choose the name of somebody else, so the name alone doesn't say who speaks (bug #23)."""
        name = getattr(who, "name", None)
        _eui_speaking[0] = "mc_first_name" in name if isinstance(name, str) and not getattr(who, "dynamic", False) else None
        return args, kwargs

    config.say_arguments_callback = eui_note_speaker

    def eui_is_player(who):
        """Is this line the player's own character?"""
        name = renpy.filter_text_tags(str(who or ""), allow=[]).strip().lower()
        return bool(name) and _eui_speaking[0] is not False and name == str(getattr(store, "mc_first_name", "") or "").strip().lower()

    def _eui_luminance(rgb):
        r, g, b = (c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb)
        return 0.2126 * r + 0.7152 * g + 0.0722 * b

    _eui_readable = {}

    def eui_readable(color, behind, ratio=4.6):
        """`color` itself, or as little lighter (or, on paper, darker) as it takes to read on `behind`."""
        key = (str(color), str(behind), ratio)
        rv = _eui_readable.get(key)
        if rv is None:
            back = _eui_luminance(Color(behind).rgb)
            to = Color("#ffffff" if back < 0.18 else "#000000")
            rv = Color(color)
            for step in range(41):
                rv = Color(color).interpolate(to, step / 40.0)
                a, b = sorted((_eui_luminance(rv.rgb), back))
                if (b + 0.05) / (a + 0.05) >= ratio:
                    break
            rv = _eui_readable[key] = rv.hexcode[:7]
        return rv

    # The surface a name stands on where it is hardest to read, by style. Every character keeps the colour the script gives them.
    EUI_NAME_BEHIND = {"classic": "#221d27", "komic": "#535058", "ellrijord": "#fffaf4"}

    def eui_speaker(who, caps=False):
        """The speaker's name as the window shows it: in the character's own colour, adjusted to read there."""
        style = pref_dialogue_window_style_key()
        style = style if style in EUI_NAME_BEHIND else "classic"
        usual = {"classic": EUI_NAME_PINK, "komic": "#ffd9e6", "ellrijord": "#55365f" if eui_is_player(who) else EUI_ROSE_DEEP}[style]
        if eui_high_contrast():
            color = EUI_HC_INK if style == "ellrijord" else "#fffaf2"
        else:
            own = renpy.get_widget_properties("who").get("color") if renpy.current_screen() is not None else None
            color = eui_readable(own, EUI_NAME_BEHIND[style]) if own and not eui_is_player(who) else usual
        return "{color=%s}%s{/color}" % (color, eui_caps(who) if caps else who)

    # ------------------------------------------------------------------ Classic

    def eui_classic_window():
        art = "window_high_contrast" if eui_high_contrast() else "window"
        return Frame(EUI_ROOT + "classic/%s.png" % art, 0, EUI_CLASSIC_CURVE, 0, 4)

    _eui_classic_sizes = {}

    def eui_classic_name_size(who):
        """48, or as much smaller (down to 30) as a very long name needs to stay on one line."""
        who, prefs = eui_caps(who), _preferences
        key = (who, prefs.font_size, prefs.font_transform)
        rv = _eui_classic_sizes.get(key)
        if rv is None:
            if len(_eui_classic_sizes) > 100:
                _eui_classic_sizes.clear()
            wide = Text(who, substitute=False, style="say_label", font=EUI_FONT_SERIF, instance="bold", size=48, layout="nobreak").size(width=9000)[0]
            rv = _eui_classic_sizes[key] = max(30, min(48, int(48 * (EUI_CLASSIC_WIDTH - 108) / float(max(1, wide)))))
        return rv

    def eui_classic_text(kind, who=None):
        """The look of Classic's "name" or "words"; the same for the real window and its Settings preview."""
        if kind == "name":
            return dict(font=EUI_FONT_SERIF, instance="bold", size=eui_classic_name_size(who), color=EUI_NAME_PINK, outlines=[], text_align=0.0, xalign=0.0, line_spacing=0)
        return dict(font=EUI_FONT_SERIF, size=34, line_spacing=2, color=pref_dialogue_text_color(), outlines=[], adjust_spacing=False,
                    text_align=0.0, xalign=None, xpos=0, xanchor=0.0, ypos=0, yanchor=0.0, xsize=None, xmaximum=EUI_CLASSIC_WIDTH)

    # ------------------------------------------------------------------ KOMIC

    def eui_komic_alpha(opacity):
        """The gradient's strength for the Window opacity setting (0.4 to 1). Words stay readable over a white scene at
        the lowest setting."""
        low, usual, high = EUI_KOMIC_STRENGTH
        opacity = max(0.4, min(1.0, float(opacity or 0.0)))
        return low + (opacity - 0.4) / 0.4 * (usual - low) if opacity < 0.8 else usual + (opacity - 0.8) / 0.2 * (high - usual)

    def eui_komic_window():
        """What darkens the scene behind KOMIC's words, at any size; it starts above the window's own box."""
        if eui_high_contrast():
            return EUI_HC_WINDOW
        glow = Frame(EUI_ROOT + "komic/window.png", 0, EUI_KOMIC_FADE, 0, 4)
        return EuiOutset(Transform(glow, alpha=eui_komic_alpha(pref_visual_value("pref_textbox_opacity", 0.80))), 0, EUI_KOMIC_FADE, 0, 0)

    def eui_komic_text(kind):
        """The look of KOMIC's "name" or "words"; the same for the real window and its Settings preview."""
        hc = eui_high_contrast()
        if kind == "name":
            return dict(font=EUI_FONT_SANS, instance="bold", size=27, xalign=0.5, text_align=0.5, xmaximum=EUI_KOMIC_WIDTH, xsize=None, line_spacing=0,
                        color="#ffd9e6", outlines=[(2, "#000000f6" if hc else "#17111c80", 0, 0)])
        return dict(font=EUI_FONT_SANS, size=44, xmaximum=EUI_KOMIC_WIDTH, xsize=None, xpos=0.5, xanchor=0.5, ypos=0, adjust_spacing=False, line_spacing=0,
                    text_align=0.5, color=pref_dialogue_text_color(), outlines=[(2, "#000000f2" if hc else "#17111c80", 0, 0)])

    # ------------------------------------------------------------------ the round quick menu

    def eui_round_button(state):
        folder = "high_contrast" if eui_high_contrast() else "komic" if pref_uses_komic_ui() else "classic"
        return EuiOutset(Transform(eui_image("%s/round_%s" % (folder, state)), xysize=(62, 62)), 6)

    def eui_round_ink(state):
        """The colour of the sign on it."""
        if eui_high_contrast():
            return "#120c1c" if state == "on" else "#ffffff"
        if pref_uses_komic_ui():
            return "#ffffff" if state == "on" else "#4a3631"
        return "#33202c" if state == "on" else "#fffaf4"

## Classic's window: the curve, the portrait, the name with its short line, and the words (transcluded).
screen eui_classic_box(who, layout, portrait=None):
    $ _left = EUI_CLASSIC_LEFT[1 if portrait is not None else 0]
    window:
        id "window"
        style "empty"
        xpos 0
        xanchor 0.0
        ypos 1080 - layout.height
        yanchor 0.0
        xysize (1920, layout.height)
        padding (0, 0)
        background eui_classic_window()
        fixed:
            if portrait is not None:
                fixed:
                    pos EUI_CLASSIC_PORTRAIT[:2]
                    xysize (EUI_CLASSIC_PORTRAIT[2], EUI_CLASSIC_PORTRAIT[2])
                    add eui_image("classic/portrait_back")
                    add portrait align (0.5, 0.5)
                    add eui_image("classic/portrait_ring")
            vbox:
                pos (_left, EUI_CLASSIC_NAME_TOP if who else EUI_CLASSIC_WORDS_TOP)
                if who:
                    hbox:
                        spacing 26
                        text eui_speaker(who, caps=True) id "who" alt str(who) xmaximum EUI_CLASSIC_WIDTH - 104 substitute False properties eui_classic_text("name", who)
                        add Solid("#faece4") xysize (78, 2) yalign 0.56 yoffset -eui_label_nudge(48)
                    null height EUI_CLASSIC_GAP
                fixed:
                    xysize (EUI_CLASSIC_WIDTH + 60, layout.view)
                    transclude

## KOMIC's: only the words, over the darkened scene.
screen eui_komic_box(who, layout):
    window:
        id "window"
        style "empty"
        xalign 0.5
        yalign 1.0
        xysize (1920, layout.height)
        padding (0, EUI_KOMIC_PAD_TOP, 0, EUI_KOMIC_PAD_BOTTOM)
        background eui_komic_window()
        vbox:
            xalign 0.5
            # A line with a name starts at the top, so the name stays in its place; narration sits in the middle.
            yalign (0.0 if who else 0.5)
            spacing EUI_KOMIC_GAP
            if who:
                text eui_speaker(who, caps=True) id "who" alt str(who) substitute False properties eui_komic_text("name")
            transclude

## At the end of the words: a diamond when the story waits, a note when there is more to read.
screen eui_dark_continue(layout, more=False):
    if more:
        hbox:
            anchor (0.5, 0.5)
            pos (960, 1032)
            spacing 10
            text "▼" font EUI_KOMIC_FONT size 18 color "#ffffff" yalign 0.5 yoffset eui_label_nudge(18)
            text L("say_more") style "eui_text" size 20 color "#ffffff" outlines [(2, "#000000d0", 0, 0)] yalign 0.5 yoffset eui_label_nudge(20)
    else:
        add eui_sign("diamond", 42, "#fde9e2") at eui_story_bob(not eui_reduced_motion()):
            anchor (0.5, 0.5)
            # KOMIC's is nearer to its words while they leave room for it.
            pos (960, 960 if pref_uses_komic_ui() and layout.height <= EUI_KOMIC_HEIGHT and layout.words < 130 else 1032)

################################################################################
## The round quick menu (Classic and KOMIC)
################################################################################

## One button. Its name shows over it while it has the focus. `live` False: a picture of it, for the Settings preview.
screen eui_round_quick_button(icon, label, action, alternate=None, selected=False, live=True):
    $ _sign = "story/icon_" + icon
    button:
        style "empty"
        xysize (50, 50)
        if live:
            action action
            if alternate is not None:
                alternate alternate
            hovered SetScreenVariable("clean_quick_tab", label)
            unhovered SetScreenVariable("clean_quick_tab", None)
        else:
            action None
        selected selected
        alt label
        background eui_round_button("on" if selected else "idle")
        hover_background eui_round_button("hover")
        # The Settings preview's buttons can't be pressed; they look as they do in the story.
        insensitive_background Transform(eui_round_button("idle"), alpha=(0.45 if live else 1.0))
        foreground Transform(eui_sign(_sign, 28, eui_round_ink("on" if selected else "idle")), align=(0.5, 0.5))
        hover_foreground Transform(eui_sign(_sign, 28, eui_round_ink("hover")), align=(0.5, 0.5))

screen eui_round_quick_menu(clean_quick_tab=None, live=True, strip=False):
    $ _left, _top, _size, _gap = EUI_ROUND_QUICK
    # Without a dialogue window, Classic's outlined buttons get a dark band to stand on.
    if strip and not pref_uses_komic_ui():
        add Solid("#17111ceb") xysize (1920, EUI_CLASSIC_STRIP) yalign 1.0
    # The name goes over its own button; over the last ones it ends at the button's edge, to stay on the screen.
    $ _names = [L("qm_" + n) for n in EUI_STORY_QUICK]
    if clean_quick_tab in _names:
        $ _at = _names.index(clean_quick_tab)
        $ _middle = _left + _size // 2 + _at * (_size + _gap)
        frame:
            style "empty"
            anchor ((1.0 if _at > 6 else 0.5), 1.0)
            pos ((_middle + _size // 2 if _at > 6 else _middle), _top - 9)
            background eui_frame("round12", tint="#0a090e")
            padding (12, 3)
            text clean_quick_tab style "eui_text" size 20 color "#ffffff" layout "nobreak"
    hbox:
        pos (_left, _top)
        spacing _gap
        use eui_round_quick_button("back", L("qm_back"), Rollback(), live=live)
        use eui_round_quick_button("history", L("qm_history"), ShowMenu("history"), live=live)
        use eui_round_quick_button("auto", L("qm_auto"), Preference("auto-forward", "toggle"), selected=(live and preferences.afm_enable), live=live)
        use eui_round_quick_button("skip", L("qm_skip"), Skip(), alternate=Skip(fast=True, confirm=True), selected=(live and bool(renpy.is_skipping())), live=live)
        use eui_round_quick_button("save", L("qm_save"), ShowMenu("save"), live=live)
        use eui_round_quick_button("load", L("qm_load"), ShowMenu("load"), live=live)
        use eui_round_quick_button("quick_save", L("qm_quick_save"), QuickSave(), live=live)
        use eui_round_quick_button("quick_load", L("qm_quick_load"), QuickLoad(), live=live)
        use eui_round_quick_button("menu", L("qm_menu"), ShowMenu("showmenu"), live=live)
        use eui_round_quick_button("settings", L("qm_settings"), ShowMenu("preferences"), live=live)
