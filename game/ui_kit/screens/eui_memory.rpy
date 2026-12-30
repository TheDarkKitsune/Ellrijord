## Ellrijord UI kit (UI Pass 2, Phase C, Stage 4): Tsuki's Memory Challenge.
##
##   ell_memory_setup             returns the id of a difficulty, or None
##   ellrijord_memory_screen      the board; returns ("flip", i), ("hide", None), ("tick", None) after another board was dealt, ("restart", None), ("finish", None) or ("leave", None)
##   ell_memory_instructions      opened as a menu from the board, so the clock stands still
##   ell_memory_restart_confirm   returns True or False
##
## The rules, the clock, the results and the personal bests are in minigames/ellrijord_memory.rpy. What Tsuki says is written by the
## game (ELL_MEMORY_REACTIONS) and stays as it is in every language.

init python:

    def eui_memory_name(difficulty_id):
        return L("mm_" + difficulty_id)

    def eui_memory_card_name(deck_id, card_id):
        """The name of a card in the interface language. A deck that isn't translated uses its own names."""
        if deck_id == "tsuki_plushies":
            return L("mm_card" + str(int(card_id[-2:])))
        return eui_plain(ell_memory_card_name(deck_id, card_id))

    def eui_memory_best_words(best):
        return L("mm_best_value").format(moves=best["moves"], time=ell_memory_time(best["elapsed_seconds"]))

    def eui_memory_is_best(game):
        """True when this finished board beats the personal best, by the rules of ell_memory_record_result."""
        best = ell_memory_best(game.deck_id, game.difficulty_id, game.mode)
        return best is None or (game.moves, game.elapsed) < (best["moves"], best["elapsed_seconds"])

    def eui_memory_tick(game):
        """Each second the clock is drawn again. The screen stays: when it ended each second, as it did before, a key that was
        pressed at that moment got lost."""
        game.turning = ()
        renpy.restart_interaction()

    def eui_memory_again():
        """Another board after a finished one. The finished one counts first: a personal best is never lost by playing on."""
        done = store.ell_memory_game
        store.ell_minigame_last_result = done.result()
        ell_memory_record_result(store.ell_minigame_last_result)
        store.ell_memory_game = EllrijordMemory(done.difficulty_id, done.deck_id, done.mode)

    def eui_memory_card_size(game, width, height, gap):
        """Cards of 5:7 that leave `gap` between them."""
        high = min(205, (height - gap * (game.rows - 1)) // game.rows, (width - gap * (game.columns - 1)) // game.columns * 560 // 400)
        return high * 400 // 560, high

    def eui_memory_tools_width(done):
        """The width of the buttons above the board, which the title leaves free."""
        icon = EUI_BUTTON_SIZES["md"][2] + 10
        tools = [(L("mm_help"), icon), (L("mg_save"), 0), (L("wr_menu"), icon)] + ([] if done else [(L("mm_restart"), 0), (L("mm_leave"), 0)])
        return sum(eui_pill_width(label, "md", 0) + more + 12 for label, more in tools)

    def eui_memory_help_cards():
        return [("cards", L("mm_r_pair"), None, L("mm_r_pair_body")), ("moon", L("mm_r_miss"), None, L("mm_r_miss_body")),
                ("paw", L("mm_moves"), None, L("mm_r_moves_body")), ("star", L("mm_best"), None, L("mm_r_best_body")),
                ("mug", L("mm_time"), None, L("mm_r_time_body")), ("journal", L("mm_r_save"), None, L("mm_r_save_body"))]

################################################################################
## Before the game
################################################################################

screen ell_memory_setup(deck_id="tsuki_plushies"):
    modal True
    zorder 250
    $ _large = eui_world_large()
    use eui_games_page(L("mg_memory"), "cards", L("wr_back"), Return(None))
    frame:
        style "eui_frame"
        background eui_frame("plain")
        pos ((64 if _large else 200), (156 if _large else 180))
        xsize (1190 if _large else 980)
        padding (32, 20, 32, 28)
        vbox:
            xfill True
            text L("mm_choose") style "eui_heading_text" size eui_title_size(EUI_SIZE_HEADING)
            null height max(6, 14 - eui_line_extra(EUI_SIZE_HEADING))
            vbox:
                spacing 12
                for difficulty_id, _caption, columns, rows in ELL_MEMORY_DIFFICULTIES:
                    $ _open = ell_memory_can_play(difficulty_id, deck_id)
                    $ _pairs = L("mm_pairs").format(count=columns * rows // 2)
                    button:
                        id ("memory_difficulty_" + difficulty_id)
                        style "eui_card_button"
                        xfill True
                        yminimum 82
                        padding (26, 10)
                        action Return(difficulty_id)
                        sensitive _open
                        default_focus (difficulty_id == "easy")
                        alt eui_spoken(eui_memory_name(difficulty_id), "{} × {}".format(columns, rows), _pairs, None if _open else L("wr_locked"))
                        at eui_lift
                        side "l c r":
                            xfill True
                            yalign 0.5
                            spacing 24
                            add eui_icon("cards" if _open else "lock", 32, alpha=(None if _open else 0.6)) yalign 0.5
                            text eui_memory_name(difficulty_id) style "eui_card_button_text" instance "extrabold" yalign 0.5 yoffset eui_label_nudge(EUI_SIZE_BODY)
                            hbox:
                                yalign 0.5
                                spacing 22
                                text "{} × {}".format(columns, rows) style "eui_muted_text" size EUI_SIZE_BODY yoffset eui_label_nudge(EUI_SIZE_BODY)
                                text _pairs style "eui_card_button_text" yoffset eui_label_nudge(EUI_SIZE_BODY)
            null height 18
            text L("mm_more") style "eui_muted_text"
    frame:
        style "eui_frame"
        background eui_frame("stitched")
        pos ((1275 if _large else 1210), (156 if _large else 180))
        xsize (580 if _large else 510)
        padding (34, 30, 34, 32)
        vbox:
            xfill True
            add Transform(ell_memory_art(deck_id, "back"), xysize=(243, 340)) xalign 0.5
            null height 22
            text L("mm_deck") style "eui_subheading_text" xalign 0.5 text_align 0.5
            null height max(4, 12 - eui_line_extra(EUI_SIZE_SUBHEADING))
            text L("mm_hint") style "eui_muted_text" size EUI_SIZE_BODY xalign 0.5 text_align 0.5

################################################################################
## The board
################################################################################

screen ell_memory_card(deck_id, card_id, revealed, matched, card_width, card_height):
    fixed:
        xysize (card_width, card_height)
        add Transform(ell_memory_art(deck_id, "front" if revealed else "back"), xysize=(card_width, card_height))
        if revealed:
            add Transform(ell_memory_art(deck_id, "illustration", card_id), xysize=(card_width, card_height))
            # Part of the picture: it doesn't grow with the player's text. The accessible name of the card says it too.
            $ _name = eui_memory_card_name(deck_id, card_id)
            $ _size = max(15.0, card_width * 0.125) / _preferences.font_size
            $ _fit = EUI_SIZE_LABEL * (card_width - 14) / float(max(1, eui_text_size(_name, "eui_label_text")[0]))
            text _name style "eui_label_text" size max(6, int(min(_size, _fit))) color EUI_COCOA layout "nobreak" alt "":
                xalign 0.5
                ypos int(card_height * 0.845)

screen ell_memory_card_button(game, index, card_id, card_width, card_height):
    $ _revealed = index in game.opened or index in game.matched
    $ _matched = index in game.matched
    $ _missed = game.locked and index in game.opened
    $ _turning = index in game.turning and not eui_reduced_motion()
    $ _play = not game.locked and not _revealed
    $ _name = eui_memory_card_name(game.deck_id, card_id)
    # Every card keeps the focus, also an open one: otherwise the keyboard would lose its place with each card it turns.
    button:
        id ("memory_card_" + str(index))
        focus ("memory_card_" + str(index))
        style "empty"
        xysize (card_width, card_height)
        action (Return(("flip", index)) if _play else NullAction())
        default_focus (index == 0)
        alt L("mm_card_matched" if _matched else "mm_card_up" if _revealed else "mm_card_down").format(number=index + 1, name=_name)
        hover_foreground EuiHoverSkin(Null(), Null(), eui_frame("focus_round"))
        if _play:
            at eui_lift
        fixed:
            xysize (card_width, card_height)
            if _turning:
                fixed at ell_memory_face_out:
                    xysize (card_width, card_height)
                    use ell_memory_card(game.deck_id, card_id, not _revealed, False, card_width, card_height)
                fixed at ell_memory_face_in:
                    xysize (card_width, card_height)
                    use ell_memory_card(game.deck_id, card_id, _revealed, _matched, card_width, card_height)
            else:
                use ell_memory_card(game.deck_id, card_id, _revealed, _matched, card_width, card_height)
            if _matched or _missed:
                fixed:
                    xysize (38, 38)
                    anchor (0.5, 0.5)
                    pos (card_width - 6, 8)
                    add eui_circle(38, eui_color(EUI_BADGE_MINT if _matched else EUI_BADGE_ROSE))
                    add (eui_sign("check", 22, eui_color(EUI_GREEN_TEXT)) if _matched else eui_icon("close", 20, "rose")) align (0.5, 0.5)

screen ell_memory_stat_card(label, value, icon, height):
    frame:
        style "eui_frame"
        background eui_frame("card")
        xysize (444, height)
        padding (24, 0, 16, 0)
        hbox:
            spacing 22
            yalign 0.5
            add eui_icon(icon, 36) yalign 0.5
            vbox:
                yalign 0.5
                yoffset (eui_line_extra(EUI_SIZE_BODY) // 2)
                spacing (-2 - eui_line_extra(EUI_SIZE_CAPTION))
                text label style "eui_caption_text" size eui_fit_size(label, "eui_caption_text", EUI_SIZE_CAPTION, 340)
                text value style "eui_row_text" instance "extrabold" size eui_fit_size(value, "eui_row_text", EUI_SIZE_BODY, 325)

screen ellrijord_memory_screen(game):
    modal True
    zorder 250
    key "game_menu" action ShowMenu("showmenu")
    $ _large = eui_world_large()
    $ _done = game.complete
    $ _top = 226 if _large else 196
    use eui_backdrop()
    hbox:
        id "memory_tools"
        pos (1872, 48)
        anchor (1.0, 0.5)
        spacing 12
        if not _done:
            use eui_button(L("mm_restart"), Return(("restart", None)), button_id="memory_restart", focus_name="memory_restart")
        use eui_button(L("mm_help"), ShowMenu("ell_memory_instructions"), icon="note", button_id="memory_instructions", focus_name="memory_instructions")
        use eui_button(L("mg_save"), ShowMenu("save"), button_id="minigame_save", focus_name="minigame_save")
        use eui_button(L("wr_menu"), ShowMenu("showmenu"), icon="gear", button_id="minigame_pause", focus_name="minigame_pause")
        if not _done:
            use eui_button(L("mm_leave"), Return(("leave", None)), button_id="minigame_back", focus_name="minigame_back")
    $ _tools = eui_memory_tools_width(_done)
    $ _title = L("mg_memory")
    text _title style "eui_chrome_title_text" size eui_fit_size(_title, "eui_chrome_title_text", eui_title_size(44), 1824 - _tools - 40):
        pos (48, 48)
        yanchor 0.5
        yoffset eui_label_nudge(eui_title_size(44))

    $ _best = ell_memory_best(game.deck_id, game.difficulty_id, game.mode)
    $ _new_best = _done and eui_memory_is_best(game)
    hbox:
        pos (48, 96)
        spacing 16
        use ell_memory_stat_card(L("mm_moves"), str(game.moves), "paw", _top - 108)
        use ell_memory_stat_card(L("mm_time"), ell_memory_time(game.elapsed), "sun", _top - 108)
        use ell_memory_stat_card(L("mm_matched"), "{} / {}".format(len(game.matched) // 2, game.pairs), "cards", _top - 108)
        use ell_memory_stat_card(L("mm_best"), eui_memory_best_words(dict(moves=game.moves, elapsed_seconds=game.elapsed) if _new_best else _best) if _best or _new_best else L("mm_best_none"), "star", _top - 108)

    frame:
        style "eui_frame"
        background eui_frame("plain")
        pos (48, _top)
        xysize (1200, 1026 - _top)
        padding (24, 26)
        $ _card_w, _card_h = eui_memory_card_size(game, 1152, 1026 - _top - 52, 22)
        grid game.columns game.rows:
            align (0.5, 0.5)
            spacing 22
            for i, card_id in enumerate(game.cards):
                use ell_memory_card_button(game, i, card_id, _card_w, _card_h)
    frame:
        style "eui_frame"
        background eui_frame("stitched")
        pos (1272, _top)
        xysize (600, 1026 - _top)
        padding (24, 24)
        if _done:
            use ell_memory_result(game, _best, _new_best, _large)
        else:
            use ell_memory_companion(game, _large)
    if game.locked:
        timer 0.85 action Return(("hide", None))
    elif not _done:
        timer 1.0 repeat True action Function(eui_memory_tick, game)

screen ell_memory_tsuki(height):
    # The existing artwork is referenced directly, never rewritten.
    add AlphaMask(Transform(Crop((0, 30, 1024, 1110), ELL_MEMORY_TSUKI_ART), xysize=(552, height), fit="contain"), Transform(eui_frame("round12", tint="#ffffff"), xysize=(552, height))) xalign 0.5

screen ell_memory_speech(game):
    frame:
        style "eui_hint_frame"
        xfill True
        padding (22, 12, 22, 16)
        vbox:
            spacing max(0, 2 - eui_line_extra(EUI_SIZE_LEAD))
            text eui_plain(ELL_WORLD_NPCS["tsuki"]["name"]) style "eui_lead_text"
            text ell_memory_reaction(game) style "eui_body_text"

screen ell_memory_companion(game, large):
    fixed:
        vbox:
            xfill True
            spacing 16
            use ell_memory_tsuki(270 if large else 490)
            use ell_memory_speech(game)
        # At the largest text Tsuki's words need the room. The instructions say the same.
        if not large:
            text L("mm_line") style "eui_muted_text" yalign 1.0 xalign 0.5 text_align 0.5

screen ell_memory_result(game, best, new_best, large):
    $ _rows = [(L("mm_moves"), str(game.moves)), (L("mm_time"), ell_memory_time(game.elapsed)), (L("mm_best"), eui_memory_best_words(best) if best else L("mm_best_none"))]
    fixed:
        vbox:
            xfill True
            if not large:
                use ell_memory_tsuki(180)
                null height 12
            text L("mm_done") style "eui_subheading_text" size (eui_fit_size(L("mm_done"), "eui_subheading_text", EUI_SIZE_SUBHEADING, 900) if large else EUI_SIZE_SUBHEADING) xalign 0.5 text_align 0.5
            if new_best:
                null height max(4, 12 - eui_line_extra(EUI_SIZE_SUBHEADING))
                fixed:
                    fit_first True
                    xalign 0.5
                    use eui_tag(L("mm_new_best"), fill="#f6e3b8", color="#6b4a12", icon="star")
            null height max(6, 14 - eui_line_extra(EUI_SIZE_SUBHEADING))
            use ell_memory_speech(game)
            # The cards above the board show the same numbers. At the largest text there is only room for them there.
            if not large:
                null height 10
                for _label, _value in (_rows[:2] if new_best else _rows):
                    use eui_result_row(_label, _value, 552)
        # They have their own names for the focus, and come before the cards: it goes here at the end of a board, and to the first card of the next.
        vbox:
            yalign 1.0
            xfill True
            spacing 14
            use eui_button(L("mm_again"), [Function(eui_memory_again), Return(("tick", None))], kind="primary", size="menu", xsize=552, default_focus=2, alt=eui_spoken(L("mm_done"), L("mm_new_best") if new_best else None, *[a + ": " + b for a, b in _rows[:2]]) + " " + L("mm_again"), button_id="memory_restart", focus_name="memory_again")
            use eui_button(L("mm_finish"), Return(("finish", None)), size="menu", xsize=552, button_id="minigame_back", focus_name="memory_finish")

## A result: what, and how much, over a hairline.
screen eui_result_row(label, value, xsize):
    vbox:
        xsize xsize
        fixed:
            xsize xsize
            yfit True
            text label style "eui_body_text" xmaximum int(xsize - 30 - eui_text_size(value, "eui_row_text")[0] * 1.12)
            text value style "eui_row_text" instance "extrabold" xalign 1.0
        null height max(0, 10 - eui_line_extra(EUI_SIZE_BODY))
        add eui_line(EUI_LINE) xysize (xsize, 2)
        null height 10

################################################################################
## The two screens over it
################################################################################

screen ell_memory_instructions():
    tag menu
    modal True
    default lesson_adj = ui.adjustment()
    key "game_menu" action Return()
    key pad_config.get_event("cancel") action Return()
    use eui_backdrop()
    use eui_lesson("ell_memory_instructions", L("mm_rules"), L("mm_rules_body"), eui_memory_help_cards(), lesson_adj, L("mm_to_cards"), Return(), "memory_instructions_back")

screen ell_memory_restart_confirm():
    modal True
    zorder 250
    key "game_menu" action Return(False)
    key pad_config.get_event("cancel") action Return(False)
    use eui_backdrop()
    use eui_game_prompt("?", L("mm_new_title"), L("mm_new_body"), [(L("mm_restart"), Return(True), "danger", "memory_restart_yes"), (L("mm_keep"), Return(False), "soft", "memory_restart_no")])
