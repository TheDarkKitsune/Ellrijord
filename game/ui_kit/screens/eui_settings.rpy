## UI Pass 2, B2: Settings (UI_Review_Archive/20-your-design-kit/design_pass2/screens/settings_display.png and the five other settings boards).
##
## Six pages: Display, Audio, Story & text, Gameplay, Controls (three subpages) and Accessibility. Every control
## changes a real preference (see eui_settings_logic.rpy).
##
## Layout: the board's 1440 grid scaled by 4/3. The left rail sits on the blurred menu art; the page is one paper
## panel with two columns, a vertical hairline between them and the footer with the one way out. Each page scrolls
## when it is taller than the panel; keyboard and controller focus scrolls it (eui_scroll.rpy). From about 120 %
## text the two columns become one wide column, so labels, values and switches keep their full size.
##
## Keys: Q / E and the controller's page buttons change page; Esc (or the controller's menu button) goes back.

define EUI_ST_LEFT = 640
define EUI_ST_RIGHT = 579
define EUI_ST_VIEW_W = 1316
define EUI_ST_VIEW_H = 626
define EUI_ST_WIDE = 1278       # the one column at large text: both columns and their gap

# Moves focus through the scrolling areas; "above" is where the Controls page has its three buttons.
define eui_settings_keys = EuiScrollKeys("preferences", ["st_view", "st_view_list", "st_view_slots"], above=(467, 262, 330), below="st_exit")

screen preferences():
    tag menu
    modal True

    default st_tab = eui_settings_initial_tab()
    default st_controls = eui_settings_initial_controls()
    default st_remapper = pad_remap.ControllerRemap()
    default st_remap_action = "dismiss"
    default st_remap_slot = 0
    default st_replay = 0

    # The main menu's "Now playing" note would sit over the title.
    on "show" action [Function(ensure_visual_pref_defaults), Function(pref_disable_engine_high_contrast),
                      Function(pref_refresh_accessibility_styles), Function(eui_settings_opened), Hide("eui_now_playing")]
    on "replace" action [Function(ensure_visual_pref_defaults), Function(pref_disable_engine_high_contrast),
                         Function(pref_refresh_accessibility_styles), Function(eui_settings_opened), Hide("eui_now_playing")]
    # An unfinished remap (one that left a required action without a button) is dropped on the way out, and says so.
    on "hide" action Function(eui_remap_leave, st_remapper)
    on "replaced" action Function(eui_remap_leave, st_remapper)

    $ st_back = ShowMenu("main_menu") if main_menu else Return()
    $ st_back_label = L("st_back_main_menu") if main_menu else L("st_back_game")
    $ st_title = eui_settings_title(st_tab)
    $ st_rail = eui_settings_rail()

    use eui_backdrop()
    use eui_chrome(L("st_title"), "story/icon_settings", st_back_label, st_back)

    fixed:
        pos (65, 155)
        fit_first True
        use eui_nav_rail(st_rail, xsize=376, spacing=13, dark=True)
    # Reset sits apart from the pages, level with the panel's lower edge, as a quieter outlined button.
    fixed:
        pos (65, 999)
        yanchor 1.0
        fit_first True
        use eui_button(L("st_reset"), Confirm(EUI_PROMPT_RESET_SETTINGS, Function(eui_reset_settings, st_remapper)), kind="outline",
                       xsize=376, button_id="st_reset_button")

    frame:
        style "eui_frame"
        pos (467, 155)
        xysize (1387, 844)
        padding (0, 0)
        fixed:
            text st_title style "eui_title_text" size eui_title_size(EUI_SIZE_TITLE) pos (42, 22) yoffset eui_title_lift(EUI_SIZE_TITLE)
            add eui_line() pos (44, 97) xysize (1301, 1)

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

            add eui_line() pos (42, 757) xysize (1301, 1)
            # The one way out, named for where it goes; the same as Esc and the controller's B (Circle).
            $ st_exit_w = eui_pill_width(st_back_label, "md", 268)
            text L("st_footer_note") style "eui_muted_text" xmaximum (1270 - st_exit_w) pos (46, 802) yanchor 0.5 yoffset eui_label_nudge(EUI_SIZE_SMALL)
            fixed:
                # Centred in the footer, so a taller button (large text) stays inside the panel.
                pos (1341, 759)
                xanchor 1.0
                xysize (st_exit_w, 85)
                vbox:
                    yalign 0.5
                    use eui_button(st_back_label, st_back, kind="primary", xsize=st_exit_w, button_id="st_exit")

    key "game_menu" action st_back
    # The controller's B (Circle) button is the game's own "cancel" event (see controller_remap.rpy).
    key pad_config.get_event("cancel") action st_back
    key pad_config.get_event("page_left") action eui_settings_go(eui_settings_step(st_tab, -1))
    key pad_config.get_event("page_right") action eui_settings_go(eui_settings_step(st_tab, 1))
    key "K_q" action eui_settings_go(eui_settings_step(st_tab, -1))
    key "K_e" action eui_settings_go(eui_settings_step(st_tab, 1))

    if st_tab == "controls" and st_controls == "setup":
        # Before the buttons, so it sees each press first.
        add eui_input_test

    # Last: it moves focus through the page, including the part that is scrolled out of view.
    add eui_settings_keys


############################################################################
## Page parts
############################################################################

## The scrolling body of a page: transclude its two columns (each a vbox) with eui_settings_divider between them.
## left: the first column's width, for the hairline.
screen eui_settings_body(ysize=EUI_ST_VIEW_H, left=EUI_ST_LEFT):
    $ st_wide = eui_settings_large()
    fixed:
        xysize (EUI_ST_VIEW_W, ysize)
        # The board's vertical hairline between the columns; it stays in place while they scroll.
        if not st_wide:
            add eui_line() pos (EUI_FOCUS_PAD + left + 26, EUI_FOCUS_PAD) xysize (1, ysize - 2 * EUI_FOCUS_PAD)
        viewport:
            id "st_view"
            style_prefix "eui"
            xysize (EUI_ST_VIEW_W, ysize)
            scrollbars "vertical"
            mousewheel True
            frame:
                style "empty"
                padding (EUI_FOCUS_PAD, EUI_FOCUS_PAD, EUI_FOCUS_PAD, 24)
                hbox:
                    box_layout ("vertical" if st_wide else "horizontal")
                    spacing 0
                    transclude

## The gap between the columns (eui_settings_body draws the hairline in it), or between them when one is below.
screen eui_settings_divider():
    null width 59 height 30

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
        use eui_dropdown(value_label, options, name, xsize=field_w, alt=eui_spoken(label + ": " + value_label, description))


############################################################################
## Display
############################################################################

screen eui_settings_display():
    $ st_transitions = eui_scene_transitions_on()
    $ st_wide = eui_settings_large()
    $ st_l = EUI_ST_WIDE if st_wide else EUI_ST_LEFT
    $ st_r = EUI_ST_WIDE if st_wide else EUI_ST_RIGHT

    use eui_settings_body():
        vbox:
            xsize st_l
            spacing 30
            use eui_settings_group(L("st_group_screen")):
                use eui_settings_select(L("st_screen_mode"), eui_screen_mode_label(),
                    [(L("st_mode_window"), Preference("display", "window"), not preferences.fullscreen),
                     (L("st_mode_fullscreen"), Preference("display", "fullscreen"), preferences.fullscreen)],
                    "st_screen_mode", st_l)
            use eui_settings_group(L("st_group_window")):
                use eui_settings_pills(eui_window_style_pills(), L("st_window_style"), xsize=180)
                if eui_story_style():
                    use eui_settings_pills(eui_portrait_pills(), L("st_portrait"), xsize=180)
                else:
                    use eui_row(L("st_portrait"), description=L("st_portrait_fixed_note"), xsize=st_l)
                if eui_window_opacity_adjustable():
                    use eui_slider_row(L("st_window_opacity"), eui_textbox_opacity_value(),
                                       eui_percent(eui_textbox_opacity()), xsize=st_l)
                else:
                    # Nothing to adjust, so there is no slider to look switched off.
                    use eui_row(L("st_window_opacity"), value=L("st_opacity_builtin"),
                                description=L("st_opacity_fixed_note").format(style=eui_window_style_name()), xsize=st_l)
            if st_wide:
                use eui_settings_group(L("st_group_window_preview")):
                    use eui_settings_window_preview(760)
            use eui_settings_group(L("st_group_motion")):
                use eui_toggle_row(L("st_scene_transitions"), Function(eui_set_scene_transitions, not st_transitions),
                                   L("st_scene_transitions_desc"), xsize=st_l, selected=st_transitions)

        use eui_settings_divider()

        vbox:
            xsize st_r
            spacing 30
            use eui_settings_group(L("st_group_menu_scene")):
                use eui_settings_pills(eui_menu_scene_pills(), xsize=180)
                text L("st_menu_scene_note") style "eui_muted_text" xsize st_r
            if eui_has_feather_pointer():
                use eui_settings_group(L("st_group_pointer")):
                    use eui_settings_pills(eui_pointer_pills(), xsize=180)
            if not st_wide:
                use eui_settings_group(L("st_group_window_preview")):
                    use eui_settings_window_preview(EUI_ST_RIGHT)

## The player's dialogue window as the story draws it: the same window, name and line widgets as screen say
## (screens.rpy) for the chosen style, with its art, fonts, colours, opacity, high contrast and portrait, over a scene. The
## quick buttons are a picture. Drawn at full size, then the part from x vx, vw wide and the bottom vh tall
## is scaled to xsize. line: a displayable from eui_say_preview_line.
transform eui_crop_zoom(x, w, h, z):
    crop (x, 1080 - h, w, h)
    zoom z

## What the previews stand on: a scene of the story with the speaker the line belongs to (Phase C).
define EUI_PREVIEW_SCENE = "scenes/arms_crossed_after.png"

screen eui_settings_say_preview(xsize, line, vx=0, vw=1920, vh=880):
    $ st_line = "".join(str(t) for t in line.text)
    $ st_z = xsize / float(vw)
    $ st_name = L("st_preview_speaker")
    $ st_layout = EuiSayLayout(st_name, st_line)
    fixed:
        xysize (xsize, int(vh * st_z))
        fixed:
            xysize (1920, 1080)
            at eui_crop_zoom(vx, vw, vh, st_z)
            add Transform(EUI_PREVIEW_SCENE, xysize=(1920, 1080), fit="cover", align=(0.5, 0.5))
            # The story's own windows and quick menus.
            if eui_story_style():
                use eui_story_window(st_name, st_layout):
                    add line
                use eui_story_continue(who=st_name)
                use eui_story_quick_menu(live=False)
            else:
                if pref_uses_komic_ui():
                    use eui_komic_box(st_name, st_layout):
                        add line
                else:
                    use eui_classic_box(st_name, st_layout, pref_dialogue_speaker_portrait_displayable(st_name, size=(213, 216))):
                        add line
                use eui_dark_continue(st_layout)
                use eui_round_quick_menu(live=False)
        add eui_line(EUI_LINE_STRONG) xysize (xsize, 1)
        add eui_line(EUI_LINE_STRONG) xysize (xsize, 1) yalign 1.0

screen eui_settings_window_preview(xsize):
    vbox:
        spacing 10
        use eui_settings_say_preview(xsize, eui_say_preview_line(L("st_window_preview_line")))


############################################################################
## Audio
############################################################################

define EUI_ST_AUDIO_LEFT = 700      # the five volume cards need a little more than the other pages' first column

screen eui_settings_audio():
    $ st_wide = eui_settings_large()
    $ st_l = EUI_ST_WIDE if st_wide else EUI_ST_AUDIO_LEFT
    $ st_r = EUI_ST_WIDE if st_wide else EUI_ST_LEFT + EUI_ST_RIGHT - EUI_ST_AUDIO_LEFT
    $ st_cards = eui_volume_cards()
    # Master stands a little apart: it sets everything after it. Large text turns the cards into rows.
    $ st_card_w = (st_l - 10 * (len(st_cards) - 1) - 12) // len(st_cards)
    $ st_rows = st_wide or not eui_volume_cards_fit(st_cards, st_card_w - 12)
    $ st_muted = eui_mute_text()
    $ st_all_muted = eui_audio_muted()
    $ st_unheard = eui_test_sound_problem()
    $ st_bg = not preferences.audio_when_unfocused

    use eui_settings_body(left=EUI_ST_AUDIO_LEFT):
        vbox:
            xsize st_l
            spacing 18
            use eui_settings_group(L("st_group_mixer")):
                if st_muted:
                    hbox:
                        spacing 12
                        add eui_icon("close_rose", 24) yalign 0.5
                        text st_muted style "eui_accent_text" xsize st_l - 40 yoffset eui_label_nudge(EUI_SIZE_LABEL)
                if st_rows:
                    vbox:
                        spacing 14
                        for _i, _c in enumerate(st_cards):
                            use eui_settings_volume_row(L(_c[0]), _c[1], _c[2], _c[3], st_l, master=(_i == 0), dim=st_all_muted)
                else:
                    hbox:
                        spacing 10
                        for _i, _c in enumerate(st_cards):
                            use eui_settings_volume_card(L(_c[0]), _c[1], _c[2], _c[3], xsize=st_card_w, master=(_i == 0), dim=st_all_muted)
                            if _i == 0:
                                null width 2
            text eui_mixer_note() style "eui_muted_text" xsize st_l

        use eui_settings_divider()

        vbox:
            xsize st_r
            spacing 30
            use eui_settings_group(L("st_group_playback")):
                use eui_toggle_row(L("st_mute_all"), Preference("all mute", "toggle"), L("st_mute_all_desc"), xsize=st_r)
                use eui_toggle_row(L("st_mute_background"),
                                   ToggleField(preferences, "audio_when_unfocused", true_value=False, false_value=True),
                                   L("st_mute_background_desc"), xsize=st_r)
                # A minimised window is also in the background, so the setting above covers this one.
                use eui_toggle_row(L("st_pause_minimised"),
                                   ToggleField(preferences, "audio_when_minimized", true_value=False, false_value=True),
                                   L("st_pause_minimised_covered") if st_bg else L("st_pause_minimised_desc"), xsize=st_r)
            use eui_settings_group(L("st_group_sound_check")):
                hbox:
                    box_wrap True
                    box_wrap_spacing 10
                    spacing 16
                    # The "sound" channel plays one sound at a time, so pressing again starts the chime over.
                    use eui_button(L("st_test_play"), Play("sound", EUI_TEST_SOUND, selected=False), size="sm", icon="music",
                                   sensitive=st_unheard is None, alt=eui_spoken(L("st_test_play"), st_unheard or L("st_test_body")))
                text (st_unheard or L("st_test_body")) style "eui_muted_text" xsize st_r

transform eui_dimmed(on=True):
    alpha (0.45 if on else 1.0)

## Board volume card: icon, value, vertical slider and name.
screen eui_settings_volume_card(label, icon, value, fraction, xsize=118, master=False, dim=False):
    frame:
        style "eui_card_frame"
        if master:
            background eui_frame("choice")
        xsize xsize
        padding (6, 16, 6, 14)
        vbox:
            xalign 0.5
            spacing 10
            add eui_icon(icon, 36) xalign 0.5
            text eui_percent(fraction) style "eui_accent_text" size EUI_SIZE_LEAD xalign 0.5
            bar value value style "eui_vslider" ysize 230 xalign 0.5 alt label + ": " + eui_percent(fraction) at eui_dimmed(dim)
            text label style "eui_label_text" xalign 0.5 text_align 0.5 xsize xsize - 12

## The same as a row, for large text: icon and name, slider, value.
screen eui_settings_volume_row(label, icon, value, fraction, xsize, master=False, dim=False):
    $ st_name_w = max(eui_text_size(L(c[0]), "eui_label_text")[0] for c in eui_volume_cards()) + 8
    $ st_value_w = eui_text_size(eui_percent(1), "eui_accent_text")[0] + 8
    frame:
        style "eui_card_frame"
        if master:
            background eui_frame("choice")
        xsize xsize
        padding (20, 10, 20, 10)
        # The slider takes what the name and the value leave.
        side "l r c":
            spacing 16
            hbox:
                spacing 16
                yalign 0.5
                add eui_icon(icon, 36) yalign 0.5
                text label style "eui_label_text" min_width st_name_w yalign 0.5 yoffset eui_label_nudge(EUI_SIZE_LABEL)
            text eui_percent(fraction) style "eui_accent_text" min_width st_value_w text_align 1.0 yalign 0.5 yoffset eui_label_nudge(EUI_SIZE_LABEL)
            bar value value style "eui_slider" xsize 1.0 yalign 0.5 alt label + ": " + eui_percent(fraction) at eui_dimmed(dim)


############################################################################
## Story & text
############################################################################

## The settings scroll on the left at any text size; the preview stays beside them, so a change to the text is seen
## at once. Text comes first: it is what a player who can't read the screen needs. Text speed sits under the preview
## that shows it, and joins the scrolling settings when large text needs the room. (The page keeps one structure at
## every size, so the size slider isn't let go while it is being dragged.)
screen eui_settings_text(replay):
    $ st_wide = eui_settings_large()
    fixed:
        xysize (EUI_ST_VIEW_W, EUI_ST_VIEW_H)
        viewport:
            id "st_view"
            style_prefix "eui"
            xysize (EUI_ST_LEFT + 2 * EUI_FOCUS_PAD + 10, EUI_ST_VIEW_H)
            scrollbars "vertical"
            mousewheel True
            frame:
                style "empty"
                padding (EUI_FOCUS_PAD, EUI_FOCUS_PAD, EUI_FOCUS_PAD, 24)
                vbox:
                    xsize EUI_ST_LEFT
                    spacing 30
                    use eui_settings_group(L("st_group_text")):
                        use eui_slider_row(L("st_text_size"), Preference("font size"), eui_percent(preferences.font_size), xsize=EUI_ST_LEFT,
                                           bar_id="st_text_size")
                        use eui_slider_row(L("st_line_spacing"), Preference("font line spacing"), eui_percent(preferences.font_line_spacing), xsize=EUI_ST_LEFT)
                        use eui_settings_select(L("st_font"), eui_font_label(preferences.font_transform), eui_font_options(),
                                                "st_font", EUI_ST_LEFT)
                    use eui_settings_group(L("st_group_reading")):
                        if st_wide:
                            use eui_slider_row(L("st_text_speed"), Preference("text speed"), eui_text_speed_text(), xsize=EUI_ST_LEFT)
                        use eui_toggle_row(L("st_afm"), Preference("auto-forward", "toggle"), L("st_afm_desc"), xsize=EUI_ST_LEFT)
                        use eui_slider_row(L("st_afm_delay"), Preference("auto-forward time"), eui_afm_text(), xsize=EUI_ST_LEFT,
                                           description=L("st_afm_delay_desc"))

        add eui_line() pos (EUI_FOCUS_PAD + EUI_ST_LEFT + 30, EUI_FOCUS_PAD) xysize (1, EUI_ST_VIEW_H - 2 * EUI_FOCUS_PAD)

        vbox:
            pos (EUI_FOCUS_PAD + EUI_ST_LEFT + 59, EUI_FOCUS_PAD)
            xsize EUI_ST_RIGHT
            spacing 18
            use eui_settings_group(L("st_group_preview")):
                use eui_settings_say_preview(EUI_ST_RIGHT, eui_say_preview_line(L("st_preview_line"), replay), vx=230, vw=1460, vh=(720 if st_wide else 480))
            if not st_wide:
                use eui_slider_row(L("st_text_speed"), Preference("text speed"), eui_text_speed_text(), xsize=EUI_ST_RIGHT)
            use eui_button(L("st_replay"), SetScreenVariable("st_replay", replay + 1), kind="soft", size="menu", xsize=EUI_ST_RIGHT)
            if eui_high_contrast():
                frame:
                    background eui_frame("row_now")
                    xsize EUI_ST_RIGHT
                    padding (22, 12)
                    hbox:
                        spacing 12
                        add eui_sign("check", 30, EUI_ROSE_DEEP) yalign 0.5
                        text L("st_high_contrast_on") style "eui_accent_text" xmaximum EUI_ST_RIGHT - 90 yalign 0.5 yoffset eui_label_nudge(EUI_SIZE_LABEL)


############################################################################
## Gameplay
############################################################################

screen eui_settings_gameplay():
    $ st_wide = eui_settings_large()
    $ st_l = EUI_ST_WIDE if st_wide else EUI_ST_LEFT
    $ st_r = EUI_ST_WIDE if st_wide else EUI_ST_RIGHT

    use eui_settings_body():
        vbox:
            xsize st_l
            spacing 30
            use eui_settings_group(L("st_group_language")):
                use eui_settings_select(L("st_language"), get_ui_lang_label(get_ui_lang()), eui_language_options(),
                                        "st_language", st_l, description=L("st_language_note"))

        use eui_settings_divider()

        vbox:
            xsize st_r
            spacing 30
            use eui_settings_group(L("st_group_skipping")):
                use eui_settings_pills([(L("st_skip_seen"), Preference("skip", "seen"), not preferences.skip_unseen),
                                        (L("st_skip_all"), Preference("skip", "all"), preferences.skip_unseen)],
                                       L("st_skip_label"), xsize=220)
                text (L("st_skip_all_desc") if preferences.skip_unseen else L("st_skip_seen_desc")) style "eui_muted_text" xsize st_r
                use eui_toggle_row(L("st_skip_after_choices"), Preference("after choices", "toggle"),
                                   L("st_skip_after_on") if preferences.skip_after_choices else L("st_skip_after_off"), xsize=st_r)
            use eui_settings_group(L("st_group_settings")):
                use eui_toggle_row(L("st_remember_page"), ToggleField(persistent, "pref_reopen_last_tab"),
                                   L("st_remember_on") if persistent.pref_reopen_last_tab else L("st_remember_off"), xsize=st_r)


############################################################################
## Accessibility
############################################################################

screen eui_settings_access():
    $ st_hc = pref_custom_high_contrast_enabled()
    $ st_still = eui_reduced_motion()
    $ st_wide = eui_settings_large()
    $ st_l = EUI_ST_WIDE if st_wide else EUI_ST_LEFT
    $ st_r = EUI_ST_WIDE if st_wide else EUI_ST_RIGHT

    use eui_settings_body():
        vbox:
            xsize st_l
            spacing 30
            # First, so it is in reach at any text size. The controls themselves are only in Story & text.
            use eui_settings_group(L("st_group_text")):
                use eui_row(L("st_access_text_title"), description=L("st_access_text_body"), xsize=st_l):
                    use eui_button(L("st_access_text_open"), eui_settings_go_text(), size="sm",
                                   alt=eui_spoken(L("st_access_text_open"), L("st_access_text_title")))
            use eui_settings_group(L("st_group_comfort")):
                use eui_toggle_row(L("st_high_contrast"), Function(pref_set_custom_high_contrast, not st_hc),
                                   L("st_high_contrast_desc"), xsize=st_l, selected=st_hc, button_id="st_high_contrast")
                use eui_toggle_row(L("st_reduce_motion"), Function(eui_set_reduced_motion, not st_still),
                                   L("st_reduce_motion_desc"), xsize=st_l, selected=st_still)

        use eui_settings_divider()

        vbox:
            xsize st_r
            spacing 30
            use eui_settings_group(L("st_group_reading_aloud")):
                use eui_toggle_row(L("st_self_voicing"), Preference("self voicing", "toggle"),
                                   L("st_self_voicing_desc"), xsize=st_r)
                use eui_slider_row(L("st_voicing_drop"), Preference("self voicing volume drop"),
                                   eui_percent(preferences.self_voicing_volume_drop), xsize=st_r,
                                   ends=(L("st_end_silent"), L("st_end_unchanged")), description=L("st_voicing_drop_desc"))


############################################################################
## Controls: keyboard and mouse, controller buttons, controller setup
############################################################################

screen eui_settings_controls(sub, remapper, action, slot):
    # What the subpage buttons leave of the page (they grow with large text, and wrap when they must).
    $ st_tabs = [(_s, L(_k)) for _s, _k in (("keyboard", "st_ctl_keyboard"), ("buttons", "st_ctl_buttons"), ("setup", "st_ctl_setup"))]
    $ st_tab_h = int(max(EUI_BUTTON_SIZES["sm"][0], eui_text_size(st_tabs[0][1], "eui_button_sm_text")[1]))
    $ st_tab_rows = eui_wrap_rows([eui_pill_width(_t[1], "sm", 0) for _t in st_tabs], EUI_ST_WIDE, 8)
    $ st_body_h = EUI_ST_VIEW_H - EUI_FOCUS_PAD - 10 - st_tab_h * st_tab_rows - 8 * (st_tab_rows - 1)
    vbox:
        spacing 10
        hbox:
            spacing 8
            box_wrap True
            box_wrap_spacing 8
            xmaximum EUI_ST_WIDE
            xpos EUI_FOCUS_PAD
            ypos EUI_FOCUS_PAD
            for _s, _label in st_tabs:
                use eui_button(_label, eui_settings_go_controls(_s), size="sm", selected=(sub == _s))
        if sub == "buttons":
            use eui_settings_buttons(remapper, action, slot, st_body_h)
        elif sub == "setup":
            use eui_settings_pad_setup(st_body_h)
        else:
            use eui_settings_keyboard(st_body_h)

## A shortcut row: what it does, and its keys as key caps. The caps are pictures of keys, not buttons. While
## self-voicing is on, the row can take focus so it can be read.
screen eui_settings_key_row(label, keys, xsize):
    if preferences.self_voicing:
        button:
            style "eui_readable_row"
            action NullAction()
            alt label + ": " + ", ".join(keys)
            use eui_settings_key_row_content(label, keys, xsize)
    else:
        use eui_settings_key_row_content(label, keys, xsize)

screen eui_settings_key_row_content(label, keys, xsize):
    use eui_row(label, xsize=xsize):
        hbox:
            spacing 8
            box_wrap True
            box_wrap_spacing 6
            for _k in keys:
                use eui_keycap(_k, wide=len(_k) > 2)

screen eui_settings_keyboard(body_h):
    $ st_wide = eui_settings_large()
    $ st_l = EUI_ST_WIDE if st_wide else EUI_ST_LEFT
    $ st_r = EUI_ST_WIDE if st_wide else EUI_ST_RIGHT
    use eui_settings_body(body_h):
        vbox:
            xsize st_l
            spacing 26
            text L("st_keys_note") style "eui_muted_text" xsize st_l
            for _g, _label in (("story", "st_keys_story"), ("settings", "st_keys_settings")):
                use eui_settings_group(L(_label)):
                    for _r in eui_key_rows(_g):
                        use eui_settings_key_row(_r[0], _r[1], st_l)

        use eui_settings_divider()

        vbox:
            xsize st_r
            spacing 26
            for _g, _label in (("system", "st_keys_system"), ("roam", "st_keys_roam")):
                use eui_settings_group(L(_label)):
                    for _r in eui_key_rows(_g):
                        use eui_settings_key_row(_r[0], _r[1], st_r)

## Controller buttons: the remappable actions on the left, the chosen one's buttons on the right. With large text
## there is one list, and the chosen action's buttons open below it.
screen eui_settings_buttons(remapper, action, slot, body_h):
    $ st_wide = eui_settings_large()
    if st_wide:
        viewport:
            id "st_view"
            style_prefix "eui"
            xysize (EUI_ST_VIEW_W, body_h)
            scrollbars "vertical"
            mousewheel True
            frame:
                style "empty"
                padding (EUI_FOCUS_PAD, EUI_FOCUS_PAD, EUI_FOCUS_PAD, 24)
                vbox:
                    xsize EUI_ST_WIDE
                    spacing 22
                    use eui_settings_action_list(remapper, action, slot, True)
                    use eui_settings_restore_buttons(remapper, EUI_ST_WIDE)
    else:
        hbox:
            viewport:
                id "st_view_list"
                style_prefix "eui"
                xysize (EUI_ST_LEFT + 2 * EUI_FOCUS_PAD + 10, body_h)
                scrollbars "vertical"
                mousewheel True
                frame:
                    style "empty"
                    padding (EUI_FOCUS_PAD, EUI_FOCUS_PAD, EUI_FOCUS_PAD, 24)
                    vbox:
                        xsize EUI_ST_LEFT
                        spacing 22
                        use eui_settings_action_list(remapper, action, slot, False)

            # The same columns as the other pages: the scrolling lists include their own margins.
            null width 9
            add eui_line() xsize 1 ypos EUI_FOCUS_PAD ysize body_h - 2 * EUI_FOCUS_PAD
            null width 32 - EUI_FOCUS_PAD

            viewport:
                id "st_view_slots"
                style_prefix "eui"
                xysize (EUI_ST_RIGHT + 2 * EUI_FOCUS_PAD + 10, body_h)
                scrollbars "vertical"
                mousewheel True
                frame:
                    style "empty"
                    padding (EUI_FOCUS_PAD, EUI_FOCUS_PAD, EUI_FOCUS_PAD, 24)
                    vbox:
                        xsize EUI_ST_RIGHT
                        spacing 12
                        use eui_group_label(L("st_ctl_chosen"))
                        text eui_remap_title(action) style "eui_lead_text"
                        use eui_settings_slots(remapper, action, slot, EUI_ST_RIGHT)
                        use eui_settings_restore_buttons(remapper, EUI_ST_RIGHT)

screen eui_settings_action_list(remapper, action, slot, inline):
    for _g in eui_remap_groups():
        use eui_settings_group(_g[0]):
            vbox:
                spacing 4
                for _a in _g[1]:
                    use eui_settings_remap_row(_a, remapper, _a == action)
                    if inline and _a == action:
                        vbox:
                            xoffset 40
                            xsize EUI_ST_WIDE - 40
                            spacing 14
                            null height 2
                            use eui_settings_slots(remapper, action, slot, EUI_ST_WIDE - 40)
                            null height 10

## The chosen action's three buttons and what can be done with the chosen one.
screen eui_settings_slots(remapper, action, slot, xsize):
    $ st_slots = eui_action_keysyms(action, remapper)
    $ st_missing = eui_remap_missing(remapper)
    $ st_hint = eui_remap_hint(action, slot, remapper)
    $ st_place = eui_remap_title(action) + ", " + eui_remap_slot_label(slot)
    text L("st_ctl_slots_note") style "eui_muted_text" xsize xsize
    vbox:
        spacing 4
        for _i in range(3):
            use eui_settings_slot_row(_i, (st_slots[_i] if _i < len(st_slots) else None), _i == slot)
    hbox:
        spacing 10
        box_wrap True
        box_wrap_spacing 10
        xmaximum xsize
        use eui_button(L("st_ctl_change"), Function(eui_remap_change, action, slot, remapper), kind="primary", size="sm",
                       sensitive=eui_pad_connected(), alt=eui_spoken(L("st_ctl_change"), st_place), button_id="st_ctl_change")
        use eui_button(L("st_ctl_clear"), Function(eui_remap_clear, action, slot, remapper), size="sm",
                       sensitive=eui_remap_can_clear(action, slot, remapper), alt=eui_spoken(L("st_ctl_clear"), st_place))
        use eui_button(L("st_ctl_restore_one"), Function(eui_remap_restore, action, remapper), size="sm",
                       sensitive=eui_remap_edited(action, remapper), alt=eui_spoken(L("st_ctl_restore_one"), eui_remap_title(action)))
    if st_missing:
        text L("st_ctl_missing").format(actions=st_missing) style "eui_body_text" color eui_color(EUI_ROSE_DEEP) xsize xsize
    else:
        text st_hint style "eui_muted_text" xsize xsize

screen eui_settings_restore_buttons(remapper, xsize):
    use eui_button(L("st_ctl_restore_all"), Confirm(EUI_PROMPT_RESET_BUTTONS, Function(eui_remap_restore_all, remapper)),
                   size="sm", icon="gear", xsize=eui_button_width(L("st_ctl_restore_all"), "sm", xsize, "gear"))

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
        alt eui_spoken(eui_remap_title(action) + ": " + st_names, L("st_ctl_edited") if eui_remap_edited(action, remapper) else None)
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
                if not st_keys:
                    text L("st_ctl_empty") style "eui_muted_text" yoffset eui_label_nudge(EUI_SIZE_SMALL)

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
            text st_label style ("eui_row_button_text" if keysym else "eui_muted_text") yoffset eui_label_nudge(EUI_SIZE_BODY)

## Controller setup: button icons, calibration, hold to skip, restore; and the one input test.
screen eui_settings_pad_setup(body_h):
    $ st_pad = eui_pad_connected()
    $ st_test = eui_input_test_state
    $ st_wide = eui_settings_large()
    $ st_l = EUI_ST_WIDE if st_wide else EUI_ST_LEFT
    $ st_r = EUI_ST_WIDE if st_wide else EUI_ST_RIGHT
    $ st_cal = L("st_calibrate_desc") if st_pad else L("st_calibrate_none")
    use eui_settings_body(body_h):
        vbox:
            xsize st_l
            spacing 22
            use eui_settings_group(L("st_group_prompts")):
                use eui_settings_select(L("st_prompt_style"), eui_layout_label(), eui_layout_options(), "st_prompt_style",
                                        st_l, description=L("st_prompt_style_desc"))
                use eui_row(L("st_calibrate"), description=st_cal, xsize=st_l):
                    use eui_button(L("st_calibrate_button"), GamepadCalibrate(), size="sm", sensitive=st_pad,
                                   alt=eui_spoken(L("st_calibrate"), st_cal))
            use eui_settings_group(L("st_group_pad_skip")):
                use eui_toggle_row(L("st_hold_to_skip"), Function(eui_set_hold_to_skip, not persistent.hold_to_skip),
                                   L("st_hold_to_skip_desc"), xsize=st_l, selected=bool(persistent.hold_to_skip))
            use eui_button(L("st_restore_setup"), Confirm(EUI_PROMPT_RESET_PAD_SETUP, Function(eui_restore_pad_setup)),
                           size="sm", icon="gear", xsize=eui_button_width(L("st_restore_setup"), "sm", st_l, "gear"))

        use eui_settings_divider()

        vbox:
            xsize st_r
            spacing 16
            use eui_group_label(L("st_group_input_test"))
            frame:
                style "eui_card_frame"
                xsize st_r
                vbox:
                    spacing 14
                    hbox:
                        spacing 12
                        add eui_circle(14, eui_color(EUI_MINT if st_pad else EUI_LINE_STRONG)) yalign 0.5
                        text (L("st_pad_connected") if st_pad else L("st_pad_none")) style "eui_row_text" xmaximum st_r - 90 yalign 0.5 yoffset eui_label_nudge(EUI_SIZE_BODY)
                    text L("st_input_test_body") style "eui_muted_text" xsize st_r - 48
                    add eui_line() xysize (st_r - 48, 1)
                    if st_test["input"] and st_test["lang"] == get_ui_lang():
                        hbox:
                            spacing 12
                            box_wrap True
                            text L("st_input_last") style "eui_muted_text" yalign 0.5 yoffset eui_label_nudge(EUI_SIZE_SMALL)
                            if st_test["glyph"]:
                                add Transform(st_test["glyph"], fit="contain", xysize=(40, 40)) yalign 0.5
                            vbox:
                                yalign 0.5
                                use eui_keycap(st_test["input"], wide=True)
                        text (", ".join(st_test["actions"]) if st_test["actions"] else L("st_input_nothing")):
                            style "eui_row_text"
                            color eui_color(EUI_ACCENT_TEXT)
                            xsize st_r - 48
                    else:
                        text L("st_input_waiting") style "eui_row_text" color eui_color(EUI_TEXT_MUTED) xsize st_r - 48


############################################################################
## Changing a controller button: wait for a press, then show it and ask
############################################################################

## Over the Settings page (nothing behind it reacts). Nothing changes until "Use this button", and every way out
## works with the controller alone: waiting, B (Circle) at the second step, or the Cancel button.
screen eui_remap_listen():
    modal True
    zorder 210
    $ rl = eui_remap_now
    if rl.get("stage"):
        $ rl_large = eui_settings_large()
        $ rl_w = 1240 if rl_large else 1018
        $ rl_in = rl_w - 2 * 76
        $ rl_place = L("st_listen_target").format(action=eui_remap_title(rl["action"]), slot=eui_remap_slot_label(rl["slot"]))
        $ rl_check = rl["stage"] == "check"
        $ rl_ok = rl_check and eui_remap_allowed()
        $ rl_lines = eui_remap_check_lines() if rl_check else []
        $ rl_name = eui_pad_glyph(rl["keysym"])[1] if rl_check else ""
        $ rl_title = L("st_listen_confirm") if rl_ok else L("st_listen_got").format(button=rl_name) if rl_check else L("st_listen_title")
        $ rl_warns = rl_check and (not rl_ok or any(w for _t, w in rl_lines))
        if rl_ok and not rl_lines:
            $ rl_lines = [(L("st_listen_others"), False)]
        $ rl_changes = eui_spoken(L("st_listen_current") + ": " + eui_remap_slot_name(), L("st_listen_new") + ": " + rl_name) if rl_ok else None
        $ rl_say = eui_spoken(rl_title, rl_place, rl_changes, *([t for t, _w in rl_lines] if rl_check else [L("st_listen_hint")]))
        $ rl_btn = min(rl_in, max([(rl_in - 74) // 2 if rl_check else 442] + [eui_pill_width(L(k), "menu", 0) for k in ("st_listen_use", "st_listen_again", "confirm_cancel")]))
        $ rl_stack = 2 * rl_btn + 40 > rl_in

        add EuiContrast(Solid("#1c1428b8"), Solid("#120c1ce0")) at eui_backdrop_fade
        frame:
            background eui_frame("stitched_shadow")
            align (0.5, 0.5)
            xsize rl_w
            padding (76, (24 if rl_large else 42), 76, (28 if rl_large else 44))
            at eui_pop_in
            vbox:
                xfill True
                if rl_warns:
                    use eui_top_badge("!", size=(64 if rl_large else 80))
                elif rl_check:
                    use eui_top_badge("check", EUI_BADGE_MINT, EUI_GREEN_TEXT, size=(64 if rl_large else 80))
                else:
                    use eui_top_badge("controller", size=(64 if rl_large else 80))
                null height (4 if rl_large else 12)
                text rl_title style "eui_title_text" size eui_word_size(rl_title, "eui_title_text", eui_title_size(EUI_SIZE_TITLE), rl_in) xalign 0.5 text_align 0.5
                null height max(2, 8 - eui_line_extra(EUI_SIZE_TITLE))
                text rl_place style "eui_muted_text" size 24 xalign 0.5 text_align 0.5
                if rl_check:
                    if rl_ok:
                        null height max(8, 26 - eui_line_extra(24))
                        hbox:
                            xalign 0.5
                            spacing 34
                            use eui_remap_box(L("st_listen_current"), eui_remap_slot_keysym(), False)
                            add eui_sign("arrow", 40, EUI_ROSE_DEEP) yalign 0.5
                            use eui_remap_box(L("st_listen_new"), rl["keysym"], True)
                    null height 24
                    for _t, _warn in rl_lines:
                        text _t style "eui_muted_text" size 24 xalign 0.5 text_align 0.5:
                            if _warn:
                                color eui_color(EUI_ROSE_DEEP)
                                instance "bold"
                    # The prompt keeps hearing the controller here as well.
                    add eui_remap_capture xsize 1
                else:
                    null height max(8, 34 - eui_line_extra(24))
                    text L("st_listen_press") style "eui_muted_text" size EUI_SIZE_PROMPT xalign 0.5 text_align 0.5
                    null height max(10, 34 - eui_line_extra(EUI_SIZE_PROMPT))
                    vbox:
                        xalign 0.5
                        xsize (rl_in if rl_large else 800)
                        spacing 8
                        add eui_remap_capture
                        side "l r":
                            xfill True
                            text L("st_listen_waiting") style "eui_accent_text"
                            add eui_remap_seconds
                null height max(8, 26 - eui_line_extra(24))
                hbox:
                    box_layout ("vertical" if rl_stack else "horizontal")
                    xalign 0.5
                    spacing (16 if rl_stack else 74)
                    use eui_button(L("confirm_cancel"), Function(eui_remap_close), kind=("normal" if rl_ok else "soft"), size="menu", xsize=rl_btn, button_id="rl_cancel", default_focus=True,
                                   alt=eui_spoken(rl_say, L("confirm_cancel")))
                    if rl_ok:
                        use eui_button(L("st_listen_use"), Function(eui_remap_commit), kind="soft", size="menu", xsize=rl_btn, button_id="rl_use",
                                       alt=eui_spoken(rl_say, L("st_listen_use")))
                    elif rl_check:
                        use eui_button(L("st_listen_again"), Function(eui_remap_again), size="menu", xsize=rl_btn, button_id="rl_again")
                if rl_ok:
                    null height 14
                    vbox:
                        xalign 0.5
                        use eui_button(L("st_listen_again"), Function(eui_remap_again), kind="ghost", button_id="rl_again")
        key "game_menu" action Function(eui_remap_close)
        if rl_check:
            key pad_config.get_event("cancel") action Function(eui_remap_close)

## The button a slot has now, or would have: its name with the controller's own sign.
screen eui_remap_box(label, keysym, new):
    $ rb_art, rb_name = eui_pad_glyph(keysym) if keysym else (None, L("st_ctl_empty"))
    frame:
        background eui_frame("row_now" if new else "row_card")
        xminimum 257
        yminimum 94
        padding (24, 10, 24, 10)
        vbox:
            align (0.5, 0.5)
            spacing 2 - eui_line_extra(EUI_SIZE_GROUP)
            text eui_group_text(label) style "eui_group_text" color eui_color(EUI_ROSE_DEEP if new else EUI_TEXT_MUTED) xalign 0.5
            hbox:
                xalign 0.5
                spacing 10
                if rb_art:
                    add Transform(rb_art, fit="contain", xysize=(34, 34)) yalign 0.5
                text rb_name style "eui_row_text" size 27 yalign 0.5 yoffset eui_label_nudge(27)
