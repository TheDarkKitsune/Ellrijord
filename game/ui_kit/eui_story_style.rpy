## Ellrijord UI kit (UI Pass 2, B3): the "Ellrijord" dialogue style.
##
## The kit's cream, stitched paper: a cream plate for the speaker's name, a lavender one for the player's own, a small
## gold divider for narration (Phase C, after the owner's designs), and the speaker as a frameless cutout that fades into
## the paper, at the left, at the right or not at all (Settings, Display: Portrait position). It is narrower
## than Classic and KOMIC, so more of the scene shows. It is what new
## players start with, and what Reset to defaults gives (VISUAL_PREF_DEFAULTS in preferences.rpy). Everybody else
## keeps the style they had: see eui_known_player() below.
##
## How the window grows, scrolls and turns pages is shared with the other styles (eui_dialogue.rpy). The window below is
## the one the story and the Settings preview both draw.

define EUI_STORY_LEFT = 257                 # the paper: left edge, width, bottom edge and least height
define EUI_STORY_WIDE = 1406
define EUI_STORY_BOTTOM = 981
define EUI_STORY_LEAST = 222                # two lines at the usual text size
define EUI_STORY_PAD = 61                   # paper edge to words, left and right
define EUI_STORY_PAD_TOP = 40               # above them, under a name plate
define EUI_STORY_PAD_NARRATION = 66         # above them, under the divider
define EUI_STORY_PAD_BOTTOM = 40
define EUI_STORY_PORTRAIT = (232, 300)      # the room for a portrait: width, height. Hair and ears may stand above the paper
define EUI_STORY_PORTRAIT_IN = (12, 12)     # from the paper's side and lower edge to that room
define EUI_STORY_PORTRAIT_HEAD = (170, 214) # everybody's head: crown to chin, and the top of the room to the chin
define EUI_STORY_BESIDE_PORTRAIT = 270      # paper edge to words on the portrait's side
define EUI_STORY_PLATE_IN = 23              # how far the name plate reaches down into the paper
define EUI_STORY_PLATE_LEAST = 59
define EUI_STORY_PLATE_WIDE = 233           # the least it is wide
define EUI_STORY_REACH = 40                 # the portrait and the shadow stand out this far to the left
define EUI_STORY_BAR = (1003, 55)           # the quick menu: top, height
define EUI_STORY_BAR_WIDE = 1566
define EUI_STORY_QUICK = ("back", "history", "auto", "skip", "save", "load", "quick_save", "quick_load", "menu", "settings")
define EUI_STORY_NIGHT = "#21192f"

## The speakers' portraits. To add one, put a picture with a transparent background in this folder, named after the speaker:
## tsuki.webp, lady_ender.png. Nothing else is needed when the camera stood as it did for Tsuki. Otherwise say here where the
## head is, in parts of the picture: (middle from the left, crown without ears from the top, chin from the top). Every head
## is then drawn at the same size and height. The pictures themselves are never changed. Somebody without a picture here
## keeps the older round one (gui/hud/portraits), without its white ring.
define EUI_STORY_PORTRAITS = "gui/dialogue_portraits/"
define EUI_STORY_HEAD = (0.471, 0.213, 0.667)
define EUI_STORY_HEADS = {}

# Before anything else of the game writes to the persistent data.
init -999 python:
    def eui_known_player():
        """True when somebody has played on this computer before, in any version. An update is not a new game.

        Every version so far has written its settings (pref_...) and its `default persistent.` values at its first start, so
        any value of the game's own is proof. So is what Ren'Py remembers about pictures and sounds, and so is a save. What it
        remembers about lines read (_seen_ever) is not: starting the game puts an entry there, on a new computer too."""
        kept = vars(persistent)
        if any(value is not None for name, value in kept.items() if not name.startswith("_")):
            return True
        if any(kept.get(name) for name in ("_seen_images", "_seen_audio", "_seen_translates", "_chosen")):
            return True
        return bool(renpy.list_slots())

    # The style is asked for once, here. A player from before the choice existed had Classic, so that is what they keep.
    if persistent.pref_dialogue_window_style is None:
        persistent.pref_dialogue_window_style = "classic" if eui_known_player() else "ellrijord"

init -15 python:
    def eui_story_style(style_name=None):
        """True when the Ellrijord dialogue style is chosen."""
        return pref_dialogue_window_style_key(style_name) == "ellrijord"

    def eui_story_alpha(opacity):
        """The paper's strength for the Window opacity setting (0.4 to 1): 0.7 to 1. Ink on it stays above 4.5:1 over a
        black scene at the lowest setting (tools/check_ui_contrast.py)."""
        opacity = max(0.4, min(1.0, float(opacity or 0.0)))
        return 0.7 + (opacity - 0.4) / 0.4 * 0.26 if opacity < 0.8 else 0.96 + (opacity - 0.8) / 0.2 * 0.04

    def eui_story_paper():
        if eui_high_contrast():
            return eui_frame("shadow")
        return Transform(eui_frame("dialogue_box"), alpha=eui_story_alpha(pref_visual_value("pref_textbox_opacity", 0.8)))

    def eui_story_plate(player=False):
        return Frame(eui_image("story/nameplate_player" if player else "story/nameplate"), 29, 29) if not eui_high_contrast() else eui_hc_frame("cap_normal", (25, 24, 25, 24))

    def eui_story_text(kind):
        """The look of the speaker's "name" or the "words"; the same for the real window and its Settings preview."""
        hc = eui_high_contrast()
        if kind == "name":
            return dict(font=EUI_FONT_SANS, instance="bold", size=29, color=(EUI_HC_INK if hc else EUI_ROSE_DEEP),
                        outlines=[], text_align=0.5, xalign=0.5, line_spacing=0)
        return dict(font=EUI_FONT_SERIF, size=EUI_SIZE_STORY, line_spacing=6, color=(EUI_HC_INK if hc else EUI_TEXT), outlines=[],
                    text_align=0.0, xalign=None, xpos=0, xanchor=0.0, ypos=0, yanchor=0.0, xsize=None, adjust_spacing=False)

    _eui_story_portraits = {}

    def eui_story_portrait_file(who):
        """The speaker's own frameless picture, or None."""
        key = pref_dialogue_speaker_key(who)
        for name in ([key] + key.split("_") if key else []):
            for end in (".webp", ".png"):
                if renpy.loadable(EUI_STORY_PORTRAITS + name + end):
                    return EUI_STORY_PORTRAITS + name + end
        return None

    def eui_story_portrait(who):
        """The speaker's portrait, as large as the room for it; None when there is none or the player hides portraits."""
        if pref_dialogue_portrait_position() == "hidden":
            return None
        cutout = eui_story_portrait_file(who)
        path = cutout or pref_dialogue_speaker_portrait(who)
        if path is None:
            return None
        rv = _eui_story_portraits.get(path)
        if rv is None:
            wide, tall = EUI_STORY_PORTRAIT
            if cutout:
                w, h = renpy.image_size(path)
                middle, crown, chin = EUI_STORY_HEADS.get(path[len(EUI_STORY_PORTRAITS):].rpartition(".")[0], EUI_STORY_HEAD)
                head, down = EUI_STORY_PORTRAIT_HEAD
                zoom = head / ((chin - crown) * h)
                picture = Transform(path, zoom=zoom, anchor=(0, 0), pos=(int(wide / 2 - middle * w * zoom), int(down - chin * h * zoom)))
                rv = AlphaMask(Fixed(picture, xysize=(wide, tall)), Transform(eui_image("story/portrait_fade"), xysize=(wide, tall)))
            else:
                size = 208
                disc = AlphaMask(pref_dialogue_speaker_portrait_displayable(who, size=(size, size)), Transform(eui_image("story/portrait_disc"), xysize=(size, size)))
                rv = Fixed(Transform(disc, xalign=0.5, yalign=1.0), xysize=(wide, tall))
            _eui_story_portraits[path] = rv
        return rv

    def eui_story_widths(portrait):
        """(where the words start on the paper, how wide they may be, how wide a name may be)."""
        beside = EUI_STORY_BESIDE_PORTRAIT if portrait else EUI_STORY_PAD
        if portrait and pref_dialogue_portrait_position() == "right":
            return EUI_STORY_PAD, EUI_STORY_WIDE - EUI_STORY_PAD - beside, EUI_STORY_WIDE - EUI_STORY_PAD - beside - 60
        return beside, EUI_STORY_WIDE - beside - EUI_STORY_PAD, EUI_STORY_WIDE - beside - 120

    def eui_story_choice(focus=False):
        """A story choice's shape: paper with an edge that shows on any scene; rose in focus."""
        name = "story/choice" + ("_hover" if focus else "") + ("_high_contrast" if eui_high_contrast() else "")
        # Whole stitches only, and none on the corners' way.
        return EuiOutset(Frame(eui_image(name), 38, 38, 38, 40, tile="integer"), 8, 8, 8, 10)

    def eui_story_quick_labels():
        """The gap between the quick menu's buttons when their names fit beside their icons, or None: then the name shows
        over the button in focus."""
        if _preferences.font_size > 1.1 or eui_settings_large():
            return None
        names = [L("qm_" + n) for n in EUI_STORY_QUICK]
        look = dict(style="eui_text", font=EUI_FONT_SANS, instance="bold", size=EUI_SIZE_CAPTION, layout="nobreak")
        spare = EUI_STORY_BAR_WIDE - 40 - sum(int(Text(n, substitute=False, **look).size(width=2000)[0]) + 54 for n in names)
        return min(24, spare // (len(names) - 1)) if spare >= 0 else None

transform eui_story_bob(moving=True):
    yoffset 0
    pause 0.6
    ease 0.45 yoffset (-7 if moving else 0)
    ease 0.45 yoffset 0
    repeat

## The window: paper, name plate and portrait, around the words (transcluded).
screen eui_story_window(who, layout):
    $ _portrait = eui_story_portrait(who)
    $ _start, _wide, _name_wide = eui_story_widths(_portrait is not None)
    $ _paper_top = layout.plate - EUI_STORY_PLATE_IN if who else 0
    window:
        id "window"
        style "empty"
        xpos EUI_STORY_LEFT - EUI_STORY_REACH
        xanchor 0.0
        ypos 1080 - layout.height
        yanchor 0.0
        xysize (EUI_STORY_WIDE + 2 * EUI_STORY_REACH, layout.height - (1080 - EUI_STORY_BOTTOM))
        padding (0, 0)
        background None
        fixed:
            fixed:
                pos (EUI_STORY_REACH, _paper_top)
                xysize (EUI_STORY_WIDE, layout.paper)
                add eui_story_paper()
                if not who:
                    # Nobody speaks: a small divider where a name would be.
                    hbox:
                        pos (_start, 38)
                        yanchor 0.5
                        spacing 11
                        add Solid(eui_color("#dcc4b4")) xysize (104, 2) yalign 0.5
                        add eui_sign("diamond", 30, eui_color(EUI_GOLD_LINE) if eui_high_contrast() else "#d9b25f") yalign 0.5
                        add Solid(eui_color("#dcc4b4")) xysize (104, 2) yalign 0.5
            if _portrait is not None:
                # It stands on the paper's lower edge, so it stays where it is while the window grows with its words.
                $ _portrait_x = EUI_STORY_PORTRAIT_IN[0] if pref_dialogue_portrait_position() == "left" else EUI_STORY_WIDE - EUI_STORY_PORTRAIT[0] - EUI_STORY_PORTRAIT_IN[0]
                fixed:
                    id "portrait"
                    xysize EUI_STORY_PORTRAIT
                    pos (EUI_STORY_REACH + _portrait_x, _paper_top + layout.paper - EUI_STORY_PORTRAIT[1] - EUI_STORY_PORTRAIT_IN[1])
                    add _portrait
            if who:
                frame:
                    style "empty"
                    pos (EUI_STORY_REACH + _start - 4, 0)
                    yminimum EUI_STORY_PLATE_LEAST
                    xminimum EUI_STORY_PLATE_WIDE
                    background eui_story_plate(eui_is_player(who))
                    padding (30, 6)
                    text eui_speaker(who) id "who" alt str(who) xmaximum _name_wide yalign 0.5 yoffset eui_label_nudge(29) substitute False properties eui_story_text("name")
            fixed:
                pos (EUI_STORY_REACH + _start, _paper_top + (EUI_STORY_PAD_TOP if who else EUI_STORY_PAD_NARRATION))
                xysize (_wide + 60, layout.view)
                transclude

## At the end of the words: a paw when the story waits, a note when there is more to read.
screen eui_story_continue(more=False, who=None):
    if more:
        hbox:
            anchor (0.5, 0.5)
            pos (0.5, EUI_STORY_BOTTOM - 22)
            spacing 10
            text "▼" font EUI_KOMIC_FONT size 16 color eui_color(EUI_ACCENT_TEXT) yalign 0.5 yoffset eui_label_nudge(16)
            text L("say_more") style "eui_text" size EUI_SIZE_CAPTION instance "bold" color eui_color(EUI_ACCENT_TEXT) yalign 0.5 yoffset eui_label_nudge(EUI_SIZE_CAPTION)
    else:
        # Beside a portrait at the right, not under it.
        $ _paw_in = EUI_STORY_BESIDE_PORTRAIT - 26 if pref_dialogue_portrait_position() == "right" and eui_story_portrait(who) is not None else 26
        add (eui_sign("paw", 34, "#b493bf") if eui_is_player(who) and not eui_high_contrast() else eui_icon("paw", 34)) at eui_story_bob(not eui_reduced_motion()):
            anchor (1.0, 1.0)
            pos (EUI_STORY_LEFT + EUI_STORY_WIDE - _paw_in, EUI_STORY_BOTTOM - 14)

################################################################################
## Quick menu
################################################################################

screen eui_story_quick_button(icon, label, action, named, alternate=None, selected=False, live=True):
    $ _sign = eui_sign("story/icon_" + icon, 26, EUI_WHITE if selected else EUI_ROSE_DEEP)
    $ _ink = EUI_WHITE if selected else eui_color(EUI_TEXT)
    button:
        style "empty"
        yminimum 42
        xminimum 54
        yalign 0.5
        padding (10, 0)
        if live:
            action action
            if alternate is not None:
                alternate alternate
            hovered SetScreenVariable("clean_quick_tab", label)
            unhovered SetScreenVariable("clean_quick_tab", None)
        else:
            # The Settings preview: a picture of the button.
            action None
        selected selected
        alt label
        background (Frame(eui_image("story/quick_on"), 25, 20) if selected else None)
        hover_background (eui_hc_frame("cap_hover", (25, 20, 25, 20)) if eui_high_contrast() and not selected else Frame(eui_image("story/quick_on" if selected else "story/quick_hover"), 25, 20))
        hbox:
            align (0.5, 0.5)
            spacing 8
            add _sign yalign 0.5
            if named:
                text label style "eui_text" size EUI_SIZE_CAPTION instance "bold" color _ink layout "nobreak" yalign 0.5 yoffset eui_label_nudge(EUI_SIZE_CAPTION)

screen eui_story_quick_menu(clean_quick_tab=None, live=True):
    $ _named_gap = eui_story_quick_labels()
    $ _named = _named_gap is not None
    $ _top, _tall = EUI_STORY_BAR
    fixed:
        ypos _top
        ysize _tall
        frame:
            style "empty"
            xalign 0.5
            ysize _tall
            padding (20, 0)
            background EuiOutset(Frame(eui_image("story/bar_high_contrast" if eui_high_contrast() else "story/bar"), 36, 36, 36, 38), 8, 8, 8, 12)
            hbox:
                yalign 0.5
                spacing (_named_gap if _named else 8)
                use eui_story_quick_button("back", L("qm_back"), Rollback(), _named, live=live)
                use eui_story_quick_button("history", L("qm_history"), ShowMenu("history"), _named, live=live)
                use eui_story_quick_button("auto", L("qm_auto"), Preference("auto-forward", "toggle"), _named, selected=(live and preferences.afm_enable), live=live)
                use eui_story_quick_button("skip", L("qm_skip"), Skip(), _named, alternate=Skip(fast=True, confirm=True), selected=(live and bool(renpy.is_skipping())), live=live)
                use eui_story_quick_button("save", L("qm_save"), ShowMenu("save"), _named, live=live)
                use eui_story_quick_button("load", L("qm_load"), ShowMenu("load"), _named, live=live)
                use eui_story_quick_button("quick_save", L("qm_quick_save"), QuickSave(), _named, live=live)
                use eui_story_quick_button("quick_load", L("qm_quick_load"), QuickLoad(), _named, live=live)
                use eui_story_quick_button("menu", L("qm_menu"), ShowMenu("showmenu"), _named, live=live)
                use eui_story_quick_button("settings", L("qm_settings"), ShowMenu("preferences"), _named, live=live)
    # Without names on the buttons, the one in focus says what it is, over itself.
    if clean_quick_tab and not _named:
        $ _names = [L("qm_" + n) for n in EUI_STORY_QUICK]
        if clean_quick_tab in _names:
            frame:
                style "empty"
                anchor (0.5, 1.0)
                pos (960 + int((_names.index(clean_quick_tab) - (len(_names) - 1) / 2.0) * 62), _top - 6)
                background eui_frame("round12", tint=EUI_STORY_NIGHT)
                padding (14, 3)
                text clean_quick_tab style "eui_text" size EUI_SIZE_CAPTION instance "bold" color EUI_WHITE layout "nobreak"
