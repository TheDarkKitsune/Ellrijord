## Ellrijord UI kit (UI Pass 2): shared styles.
##
## Text roles, buttons, tabs, choices, cards, toggles, checkboxes, select fields, sliders, scrollbars and
## frames, all drawn with the original kit art (eui_assets.rpy) and the tokens in eui_tokens.rpy.
## Widgets in eui_widgets.rpy use these styles; a screen can also use them directly.
##
## Every interactive style has idle, hover, selected, insensitive (disabled) art, plus pressed and keyboard /
## controller focus art through EuiHoverSkin (Ren'Py itself has one hover state for all three).

init offset = -20

################################################################################
## Text roles
################################################################################

style eui_text is default:
    font EUI_FONT_SANS
    instance "regular"
    size EUI_SIZE_BODY
    color EUI_TEXT
    bold False
    italic False
    outlines []
    kerning 0.0
    line_spacing 3
    text_align 0.0
    layout "tex"

# Lora (titles). Lora's default instance is its regular weight.
style eui_serif_text is eui_text:
    font EUI_FONT_SERIF
    instance None
    line_spacing 2

style eui_display_text is eui_serif_text:
    size EUI_SIZE_DISPLAY

style eui_title_text is eui_serif_text:
    size EUI_SIZE_TITLE

style eui_chrome_title_text is eui_serif_text:
    size EUI_SIZE_CHROME
    color EUI_ON_DARK

style eui_heading_text is eui_serif_text:
    size EUI_SIZE_HEADING

style eui_subheading_text is eui_serif_text:
    size EUI_SIZE_SUBHEADING

style eui_lead_text is eui_serif_text:
    size EUI_SIZE_LEAD

style eui_dialogue_text is eui_serif_text:
    size EUI_SIZE_DIALOGUE
    line_spacing 8

# Nunito (body and interface).
style eui_body_text is eui_text

style eui_row_text is eui_text:
    instance "bold"

style eui_label_text is eui_text:
    size EUI_SIZE_LABEL
    instance "bold"

style eui_value_text is eui_text:
    size EUI_SIZE_LABEL
    instance "semibold"
    color EUI_TEXT_MUTED

style eui_accent_text is eui_text:
    size EUI_SIZE_LABEL
    instance "extrabold"
    color EUI_ACCENT_TEXT

style eui_muted_text is eui_text:
    size EUI_SIZE_SMALL
    instance "medium"
    color EUI_TEXT_MUTED

style eui_small_text is eui_text:
    size EUI_SIZE_SMALL
    instance "medium"

style eui_caption_text is eui_text:
    size EUI_SIZE_CAPTION
    instance "semibold"
    color EUI_TEXT_MUTED

style eui_group_text is eui_text:
    size EUI_SIZE_GROUP
    instance "extrabold"
    color EUI_ACCENT_TEXT
    kerning 0.6

style eui_name_text is eui_text:
    size EUI_SIZE_NAME
    instance "extrabold"
    color EUI_ACCENT_TEXT

style eui_tag_text is eui_text:
    size EUI_SIZE_CAPTION
    instance "extrabold"
    color EUI_PLUM_2

style eui_ribbon_text is eui_text:
    size EUI_SIZE_CAPTION
    instance "extrabold"
    color EUI_ON_DARK

style eui_keycap_text is eui_text:
    size EUI_SIZE_CAPTION
    instance "black"
    text_align 0.5
    xalign 0.5
    yalign 0.5

style eui_on_dark_text is eui_text:
    color EUI_ON_DARK

style eui_on_dark_muted_text is eui_text:
    size EUI_SIZE_SMALL
    instance "medium"
    color EUI_ON_DARK_MUTED

################################################################################
## Buttons
################################################################################

style eui_button is empty:
    # Heights here are minimums, so controls grow with larger accessibility text sizes and spacing.
    yminimum 50
    xpadding 26
    xminimum 50
    focus_mask None
    keyboard_focus True

style eui_button_text is eui_text:
    size EUI_SIZE_LABEL
    instance "extrabold"
    color EUI_TEXT
    insensitive_color EUI_TEXT_DISABLED
    text_align 0.5
    xalign 0.5
    yalign 0.5
    layout "nobreak"

# Capsule buttons are generated below for every size in EUI_BUTTON_SIZES and every kind:
#   eui_button_<size>, eui_button_primary_<size>, eui_button_ghost_<size>, eui_button_danger_<size>
# plus eui_button, eui_button_primary, eui_button_ghost and eui_button_danger at the default "md" size.
# "danger" is the normal capsule art with rose-deep text (6.3:1 on paper), for actions that destroy
# something (delete, overwrite, restore defaults); prompts pair it with a primary Cancel.

# Round icon button (Buttons/icon_normal, 46 px).
style eui_icon_button is empty:
    xysize (46, 46)
    focus_mask None

# On plum (the main-menu strip, the pause menu): cream labels; hover shows a plum-2 pill and gold text;
# keyboard and controller focus add the rose capsule ring.
style eui_strip_button is empty:
    yminimum 56
    xpadding 22
    xminimum 196

style eui_strip_button_text is eui_text:
    size EUI_SIZE_LABEL
    instance "extrabold"
    color EUI_ON_DARK
    hover_color EUI_GOLD
    selected_color EUI_GOLD
    insensitive_color "#fffaf480"
    yalign 0.5
    layout "nobreak"

style eui_strip_icon_button is empty:
    xysize (52, 52)
    focus_mask None

# Tabs (Tabs/normal and Tabs/selected, at the boards' 4/3 size).
style eui_tab is empty:
    yminimum 59
    xpadding 26
    xminimum 120

style eui_tab_text is eui_text:
    size EUI_SIZE_LABEL
    instance "extrabold"
    color EUI_TEXT_MUTED
    hover_color EUI_ACCENT_TEXT
    selected_color EUI_ACCENT_TEXT
    insensitive_color EUI_TEXT_DISABLED
    xalign 0.5
    yalign 0.5
    layout "nobreak"

# Story choices (Dialogue/choice_normal, choice_hover, choice_selected).
style eui_choice_button is empty:
    xsize 900
    yminimum 64
    left_padding 24
    right_padding 32
    ypadding 14

style eui_choice_button_text is eui_text:
    instance "bold"
    color EUI_TEXT
    insensitive_color EUI_TEXT_DISABLED
    yalign 0.5

# List rows and navigation rows (Nine_Slice/choice when hovered or selected).
style eui_row_button is empty:
    xfill True
    yminimum 80
    left_padding 28
    right_padding 20

style eui_row_button_text is eui_row_text:
    selected_color EUI_ACCENT_TEXT
    hover_color EUI_ACCENT_TEXT
    insensitive_color EUI_TEXT_DISABLED
    yalign 0.5

# A row that only takes focus so it can be read aloud: no surface, just the focus ring.
style eui_readable_row is empty:
    hover_background eui_frame("focus_round")

style eui_nav_button is eui_row_button

style eui_nav_button_text is eui_row_button_text

# The nav rail on the plum backdrop (Settings): cream idle labels; hover and selected rows are paper.
style eui_nav_dark_button_text is eui_nav_button_text:
    # A plain colour here would also replace the inherited hover and selected colours, so they are restated.
    color EUI_ON_DARK
    hover_color EUI_ACCENT_TEXT
    selected_color EUI_ACCENT_TEXT
    insensitive_color EUI_ON_DARK_MUTED

# Card buttons (Nine_Slice/card; hover rose border; selected rose border with the pink-2 ring).
style eui_card_button is empty:
    padding (20, 18)

style eui_card_button_text is eui_row_text:
    insensitive_color EUI_TEXT_DISABLED

# Toggle switch (60 x 35).
style eui_toggle is empty:
    xysize (60, 35)
    yalign 0.5

# Checkbox (Menus/checkbox_*, 25 px).
style eui_checkbox is empty:
    xysize (25, 25)
    yalign 0.5

# Select field (Menus/select at the boards' 49 px height).
style eui_select is empty:
    yminimum 49
    xminimum 160
    left_padding 18
    right_padding 46

style eui_select_text is eui_text:
    size EUI_SIZE_LABEL
    instance "semibold"
    color EUI_TEXT
    insensitive_color EUI_TEXT_DISABLED
    yalign 0.5
    layout "nobreak"

# Keyboard key cap (Interaction/keyboard_key), for key hints inside text rows.
style eui_keycap is empty:
    yminimum 30
    xminimum 32
    xpadding 9
    background eui_frame("keycap")

################################################################################
## Bars
################################################################################

# Slider: board dial (track #f5e1dc with a line-strong edge, fill #dc88a3, rose-edged knob).
style eui_slider is empty:
    ysize 36
    xsize 400
    bar_vertical False
    thumb_offset 18
    left_bar eui_frame("slider_fill")
    right_bar eui_frame("slider_track")
    insensitive_left_bar eui_frame("slider_fill_disabled")
    insensitive_right_bar eui_frame("slider_track_disabled")
    thumb eui_art("derived/slider_knob", "slider_knob")
    hover_thumb EuiHoverSkin(eui_art("derived/slider_knob_hover", "slider_knob_hover"), eui_art("derived/slider_knob_hover", "slider_knob_hover"), eui_art("derived/slider_knob_focus", "slider_knob_focus"))
    insensitive_thumb eui_art("derived/slider_knob_disabled", "slider_knob_disabled")
    keyboard_focus True

style eui_vslider is empty:
    xsize 36
    ysize 300
    bar_vertical True
    bar_invert False
    thumb_offset 18
    bottom_bar eui_frame("vslider_fill")
    top_bar eui_frame("vslider_track")
    insensitive_bottom_bar eui_frame("vslider_fill_disabled")
    insensitive_top_bar eui_frame("vslider_track_disabled")
    thumb eui_art("derived/slider_knob", "slider_knob")
    hover_thumb EuiHoverSkin(eui_art("derived/slider_knob_hover", "slider_knob_hover"), eui_art("derived/slider_knob_hover", "slider_knob_hover"), eui_art("derived/slider_knob_focus", "slider_knob_focus"))
    insensitive_thumb eui_art("derived/slider_knob_disabled", "slider_knob_disabled")
    keyboard_focus True

style eui_vscrollbar is empty:
    xsize 10
    bar_vertical True
    bar_invert True
    unscrollable "hide"
    base_bar eui_frame("vscroll_track")
    thumb eui_frame("vscroll_thumb")
    hover_thumb eui_frame("vscroll_thumb_hover")
    keyboard_focus False

style eui_viewport is empty

################################################################################
## Frames
################################################################################

style eui_frame is empty:
    padding (32, 28)
    background eui_frame("plain")

style eui_card_frame is eui_frame:
    padding (24, 20)
    background eui_frame("card")

style eui_stitched_frame is eui_frame:
    padding (36, 32)
    background eui_frame("stitched")

style eui_panel_frame is eui_frame:
    padding (40, 34)
    background eui_frame("shadow")

style eui_stitched_panel_frame is eui_frame:
    padding (44, 38)
    background eui_frame("stitched_shadow")

style eui_hint_frame is eui_frame:
    padding (22, 16)
    background eui_frame("hint")

style eui_stat_frame is eui_frame:
    padding (20, 16)
    background eui_frame("stat")

style eui_pinned_frame is eui_frame:
    padding (24, 18)
    background eui_frame("quest_pinned")

style eui_dialogue_frame is eui_frame:
    padding (56, 44)
    background eui_frame("dialogue_box")

style eui_nameplate_frame is eui_frame:
    yminimum 58
    padding (30, 0)
    xminimum 180
    background eui_frame("nameplate")

style eui_history_frame is eui_frame:
    padding (40, 34)
    background eui_frame("history")

style eui_tag_frame is eui_frame:
    yminimum 35
    padding (16, 0)
    background eui_frame("pill", tint=EUI_LAVENDER_2)

style eui_ribbon_frame is eui_frame:
    yminimum 39
    padding (18, 0)
    background eui_frame("round4", tint=EUI_ROSE_DEEP)

style eui_dark_frame is eui_frame:
    padding (28, 18)
    background eui_frame("round12", tint="#21192fe6")

################################################################################
## Boxes
################################################################################

style eui_vbox is vbox:
    spacing EUI_SPACE_SM

style eui_hbox is hbox:
    spacing EUI_SPACE_SM

################################################################################
## Generated: capsule buttons per size and kind, and skinned controls
################################################################################

init 1 python:

    # The art behind every skinned style, by style name and state, for previews and tests.
    EUI_SKINS = {}

    def _eui_set_skin(st, skin, name=None):
        if name:
            EUI_SKINS[name] = skin
        st.background = skin["idle"]
        st.hover_background = skin["hover"]
        st.insensitive_background = skin["insensitive"]
        if "selected_idle" in skin:
            st.selected_background = skin["selected_idle"]
            st.selected_hover_background = skin["selected_hover"]
            st.selected_insensitive_background = skin["selected_insensitive"]

    def _eui_define_capsules():
        for kind in ("normal", "primary", "ghost", "danger", "outline", "soft"):
            for size, (height, text_size, icon_size, padding) in EUI_BUTTON_SIZES.items():
                name = "eui_button" + ("" if kind == "normal" else "_" + kind) + "_" + size
                st = Style(style.eui_button)
                # A minimum, not a fixed height: with larger accessibility text sizes the capsule grows.
                st.yminimum = height
                st.xpadding = padding
                st.xminimum = height
                _eui_set_skin(st, eui_capsule_skin(kind, height), name)
                setattr(style, name, st)
                text = Style(style.eui_button_text)
                text.size = text_size
                if kind in ("danger", "soft"):
                    text.color = EUI_ROSE_DEEP
                    text.hover_color = EUI_TAG_ROSE if kind == "soft" else EUI_ROSE_DEEP     # darker on its pinker surface
                elif kind == "outline":
                    text.color = EUI_ON_DARK
                setattr(style, name + "_text", text)
            plain = "eui_button" + ("" if kind == "normal" else "_" + kind)
            if kind != "normal":
                setattr(style, plain, Style(getattr(style, plain + "_md")))
                setattr(style, plain + "_text", Style(getattr(style, plain + "_md_text")))
                EUI_SKINS[plain] = EUI_SKINS[plain + "_md"]

        _eui_set_skin(style.eui_button, eui_capsule_skin("normal", 50), "eui_button")

    _eui_define_capsules()

    _eui_set_skin(style.eui_icon_button, eui_image_skin(
        "derived/ctl_icon", "derived/icon_hover", "derived/icon_focus_ring", 6, "derived/icon_disabled"), "eui_icon_button")

    # Strip buttons on plum.
    _eui_strip_pill = eui_frame("pill", scale=56 / 36.0, tint=EUI_PLUM_2)
    _eui_strip_ring = eui_frame("cap_ring", scale=56 / 50.0)
    _eui_strip_hover = EuiHoverSkin(_eui_strip_pill, _eui_strip_pill, eui_focus_layers(_eui_strip_pill, _eui_strip_ring))
    _eui_set_skin(style.eui_strip_button, dict(
        idle=Null(), hover=_eui_strip_hover, insensitive=Null(),
        selected_idle=_eui_strip_pill, selected_hover=_eui_strip_hover, selected_insensitive=Null()), "eui_strip_button")
    _eui_strip_dot = Transform(eui_image("derived/mask_circle"), xysize=(52, 52), matrixcolor=TintMatrix(EUI_PLUM_2))
    _eui_strip_dot_ring = EuiOutset(Transform(eui_image("derived/icon_focus_ring"), xysize=(66, 66)), 7)
    _eui_set_skin(style.eui_strip_icon_button, dict(
        idle=Null(), hover=EuiHoverSkin(_eui_strip_dot, _eui_strip_dot, eui_focus_layers(_eui_strip_dot, _eui_strip_dot_ring)),
        insensitive=Null()), "eui_strip_icon_button")

    def _eui_skin(idle, hover, pressed, focus, selected=None, selected_hover=None, selected_focus=None,
                  disabled=None, selected_disabled=None):
        selected = idle if selected is None else selected
        selected_hover = selected if selected_hover is None else selected_hover
        return dict(
            idle=idle,
            hover=EuiHoverSkin(hover, pressed, focus),
            insensitive=disabled if disabled is not None else Transform(idle, alpha=0.5),
            selected_idle=selected,
            selected_hover=EuiHoverSkin(selected_hover, selected_hover, selected_focus or selected),
            selected_insensitive=selected_disabled if selected_disabled is not None else Transform(selected, alpha=0.5),
        )

    _eui_ring = eui_frame("focus_round")

    # Tabs: hover tints the label rose; keyboard focus adds the rose ring.
    _eui_tab = eui_frame("tab", scale=4.0 / 3.0)
    _eui_tab_sel = eui_frame("tab_selected", scale=4.0 / 3.0)
    _eui_set_skin(style.eui_tab, _eui_skin(
        _eui_tab, _eui_tab, _eui_tab, eui_focus_layers(_eui_tab, _eui_ring),
        _eui_tab_sel, _eui_tab_sel, eui_focus_layers(_eui_tab_sel, _eui_ring)), "eui_tab")

    # Story choices.
    _eui_choice = eui_frame("choice_normal")
    _eui_choice_hover = eui_frame("choice_hover")
    _eui_choice_sel = eui_frame("choice_selected")
    _eui_set_skin(style.eui_choice_button, _eui_skin(
        _eui_choice, _eui_choice_hover, _eui_choice_sel, eui_focus_layers(_eui_choice, _eui_ring),
        _eui_choice_sel, _eui_choice_sel, eui_focus_layers(_eui_choice_sel, _eui_ring)), "eui_choice_button")

    # Rows: no surface until hovered or selected (high contrast outlines every row). A chosen row also has the
    # 4 px rose bar at its left edge, so it doesn't rely on the tint alone.
    _eui_row = eui_frame("choice")
    _eui_row_sel = EuiContrast(Frame(eui_image("Nine_Slice/choice"), 20, 20, 20, 20), eui_hc_frame("row_selected"))
    _eui_row_idle = EuiContrast(Null(), eui_hc_frame("row_idle"))
    _eui_row_sel = eui_focus_layers(_eui_row_sel, Transform(eui_line(EUI_ROSE), xsize=4, ysize=30, xpos=9, yalign=0.5))
    _eui_set_skin(style.eui_row_button, _eui_skin(
        _eui_row_idle, _eui_row, _eui_row, eui_focus_layers(_eui_row, _eui_ring),
        _eui_row_sel, _eui_row_sel, eui_focus_layers(_eui_row_sel, _eui_ring), Null(), Transform(_eui_row_sel, alpha=0.5)), "eui_row_button")
    _eui_bar = Transform(eui_line(EUI_ROSE), xsize=4, ysize=40, xpos=12, yalign=0.5)
    _eui_nav_sel = eui_focus_layers(EuiContrast(_eui_row, eui_hc_frame("row_selected")), _eui_bar)
    _eui_nav_idle = EuiContrast(Null(), eui_hc_frame("nav_idle"))
    _eui_set_skin(style.eui_nav_button, _eui_skin(
        _eui_nav_idle, _eui_row, _eui_row, eui_focus_layers(_eui_row, _eui_ring),
        _eui_nav_sel, _eui_nav_sel, eui_focus_layers(_eui_nav_sel, _eui_ring), Null(), Transform(_eui_nav_sel, alpha=0.5)), "eui_nav_button")

    # Cards.
    _eui_card = eui_frame("card")
    _eui_card_hover = eui_frame("card_hover")
    _eui_card_sel = eui_frame("card_selected")
    _eui_set_skin(style.eui_card_button, _eui_skin(
        _eui_card, _eui_card_hover, _eui_card_hover, eui_focus_layers(_eui_card, _eui_ring),
        _eui_card_sel, _eui_card_sel, eui_focus_layers(_eui_card_sel, _eui_ring)), "eui_card_button")

    # Toggle switch.
    _eui_set_skin(style.eui_toggle, _eui_skin(
        eui_toggle_art("off"), eui_toggle_art("off_hover"), eui_toggle_art("off_hover"), eui_toggle_art("off_focus"),
        eui_toggle_art("on"), eui_toggle_art("on_hover"), eui_toggle_art("on_focus"),
        eui_toggle_art("off_disabled"), eui_toggle_art("on_disabled")), "eui_toggle")

    # Checkbox.
    _eui_box_off = eui_art("Menus/checkbox_unchecked", "checkbox_unchecked")
    _eui_box_on = eui_art("Menus/checkbox_checked", "checkbox_checked")
    _eui_box_hover = eui_image("derived/checkbox_hover_ring")
    _eui_box_ring = EuiOutset(eui_art("derived/checkbox_focus_ring", "checkbox_focus_ring"), 6)
    _eui_set_skin(style.eui_checkbox, _eui_skin(
        _eui_box_off, eui_focus_layers(_eui_box_off, _eui_box_hover), eui_focus_layers(_eui_box_off, _eui_box_hover),
        eui_focus_layers(_eui_box_off, _eui_box_ring),
        _eui_box_on, eui_focus_layers(_eui_box_on, _eui_box_hover), eui_focus_layers(_eui_box_on, _eui_box_ring)), "eui_checkbox")

    # Select field.
    _eui_sel = eui_frame("ctl_select", scale=7.0 / 6.0)
    _eui_sel_hover = eui_frame("select_hover", scale=7.0 / 6.0)
    _eui_set_skin(style.eui_select, _eui_skin(
        _eui_sel, _eui_sel_hover, _eui_sel_hover, eui_focus_layers(_eui_sel, _eui_ring),
        _eui_sel_hover, _eui_sel_hover, eui_focus_layers(_eui_sel_hover, _eui_ring)), "eui_select")

    # ------------------------------------------------------------------ high contrast
    # Text colours for the high-contrast setting. The art switches by itself (EuiContrast); text colours are
    # style properties, so they are set here and the styles rebuilt, only when the setting changes. Checked at
    # every interaction, so the page the player changes it on follows at once.
    _off, _disabled = EUI_HC_OFF_TEXT, EUI_TEXT_DISABLED
    EUI_CONTRAST_RULES = [
        # (style, ((property, normal, high contrast), ...)), applied in this order
        ("eui_text", (("color", EUI_TEXT, EUI_HC_INK),)),
        ("eui_value_text", (("color", EUI_TEXT_MUTED, EUI_HC_INK),)),
        ("eui_muted_text", (("color", EUI_TEXT_MUTED, EUI_HC_INK),)),
        ("eui_caption_text", (("color", EUI_TEXT_MUTED, EUI_HC_INK),)),
        ("eui_accent_text", (("color", EUI_ACCENT_TEXT, EUI_HC_ACCENT),)),
        ("eui_group_text", (("color", EUI_ACCENT_TEXT, EUI_HC_ACCENT),)),
        ("eui_name_text", (("color", EUI_ACCENT_TEXT, EUI_HC_ACCENT),)),
        ("eui_on_dark_muted_text", (("color", EUI_ON_DARK_MUTED, EUI_WHITE),)),
        ("eui_button_text", (("color", EUI_TEXT, EUI_HC_INK), ("selected_color", EUI_TEXT, EUI_WHITE),
                             ("insensitive_color", _disabled, _off))),
        ("eui_tab_text", (("color", EUI_TEXT_MUTED, EUI_HC_INK), ("hover_color", EUI_ACCENT_TEXT, EUI_HC_ACCENT),
                          ("selected_color", EUI_ACCENT_TEXT, EUI_HC_ACCENT), ("insensitive_color", _disabled, _off))),
        ("eui_choice_button_text", (("color", EUI_TEXT, EUI_HC_INK), ("insensitive_color", _disabled, _off))),
        ("eui_row_button_text", (("color", EUI_TEXT, EUI_HC_INK), ("hover_color", EUI_ACCENT_TEXT, EUI_HC_INK),
                                 ("selected_color", EUI_ACCENT_TEXT, EUI_HC_ACCENT), ("insensitive_color", _disabled, _off))),
        ("eui_nav_dark_button_text", (("color", EUI_ON_DARK, EUI_WHITE), ("hover_color", EUI_ACCENT_TEXT, EUI_HC_ACCENT),
                                      ("selected_color", EUI_ACCENT_TEXT, EUI_HC_ACCENT),
                                      ("insensitive_color", EUI_ON_DARK_MUTED, EUI_WHITE))),
        ("eui_card_button_text", (("insensitive_color", _disabled, _off),)),
        ("eui_select_text", (("color", EUI_TEXT, EUI_HC_INK), ("insensitive_color", _disabled, _off))),
    ]
    for _size in [""] + ["_" + s for s in EUI_BUTTON_SIZES]:
        EUI_CONTRAST_RULES += [
            ("eui_button_primary%s_text" % _size, (("color", EUI_TEXT, EUI_WHITE), ("insensitive_color", _disabled, _off))),
            ("eui_button_soft%s_text" % _size, (("color", EUI_ROSE_DEEP, EUI_WHITE), ("hover_color", EUI_TAG_ROSE, EUI_WHITE))),
            ("eui_button_danger%s_text" % _size, (("color", EUI_ROSE_DEEP, EUI_HC_ACCENT), ("insensitive_color", _disabled, _off))),
        ]
    del _off, _disabled, _size

    _eui_contrast_state = [None]

    def eui_sync_contrast():
        hc = eui_high_contrast()
        if hc == _eui_contrast_state[0]:
            return
        first = _eui_contrast_state[0] is None
        _eui_contrast_state[0] = hc
        for name, properties in EUI_CONTRAST_RULES:
            target = getattr(style, name)
            for prop, normal, high in properties:
                setattr(target, prop, high if hc else normal)
        if not first:
            style.rebuild()

    eui_sync_contrast()
    config.interact_callbacks.append(eui_sync_contrast)
