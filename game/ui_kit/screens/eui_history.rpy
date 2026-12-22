## UI Pass 2, B3: dialogue history, in the kit style (screens.rpy's own only said "History is disabled.").
##
## It shows what Ren'Py already keeps (_history_list, up to config.history_length lines): nothing is stored, changed or
## replayed here, so rollback and saves are untouched. It opens at the newest line, which is the one the story is waiting
## on, and every way out returns to that line.
##   * Arrow keys, Page Up and Page Down, Home and End, the mouse wheel and the bar scroll; on a controller the d-pad and
##     sticks scroll and the shoulder buttons turn pages.
##   * Read aloud (self-voicing), each line can be focused on its own and is spoken with its speaker.
##   * Away from the newest line, "Back to latest" goes there. Narration has a thin line beside it, and quieter ink.
## Reached from the pause menu, the Ellrijord style's quick menu, and the controller's own history button (left trigger).

define EUI_HI_VIEW = (1660, 800)
define EUI_HI_NAME = 320            # the speakers' column
define EUI_HI_WORDS = 1130          # the words: about 75 letters a line at the usual text size
define EUI_HI_TAGS = {"alt", "noalt", "b", "i", "s", "u"}      # emphasis stays; anything else is dropped
define eui_history_keys = EuiScrollKeys("history", ["hist_view"], below="hist_back")

init python:
    def eui_history_lines():
        """[(speaker or None, words)], oldest first."""
        rv = []
        for h in _history_list:
            what = renpy.filter_text_tags(h.what or "", allow=EUI_HI_TAGS).strip()
            if what:
                who = renpy.filter_text_tags(str(h.who), allow=[]).strip() if h.who else None
                rv.append((who or None, what))
        return rv

    def eui_page_scroll(adjustment, pages=0, end=None):
        """Move by pages (one line of the last page stays in sight), or to the start (0) or the end (1)."""
        if end is not None:
            value = adjustment.range * end
        else:
            value = adjustment.value + pages * max(60, adjustment.page - 70)
        adjustment.change(max(0, min(adjustment.range, value)))

    def eui_history_away(adjustment):
        """The newest line is out of sight, or partly."""
        return adjustment.range > 0 and adjustment.value < adjustment.range - 40

    _eui_history_was = [False]

    def eui_history_moved(value):
        """Scrolled: draw the screen again only when "Back to latest" has to come or go."""
        shown = renpy.get_screen("history")
        adjustment = shown.scope.get("hi_adj") if shown else None
        if adjustment is not None and eui_history_away(adjustment) != _eui_history_was[0]:
            _eui_history_was[0] = not _eui_history_was[0]
            renpy.restart_interaction()

    def eui_history_latest(adjustment):
        """Back to the newest line. The button goes away, so the focus goes to the way out, as when history opens."""
        eui_page_scroll(adjustment, end=1)
        renpy.display.focus.focus_type = renpy.display.focus.pending_focus_type = "keyboard"
        renpy.set_focus("history", "hist_back")
        renpy.restart_interaction()

## One line. `latest` marks the one the story is waiting on.
screen eui_history_line(who, what, latest, large):
    frame:
        style "empty"
        xfill True
        padding (28, 14)
        if latest:
            background eui_frame("choice_selected")
        hbox:
            box_layout ("vertical" if large else "horizontal")
            spacing (4 if large else 28)
            frame:
                style "empty"
                xsize (EUI_HI_WORDS + EUI_HI_NAME if large else EUI_HI_NAME)
                if latest and large:
                    # Beside the name when the name has a line of its own.
                    hbox:
                        spacing 18
                        if who:
                            text who style "eui_name_text" substitute False
                        text L("hist_now") style "eui_muted_text" yalign 0.5
                else:
                    vbox:
                        xalign (0.0 if large else 1.0)
                        if who:
                            text who style "eui_name_text" size EUI_SIZE_BODY xalign (0.0 if large else 1.0) text_align (0.0 if large else 1.0) substitute False
                        if latest:
                            text L("hist_now") style "eui_muted_text" xalign 1.0 text_align 1.0
            frame:
                style "empty"
                # Narration has no name. It is a shade quieter, and a thin line runs beside it.
                if not who:
                    foreground Transform(eui_line(EUI_LINE_STRONG), xsize=3, xpos=0)
                    left_padding 22
                text what style "eui_serif_text" size 28 line_spacing 6 xmaximum ((EUI_HI_WORDS + EUI_HI_NAME if large else EUI_HI_WORDS) - (0 if who else 22)) substitute False:
                    color eui_color(EUI_TEXT if who else EUI_TEXT_MUTED)

screen history():
    tag menu
    modal True
    predict False

    default hi_lines = eui_history_lines()
    default hi_adj = ui.adjustment(changed=eui_history_moved)

    $ hi_large = eui_settings_large()
    $ hi_read = bool(preferences.self_voicing)
    $ hi_back_w = eui_pill_width(L("st_back_game"), "md", 268)
    $ hi_away = _eui_history_was[0] = eui_history_away(hi_adj)
    $ hi_latest_w = max(268, eui_pill_width(L("hist_latest"), "md", 0) + 38)

    use eui_backdrop()
    use eui_chrome(L("qm_history"), "journal")

    frame:
        style "eui_frame"
        pos (65, 155)
        xysize (1789, 860)
        padding (0, 0)
        if hi_lines:
            viewport:
                id "hist_view"
                pos (44, 30)
                xysize EUI_HI_VIEW
                yadjustment hi_adj
                yinitial 1.0
                mousewheel True
                draggable True
                arrowkeys (not hi_read)
                pagekeys True
                vbox:
                    xfill True
                    for _i, (_who, _what) in enumerate(hi_lines):
                        $ _latest = _i == len(hi_lines) - 1
                        if hi_read:
                            button:
                                style "eui_readable_row"
                                xfill True
                                action NullAction()
                                default_focus _latest
                                alt eui_spoken(L("hist_now") if _latest else None, _who, _what)
                                use eui_history_line(_who, _what, _latest, hi_large)
                        else:
                            use eui_history_line(_who, _what, _latest, hi_large)
            vbar:
                adjustment hi_adj
                style "eui_vscrollbar"
                pos (1738, 30)
                ysize EUI_HI_VIEW[1]
        else:
            fixed:
                vbox:
                    align (0.5, 0.45)
                    use eui_empty_state("journal", L("hist_empty"), L("hist_empty_body"), xsize=1000)

    fixed:
        pos (1853, 48)
        xanchor 1.0
        xysize (hi_back_w, 56)
        use eui_button(L("st_back_game"), Return(), xsize=hi_back_w, default_focus=(not hi_read), button_id="hist_back")

    # Only while older lines are in sight.
    if hi_away:
        fixed:
            pos (1853 - hi_back_w - 20, 48)
            xanchor 1.0
            xysize (hi_latest_w, 56)
            use eui_button(L("hist_latest"), Function(eui_history_latest, hi_adj), icon="sparkle", xsize=hi_latest_w, button_id="hist_latest")

    key "K_HOME" action Function(eui_page_scroll, hi_adj, end=0)
    key "K_END" action Function(eui_page_scroll, hi_adj, end=1)
    key pad_config.get_event("page_left") action Function(eui_page_scroll, hi_adj, -1)
    key pad_config.get_event("page_right") action Function(eui_page_scroll, hi_adj, 1)
    key "game_menu" action Return()
    key pad_config.get_event("cancel") action Return()
    # The button that opened it closes it again.
    key pad_config.get_event("history") action Return()

    if hi_read:
        add eui_history_keys
