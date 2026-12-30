## Ellrijord UI kit (UI Pass 2): reusable widgets.
##
## Screens to `use` from any menu, DLC page or future feature. They draw the original kit components with
## live data passed in by the caller: they hold no text of their own, so every label comes from the game's
## language tables (L("...")) or the caller's data, in all five languages.
##
## Conventions
##   * Actions decide the selected and sensitive state unless `selected` / `sensitive` are passed.
##   * Sizes are 1080p virtual pixels; positions are left to the caller (wrap in a fixed, or pass pos).
##   * Widgets with content take it by `transclude`:   use eui_panel(): text "..."
##
## Screen chrome:   eui_backdrop, eui_chrome, eui_hairline, eui_group_label
## Containers:      eui_panel, eui_scroll, eui_modal, eui_journal, eui_empty_state
## Controls:        eui_button, eui_icon_button, eui_tabs, eui_segmented, eui_nav_rail, eui_toggle,
##                  eui_toggle_row, eui_checkbox, eui_slider, eui_slider_row, eui_select, eui_select_popup,
##                  eui_row, eui_choice_button, eui_card_button
## Display:         eui_progress, eui_tag, eui_ribbon, eui_keycap, eui_key_hint, eui_badge, eui_stat_card,
##                  eui_dialogue_box, eui_nameplate, eui_toast

init -15 python:

    # Line height as a share of the font size, measured in Ren'Py 8.5.3 (Nunito 31 px at 22, 46 at 33;
    # OpenDyslexic 26 at 22, 39 at 33).
    EUI_LINE_RATIO = {"opendyslexic": 1.18}
    EUI_LINE_RATIO_DEFAULT = 1.40

    def eui_label_nudge(size):
        """How far to move a centred one-line label down so it stays centred at any line spacing.

        The accessibility "line spacing" preference makes every line taller by its factor and puts all of
        the extra room below the letters, which lifts a centred label towards the top of its button
        (by 11 px for a 22 px label at the largest text and spacing). Moving the label down by half the
        extra room puts the letters back in the middle; at the default spacing this is 0.
        """
        prefs = _preferences
        spacing = prefs.font_line_spacing
        if spacing == 1.0:
            return 0
        ratio = EUI_LINE_RATIO.get(prefs.font_transform, EUI_LINE_RATIO_DEFAULT)
        return int(round(size * prefs.font_size * ratio * (spacing - 1.0) / 2.0))

    def eui_plain(text):
        """A name or other words from the game's data, for a text: brackets and braces are shown, not read."""
        return str(text or "").replace("[", "[[").replace("{", "{{")

    def eui_line_extra(size):
        """The extra room the "line spacing" preference leaves below the last line of a text of this size.
        Subtract it from the spacing after a text, so gaps stay even at any line spacing (0 by default)."""
        return 2 * eui_label_nudge(size)

    # Screen and page titles grow up to this much with the text size preference. They are already more than
    # twice the size of body text, and their header has a fixed height.
    EUI_TITLE_GROWTH = 1.25

    def eui_title_size(size):
        """The size to give a title over a hairline, so that it grows by EUI_TITLE_GROWTH at most."""
        return int(round(size * min(1.0, EUI_TITLE_GROWTH / _preferences.font_size)))

    def eui_title_lift(size):
        """How far to move a title up so it stays clear of the hairline below it at any text size.

        Larger text grows downwards from the top of its line. This lifts the title by the extra height above
        the baseline and the extra depth of letters such as p and y. At the default size it is 0.
        """
        return -int(round(size * 1.25 * (min(EUI_TITLE_GROWTH, _preferences.font_size) - 1.0)))

    _eui_text_sizes = {}

    def eui_text_size(label, style_name):
        """(width, height) of a one-line label in a style, at the player's text size, spacing and font."""
        prefs = _preferences
        key = (label, style_name, prefs.font_size, prefs.font_line_spacing, prefs.font_transform)
        rv = _eui_text_sizes.get(key)
        if rv is None:
            if len(_eui_text_sizes) > 400:
                _eui_text_sizes.clear()
            rv = _eui_text_sizes[key] = Text(label, style=style_name, layout="nobreak").size()
        return rv

    def eui_pill_width(label, size, minimum):
        """The width for a capsule that is `minimum` wide unless its label (without icon) needs more."""
        return int(max(minimum, eui_text_size(label, "eui_button_" + size + "_text")[0] + 2 * EUI_BUTTON_SIZES[size][3]))

    def eui_fit_size(label, style_name, size, width):
        """`size`, or the smaller size at which a one-line label fits `width`."""
        need = eui_text_size(label, style_name)[0]
        return size if need <= width else max(12, int(size * width / float(need)))

    def eui_button_style(kind="normal", size="md"):
        """The capsule style name for a kind ("normal", "primary", "ghost") and size (EUI_BUTTON_SIZES)."""
        return "eui_button" + ("" if kind == "normal" else "_" + kind) + "_" + size

    def eui_journal_pages(xsize, ysize, padding=56, gutter=40):
        """The two page rectangles (x, y, w, h) inside an eui_journal of the given size."""
        spine = int(round(xsize * 0.5))
        page_w = spine - padding - gutter
        page_h = ysize - 2 * padding
        return [(padding, padding, page_w, page_h), (spine + gutter, padding, page_w, page_h)]

    # Interface languages that put a (no-break) space before the percent sign, and that write 5,1 rather than 5.1.
    EUI_PERCENT_SPACE = ("de_de", "fr_fr", "es_es")
    EUI_DECIMAL_COMMA = ("de_de", "fr_fr", "es_es", "pt_br")

    def eui_percent(value):
        """A fraction (0..1) as a whole percentage, written as the interface language writes it."""
        try:
            number = int(round(float(value) * 100))
        except Exception:
            return ""
        return "{}{}%".format(number, "\u00a0" if get_ui_lang() in EUI_PERCENT_SPACE else "")

    def eui_decimal(value, digits=1):
        """A number with up to `digits` decimals, with the interface language's decimal mark."""
        text = "%.*f" % (digits, float(value))
        if "." in text:
            text = text.rstrip("0").rstrip(".")
        return text.replace(".", ",") if get_ui_lang() in EUI_DECIMAL_COMMA else text

    # A button with a sign at its left end: where the sign starts, and the room it takes with its gap.
    EUI_MARK_X = 20

    def eui_mark_room(size):
        return EUI_MARK_X + EUI_BUTTON_SIZES[size][2] + 10

    def eui_button_room(kind, size, xsize, icon=None, mark=None):
        """The width a button of a fixed xsize leaves for its label."""
        return xsize - 28 - ((EUI_BUTTON_SIZES[size][2] + 10) if icon else 0) - ((eui_mark_room(size) - 14) if mark else 0)

    def eui_button_wraps(label, kind, size, xsize, icon=None, mark=None):
        """True when a fixed-width button's label needs more than one line at the player's text size."""
        return bool(xsize) and eui_text_size(label, eui_button_style(kind, size) + "_text")[0] > eui_button_room(kind, size, xsize, icon, mark)

    def eui_mark_shift(label, kind, size, xsize):
        """How far the label of a button with a sign at its left end moves right: only as far as it needs to clear it."""
        need = min(eui_text_size(label, eui_button_style(kind, size) + "_text")[0], eui_button_room(kind, size, xsize, None, True))
        return max(0, int(round(eui_mark_room(size) - (xsize - need) / 2.0)))

    def eui_mark_art(mark, size):
        """The sign, as the foreground of its button."""
        return Fixed(Transform(mark, xpos=EUI_MARK_X, yalign=0.5), xfill=True, yfill=True)

    def eui_word_size(label, style_name, size, width):
        """`size`, or smaller only when the longest single word of a wrapping label is wider than `width`."""
        return min([size] + [eui_fit_size(word, style_name, size, width) for word in label.split()])

    def eui_button_text_size(label, kind, size, xsize, icon=None, mark=None):
        """The label size for a button: the design size. A label too long for a fixed width wraps onto more lines;
        it is only made smaller when a single word doesn't fit."""
        base = EUI_BUTTON_SIZES[size][1]
        if not eui_button_wraps(label, kind, size, xsize, icon, mark):
            return base
        return eui_word_size(label, eui_button_style(kind, size) + "_text", base, eui_button_room(kind, size, xsize, icon, mark))

    def eui_is_on(action, selected=None):
        """Whether a switch is on: `selected` when given, else what its action says."""
        return bool(renpy.is_selected(action)) if selected is None else bool(selected)

    def eui_on_off(on):
        return L("eui_on") if on else L("eui_off")

    def eui_spoken(*parts):
        """Joins the parts of an accessible name into sentences, leaving out empty ones."""
        return " ".join(p if p[-1] in ".!?:" else p + "." for p in parts if p)

    def eui_dropdown_width(options, minimum):
        """The width at which every option of a select field fits on one line, with its tick; at least `minimum`."""
        widest = max([0] + [eui_text_size(o[0], "eui_row_button_text")[0] for o in options])
        return int(max(minimum, widest + 100))

    def eui_button_width(label, size, limit, icon=None):
        """None (the button's own width) unless that is wider than `limit`: then `limit`, for xsize."""
        need = eui_pill_width(label, size, 0) + ((EUI_BUTTON_SIZES[size][2] + 10) if icon else 0)
        return limit if need > limit else None

############################################################################
## Screen chrome
############################################################################

## The observatory of the owner's designs under a plum tint (Phase C). mode "light", "dark" or "twilight" shows the
## blurred menu art instead.
screen eui_backdrop(mode="observatory", tint=None):
    add eui_backdrop_image(mode)
    add EuiContrast(Solid(tint or (EUI_OBSERVATORY_TINT if mode == "observatory" else EUI_BACKDROP_TINT)), Solid(EUI_HC_BACKDROP))

## Screen title row: icon, Lora title in cream, the top-right return button and the gold hairline.
screen eui_chrome(title, icon=None, back_label=None, back_action=None, back_id=None, back_kind="normal"):
    if icon:
        fixed:
            pos (56, 47)
            xysize (60, 60)
            add eui_circle(60, eui_color(EUI_CHROME_BADGE), ring=False)
            add eui_any_icon(icon, 34, EUI_WHITE) align (0.5, 0.5)
    text title style "eui_chrome_title_text" size eui_title_size(EUI_SIZE_CHROME) pos (133, 44) yoffset eui_title_lift(EUI_SIZE_CHROME)
    if back_action is not None and back_label:
        $ _eui_bw = eui_pill_width(back_label, "md", 272)
        fixed:
            pos (1853, 47)
            xanchor 1.0
            xysize (_eui_bw, 56)
            use eui_button(back_label, back_action, kind=back_kind, size="md", xsize=_eui_bw, button_id=back_id)
    add eui_line(EUI_GOLD_LINE) pos (64, 131) xysize (1789, 1)

screen eui_hairline(xsize=600, color=EUI_LINE):
    add eui_line(color) xsize xsize ysize 1

## Rose group label ("VOLUME MIXER"): the only uppercase text in the design.
screen eui_group_label(label, color=None):
    text eui_group_text(label) style "eui_group_text" color eui_color(color or EUI_ACCENT_TEXT)

############################################################################
## Containers
############################################################################

## kind: plain | card | stitched | panel (shadow) | stitched_panel (shadow) | hint | stat | pinned | history
screen eui_panel(kind="plain", xsize=None, ysize=None, padding=None):
    $ _eui_style = "eui_frame" if kind == "plain" else "eui_" + kind + "_frame"
    if padding is None:
        frame:
            style _eui_style
            xsize xsize
            ysize ysize
            transclude
    else:
        frame:
            style _eui_style
            xsize xsize
            ysize ysize
            padding padding
            transclude

## Content is inset by EUI_FOCUS_PAD on every side, so the focus ring of the first, last and edge rows is
## never clipped by the viewport. Usable width is xsize - 10 (scrollbar) - 2 * pad.
screen eui_scroll(xsize=800, ysize=600, pad=EUI_FOCUS_PAD):
    viewport:
        style_prefix "eui"
        xysize (xsize, ysize)
        scrollbars "vertical"
        mousewheel True
        draggable True
        pagekeys True
        frame:
            style "empty"
            padding (pad, pad, pad, pad)
            transclude

## A centred modal panel over a dimmed backdrop (kit .modal with popIn).
screen eui_modal(title, close_action=None, close_label=None, xsize=1100, ysize=None, icon=None):
    modal True
    add Solid("#301e2261") at eui_backdrop_fade
    frame:
        style "eui_panel_frame"
        xsize xsize
        ysize ysize
        align (0.5, 0.5)
        at eui_pop_in
        vbox:
            spacing EUI_SPACE_LG
            xfill True
            side "l r":
                xfill True
                hbox:
                    spacing EUI_SPACE_SM
                    yalign 0.5
                    if icon:
                        add eui_icon(icon, 40) yalign 0.5
                    text title style "eui_subheading_text" yalign 0.5
                if close_action is not None:
                    use eui_icon_button("close", close_action, tooltip=close_label)
                else:
                    null
            transclude
    if close_action is not None:
        key "game_menu" action close_action

## The journal book (Panels/journal): two pages on either side of the spine.
## Content is placed by the caller inside the book's box; eui_journal_pages() gives the page rectangles.
screen eui_journal(xsize=1660, ysize=780):
    fixed:
        xysize (xsize, ysize)
        hbox:
            add eui_frame("journal_left") xysize (xsize // 2, ysize)
            add eui_frame("journal_right") xysize (xsize - xsize // 2, ysize)
        add Frame(eui_image("derived/journal_spine"), 0, 12, 0, 12):
            xpos int(round(xsize * 0.48))
            xsize int(round(xsize * 0.04))
            ysize ysize
        fixed:
            xysize (xsize, ysize)
            transclude

screen eui_empty_state(icon, title, message=None, xsize=640):
    vbox:
        spacing EUI_SPACE_SM
        xalign 0.5
        add eui_icon(icon, 72, alpha=0.75) xalign 0.5
        text title style "eui_lead_text" xalign 0.5 text_align 0.5 xmaximum xsize
        if message:
            text message style "eui_muted_text" xalign 0.5 text_align 0.5 xmaximum xsize

############################################################################
## Controls
############################################################################

## Capsule button. kind: normal | primary | ghost | outline | soft | danger; size: xs | sm | md | lg | xl | menu | prompt | hero.
## icon stands beside the label; mark (a displayable, with a fixed xsize) stands at the left end, the label stays centred.
## default_focus=True gives the button keyboard and controller focus when the screen opens.
screen eui_button(label, action=None, kind="normal", size="md", icon=None, icon_variant=None,
                  selected=None, sensitive=None, xsize=None, tooltip=None, alt=None, default_focus=False, button_id=None, mark=None, keyboard=True, focus_name=None):
    $ _eui_st = eui_button_style(kind, size)
    $ _eui_wrap = eui_button_wraps(label, kind, size, xsize, icon, mark)
    $ _eui_isz = EUI_BUTTON_SIZES[size][2]
    button:
        id button_id
        style _eui_st
        action action
        selected selected
        sensitive sensitive
        xsize xsize
        tooltip tooltip
        # The label is the accessible name unless the caller gives one (self-voicing reads it).
        alt (alt if alt is not None else label)
        default_focus default_focus
        # For a screen that is called again and again while somebody uses it: the focus finds its button by this name. Without one
        # the engine counts the buttons, and the focus moves when their number changes.
        focus focus_name
        # False: only the mouse reaches it, for example in a window that lies behind another one.
        keyboard_focus keyboard
        if mark is not None:
            foreground eui_mark_art(mark, size)
        at eui_lift
        hbox:
            spacing 10
            align (0.5, 0.5)
            if mark is not None:
                xoffset eui_mark_shift(label, kind, size, xsize)
            if icon:
                add eui_icon(icon, _eui_isz, icon_variant) yalign 0.5
            text label style (_eui_st + "_text") size eui_button_text_size(label, kind, size, xsize, icon, mark) yalign 0.5 yoffset eui_label_nudge(EUI_BUTTON_SIZES[size][1]):
                if _eui_wrap:
                    layout "tex"
                    xmaximum eui_button_room(kind, size, xsize, icon, mark)
                    text_align 0.5

## Round icon button (46 px; the tooltip doubles as the accessible name).
screen eui_icon_button(icon, action=None, tooltip=None, selected=None, sensitive=None, icon_variant=None):
    button:
        style "eui_icon_button"
        action action
        selected selected
        sensitive sensitive
        tooltip tooltip
        alt tooltip
        at eui_lift
        add eui_icon(icon, 26, icon_variant) align (0.5, 0.5)

## Tabs: a list of (label, action) or (label, action, icon), on the 2 px line-strong rule of the tab panel.
screen eui_tabs(tabs, xsize=None, spacing=8):
    fixed:
        fit_first True
        hbox:
            spacing spacing
            for _eui_t in tabs:
                button:
                    style "eui_tab"
                    action _eui_t[1]
                    hbox:
                        spacing 10
                        align (0.5, 0.5)
                        if len(_eui_t) > 2 and _eui_t[2]:
                            add eui_icon(_eui_t[2], 33) yalign 0.5
                        text _eui_t[0] style "eui_tab_text" yalign 0.5 yoffset eui_label_nudge(EUI_SIZE_LABEL)
        if xsize:
            add eui_line(EUI_LINE_STRONG) xsize xsize ysize 2 yalign 1.0

## Pill group (board pillTabs): the selected option uses the primary capsule. options: (label, action).
screen eui_segmented(options, size="sm", spacing=8, xsize=None):
    hbox:
        spacing spacing
        for _eui_o in options:
            use eui_button(_eui_o[0], _eui_o[1], size=size, xsize=xsize)

## Vertical navigation (Settings / Extras): items are (label, icon, action). dark: the rail sits on the plum
## backdrop (Settings), so idle labels are cream; hover and selected rows get the paper row and rose text.
screen eui_nav_rail(items, xsize=376, spacing=4, dark=False):
    vbox:
        spacing spacing
        xsize xsize
        for _eui_i in items:
            button:
                style "eui_nav_button"
                action _eui_i[2]
                alt _eui_i[0]
                hbox:
                    spacing 16
                    yalign 0.5
                    # Large text: a label that needs the icon's room takes it, before it is ever made smaller.
                    $ _eui_ic = bool(_eui_i[1]) and eui_text_size(_eui_i[0], "eui_nav_button_text")[0] <= xsize - 100
                    if _eui_ic:
                        add eui_any_icon(_eui_i[1], 32) yalign 0.5
                    text _eui_i[0] style ("eui_nav_dark_button_text" if dark else "eui_nav_button_text") size eui_fit_size(_eui_i[0], "eui_nav_button_text", EUI_SIZE_BODY, xsize - 52) yalign 0.5 yoffset eui_label_nudge(EUI_SIZE_BODY)

## A labelled row with a value and/or a control on the right (transclude), and a hairline below.
screen eui_row(label, value=None, description=None, xsize=900, hairline=True):
    vbox:
        xsize xsize
        spacing 6
        hbox:
            xfill True
            box_wrap True
            box_justify "all"
            spacing EUI_SPACE_SM
            text label style "eui_row_text" yalign 0.5 yoffset eui_label_nudge(EUI_SIZE_BODY)
            hbox:
                spacing EUI_SPACE_SM
                yalign 0.5
                if value is not None:
                    text value style "eui_value_text" yalign 0.5 yoffset eui_label_nudge(EUI_SIZE_LABEL)
                transclude
        if description:
            vbox:
                spacing 6 - eui_line_extra(EUI_SIZE_SMALL)
                text description style "eui_muted_text"
                if hairline:
                    add eui_line() xsize xsize ysize 1
        elif hairline:
            add eui_line() xsize xsize ysize 1

screen eui_toggle(action, selected=None, sensitive=None, tooltip=None, alt=None):
    button:
        style "eui_toggle"
        action action
        selected selected
        sensitive sensitive
        tooltip tooltip
        alt alt
        null

## A whole-row toggle (board toggle rows): the row is the button, so mouse, keyboard and controller
## users get one large target.
## Its accessible name says the label, On or Off, and the description; high contrast also writes On or Off.
screen eui_toggle_row(label, action, description=None, xsize=900, selected=None, sensitive=None, tooltip=None, button_id=None):
    $ _eui_on = eui_is_on(action, selected)
    button:
        id button_id
        style "empty"
        alt eui_spoken(label + ": " + eui_on_off(_eui_on), description)
        xsize xsize
        action action
        selected selected
        sensitive sensitive
        tooltip tooltip
        vbox:
            xsize xsize
            spacing 6
            # The switch keeps its place on the right; a long label wraps beside it.
            side "c r":
                xfill True
                spacing EUI_SPACE_SM
                text label style "eui_row_text" yalign 0.5 yoffset eui_label_nudge(EUI_SIZE_BODY)
                hbox:
                    spacing EUI_SPACE_SM
                    yalign 0.5
                    if eui_high_contrast():
                        text eui_on_off(_eui_on) style "eui_value_text" yalign 0.5 yoffset eui_label_nudge(EUI_SIZE_LABEL)
                    frame:
                        style "eui_toggle"
                        yalign 0.5
                        null
            if description:
                vbox:
                    spacing 6 - eui_line_extra(EUI_SIZE_SMALL)
                    text description style "eui_muted_text"
                    add eui_line() xsize xsize ysize 1
            else:
                add eui_line() xsize xsize ysize 1

screen eui_checkbox(label, action, selected=None, sensitive=None, tooltip=None):
    button:
        style "empty"
        action action
        selected selected
        sensitive sensitive
        tooltip tooltip
        hbox:
            spacing 14
            frame:
                style "eui_checkbox"
                null
            text label style "eui_label_text" yalign 0.5 yoffset eui_label_nudge(EUI_SIZE_LABEL)

screen eui_slider(value, xsize=400, vertical=False, ysize=300, sensitive=None, tooltip=None):
    if vertical:
        vbar value value style "eui_vslider" ysize ysize tooltip tooltip
    else:
        bar value value style "eui_slider" xsize xsize tooltip tooltip

## Board dial: label and value text above the slider; optional end labels (what the two ends mean) and description.
screen eui_slider_row(label, value, value_text=None, xsize=600, tooltip=None, description=None, ends=None, bar_id=None):
    vbox:
        xsize xsize
        spacing 4
        # Wide line spacing adds room below the label's letters; the slider takes it back, the text below doesn't.
        vbox:
            xsize xsize
            spacing 4 - eui_line_extra(EUI_SIZE_LABEL)
            if value_text is not None and len(value_text) <= 6:
                # A short value ("50%") keeps its place on the right; a long label wraps beside it.
                side "c r":
                    xfill True
                    spacing EUI_SPACE_SM
                    text label style "eui_label_text"
                    text value_text style "eui_accent_text"
            else:
                hbox:
                    xfill True
                    box_wrap True
                    box_wrap_spacing -eui_line_extra(EUI_SIZE_LABEL)
                    box_justify "all"
                    spacing EUI_SPACE_SM
                    text label style "eui_label_text"
                    if value_text is not None:
                        text value_text style "eui_accent_text"
            bar value value style "eui_slider" xsize xsize tooltip tooltip id bar_id alt eui_spoken(label + ((": " + value_text) if value_text else ""), description)
        if ends:
            side "c r":
                xfill True
                text ends[0] style "eui_caption_text"
                text ends[1] style "eui_caption_text"
        if description:
            text description style "eui_muted_text" xsize xsize

## Select field: shows the current value; the action usually opens eui_select_popup or eui_dropdown_menu.
## alt: what self-voicing reads (for example "Screen mode: Full screen"); the value alone by default.
screen eui_select(value_label, action, xsize=280, sensitive=None, tooltip=None, alt=None, button_id=None):
    button:
        id button_id
        style "eui_select"
        xsize xsize
        action action
        sensitive sensitive
        tooltip tooltip
        alt (alt if alt is not None else value_label)
        text value_label style "eui_select_text" yoffset eui_label_nudge(EUI_SIZE_LABEL)

## A select field whose option list opens just below it (above it near the bottom of the screen), wherever it
## sits, including inside a scrolling area. options: (label, action, selected). name: a unique focus name.
## Keyboard and controller focus starts on the chosen option; Esc or a click outside closes the list.
screen eui_dropdown(value_label, options, name, xsize=280, alt=None, sensitive=None):
    $ _eui_w = eui_dropdown_width(options, xsize)
    use eui_select(value_label, [CaptureFocus(name), Show("eui_dropdown_menu", options=options, name=name, xsize=_eui_w)],
                   xsize=_eui_w, alt=alt, sensitive=sensitive, button_id=name)

screen eui_dropdown_menu(options, name, xsize=280):
    modal True
    zorder 200
    button:
        style "empty"
        xfill True
        yfill True
        action [ClearFocus(name), Hide("eui_dropdown_menu")]
    nearrect:
        focus name
        frame:
            style "eui_card_frame"
            xsize xsize
            padding (8, 8)
            at eui_pop_in(EUI_MOTION_BASE)
            vbox:
                spacing 2
                for _eui_o in options:
                    button:
                        style "eui_row_button"
                        yminimum 52
                        left_padding 22
                        selected _eui_o[2]
                        default_focus _eui_o[2]
                        # Without an alt, self-voicing would also read the action's own name ("display Window").
                        alt _eui_o[0]
                        action [_eui_o[1], ClearFocus(name), Hide("eui_dropdown_menu")]
                        hbox:
                            xfill True
                            box_justify "all"
                            yalign 0.5
                            text _eui_o[0] style "eui_row_button_text" yoffset eui_label_nudge(EUI_SIZE_BODY)
                            # The chosen option is marked with a tick as well as its colour.
                            if _eui_o[2]:
                                add eui_icon("check", 24) yalign 0.5
    key "game_menu" action [ClearFocus(name), Hide("eui_dropdown_menu")]
    # The controller's B (Circle) button is the game's own "cancel" event.
    key pad_config.get_event("cancel") action [ClearFocus(name), Hide("eui_dropdown_menu")]

## Option list for a select field. options: (label, action); the chosen action runs and the list closes.
screen eui_select_popup(options, pos=(0, 0), xsize=280):
    modal True
    zorder 200
    button:
        style "empty"
        xfill True
        yfill True
        action Hide("eui_select_popup")
    frame:
        style "eui_card_frame"
        pos pos
        xsize xsize
        padding (8, 8)
        at eui_pop_in(EUI_MOTION_BASE)
        vbox:
            spacing 2
            for _eui_o in options:
                button:
                    style "eui_row_button"
                    ysize 52
                    left_padding 16
                    action [_eui_o[1], Hide("eui_select_popup")]
                    text _eui_o[0] style "eui_row_button_text" yoffset eui_label_nudge(EUI_SIZE_BODY)
    key "game_menu" action Hide("eui_select_popup")

## Story choice (Dialogue/choice_*), with the optional pink number dot.
screen eui_choice_button(caption, action, number=None, xsize=900, selected=None, sensitive=None):
    button:
        style "eui_choice_button"
        xsize xsize
        action action
        selected selected
        sensitive sensitive
        at eui_lift
        hbox:
            spacing 18
            yalign 0.5
            if number is not None:
                fixed:
                    xysize (37, 37)
                    yalign 0.5
                    add eui_image("Dialogue/choice_number") xysize (37, 37)
                    text str(number) style "eui_accent_text" align (0.5, 0.5)
            text caption style "eui_choice_button_text"

## Card button (Nine_Slice/card): content by transclude.
screen eui_card_button(action, xsize=None, ysize=None, selected=None, sensitive=None, tooltip=None):
    button:
        style "eui_card_button"
        xsize xsize
        ysize ysize
        action action
        selected selected
        sensitive sensitive
        tooltip tooltip
        at eui_lift
        transclude

############################################################################
## Display
############################################################################

## kind "quest": Journal/quest_progress (7 px in the kit); kind "loading": Loading/bar (12 px).
screen eui_progress(value, maximum=1.0, xsize=300, kind="quest", ysize=None):
    fixed:
        xysize (xsize, ysize or (10 if kind == "quest" else 12))
        add EuiMeter(value, maximum, kind)

screen eui_tag(label, fill=EUI_LAVENDER_2, color=EUI_PLUM_2, icon=None):
    frame:
        style "eui_tag_frame"
        background eui_frame("pill", tint=fill)
        hbox:
            spacing 6
            yalign 0.5
            if icon:
                add eui_icon(icon, 22) yalign 0.5
            text label style "eui_tag_text" color color yalign 0.5 yoffset eui_label_nudge(EUI_SIZE_CAPTION)

screen eui_ribbon(label, color=EUI_ROSE_DEEP):
    frame:
        style "eui_ribbon_frame"
        background eui_frame("round4", tint=color)
        text label style "eui_ribbon_text" yalign 0.5 yoffset eui_label_nudge(EUI_SIZE_CAPTION)

screen eui_keycap(key, wide=False, ysize=None):
    frame:
        style "eui_keycap"
        ysize ysize
        xminimum (58 if wide else 32)
        text key style "eui_keycap_text" yoffset eui_label_nudge(EUI_SIZE_CAPTION)

## Key hint: one or more key caps and what they do (for example "E  Interact").
screen eui_key_hint(keys, label, dark=False):
    hbox:
        spacing 8
        for _eui_k in keys:
            use eui_keycap(_eui_k, wide=len(_eui_k) > 2)
        text label style ("eui_on_dark_text" if dark else "eui_label_text") yalign 0.5 yoffset eui_label_nudge(EUI_SIZE_LABEL)

## Round badge with an icon (board badgeIcon).
screen eui_badge(icon, size=56, fill=EUI_LAVENDER_2):
    fixed:
        xysize (size, size)
        add eui_circle(size, fill)
        add eui_icon(icon, int(size * 0.64)) align (0.5, 0.5)

## The badge at the top of a prompt or a menu (Phase C): a round field with a sign, a letter or a kit icon.
## Part of the picture: it doesn't grow with the player's text settings, and self-voicing reads the title instead.
screen eui_top_badge(sign, fill=EUI_BADGE_ROSE, color=EUI_ROSE_DEEP, size=80):
    fixed:
        xysize (size, size)
        xalign 0.5
        add eui_circle(size, eui_color(fill), ring=eui_high_contrast())
        if len(sign) == 1:
            add Transform(Text(sign, style="eui_title_text", size=int(round(size * 0.54 / _preferences.font_size)), bold=True, color=eui_color(color), alt=""), subpixel=True):
                xalign 0.5
                ypos size // 2
                yanchor 0.48
                yoffset int(eui_label_nudge(size * 0.54 / _preferences.font_size))
        else:
            add eui_sign(sign, int(size * 0.62), color) align (0.5, 0.5)

screen eui_stat_card(value, label, icon=None, xsize=260):
    frame:
        style "eui_stat_frame"
        xsize xsize
        hbox:
            spacing EUI_SPACE_SM
            if icon:
                add eui_icon(icon, 40) yalign 0.5
            vbox:
                spacing 0
                text value style "eui_lead_text"
                text label style "eui_caption_text"

## Speaker nameplate (Dialogue/nameplate).
screen eui_nameplate(who, color=None):
    frame:
        style "eui_nameplate_frame"
        text who style "eui_name_text" color eui_color(color or EUI_ACCENT_TEXT) align (0.5, 0.5)

## Dialogue box with its nameplate, for previews and as the base of the kit say screen (Phase B).
screen eui_dialogue_box(who=None, what="", xsize=1500, ysize=230, who_color=None):
    fixed:
        xysize (xsize, ysize + 30)
        frame:
            style "eui_dialogue_frame"
            xysize (xsize, ysize)
            ypos 30
            text what style "eui_dialogue_text"
        if who:
            fixed:
                pos (40, 0)
                fit_first True
                use eui_nameplate(who, who_color)

## A quest objective: the kit's quest-state dot (Journal/quest_state_*), with a cocoa tick on the mint "done"
## dot so its meaning never relies on colour alone. locked=True shows the kit's locked state.
screen eui_objective(label, done=False, locked=False):
    hbox:
        spacing 14
        fixed:
            xysize (33, 33)
            yalign 0.5
            add eui_image("Journal/quest_state_" + ("locked" if locked else "done" if done else "empty"))
            if done:
                add eui_icon("check", 22) align (0.5, 0.55)
        text label style ("eui_muted_text" if locked else "eui_row_text") yalign 0.5 yoffset eui_label_nudge(EUI_SIZE_BODY)

## Notification card (Phase C, after the owner's design): a small stitched card with a round sign, and a line that
## runs out with the time it stays. item: (language key, name, how many) shows the three apart; otherwise the message.
## kind: default | done | warn.
screen eui_notice_card(message, kind="default", sign="sparkle", item=None, seconds=3.25):
    $ nc_fill, nc_color = {"done": (EUI_BADGE_MINT, EUI_GREEN_TEXT), "warn": (EUI_BADGE_ROSE, EUI_ROSE_DEEP)}.get(kind, (EUI_LAVENDER_2, EUI_PLUM_2))
    frame:
        background eui_frame("stitched_shadow")
        xminimum 356
        yminimum 76
        padding (14, 5, 20, 11)
        # The time it stays: runs out, or stands still when Reduce motion is on.
        foreground EuiTimeLine(seconds, eui_color(EUI_ROSE), eui_color(EUI_LINE))
        alt message
        hbox:
            spacing 12
            yalign 0.5
            fixed:
                xysize (38, 38)
                yalign 0.5
                add eui_circle(38, eui_color(nc_fill), ring=eui_high_contrast())
                if sign in EUI_ICONS:
                    add eui_icon(sign, 26) align (0.5, 0.5)
                else:
                    add eui_sign("warn" if sign == "!" else sign, 27, nc_color) align (0.5, 0.5)
            if item is not None:
                vbox:
                    yalign 0.5
                    text L(item[0]) style "eui_caption_text" instance "extrabold" color eui_color(nc_color) alt ""
                    null height -6 - eui_line_extra(EUI_SIZE_CAPTION)
                    hbox:
                        spacing 24
                        text eui_plain(item[1]) style "eui_serif_text" size 24 xminimum 214 alt ""
                        if item[2] is not None:
                            text "\u00d7%s" % item[2] style "eui_accent_text" size 24 instance "extrabold" alt ""
            else:
                text message style "eui_label_text" xmaximum 760 yalign 0.5 yoffset eui_label_nudge(EUI_SIZE_LABEL) alt ""

## Toast (Notifications/*). kind: default | collect | memory | task | warn.
screen eui_toast(message, kind="default", icon=None):
    frame:
        background eui_frame("toast_" + kind)
        yminimum 52
        padding (16, 0, 28, 0)
        hbox:
            spacing 12
            yalign 0.5
            if icon:
                add eui_icon(icon, 30) yalign 0.5
            text message style "eui_label_text" xmaximum 1200 yalign 0.5 yoffset eui_label_nudge(EUI_SIZE_LABEL)
