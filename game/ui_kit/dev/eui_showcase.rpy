## Ellrijord UI kit (UI Pass 2): developer-only component showcase.
##
## Open it with Shift+U while running the game from the Ren'Py SDK (config.developer is True), or from the
## console with:  call eui_showcase
## This folder is excluded from every build (game/ui_kit/eui_build.rpy), and every entry point also checks
## config.developer, so players can't reach it. Nothing here reads or writes saves or persistent data.
##
## Pages: fixed state matrices (normal, hover, pressed, selected, focused, disabled), type and colour,
## panels and data, journal, story, icons, live controls, and the game's real interface text in all five
## languages. The fixed states are drawn from the same art the live styles use (EUI_SKINS).

init -10 python:

    class EuiForcePrefix(renpy.Displayable):
        """Shows `child` (text, or a box of text and icons) in a fixed style state, without taking focus."""

        def __init__(self, child, prefix, **properties):
            super(EuiForcePrefix, self).__init__(**properties)
            self.child = renpy.displayable(child)
            self.prefix = prefix
            # Set once, before anything is drawn: nothing focuses this child, so the state stays.
            self.child.set_style_prefix(prefix, True)

        def render(self, width, height, st, at):
            cr = renpy.render(self.child, width, height, st, at)
            rv = renpy.Render(*cr.get_size())
            rv.blit(cr, (0, 0), focus=False)
            return rv

        def visit(self):
            return [self.child]

    EUI_STATE_COLUMNS = [
        ("idle", "Normal"), ("hover", "Hover"), ("pressed", "Pressed"),
        ("selected", "Selected"), ("focus", "Focused"), ("disabled", "Disabled"),
    ]

    EUI_STATE_PREFIX = {
        "idle": "idle_", "hover": "hover_", "pressed": "hover_", "focus": "hover_",
        "selected": "selected_idle_", "selected_hover": "selected_hover_", "selected_focus": "selected_hover_",
        "disabled": "insensitive_", "selected_disabled": "selected_insensitive_",
    }

    def eui_state_art(style_name, state):
        """The background art a style uses in `state`, or None when the control has no such state."""
        skin = EUI_SKINS.get(style_name, {})
        if state in ("hover", "pressed", "focus"):
            return getattr(skin.get("hover"), {"hover": "hover", "pressed": "pressed", "focus": "focus"}[state], None)
        if state in ("selected_hover", "selected_focus"):
            return getattr(skin.get("selected_hover"), "hover" if state == "selected_hover" else "focus", None)
        key = {"idle": "idle", "selected": "selected_idle", "disabled": "insensitive",
               "selected_disabled": "selected_insensitive"}[state]
        return skin.get(key)

    def eui_preview(style_name, state, label=None, icon=None, icon_size=28, lift=False, child_xalign=0.5, **properties):
        """A control drawn in a fixed state: the style's own size and padding, the state's art and text colour."""
        art = eui_state_art(style_name, state)
        if art is None:
            return None
        child = Null()
        if label is not None or icon is not None:
            parts = []
            if icon is not None:
                parts.append(eui_icon(icon, icon_size))
            if label is not None:
                parts.append(Text(label, style=style_name + "_text"))
            box = HBox(*parts, spacing=10 if style_name != "eui_nav_button" else 16)
            child = EuiForcePrefix(box, EUI_STATE_PREFIX[state], xalign=child_xalign, yalign=0.5)
        properties = {k: v for k, v in properties.items() if v is not None}
        rv = Window(child, style=style_name, background=art, **properties)
        offset = -1 if state in ("hover", "selected_hover") else 1 if state == "pressed" else 0
        return Transform(rv, yoffset=offset) if (lift and offset) else rv

    def eui_slider_preview(value, state, width=220):
        """A slider drawn in a fixed state, laid out as Ren'Py lays out the eui_slider bar."""
        off = "_disabled" if state == "disabled" else ""
        knob = {"hover": "_hover", "pressed": "_hover", "focus": "_focus", "disabled": "_disabled"}.get(state, "")
        x = int(round(value * (width - 36)))
        return Fixed(
            Transform(eui_frame("slider_track" + off), xsize=width, ysize=36),
            Transform(eui_frame("slider_fill" + off), xsize=x + 18, ysize=36),
            Transform(eui_image("derived/slider_knob" + knob), xpos=x),
            xysize=(width, 36))

    EUI_SPEAKER_SAMPLES = [("Tsuki", "tsuki"), ("Hana", "hana"), ("Sibling", "sibling"), ("Narration", "narration")]

    EUI_LANGS = ["en_gb", "de_de", "fr_fr", "es_es", "pt_br"]

    # Interface strings shown on the language page: the game's own keys, nothing invented.
    EUI_LANG_KEYS = dict(
        tabs=["pref_tab_display", "pref_tab_audio", "pref_tab_controls", "pref_tab_access"],
        buttons=["mm_new_game", "mm_settings", "mm_extra", "mm_news", "mm_exit"],
        primary="mm_continue",
        title="extra_menu_title",
        group="pref_label_remaps",
        rows=["pref_label_music_volume", "pref_label_text_speed"],
        toggle=("pref_label_skip_unseen", "pref_tip_skip_unseen_on"),
        display=("pref_label_display", "pref_button_window", "pref_button_fullscreen"),
        language="pref_label_language",
        tips=["pref_tip_text_speed", "pref_tip_auto_forward"],
        back=["pref_button_main_menu", "pref_button_back", "pref_button_default"],
        extras=["extra_image_gallery", "extra_music_gallery", "extra_achievements", "extra_credits"],
        modes=["mm_light_mode", "mm_dark_mode", "mm_twilight_mode"],
    )

    # A glyph check for each language, set in both fonts (not game text).
    EUI_GLYPH_SAMPLES = {
        "en_gb": "Quick brown fox - \u2018quotes\u2019, \u201cdouble\u201d \u2026 \u00a3 \u00a9",
        "de_de": "Musiklautst\u00e4rke \u00b7 \u00dcberspringen \u00b7 \u00c4\u00d6\u00dc \u00e4\u00f6\u00fc \u00df \u201eAnf\u00fchrung\u201c",
        "fr_fr": "Param\u00e8tres \u00b7 \u00e9l\u00e8ve \u00e0 \u00e7a \u00ea \u00ee \u00f4 \u00fb \u00eb \u0153 \u00ab Bient\u00f4t \u00bb",
        "es_es": "M\u00fasica \u00b7 \u00bfContinuar? \u00a1S\u00ed! \u00f1 \u00e1 \u00e9 \u00ed \u00f3 \u00fa \u00fc",
        "pt_br": "Portugu\u00eas \u00b7 M\u00fasica \u00b7 a\u00e7\u00e3o \u00e3 \u00f5 \u00e2 \u00ea \u00f4 \u00e0 \u00e7",
    }

    def eui_lang_text(code, key):
        """A string from one language table, as L() would return it in that language; "" if absent everywhere."""
        table = UI_TEXT.get(code, {})
        if key in table:
            return table[key]
        fallback = UI_TEXT.get("en_gb", {}).get(key)
        return ("[[en] " + fallback) if fallback else ""

    def eui_lang_tabs(code):
        icons = ("sun", "music", "gear", "heart")
        return [(eui_lang_text(code, k), NullAction(), i) for k, i in zip(EUI_LANG_KEYS["tabs"], icons)]

    def eui_lang_pairs(code, keys):
        return [(eui_lang_text(code, k), NullAction()) for k in keys]

    def eui_lang_missing(code):
        """Keys present in en_gb but missing from `code`."""
        en = UI_TEXT.get("en_gb", {})
        table = UI_TEXT.get(code, {})
        return sorted(k for k in en if k not in table)

    def eui_showcase_open():
        if not config.developer:
            return
        if renpy.get_screen("eui_showcase"):
            return
        renpy.call_in_new_context("eui_showcase")

    def eui_showcase_set(name, value):
        """Sets a variable of the open showcase screen (used by the select popup, which is its own screen)."""
        screen = renpy.get_screen("eui_showcase")
        if screen is not None:
            screen.scope[name] = value
            renpy.restart_interaction()

    if config.developer:
        config.keymap["eui_showcase"] = ["shift_K_u"]
        config.underlay.append(renpy.Keymap(eui_showcase=eui_showcase_open))

label eui_showcase:
    if config.developer:
        call screen eui_showcase
    return

################################################################################
## Shell
################################################################################

screen eui_showcase(page="states_a", lang="en_gb"):
    modal True
    zorder 150
    default sc_page = page
    default sc_lang = lang
    default sc_tab = "display"
    default sc_seg = "window"
    default sc_toggle = True
    default sc_toggle_2 = False
    default sc_check = True
    default sc_value = 0.65
    default sc_vvalue = 0.4
    default sc_select = "Fullscreen"
    default sc_choice = 2

    use eui_backdrop("twilight")
    use eui_chrome("Component showcase", "sparkle", "Close", Return())
    text "Developer only \u00b7 sample content \u00b7 Shift+U" style "eui_on_dark_muted_text" pos (1568, 76) anchor (1.0, 0.5)

    fixed:
        pos (64, 150)
        fit_first True
        use eui_tabs([
            ("Buttons", SetScreenVariable("sc_page", "states_a"), "check"),
            ("Controls", SetScreenVariable("sc_page", "states_b"), "cards"),
            ("Type", SetScreenVariable("sc_page", "type"), "book"),
            ("Panels", SetScreenVariable("sc_page", "panels"), "frame"),
            ("Journal", SetScreenVariable("sc_page", "journal"), "journal"),
            ("Story", SetScreenVariable("sc_page", "story"), "heart"),
            ("Icons", SetScreenVariable("sc_page", "icons"), "star"),
            ("Live", SetScreenVariable("sc_page", "live"), "sparkle"),
            ("Languages", SetScreenVariable("sc_page", "lang"), "note"),
        ], spacing=6)

    frame:
        style "eui_frame"
        pos (64, 209)
        xysize (1792, 846)
        if sc_page == "states_a":
            use eui_sc_states_a
        elif sc_page == "states_b":
            use eui_sc_states_b
        elif sc_page == "type":
            use eui_sc_type
        elif sc_page == "panels":
            use eui_sc_panels
        elif sc_page == "journal":
            use eui_sc_journal
        elif sc_page == "story":
            use eui_sc_story(sc_choice)
        elif sc_page == "icons":
            use eui_sc_icons
        elif sc_page == "lang":
            use eui_sc_lang(sc_lang)
        else:
            # Live controls: real widgets with real actions on screen variables.
            hbox:
                spacing 64
                vbox:
                    xsize 820
                    spacing 14
                    use eui_group_label("Tabs and pill group")
                    use eui_tabs([
                        ("Display", SetScreenVariable("sc_tab", "display"), "sun"),
                        ("Audio", SetScreenVariable("sc_tab", "audio"), "music"),
                        ("Controls", SetScreenVariable("sc_tab", "controls"), "gear"),
                    ], xsize=820)
                    use eui_segmented([
                        ("Window", SetScreenVariable("sc_seg", "window")),
                        ("Fullscreen", SetScreenVariable("sc_seg", "fullscreen")),
                        ("Borderless", SetScreenVariable("sc_seg", "borderless")),
                    ], xsize=200)
                    use eui_group_label("Buttons")
                    hbox:
                        spacing 14
                        use eui_button("Continue", Notify("Primary pressed"), kind="primary", size="lg", icon="heart")
                        use eui_button("Load game", Notify("Pressed"), size="lg")
                        use eui_button("Ghost", Notify("Ghost pressed"), kind="ghost", size="lg")
                    hbox:
                        spacing 14
                        use eui_button("Disabled", None, sensitive=False)
                        use eui_button("Small", Notify("Small"), size="sm")
                        use eui_icon_button("gear", Notify("Settings"), tooltip="Settings")
                        use eui_icon_button("close", Notify("Close"), tooltip="Close")
                        use eui_icon_button("lock", None, tooltip="Locked", sensitive=False)
                    use eui_group_label("Rows")
                    use eui_toggle_row("Skip unseen text", ToggleScreenVariable("sc_toggle"), "The whole row is the button.", xsize=820)
                    use eui_row("Text window", xsize=820):
                        use eui_select(sc_select, Show("eui_select_popup", options=[
                            (_eui_o, Function(eui_showcase_set, "sc_select", _eui_o)) for _eui_o in ("Window", "Fullscreen", "Borderless")
                        ], pos=(636, 620), xsize=280))
                    use eui_toggle_row("Disabled toggle", ToggleScreenVariable("sc_toggle_2"), sensitive=False, xsize=820)
                    use eui_checkbox("Show tutorial hints", ToggleScreenVariable("sc_check"))
                    use eui_slider_row("Music volume", ScreenVariableValue("sc_value", 1.0), eui_percent(sc_value), xsize=820)
                vbox:
                    spacing 22
                    use eui_group_label("Scrolling list")
                    use eui_scroll(560, 420):
                        vbox:
                            spacing 2
                            xsize 540
                            for _i in range(1, 21):
                                button:
                                    style "eui_row_button"
                                    ysize 56
                                    action Notify("Row {}".format(_i))
                                    text "List row {}".format(_i) style "eui_row_button_text"
                    use eui_group_label("Overlays")
                    hbox:
                        spacing 14
                        use eui_button("Open modal", Show("eui_sc_modal"))
                        use eui_button("Show toast", Show("eui_sc_toast", kind="collect"))
                    hbox:
                        spacing 24
                        use eui_slider(ScreenVariableValue("sc_vvalue", 1.0), vertical=True, ysize=160)
                        vbox:
                            spacing 8
                            yalign 0.5
                            $ _tip = GetTooltip()
                            text ("Tooltip: " + _tip if _tip else "Hover or focus a round button to see its tooltip.") style "eui_muted_text" xmaximum 480
                            text "Keyboard / controller: arrows or the d-pad move focus and the rose ring follows." style "eui_caption_text" xmaximum 480

    key "game_menu" action Return()

################################################################################
## Pages
################################################################################

## A row of one control in every state.
screen eui_sc_state_row(title, style_name, label=None, icon=None, states=None, row_h=64, cell_w=236, lift=False, note=None, xsize=None, ysize=None, child_xalign=0.5):
    $ _states = states or [k for k, _ in EUI_STATE_COLUMNS]
    hbox:
        vbox:
            xsize 300
            yalign 0.5
            text title style "eui_row_text"
            if note:
                text note style "eui_caption_text"
        for _s in _states:
            fixed:
                xysize (cell_w, row_h)
                $ _d = eui_preview(style_name, _s, label, icon, lift=lift, child_xalign=child_xalign, xsize=xsize, ysize=ysize) if _s else None
                if _d is not None:
                    add _d yalign 0.5
                else:
                    text "\u2014" style "eui_muted_text" yalign 0.5

screen eui_sc_state_header():
    hbox:
        null width 300
        for _k, _label in EUI_STATE_COLUMNS:
            fixed:
                xysize (236, 28)
                text eui_group_text(_label) style "eui_group_text"

screen eui_sc_states_a():
    vbox:
        spacing 10
        use eui_sc_state_header
        use eui_sc_state_row("Capsule", "eui_button", "Load game", lift=True, note="Selected = pill group choice")
        use eui_sc_state_row("Primary", "eui_button_primary", "Continue", lift=True)
        use eui_sc_state_row("Ghost", "eui_button_ghost", "Ghost", lift=True)
        use eui_sc_state_row("With icon", "eui_button", "Settings", icon="gear", lift=True)
        use eui_sc_state_row("Tab", "eui_tab", "Display", row_h=66, note="Panel tab, 4/3 kit size")
        use eui_sc_state_row("Icon button", "eui_icon_button", None, icon="gear", states=["idle", "hover", "pressed", None, "focus", "disabled"], row_h=58, lift=True)
        use eui_sc_state_row("Select field", "eui_select", "Fullscreen", xsize=210, row_h=58)
        null height 6
        add Solid(EUI_LINE) xsize 1728 ysize 1
        null height 4
        text eui_group_text("Capsule sizes") style "eui_group_text"
        hbox:
            spacing 14
            for _size in ("xs", "sm", "md", "lg", "xl"):
                vbox:
                    spacing 6
                    add eui_preview(eui_button_style("normal", _size), "idle", "Size " + _size)
                    text "{} px".format(EUI_BUTTON_SIZES[_size][0]) style "eui_caption_text"
            for _size in ("lg", "xl"):
                vbox:
                    spacing 6
                    add eui_preview(eui_button_style("primary", _size), "idle", "Primary " + _size, icon="heart", icon_size=EUI_BUTTON_SIZES[_size][2])
                    text "{} px".format(EUI_BUTTON_SIZES[_size][0]) style "eui_caption_text"

screen eui_sc_states_b():
    vbox:
        spacing 8
        use eui_sc_state_header
        use eui_sc_state_row("Story choice", "eui_choice_button", "A quiet walk", xsize=220, row_h=70, lift=True, child_xalign=0.0)
        use eui_sc_state_row("List / nav row", "eui_nav_button", "Display", icon="sun", xsize=220, ysize=64, row_h=70, note="Selected adds the rose bar", child_xalign=0.0)
        use eui_sc_state_row("Card", "eui_card_button", "Memory card", xsize=220, ysize=70, row_h=80, lift=True, child_xalign=0.0)
        use eui_sc_state_row("Toggle", "eui_toggle", None, row_h=46, note="Selected = on")
        use eui_sc_state_row("Toggle (on)", "eui_toggle", None, states=["selected", "selected_hover", "selected_hover", "selected", "selected_focus", "selected_disabled"], row_h=46)
        use eui_sc_state_row("Checkbox", "eui_checkbox", None, row_h=40, note="Selected = checked")
        use eui_sc_state_row("Checkbox (on)", "eui_checkbox", None, states=["selected", "selected_hover", "selected_hover", "selected", "selected_focus", "selected_disabled"], row_h=40)
        hbox:
            vbox:
                xsize 300
                yalign 0.5
                text "Slider" style "eui_row_text"
                text "Board dial, 60 %" style "eui_caption_text"
            for _s in ("idle", "hover", "pressed", None, "focus", "disabled"):
                fixed:
                    xysize (236, 50)
                    if _s:
                        add eui_slider_preview(0.6, _s, 210) yalign 0.5
                    else:
                        text "\u2014" style "eui_muted_text" yalign 0.5

screen eui_sc_type():
    hbox:
        spacing 56
        vbox:
            xsize 980
            spacing 6
            text eui_group_text("Lora \u00b7 titles") style "eui_group_text"
            text "Ellrijord" style "eui_display_text"
            text "Tales of Light and Void" style "eui_title_text"
            frame:
                background eui_frame("round12", tint=EUI_PLUM)
                padding (20, 4)
                text "Settings" style "eui_chrome_title_text"
            text "Heading \u00b7 44" style "eui_heading_text"
            text "Subheading \u00b7 36" style "eui_subheading_text"
            text "Lead \u00b7 30 \u2013 card and quest titles" style "eui_lead_text"
            text "Dialogue \u00b7 34 \u2013 \u201cEven when the world changes\u2026\u201d" style "eui_dialogue_text"
            null height 10
            text eui_group_text("Nunito \u00b7 interface") style "eui_group_text"
            text "Row label \u00b7 23 bold" style "eui_row_text"
            text "Body \u00b7 23 \u2013 paragraphs and descriptions read comfortably at this size." style "eui_body_text"
            hbox:
                spacing 24
                text "Control label \u00b7 21" style "eui_label_text"
                text "Value \u00b7 21" style "eui_value_text"
                text "Accent \u00b7 65 %" style "eui_accent_text"
            text "Small and muted \u00b7 19 \u2013 hints, secondary details and long descriptions." style "eui_muted_text"
            text "Caption \u00b7 18 \u2013 the smallest size used" style "eui_caption_text"
            hbox:
                spacing 18
                for _w in ("light", "regular", "medium", "semibold", "bold", "extrabold", "black"):
                    text _w style "eui_label_text" instance _w
        vbox:
            spacing 14
            text eui_group_text("Palette") style "eui_group_text"
            grid 3 6:
                spacing 10
                for _name, _hex in EUI_PALETTE:
                    fixed:
                        xysize (220, 56)
                        add eui_circle(40, _hex) ypos 8
                        text _name style "eui_label_text" pos (54, 0)
                        text _hex.upper() style "eui_caption_text" pos (54, 28)
            null height 4
            text eui_group_text("Speakers") style "eui_group_text"
            hbox:
                spacing 22
                for _who, _key in EUI_SPEAKER_SAMPLES:
                    text _who style "eui_name_text" color EUI_SPEAKER_COLORS[_key]
            text eui_group_text("Achievement tiers") style "eui_group_text"
            hbox:
                spacing 10
                for _tier in ("bronze", "silver", "gold", "platinum"):
                    use eui_tag(_tier.capitalize(), EUI_TIER_COLORS[_tier][0], EUI_TIER_COLORS[_tier][1], icon="star")

screen eui_sc_panels():
    hbox:
        spacing 40
        vbox:
            spacing 22
            xsize 1110
            text eui_group_text("Frames") style "eui_group_text"
            grid 3 3:
                spacing 16
                for _kind, _name in (("plain", "Plain"), ("card", "Card"), ("stitched", "Stitched"),
                                     ("panel", "Panel + shadow"), ("stitched_panel", "Stitched + shadow"), ("hint", "Hint"),
                                     ("stat", "Stat card"), ("pinned", "Pinned quest"), ("history", "History")):
                    use eui_panel(_kind, xsize=350, ysize=116):
                        vbox:
                            text _name style "eui_row_text"
                            text "Nine-slice, any size" style "eui_caption_text"
            text eui_group_text("Progress") style "eui_group_text"
            hbox:
                spacing 30
                for _v in (0.0, 0.35, 1.0):
                    vbox:
                        spacing 6
                        text "Quest {}%".format(int(_v * 100)) style "eui_caption_text"
                        use eui_progress(_v, 1.0, 230)
                vbox:
                    spacing 6
                    text "Loading 60%" style "eui_caption_text"
                    use eui_progress(0.6, 1.0, 300, kind="loading")
            text eui_group_text("Tags, ribbons, keys, badges") style "eui_group_text"
            hbox:
                spacing 14
                use eui_tag("Main story")
                use eui_tag("Collection", EUI_PINK_2, EUI_ROSE_DEEP, icon="paw")
                use eui_tag("Completed", EUI_MINT, "#2f6b4f", icon="check")
                use eui_ribbon("New")
                use eui_ribbon("Locked", EUI_MUTED)
            hbox:
                spacing 22
                use eui_key_hint(["E"], "Interact")
                use eui_key_hint(["Esc"], "Back")
                use eui_key_hint(["Shift", "U"], "Showcase")
                for _ic, _fill in (("fox", EUI_PINK_2), ("star", EUI_GOLD), ("leaf", EUI_MINT), ("moon", EUI_LAVENDER_2)):
                    use eui_badge(_ic, 52, _fill)
        vbox:
            spacing 16
            text eui_group_text("Toasts") style "eui_group_text"
            vbox:
                spacing 8
                use eui_toast("Saved to slot 3", "default", "check")
                use eui_toast("Plushie found: 6 / 15", "collect", "paw")
                use eui_toast("New memory unlocked", "memory", "sparkle")
                use eui_toast("Quest updated", "task", "journal")
                use eui_toast("Controller disconnected", "warn", "close_rose")
            text eui_group_text("Stat cards") style "eui_group_text"
            hbox:
                spacing 14
                use eui_stat_card("6 / 15", "Plushies", "paw", xsize=186)
                use eui_stat_card("42%", "Story", "book", xsize=186)
                use eui_stat_card("3", "Memories", "sparkle", xsize=186)
            text eui_group_text("Empty state") style "eui_group_text"
            use eui_panel("card", xsize=586, ysize=216):
                fixed:
                    use eui_empty_state("book", "Nothing here yet", "Entries appear as you discover them in the story.", xsize=500)

screen eui_sc_journal():
    $ _jw, _jh = 1660, 760
    $ _pages = eui_journal_pages(_jw, _jh)
    fixed:
        xpos 34
        ypos 8
        use eui_journal(_jw, _jh):
            $ _lx, _ly, _lw, _lh = _pages[0]
            $ _rx, _ry, _rw, _rh = _pages[1]
            vbox:
                pos (_lx, _ly)
                xsize _lw
                spacing 14
                text eui_group_text("Active quests") style "eui_group_text"
                text "Explore your surroundings" style "eui_heading_text"
                text "Get comfortable with your new surroundings before heading out." style "eui_muted_text"
                for _i, (_step, _done) in enumerate((("Open the Player Hub", True), ("Check the house map", False), ("Explore the house", False))):
                    hbox:
                        spacing 14
                        add eui_image("Journal/quest_state_" + ("done" if _done else "empty")) yalign 0.5
                        text _step style "eui_row_text" yalign 0.5
                use eui_progress(1, 3, _lw)
                text "1 of 3 steps" style "eui_caption_text"
                use eui_panel("pinned", xsize=_lw):
                    hbox:
                        spacing 14
                        add eui_icon("pin_rose", 30) yalign 0.5
                        text "Pinned: Tsuki\u2019s hidden treasures" style "eui_row_text" yalign 0.5
            vbox:
                pos (_rx, _ry)
                xsize _rw
                spacing 14
                text eui_group_text("Collections") style "eui_group_text"
                text "Tsuki\u2019s Plushies" style "eui_heading_text"
                hbox:
                    spacing 6
                    for _i in range(15):
                        add eui_image("Collectibles/dot_" + ("collected" if _i < 6 else "empty"))
                use eui_progress(6, 15, _rw)
                hbox:
                    spacing 18
                    fixed:
                        xysize (138, 158)
                        add eui_image("Journal/plush_found") zoom 0.72
                        add eui_icon("fox", 64) align (0.5, 0.4)
                        text "Kitsune" style "eui_caption_text" align (0.5, 0.88)
                    fixed:
                        xysize (138, 158)
                        add eui_image("Journal/plush_missing") zoom 0.72
                        add eui_icon("lock", 40, alpha=0.5) align (0.5, 0.4)
                    vbox:
                        spacing 12
                        fixed:
                            xysize (224, 84)
                            add eui_image("Journal/memory_found") zoom 0.8
                            hbox:
                                spacing 10
                                align (0.5, 0.5)
                                add eui_icon("sparkle", 32) yalign 0.5
                                text "First snow" style "eui_row_text" yalign 0.5
                        fixed:
                            xysize (224, 84)
                            add eui_image("Journal/memory_locked") zoom 0.8
                            add eui_icon("lock", 30, alpha=0.5) align (0.5, 0.5)
                use eui_panel("hint", xsize=_rw):
                    text "Hint: plushies like quiet, cosy corners." style "eui_muted_text"

screen eui_sc_story(choice=2):
    vbox:
        spacing 30
        use eui_dialogue_box("Tsuki", "Even when the world changes, the little moments we share will always be ours.", xsize=1728, ysize=200, who_color=EUI_SPEAKER_COLORS["tsuki"])
        hbox:
            spacing 48
            vbox:
                spacing 14
                text eui_group_text("Choices") style "eui_group_text"
                use eui_choice_button("Stay a little longer", Notify("Choice 1"), 1, xsize=860)
                use eui_choice_button("Walk home together", Notify("Choice 2"), 2, xsize=860, selected=(choice == 2))
                use eui_choice_button("Head out alone", None, 3, xsize=860, sensitive=False)
                null height 10
                text eui_group_text("Nameplates") style "eui_group_text"
                hbox:
                    spacing 18
                    for _who, _key in EUI_SPEAKER_SAMPLES:
                        use eui_nameplate(_who, EUI_SPEAKER_COLORS[_key])
            vbox:
                spacing 14
                text eui_group_text("Confirmation (modal panel)") style "eui_group_text"
                frame:
                    style "eui_panel_frame"
                    xsize 780
                    vbox:
                        spacing 22
                        side "l r":
                            xfill True
                            text "Return to the main menu?" style "eui_subheading_text" yalign 0.5
                            use eui_icon_button("close", NullAction(), tooltip="Close")
                        text "Unsaved progress since your last save will be lost." style "eui_body_text"
                        hbox:
                            spacing 14
                            xalign 1.0
                            use eui_button("Cancel", NullAction())
                            use eui_button("Main menu", NullAction(), kind="primary")

screen eui_sc_icons():
    $ _all = list(EUI_ICONS) + [n + "_" + v for n in EUI_ICON_VARIANTS for v in ("rose", "white")]
    grid 10 5:
        spacing 8
        for _name in _all:
            frame:
                xysize (164, 148)
                background (eui_frame("round12", tint=EUI_ROSE_DEEP) if _name.endswith("_white") else eui_frame("card"))
                padding (6, 12)
                vbox:
                    xalign 0.5
                    spacing 8
                    add eui_icon(_name, 64) xalign 0.5
                    text _name style ("eui_on_dark_muted_text" if _name.endswith("_white") else "eui_caption_text") xalign 0.5
        for _i in range(50 - len(_all)):
            null

screen eui_sc_lang(code):
    $ K = EUI_LANG_KEYS
    $ _missing = eui_lang_missing(code)
    vbox:
        spacing 16
        side "l r":
            xfill True
            use eui_segmented([(UI_TEXT.get(_c, {}).get("lang_name", _c), SetScreenVariable("sc_lang", _c)) for _c in EUI_LANGS], size="sm")
            text ("Missing keys: " + ", ".join(_missing) if _missing else "All en_gb keys present") style ("eui_accent_text" if _missing else "eui_value_text") yalign 0.5
        hbox:
            spacing 56
            vbox:
                xsize 1010
                spacing 14
                text eui_lang_text(code, K["title"]) style "eui_title_text"
                use eui_tabs(eui_lang_tabs(code), xsize=1010)
                use eui_group_label(eui_lang_text(code, K["group"]))
                for _k in K["rows"]:
                    use eui_slider_row(eui_lang_text(code, _k), StaticValue(0.65, 1.0), "65%", xsize=1010)
                use eui_toggle_row(eui_lang_text(code, K["toggle"][0]), NullAction(), eui_lang_text(code, K["toggle"][1]), xsize=1010, selected=True)
                use eui_row(eui_lang_text(code, K["display"][0]), xsize=1010):
                    use eui_segmented(eui_lang_pairs(code, K["display"][1:]), size="sm")
                use eui_row(eui_lang_text(code, K["language"]), xsize=1010):
                    use eui_select(eui_lang_text(code, "lang_name"), NullAction(), xsize=300)
                for _k in K["tips"]:
                    text eui_lang_text(code, _k) style "eui_muted_text"
            vbox:
                xsize 660
                spacing 14
                use eui_button(eui_lang_text(code, K["primary"]), NullAction(), kind="primary", size="xl", xsize=660)
                grid 2 3:
                    spacing 14
                    for _k in K["buttons"]:
                        use eui_button(eui_lang_text(code, _k), NullAction(), size="lg", xsize=323)
                    use eui_button(eui_lang_text(code, K["back"][0]), NullAction(), size="lg", xsize=323, icon="close")
                hbox:
                    spacing 10
                    use eui_button(eui_lang_text(code, K["back"][1]), NullAction(), size="sm")
                    use eui_button(eui_lang_text(code, K["back"][2]), NullAction(), size="sm")
                grid 2 2:
                    xspacing 36
                    yspacing 10
                    for _k in K["extras"]:
                        text eui_lang_text(code, _k) style "eui_row_text" xsize 312
                hbox:
                    spacing 8
                    for _k in K["modes"]:
                        use eui_tag(eui_lang_text(code, _k))
                null height 4
                text eui_group_text("Glyph check (both fonts)") style "eui_group_text"
                text EUI_GLYPH_SAMPLES[code] style "eui_lead_text" size 27
                text EUI_GLYPH_SAMPLES[code] style "eui_row_text"

################################################################################
## Overlays for the live page
################################################################################

screen eui_sc_modal():
    zorder 160
    use eui_modal("Delete this save?", Hide("eui_sc_modal"), "Close", xsize=860, icon="close_rose"):
        text "This removes the save in slot 3. You can't undo this." style "eui_body_text"
        hbox:
            spacing 14
            xalign 1.0
            use eui_button("Cancel", Hide("eui_sc_modal"))
            use eui_button("Delete", Hide("eui_sc_modal"), kind="primary")

screen eui_sc_toast(kind="default"):
    zorder 170
    timer 2.5 action Hide("eui_sc_toast")
    fixed:
        xalign 0.5
        ypos 24
        fit_first True
        at eui_toast_motion
        use eui_toast("Plushie found: 7 / 15", kind, "paw")
