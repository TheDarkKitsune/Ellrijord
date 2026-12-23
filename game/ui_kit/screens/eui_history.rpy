## UI Pass 2, B3: dialogue history, in the kit style (screens.rpy's own only said "History is disabled.").
##
## It shows what Ren'Py already keeps (_history_list, up to config.history_length lines): nothing is stored, changed or
## replayed here, so rollback and saves are untouched. It opens at the newest line, which is the one the story is waiting
## on, and every way out returns to that line.
##   * Arrow keys, Page Up and Page Down, Home and End, the mouse wheel and the bar scroll; on a controller the d-pad and
##     sticks scroll and the shoulder buttons turn pages.
##   * Read aloud (self-voicing), each line can be focused on its own and is spoken with its speaker.
##   * Away from the newest line, "Back to latest" goes there. Narration says so, in quieter italics.
## Phase C: each line on its own card, as in the owner's design.
## Reached from the pause menu, the Ellrijord style's quick menu, and the controller's own history button (left trigger).

define EUI_HI_VIEW = (1682, 590)    # the scrolling part, with room for the focus ring around a card
define EUI_HI_VIEW_LARGE = (1682, 664)
define EUI_HI_CARD = 1656           # one line's card
define EUI_HI_NAME = 249            # the speakers' column
define EUI_HI_WORDS = 1290          # the words
define EUI_SIZE_HISTORY = 32
# The newest line: filled, with a bar at its left end.
define eui_history_now = eui_focus_layers(eui_frame("row_now"), Transform(eui_line(EUI_ROSE_DEEP), xsize=8, xpos=2, ysize=0.86, yalign=0.5))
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

## One line, on its own card. `latest` marks the one the story is waiting on.
screen eui_history_line(who, what, latest, large):
    $ hl_words = EUI_HI_CARD - 70 if large else EUI_HI_WORDS
    frame:
        background (eui_history_now if latest else eui_frame("row_card" if who else "plain"))
        xsize EUI_HI_CARD
        yminimum (0 if large else 116)
        padding (36, 22, 30, 20)
        hbox:
            box_layout ("vertical" if large else "horizontal")
            spacing (4 - eui_line_extra(28) if large else 0)
            frame:
                style "empty"
                xsize (hl_words if large else EUI_HI_NAME)
                hbox:
                    # Beside the name when the name has a line of its own, under it otherwise.
                    box_layout ("horizontal" if large else "vertical")
                    spacing (22 if large else -2)
                    if who:
                        text who style "eui_name_text" size 28 substitute False xmaximum (hl_words if large else EUI_HI_NAME - 24)
                    else:
                        text L("hist_narration") style "eui_serif_text" size 24 italic True color eui_color(EUI_TEXT_MUTED)
                    if latest:
                        text L("hist_now") style "eui_accent_text" size EUI_SIZE_CAPTION yalign 0.5
            text what style "eui_serif_text" size EUI_SIZE_HISTORY xmaximum hl_words substitute False:
                color eui_color(EUI_TEXT if who else EUI_TEXT_MUTED)
                if not who:
                    italic True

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
    use eui_chrome(L("qm_history"), "story/icon_history")

    frame:
        style "eui_frame"
        pos (65, 164)
        xysize (1790, 842)
        padding (0, 0)
        $ hi_view = EUI_HI_VIEW_LARGE if hi_large else EUI_HI_VIEW
        text L("hist_title") style "eui_title_text" size eui_title_size(EUI_SIZE_HEADING) pos (51, 26) yoffset eui_title_lift(EUI_SIZE_HEADING)
        text L("hist_below") style "eui_muted_text" size 24 pos (1735, 62) anchor (1.0, 0.5) yoffset eui_label_nudge(24)
        add eui_line() pos (51, 104) xysize (1684, 1)
        if hi_lines:
            viewport:
                id "hist_view"
                pos (32, 118)
                xysize hi_view
                yadjustment hi_adj
                yinitial 1.0
                mousewheel True
                draggable True
                arrowkeys (not hi_read)
                pagekeys True
                frame:
                    style "empty"
                    padding (13, 13)
                    vbox:
                        spacing 16
                        for _i, (_who, _what) in enumerate(hi_lines):
                            $ _latest = _i == len(hi_lines) - 1
                            if hi_read:
                                button:
                                    style "eui_readable_row"
                                    action NullAction()
                                    default_focus _latest
                                    alt eui_spoken(L("hist_now") if _latest else None, _who, _what)
                                    use eui_history_line(_who, _what, _latest, hi_large)
                            else:
                                use eui_history_line(_who, _what, _latest, hi_large)
            vbar:
                adjustment hi_adj
                style "eui_vscrollbar"
                # A track shows even when every line is in sight.
                unscrollable None
                pos (1728, 131)
                ysize hi_view[1] - 26
        else:
            fixed:
                vbox:
                    align (0.5, 0.45)
                    use eui_empty_state("journal", L("hist_empty"), L("hist_empty_body"), xsize=1000)
        if not hi_large:
            add eui_line() pos (51, 726) xysize (1684, 1)
            if hi_lines:
                text L("hist_hint") style "eui_muted_text" size 24 pos (51, 778) yanchor 0.5 yoffset eui_label_nudge(24)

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
