## UI Pass 2, B2: Settings (design_pass2/screens/settings_display.png and the five other settings boards).
##
## Six pages: Display, Audio, Story & text, Gameplay, Controls (three subpages) and Accessibility. Every control
## changes a real preference (see eui_settings_logic.rpy). The previous screen is kept as preferences_legacy in
## custom_menus/custom_preferences.rpy, with its tab screens in game/preferences_tabs/.
##
## Layout: the board's 1440 grid scaled by 4/3. The left rail sits on the blurred menu art; the page is one paper
## panel with two columns, a vertical hairline between them and the footer with Done. Each page scrolls when
## large text makes it taller than the panel, so nothing is clipped.
##
## Keys: Q / E and the controller's page buttons change page; Esc (or the controller's menu button) goes back.

define EUI_ST_LEFT = 640
define EUI_ST_RIGHT = 579
define EUI_ST_VIEW_W = 1316
define EUI_ST_VIEW_H = 626

screen preferences():
    tag menu
    modal True

    default st_tab = eui_settings_initial_tab()
    default st_controls = "keyboard"
    default st_remapper = pad_remap.ControllerRemap()
    default st_remap_action = "dismiss"
    default st_remap_slot = 0
    default st_replay = 0

    # The main menu's "Now playing" note would sit over the title.
    on "show" action [Function(ensure_visual_pref_defaults), Function(pref_disable_engine_high_contrast),
                      Function(pref_refresh_accessibility_styles), Hide("eui_now_playing")]
    on "replace" action [Function(ensure_visual_pref_defaults), Function(pref_disable_engine_high_contrast),
                         Function(pref_refresh_accessibility_styles)]
    # An unfinished remap (one that left a required action without a button) is dropped on the way out, as before.
    on "hide" action Function(st_remapper.finalize_keymap)
    on "replaced" action Function(st_remapper.finalize_keymap)

    $ st_back = ShowMenu("main_menu") if main_menu else Return()
    $ st_back_label = L("st_back_main_menu") if main_menu else L("st_back_game")
    $ st_title = eui_settings_title(st_tab)
    $ st_rail = eui_settings_rail()

    use eui_backdrop()
    use eui_chrome(L("st_title"), "gear_rose", st_back_label, st_back)

    text L("st_preferences") style "eui_on_dark_text" size EUI_SIZE_LABEL pos (67, 160) yoffset eui_title_lift(EUI_SIZE_LABEL)
    fixed:
        pos (65, 205)
        fit_first True
        use eui_nav_rail(st_rail, xsize=376, spacing=13, dark=True)
    fixed:
        pos (65, 884)
        xysize (376, 56)
        use eui_button(L("st_reset"), Confirm(EUI_PROMPT_RESET_SETTINGS, Function(eui_reset_settings, st_remapper)), xsize=376)

    frame:
        style "eui_frame"
        pos (467, 155)
        xysize (1387, 844)
        padding (0, 0)
        fixed:
            text st_title style "eui_title_text" size eui_title_size(EUI_SIZE_TITLE) pos (42, 22) yoffset eui_title_lift(EUI_SIZE_TITLE)
            add Solid(EUI_LINE) pos (44, 97) xysize (1301, 1)

            fixed:
                pos (38, 119)
                xysize (EUI_ST_VIEW_W, EUI_ST_VIEW_H)
                if st_tab == "display":
                    use eui_settings_display()
                elif st_tab == "audio":
                    use eui_settings_audio()
                elif st_tab == "text":
                    use eui_settings_text(st_replay)
                elif st_tab == "gameplay":
                    use eui_settings_gameplay()
                elif st_tab == "controls":
                    use eui_settings_controls(st_controls, st_remapper, st_remap_action, st_remap_slot)
                else:
                    use eui_settings_access()

            add Solid(EUI_LINE) pos (42, 757) xysize (1301, 1)
            text L("st_footer_note") style "eui_muted_text" size eui_fit_size(L("st_footer_note"), "eui_muted_text", EUI_SIZE_SMALL, 1003) pos (46, 802) yanchor 0.5 yoffset eui_label_nudge(EUI_SIZE_SMALL)
            fixed:
                # Centred in the footer, so a taller button (large text) stays inside the panel.
                pos (1073, 759)
                xysize (268, 85)
                vbox:
                    yalign 0.5
                    use eui_button(L("st_done"), st_back, kind="primary", xsize=268)

    key "game_menu" action st_back
    # The controller's B (Circle) button is the game's own "cancel" event (see controller_remap.rpy).
    key pad_config.get_event("cancel") action st_back
    key pad_config.get_event("page_left") action eui_settings_go(eui_settings_step(st_tab, -1))
    key pad_config.get_event("page_right") action eui_settings_go(eui_settings_step(st_tab, 1))
    key "K_q" action eui_settings_go(eui_settings_step(st_tab, -1))
    key "K_e" action eui_settings_go(eui_settings_step(st_tab, 1))

    if st_tab == "controls" and st_controls == "setup":
        # Last, so it sees each press before the buttons do (it never stops a press).
        add eui_input_test


############################################################################
## Page parts
############################################################################

## The scrolling two-column body of a page: transclude an hbox holding the two columns.
screen eui_settings_body(ysize=EUI_ST_VIEW_H):
    fixed:
        xysize (EUI_ST_VIEW_W, ysize)
        # The board's vertical hairline between the columns; it stays in place while they scroll.
        add Solid(EUI_LINE) pos (EUI_FOCUS_PAD + EUI_ST_LEFT + 26, EUI_FOCUS_PAD) xysize (1, ysize - 2 * EUI_FOCUS_PAD)
        viewport:
            style_prefix "eui"
            xysize (EUI_ST_VIEW_W, ysize)
            scrollbars "vertical"
            mousewheel True
            frame:
                style "empty"
                padding (EUI_FOCUS_PAD, EUI_FOCUS_PAD, EUI_FOCUS_PAD, EUI_FOCUS_PAD)
                transclude

## The gap between the columns (eui_settings_body draws the hairline in it).
screen eui_settings_divider():
    null width 59

## A column: a rose group label, then its rows.
screen eui_settings_group(label):
    vbox:
        spacing 12
        first_spacing 12 - eui_line_extra(EUI_SIZE_GROUP)
        use eui_group_label(label)
        transclude

## Pill group with an optional caption: options (label, action, selected).
screen eui_settings_pills(options, label=None, xsize=None):
    vbox:
        spacing 10 - eui_line_extra(EUI_SIZE_BODY)
        if label:
            text label style "eui_row_text"
        hbox:
            spacing 8
            box_wrap True
            box_wrap_spacing 8
            for _o in options:
                use eui_button(_o[0], _o[1], size="sm", selected=_o[2],
                               xsize=(eui_pill_width(_o[0], "sm", xsize) if xsize else None))

## A labelled select field on its row.
screen eui_settings_select(label, value_label, options, name, xsize, field_w=300, description=None):
    use eui_row(label, description=description, xsize=xsize):
        use eui_dropdown(value_label, options, name, xsize=field_w, alt=label + ": " + value_label)


############################################################################
## Display
############################################################################

screen eui_settings_display():
    $ st_style = pref_dialogue_window_style_key()
    $ st_transitions = eui_scene_transitions_on()

    use eui_settings_body():
        hbox:
            vbox:
                xsize EUI_ST_LEFT
                spacing 30
                use eui_settings_group(L("st_group_screen")):
                    use eui_settings_select(L("st_screen_mode"), eui_screen_mode_label(),
                        [(L("st_mode_window"), Preference("display", "window"), not preferences.fullscreen),
                         (L("st_mode_fullscreen"), Preference("display", "fullscreen"), preferences.fullscreen)],
                        "st_screen_mode", EUI_ST_LEFT)
                use eui_settings_group(L("st_group_window")):
                    use eui_settings_pills(eui_window_style_pills(), L("st_window_style"), xsize=180)
                    if st_style == "classic":
                        use eui_row(L("st_window_opacity"), value=L("st_opacity_solid"),
                                    description=L("st_opacity_classic_note"), xsize=EUI_ST_LEFT)
                    else:
                        use eui_slider_row(L("st_window_opacity"), eui_textbox_opacity_value(),
                                           eui_percent(eui_textbox_opacity()), xsize=EUI_ST_LEFT)
                use eui_settings_group(L("st_group_motion")):
                    use eui_toggle_row(L("st_scene_transitions"), Function(eui_set_scene_transitions, not st_transitions),
                                       L("st_scene_transitions_desc"), xsize=EUI_ST_LEFT, selected=st_transitions)

            use eui_settings_divider()

            vbox:
                xsize EUI_ST_RIGHT
                spacing 30
                use eui_settings_group(L("st_group_menu_scene")):
                    use eui_settings_pills(eui_menu_scene_pills(), xsize=180)
                if eui_has_feather_pointer():
                    use eui_settings_group(L("st_group_pointer")):
                        use eui_settings_pills(eui_pointer_pills(), xsize=180)
                use eui_settings_group(L("st_group_window_preview")):
                    use eui_settings_window_preview(EUI_ST_RIGHT)

## The player's dialogue window as the story draws it: the same window, name and line widgets as screen say
## (screens.rpy) for the chosen style, with its art, fonts, colours, opacity and high contrast, over a scene. No
## portrait, quick buttons or arrow. Drawn at full size, then the part from x vx, vw wide and the bottom vh tall
## is scaled to xsize. line: a displayable from eui_say_preview_line.
transform eui_crop_zoom(x, w, h, z):
    crop (x, 1080 - h, w, h)
    zoom z

screen eui_settings_say_preview(xsize, line, vx=340, vw=1240, vh=470):
    $ st_komic = pref_uses_komic_ui()
    $ st_hc = pref_custom_high_contrast_enabled()
    $ st_w = pref_dialogue_window_width()
    $ st_h = pref_dialogue_window_height()
    $ st_z = xsize / float(vw)
    $ st_name = L("st_preview_speaker")
    fixed:
        xysize (xsize, int(vh * st_z))
        fixed:
            xysize (1920, 1080)
            at eui_crop_zoom(vx, vw, vh, st_z)
            add "scenes/Hallway.png"
            # Characters give the window the say_window style and the name the say_label style.
            if st_komic:
                window:
                    style "say_window"
                    xalign 0.5
                    yalign 1.0
                    ysize st_h
                    background pref_dialogue_window_background(width=st_w, height=st_h)
                    fixed:
                        xysize (1920, st_h)
                        vbox:
                            xanchor 0.5
                            xpos 960
                            ypos 40
                            xsize 1040
                            spacing 14
                            text st_name style "say_label" xalign 0.5 xsize 720 font "DejaVuSans.ttf" size 32:
                                color ("#fffaf2" if st_hc else "#f5fbff")
                                outlines [(2, "#000000f6" if st_hc else "#102f42d8", 0, 0)]
                            add line
            else:
                frame:
                    style "say_window"
                    xalign 0.5
                    vbox:
                        spacing 20
                        xalign 0.5
                        ypos 18
                        frame:
                            style "namebox"
                            hbox:
                                spacing 15
                                add Transform(pref_ui_asset("namebox_right", fallback="gui/clean_ui/gui/namebox_right.png"), xzoom=-1) yalign 0.5
                                text st_name style "say_label" font gui.name_text_font size gui.name_text_size bold True:
                                    color ("#fffaf2" if st_hc else "#ff82d7")
                                    outlines [(2, "#000000f6" if st_hc else "#24101fb8", 0, 0)]
                                add pref_ui_asset("namebox_right", fallback="gui/clean_ui/gui/namebox_right.png") yalign 0.5
                        add line
            # The quick menu's band, which the story always draws under the window (screen quick_menu).
            add Transform("gui/clean_ui/gui/quickmenu_ui.png", xalign=0.5, yalign=1.0)
        add Solid(EUI_LINE) xysize (xsize, 1)
        add Solid(EUI_LINE) xysize (xsize, 1) yalign 1.0

screen eui_settings_window_preview(xsize):
    vbox:
        spacing 10
        use eui_settings_say_preview(xsize, eui_say_preview_line(L("st_window_preview_line")))
        text L("st_window_preview_caption").format(style=eui_window_style_name()) style "eui_muted_text"


############################################################################
## Audio
############################################################################

screen eui_settings_audio():
    use eui_settings_body():
        hbox:
            vbox:
                xsize EUI_ST_LEFT
                spacing 20
                use eui_settings_group(L("st_group_mixer")):
                    $ st_cards = eui_volume_cards()
                    # The cards share the column (up to 150 px each), so large text still fits.
                    $ st_card_w = min(150, (EUI_ST_LEFT - 12 * (len(st_cards) - 1)) // len(st_cards))
                    $ st_card_text = eui_volume_label_size(st_cards, st_card_w - 20)
                    hbox:
                        spacing 12
                        for _c in st_cards:
                            use eui_settings_volume_card(L(_c[0]), _c[1], _c[2], _c[3], st_card_text, xsize=st_card_w)
                text L("st_mixer_note") style "eui_muted_text" xsize EUI_ST_LEFT

            use eui_settings_divider()

            vbox:
                xsize EUI_ST_RIGHT
                spacing 30
                use eui_settings_group(L("st_group_playback")):
                    use eui_toggle_row(L("st_mute_all"), Preference("all mute", "toggle"), xsize=EUI_ST_RIGHT)
                    use eui_toggle_row(L("st_mute_background"),
                                       ToggleField(preferences, "audio_when_unfocused", true_value=False, false_value=True),
                                       L("st_mute_background_desc"), xsize=EUI_ST_RIGHT)
                    use eui_toggle_row(L("st_pause_minimised"),
                                       ToggleField(preferences, "audio_when_minimized", true_value=False, false_value=True),
                                       xsize=EUI_ST_RIGHT)
                use eui_settings_group(L("st_group_sound_check")):
                    frame:
                        style "eui_stitched_frame"
                        xsize EUI_ST_RIGHT
                        hbox:
                            spacing 20
                            use eui_badge("music", 56)
                            vbox:
                                spacing 8
                                xsize EUI_ST_RIGHT - 140
                                text L("st_test_title") style "eui_row_text"
                                text L("st_test_body") style "eui_muted_text"
                                null height 4
                                use eui_button(L("st_test_play"), Play("sound", EUI_TEST_SOUND, selected=False), size="sm", icon="music")

## Board volume card: icon, value, vertical slider and name.
screen eui_settings_volume_card(label, icon, value, fraction, text_size, xsize=118):
    frame:
        style "eui_card_frame"
        xsize xsize
        padding (6, 16, 6, 14)
        vbox:
            xalign 0.5
            spacing 10
            add eui_icon(icon, 36) xalign 0.5
            text eui_percent(fraction) style "eui_accent_text" size EUI_SIZE_LEAD xalign 0.5
            bar value value style "eui_vslider" ysize 230 xalign 0.5 alt label
            text label style "eui_label_text" size text_size xalign 0.5 text_align 0.5 xsize xsize - 12


############################################################################
## Story & text
############################################################################

screen eui_settings_text(replay):
    use eui_settings_body():
        hbox:
            vbox:
                xsize EUI_ST_LEFT
                spacing 30
                use eui_settings_group(L("st_group_reading")):
                    use eui_slider_row(L("st_text_speed"), Preference("text speed"), eui_text_speed_text(), xsize=EUI_ST_LEFT)
                    use eui_slider_row(L("st_afm_delay"), Preference("auto-forward time"), eui_afm_text(), xsize=EUI_ST_LEFT)
                    use eui_toggle_row(L("st_afm"), Preference("auto-forward", "toggle"), L("st_afm_desc"), xsize=EUI_ST_LEFT)
                use eui_settings_group(L("st_group_text")):
                    use eui_slider_row(L("st_text_size"), Preference("font size"), eui_percent(preferences.font_size), xsize=EUI_ST_LEFT)
                    use eui_slider_row(L("st_line_spacing"), Preference("font line spacing"), eui_percent(preferences.font_line_spacing), xsize=EUI_ST_LEFT)

            use eui_settings_divider()

            vbox:
                xsize EUI_ST_RIGHT
                spacing 16
                use eui_settings_group(L("st_group_preview")):
                    use eui_settings_select(L("st_font"), eui_font_label(preferences.font_transform), eui_font_options(),
                                            "st_font", EUI_ST_RIGHT)
                    use eui_settings_say_preview(EUI_ST_RIGHT, eui_say_preview_line(L("st_preview_line"), replay), vx=380, vw=1160, vh=420)
                hbox:
                    spacing 16
                    use eui_button(L("st_replay"), SetScreenVariable("st_replay", replay + 1), icon="sparkle",
                                   xsize=eui_pill_width(L("st_replay"), "md", 200) + 40)
                text L("st_preview_note") style "eui_muted_text" xsize EUI_ST_RIGHT


############################################################################
## Gameplay
############################################################################

screen eui_settings_gameplay():
    use eui_settings_body():
        hbox:
            vbox:
                xsize EUI_ST_LEFT
                spacing 30
                use eui_settings_group(L("st_group_language")):
                    use eui_settings_select(L("st_language"), get_ui_lang_label(get_ui_lang()), eui_language_options(),
                                            "st_language", EUI_ST_LEFT)
                    frame:
                        style "eui_stitched_frame"
                        xsize EUI_ST_LEFT
                        hbox:
                            spacing 20
                            add eui_icon("book", 56)
                            vbox:
                                spacing 6
                                xsize EUI_ST_LEFT - 140
                                text L("st_language_card_title") style "eui_lead_text"
                                text L("st_language_card_body") style "eui_muted_text"

            use eui_settings_divider()

            vbox:
                xsize EUI_ST_RIGHT
                spacing 30
                use eui_settings_group(L("st_group_skipping")):
                    use eui_settings_pills([(L("st_skip_seen"), Preference("skip", "seen"), not preferences.skip_unseen),
                                            (L("st_skip_all"), Preference("skip", "all"), preferences.skip_unseen)],
                                           L("st_skip_label"), xsize=220)
                    use eui_toggle_row(L("st_skip_after_choices"), Preference("after choices", "toggle"),
                                       L("st_skip_after_choices_desc"), xsize=EUI_ST_RIGHT)
                use eui_settings_group(L("st_group_settings")):
                    use eui_toggle_row(L("st_remember_page"), ToggleField(persistent, "pref_remember_last_tab"),
                                       L("st_remember_page_desc"), xsize=EUI_ST_RIGHT)


############################################################################
## Accessibility
############################################################################

screen eui_settings_access():
    $ st_hc = pref_custom_high_contrast_enabled()
    $ st_still = eui_reduced_motion()

    use eui_settings_body():
        hbox:
            vbox:
                xsize EUI_ST_LEFT
                spacing 30
                use eui_settings_group(L("st_group_comfort")):
                    use eui_toggle_row(L("st_reduce_motion"), Function(eui_set_reduced_motion, not st_still),
                                       L("st_reduce_motion_desc"), xsize=EUI_ST_LEFT, selected=st_still)
                    use eui_toggle_row(L("st_high_contrast"), Function(pref_set_custom_high_contrast, not st_hc),
                                       L("st_high_contrast_desc"), xsize=EUI_ST_LEFT, selected=st_hc)
                frame:
                    style "eui_stitched_frame"
                    xsize EUI_ST_LEFT
                    hbox:
                        spacing 20
                        add eui_icon("book", 56)
                        vbox:
                            spacing 8
                            xsize EUI_ST_LEFT - 140
                            text L("st_access_text_title") style "eui_lead_text"
                            text L("st_access_text_body") style "eui_muted_text"
                            null height 4
                            use eui_button(L("st_access_text_open"), eui_settings_go("text"), size="sm")

            use eui_settings_divider()

            vbox:
                xsize EUI_ST_RIGHT
                spacing 30
                use eui_settings_group(L("st_group_reading_aloud")):
                    use eui_toggle_row(L("st_self_voicing"), Preference("self voicing", "toggle"),
                                       L("st_self_voicing_desc"), xsize=EUI_ST_RIGHT)
                    use eui_slider_row(L("st_voicing_drop"), Preference("self voicing volume drop"),
                                       eui_percent(preferences.self_voicing_volume_drop), xsize=EUI_ST_RIGHT)
                    text L("st_voicing_drop_desc") style "eui_muted_text" xsize EUI_ST_RIGHT


############################################################################
## Controls: keyboard and mouse, controller buttons, controller setup
############################################################################

screen eui_settings_controls(sub, remapper, action, slot):
    # What the subpage buttons leave of the page (they grow with large text).
    $ st_body_h = EUI_ST_VIEW_H - EUI_FOCUS_PAD - 10 - int(max(EUI_BUTTON_SIZES["sm"][0], eui_text_size(L("st_ctl_keyboard"), "eui_button_sm_text")[1]))
    vbox:
        spacing 10
        hbox:
            spacing 8
            xpos EUI_FOCUS_PAD
            ypos EUI_FOCUS_PAD
            for _s, _k in (("keyboard", "st_ctl_keyboard"), ("buttons", "st_ctl_buttons"), ("setup", "st_ctl_setup")):
                use eui_button(L(_k), SetScreenVariable("st_controls", _s), size="sm", selected=(sub == _s))
        if sub == "buttons":
            use eui_settings_buttons(remapper, action, slot, st_body_h)
        elif sub == "setup":
            use eui_settings_pad_setup(st_body_h)
        else:
            use eui_settings_keyboard(st_body_h)

## A shortcut row: what it does, and its keys as key caps.
screen eui_settings_key_row(label, keys, xsize):
    use eui_row(label, xsize=xsize):
        for _k in keys:
            use eui_keycap(_k, wide=len(_k) > 2)

screen eui_settings_keyboard(body_h):
    use eui_settings_body(body_h):
        hbox:
            vbox:
                xsize EUI_ST_LEFT
                spacing 30
                use eui_settings_group(L("st_keys_story")):
                    for _r in eui_key_rows("story"):
                        use eui_settings_key_row(_r[0], _r[1], EUI_ST_LEFT)
                use eui_settings_group(L("st_keys_settings")):
                    for _r in eui_key_rows("settings"):
                        use eui_settings_key_row(_r[0], _r[1], EUI_ST_LEFT)
                text L("st_keys_note") style "eui_muted_text" xsize EUI_ST_LEFT

            use eui_settings_divider()

            vbox:
                xsize EUI_ST_RIGHT
                spacing 30
                use eui_settings_group(L("st_keys_system")):
                    for _r in eui_key_rows("system"):
                        use eui_settings_key_row(_r[0], _r[1], EUI_ST_RIGHT)
                use eui_settings_group(L("st_keys_roam")):
                    for _r in eui_key_rows("roam"):
                        use eui_settings_key_row(_r[0], _r[1], EUI_ST_RIGHT)

## Controller buttons: the remappable actions on the left, the chosen one's buttons on the right.
screen eui_settings_buttons(remapper, action, slot, body_h):
    $ st_pad = eui_pad_connected()
    $ st_slots = eui_action_keysyms(action, remapper)
    $ st_missing = eui_remap_missing(remapper)
    hbox:
        viewport:
            style_prefix "eui"
            xysize (EUI_ST_LEFT + 2 * EUI_FOCUS_PAD + 10, body_h)
            scrollbars "vertical"
            mousewheel True
            frame:
                style "empty"
                padding (EUI_FOCUS_PAD, EUI_FOCUS_PAD, EUI_FOCUS_PAD, EUI_FOCUS_PAD)
                vbox:
                    xsize EUI_ST_LEFT
                    spacing 22
                    for _g in eui_remap_groups():
                        use eui_settings_group(_g[0]):
                            vbox:
                                spacing 4
                                for _a in _g[1]:
                                    use eui_settings_remap_row(_a, remapper, _a == action)

        # The same columns as the other pages: the scrolling lists include their own margins.
        null width 9
        add Solid(EUI_LINE) xsize 1 ypos EUI_FOCUS_PAD ysize body_h - 2 * EUI_FOCUS_PAD
        null width 32 - EUI_FOCUS_PAD

        viewport:
            style_prefix "eui"
            xysize (EUI_ST_RIGHT + 2 * EUI_FOCUS_PAD + 10, body_h)
            scrollbars "vertical"
            mousewheel True
            frame:
                style "empty"
                padding (EUI_FOCUS_PAD, EUI_FOCUS_PAD, EUI_FOCUS_PAD, EUI_FOCUS_PAD)
                vbox:
                    xsize EUI_ST_RIGHT
                    spacing 16
                    use eui_group_label(L("st_ctl_chosen"))
                    text eui_remap_title(action) style "eui_lead_text"
                    vbox:
                        spacing 4
                        for _i in range(3):
                            use eui_settings_slot_row(_i, (st_slots[_i] if _i < len(st_slots) else None), _i == slot)
                    hbox:
                        spacing 10
                        box_wrap True
                        box_wrap_spacing 10
                        use eui_button(L("st_ctl_change"), Function(eui_remap_change, action, slot, remapper), kind="primary", size="sm",
                                       sensitive=st_pad)
                        use eui_button(L("st_ctl_clear"), Function(eui_remap_clear, action, slot, remapper), size="sm",
                                       sensitive=eui_remap_can_clear(action, slot, remapper))
                        use eui_button(L("st_ctl_restore_one"), Function(eui_remap_restore, action, remapper), size="sm",
                                       sensitive=eui_remap_edited(action, remapper))
                    if st_missing:
                        text L("st_ctl_missing").format(actions=st_missing) style "eui_body_text" color EUI_ROSE_DEEP xsize EUI_ST_RIGHT
                    elif not st_pad:
                        text L("st_ctl_no_pad") style "eui_muted_text" xsize EUI_ST_RIGHT
                    else:
                        text L("st_ctl_change_hint") style "eui_muted_text" xsize EUI_ST_RIGHT
                    null height 6
                    use eui_button(L("st_ctl_restore_all"), Confirm(EUI_PROMPT_RESET_BUTTONS, Function(eui_remap_restore_all, remapper)),
                                   size="sm", icon="gear", xsize=eui_button_width(L("st_ctl_restore_all"), "sm", EUI_ST_RIGHT, "gear"))

## One remappable action: its name, its buttons (in the chosen prompt style) and whether it was changed.
screen eui_settings_remap_row(action, remapper, chosen):
    $ st_keys = eui_action_keysyms(action, remapper)
    $ st_names = eui_remap_names(st_keys)
    button:
        style "eui_row_button"
        yminimum 58
        left_padding 24
        right_padding 14
        selected chosen
        action [SetScreenVariable("st_remap_action", action), SetScreenVariable("st_remap_slot", 0)]
        alt eui_remap_title(action) + ": " + st_names
        hbox:
            xfill True
            box_wrap True
            box_justify "all"
            yalign 0.5
            hbox:
                spacing 12
                yalign 0.5
                text eui_remap_title(action) style "eui_row_button_text" yoffset eui_label_nudge(EUI_SIZE_BODY)
                if eui_remap_edited(action, remapper):
                    use eui_tag(L("st_ctl_edited"))
            hbox:
                spacing 6
                yalign 0.5
                for _k in st_keys:
                    use eui_settings_glyph(_k)

screen eui_settings_glyph(keysym, size=38):
    $ st_glyph = eui_pad_glyph(keysym)
    if st_glyph[0]:
        add Transform(st_glyph[0], fit="contain", xysize=(size, size)) yalign 0.5
    else:
        use eui_keycap(st_glyph[1], wide=True)

## One of the chosen action's three button slots.
screen eui_settings_slot_row(index, keysym, chosen):
    $ st_label = eui_pad_glyph(keysym)[1] if keysym else L("st_ctl_empty")
    button:
        style "eui_row_button"
        yminimum 56
        left_padding 20
        selected chosen
        action SetScreenVariable("st_remap_slot", index)
        alt L("st_ctl_slot").format(n=index + 1) + ": " + st_label
        hbox:
            spacing 14
            yalign 0.5
            text L("st_ctl_slot").format(n=index + 1) style "eui_muted_text" yalign 0.5 min_width 120 yoffset eui_label_nudge(EUI_SIZE_SMALL)
            if keysym:
                use eui_settings_glyph(keysym, 34)
            text st_label style "eui_row_button_text" yoffset eui_label_nudge(EUI_SIZE_BODY)

## Controller setup: prompt pictures, calibration, hold to skip, restore; and the one input test.
screen eui_settings_pad_setup(body_h):
    $ st_pad = eui_pad_connected()
    $ st_layout = pref_controls_layout_label()
    $ st_test = eui_input_test_state
    use eui_settings_body(body_h):
        hbox:
            vbox:
                xsize EUI_ST_LEFT
                spacing 30
                use eui_settings_group(L("st_group_prompts")):
                    use eui_settings_select(L("st_prompt_style"), st_layout, eui_layout_options(), "st_prompt_style",
                                            EUI_ST_LEFT, description=L("st_prompt_style_desc"))
                    use eui_row(L("st_calibrate"), description=L("st_calibrate_desc"), xsize=EUI_ST_LEFT):
                        use eui_button(L("st_calibrate_button"), GamepadCalibrate(), size="sm", sensitive=st_pad)
                use eui_settings_group(L("st_group_pad_skip")):
                    use eui_toggle_row(L("st_hold_to_skip"), Function(eui_set_hold_to_skip, not persistent.hold_to_skip),
                                       L("st_hold_to_skip_desc"), xsize=EUI_ST_LEFT, selected=bool(persistent.hold_to_skip))
                use eui_button(L("st_restore_setup"), Confirm(EUI_PROMPT_RESET_PAD_SETUP, Function(eui_restore_pad_setup)),
                               size="sm", icon="gear", xsize=eui_button_width(L("st_restore_setup"), "sm", EUI_ST_LEFT, "gear"))

            use eui_settings_divider()

            vbox:
                xsize EUI_ST_RIGHT
                spacing 16
                use eui_group_label(L("st_group_input_test"))
                frame:
                    style "eui_stitched_frame"
                    xsize EUI_ST_RIGHT
                    vbox:
                        spacing 14
                        hbox:
                            spacing 12
                            add eui_circle(14, (EUI_MINT if st_pad else EUI_LINE_STRONG)) yalign 0.5
                            text (L("st_pad_connected") if st_pad else L("st_pad_none")) style "eui_row_text" yalign 0.5 yoffset eui_label_nudge(EUI_SIZE_BODY)
                        text L("st_input_test_body") style "eui_muted_text" xsize EUI_ST_RIGHT - 60
                        add Solid(EUI_LINE) xysize (EUI_ST_RIGHT - 60, 1)
                        if st_test["input"] and st_test["lang"] == get_ui_lang():
                            hbox:
                                spacing 12
                                text L("st_input_last") style "eui_muted_text" yalign 0.5 yoffset eui_label_nudge(EUI_SIZE_SMALL)
                                if st_test["glyph"]:
                                    add Transform(st_test["glyph"], fit="contain", xysize=(40, 40)) yalign 0.5
                                vbox:
                                    yalign 0.5
                                    use eui_keycap(st_test["input"], wide=True)
                            text (", ".join(st_test["actions"]) if st_test["actions"] else L("st_input_nothing")):
                                style "eui_row_text"
                                color EUI_ACCENT_TEXT
                                xsize EUI_ST_RIGHT - 60
                        else:
                            text L("st_input_waiting") style "eui_row_text" color EUI_TEXT_MUTED


############################################################################
## Listening for a controller button (called in a new context, like the backend's own prompt)
############################################################################

screen eui_remap_listen(title, action, remapper):
    modal True
    zorder 210
    use eui_backdrop()
    frame:
        background eui_frame("stitched_shadow")
        align (0.5, 0.5)
        xsize 760
        padding (56, 44, 56, 48)
        at eui_pop_in
        vbox:
            xfill True
            spacing 16
            fixed:
                xysize (64, 64)
                xalign 0.5
                use eui_badge("gear", 64)
            text L("st_listen_title") style "eui_title_text" size EUI_SIZE_SUBHEADING xalign 0.5 text_align 0.5
            text L("st_listen_body").format(action=title) style "eui_body_text" xalign 0.5 text_align 0.5
            text L("st_listen_hint") style "eui_muted_text" xalign 0.5 text_align 0.5
            null height 6
            fixed:
                xalign 0.5
                xysize (280, 56)
                use eui_button(L("confirm_cancel"), Return(False), xsize=280)
    key "game_menu" action Return(False)
    # Last, so a controller button reaches it before anything else (as in the backend's own prompt).
    add pad_remap.RemapKey(action, remapper)
    on "hide" action Function(pad_config.manage_focus)
