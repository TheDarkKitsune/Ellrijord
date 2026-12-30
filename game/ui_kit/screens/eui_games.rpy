## Ellrijord UI kit (UI Pass 2, Phase C, Stage 4): the list of minigames, and what the minigames share.
##
##   ell_minigames_menu   every minigame the game has (ELL_MINIGAMES), each with what the player reached in it. Returns its id, or None
##   eui_games_page       the page of a minigame outside of play: Save and Menu beside the way back
##   eui_game_prompt      a question or a pause over the minigame, like the game's own prompts
##   eui_lesson           "How to play": Mini Tsuki, cards with words, one button
##
## Only minigames that can be played are listed: nothing is announced here.

# id: (title, words, picture). A minigame without an entry shows the title and description it has itself.
define EUI_GAMES = {"tsuki_memory": ("mg_memory", "mg_memory_body", "cards"), "forest_fishing": ("mg_fishing", "mg_fishing_body", "leaf")}

init python:

    def eui_game_state(minigame_id):
        """What the player reached in a minigame, from its own records."""
        if minigame_id == "tsuki_memory":
            open_now = [d[0] for d in ELL_MEMORY_DIFFICULTIES if ell_memory_can_play(d[0])]
            return L("mg_memory_state").format(count=len([d for d in open_now if ell_memory_best("tsuki_plushies", d)]), total=len(open_now))
        if minigame_id == "forest_fishing":
            return L("mg_fishing_state").format(count=len(ell_fishing_journal), total=len(ELL_FISHING_SPECIES))
        return None

    def eui_game_words(minigame_id):
        """(title, words, picture, state)"""
        title, words, art = EUI_GAMES.get(minigame_id, (None, None, "cards"))
        entry = ELL_MINIGAMES[minigame_id]
        return (L(title) if title else eui_plain(entry["title"]), L(words) if words else eui_plain(entry["description"]), art, eui_game_state(minigame_id))

    def eui_lesson_width(large, words):
        """The width of a lesson: more words get wider cards."""
        return 1760 if large else 1560 if words > 900 else 1360

screen eui_games_page(title, icon, back_label, back_action, back_id="minigame_back", scene=None):
    use eui_page(title, icon, back_label, back_action, back_id=back_id, scene=scene)
    hbox:
        pos (1853 - eui_pill_width(back_label, "md", 272) - 14, 47)
        xanchor 1.0
        spacing 14
        use eui_button(L("mg_save"), ShowMenu("save"), button_id="minigame_save")
        use eui_button(L("wr_menu"), ShowMenu("showmenu"), icon="gear", button_id="minigame_pause")

screen ell_minigames_menu():
    modal True
    zorder 250
    $ _large = eui_world_large()
    use eui_games_page(L("pc_app_minigames"), "cards", L("wr_back"), Return(None))
    hbox:
        pos (64, 156 if _large else 270)
        xmaximum 1792
        box_wrap True
        spacing 21
        box_wrap_spacing 21
        for _n, minigame_id in enumerate(ELL_MINIGAMES):
            use eui_game_card(minigame_id, _large, first=(_n == 0))

screen eui_game_card(minigame_id, large, first=False):
    $ _title, _words, _art, _state = eui_game_words(minigame_id)
    $ _open = ell_minigame_available(minigame_id)
    $ _h = 800 if large else 480
    $ _pic = (260 if large else 321, _h - 40)
    $ _w = 884 - 40 - _pic[0] - 33 - 20
    frame:
        style "eui_frame"
        background eui_frame("plain")
        xysize (884, _h)
        padding (20, 20)
        fixed:
            xysize _pic
            add eui_frame("round12", tint=eui_color(EUI_PINK_2 if _art == "cards" else "#d3eadd")) xysize _pic
            if _art == "cards":
                add Transform(ell_memory_art("tsuki_plushies", "back"), xysize=(110, 154)) align (0.5, 0.5) offset (-49, -28)
                fixed:
                    xysize (110, 154)
                    align (0.5, 0.5)
                    offset (47, 28)
                    add Transform(ell_memory_art("tsuki_plushies", "front"), xysize=(110, 154))
                    add Transform(ell_memory_art("tsuki_plushies", "illustration", "plush_02"), xysize=(110, 154))
            else:
                fixed:
                    xysize (214, 214)
                    align (0.5, 0.5)
                    add eui_circle(214, EUI_PAPER)
                    add eui_icon(_art, 104) align (0.5, 0.5)
        fixed:
            xpos (_pic[0] + 33)
            xysize (_w, _h - 40)
            vbox:
                ypos (4 if large else 34)
                xsize _w
                text _title style "eui_subheading_text" size eui_word_size(_title, "eui_subheading_text", EUI_SIZE_SUBHEADING, _w)
                null height max(4, 14 - eui_line_extra(EUI_SIZE_SUBHEADING))
                text _words style "eui_muted_text" size EUI_SIZE_BODY
            vbox:
                yalign 1.0
                yoffset -8
                xsize _w
                spacing 24
                if _state or not _open:
                    use eui_tag(L("wr_locked") if not _open else _state, icon=(None if _open else "lock"))
                use eui_button(L("mg_play"), Return(minigame_id), kind="primary", size="lg", xsize=min(_w, 420), sensitive=_open, default_focus=first, alt=eui_spoken(_title, _words, _state, L("mg_play")), button_id="minigame_" + minigame_id)

## A question, or a pause, over a minigame. answers: (label, action, kind, id); the first one has the focus.
## stack: one above the other, as in the pause menu; otherwise side by side when there is room.
screen eui_game_prompt(sign, title, words, answers, stack=False):
    $ _large = _preferences.font_size > 1.2
    $ _w = 1240 if _large else 928
    $ _in = _w - 2 * 62
    $ _size = "menu" if stack else "prompt"
    $ _wide = max(eui_pill_width(a[0], _size, 0) for a in answers)
    # The safe answer ("soft") has the focus. Of two, it stands on the right, as in every other question of the game.
    $ _safe = next((n for n, a in enumerate(answers) if a[2] == "soft"), 0)
    $ _stack = stack or len(answers) * _wide + (len(answers) - 1) * 40 > _in
    $ _btn = _in if stack else min(_in, _wide + 20) if _stack else max(_wide, (_in - 60) // 2)
    frame:
        background eui_frame("stitched_shadow")
        align (0.5, 0.5)
        xsize _w
        padding (62, (28 if _large else 42), 62, (32 if _large else 46))
        at eui_pop_in
        vbox:
            xfill True
            use eui_top_badge(sign, size=(64 if _large else 80))
            null height (4 if _large else 12)
            text title style "eui_title_text" size eui_word_size(title, "eui_title_text", eui_title_size(EUI_SIZE_TITLE), _in) xalign 0.5 text_align 0.5
            null height max(4, 14 - eui_line_extra(EUI_SIZE_TITLE))
            text words style "eui_muted_text" size EUI_SIZE_PROMPT xalign 0.5 text_align 0.5
            null height max(16, (30 if stack else 42) - eui_line_extra(EUI_SIZE_PROMPT))
            hbox:
                box_layout ("vertical" if _stack else "horizontal")
                xalign 0.5
                spacing (16 if _stack else _in - 2 * _btn if len(answers) == 2 else 40)
                for _n, (_label, _action, _kind, _id) in enumerate(answers):
                    use eui_button(_label, _action, kind=_kind, size=_size, xsize=_btn, default_focus=(_n == _safe), alt=(eui_spoken(title, words) + " " + _label if _n == _safe else _label), button_id=_id)

## cards: (icon, title, None, words), as in the reminders of free roam. adj is kept by the screen.
screen eui_lesson(owner, title, words, cards, adj, label, action, button_id):
    $ _large = eui_world_large()
    $ _w = eui_lesson_width(_large, sum(len(c[3]) for c in cards))
    frame:
        background eui_frame("stitched_shadow")
        align (0.5, 0.5)
        xsize _w
        padding (52, (20 if _large else 30), 52, (24 if _large else 34))
        at eui_pop_in
        vbox:
            xfill True
            if not _large:
                add Transform(ELL_WORLD_NPCS["tsuki"]["portrait"], xysize=(96, 97), fit="contain") xalign 0.5
                null height 8
            text title style "eui_title_text" size eui_fit_size(title, "eui_title_text", eui_title_size(EUI_SIZE_TITLE), _w - 110) xalign 0.5
            null height max(2, 8 - eui_line_extra(EUI_SIZE_TITLE))
            text words style "eui_muted_text" xalign 0.5 text_align 0.5
            null height max(10, 22 - eui_line_extra(EUI_SIZE_SMALL))
            if _large:
                use eui_details(owner, "lesson_view", adj, _w - 104, 640):
                    use eui_card_grid(cards, (_w - 104 - 26 - 14) // 2)
            else:
                use eui_card_grid(cards, (_w - 104 - 14) // 2)
            null height 24
            hbox:
                xalign 0.5
                use eui_button(label, action, kind="primary", size="lg", default_focus=True, alt=eui_spoken(title, words) + " " + label, button_id=button_id)
