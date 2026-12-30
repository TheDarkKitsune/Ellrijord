## Ellrijord UI kit (UI Pass 2, Phase C, Stage 4): fishing at Forest Lake.
##
##   ell_fishing_setup            returns "play" or None
##   ell_fishing_tutorial         the lesson before the first cast; returns True
##   ell_fishing_play             the lake; returns a result, or "restart". Help, pause, starting again and leaving lie over it
##   ell_fishing_results          returns "again" or "return"
##   ell_fishing_journal_screen   the Lakekeeper's Journal, also from free roam
##
## The rules are in minigames/fishing_model.rpy, and what a player keeps in minigames/fishing.rpy. The lake itself, and moving the
## hook with the mouse, the keyboard or a controller, is in minigames/fishing_displayable.rpy.
## Fish and rods keep the names the game gives them in every language, and so do the words about each fish.

define eui_fish_journal_keys = EuiScrollKeys("ell_fishing_journal_screen", ["fj_list"])

define EUI_FISH_RARITY = {"Common": "fs_common", "Uncommon": "fs_uncommon", "Rare": "fs_rare_one", "Epic": "fs_epic", "Legendary": "fs_legendary"}

# What the lake says (EllFishingModel.tell), and the words for it.
define EUI_FISH_NOTICES = {
    "Move your mouse down to lower the hook.": "fs_hint",
    "Your rod held firm!": "fs_n_firm",
    "The branch snagged your line!": "fs_n_snag",
    "Tangled in weeds. Keep reeling!": "fs_n_weeds",
    "Void magic! Controls reversed for four seconds.": "fs_n_void",
    "The deep water stirs... Keep a Moonfin on your hook.": "fs_n_stirs",
    "Offer a hooked Moonfin to the guardian of the deep.": "fs_n_offer",
    "The guardian slips back into the deep.": "fs_n_gone",
    "The Leviathan took the Moonfin! Reel it above the water!": "fs_n_took",
    "Ordinary bait cannot tempt the guardian. Find a Moonfin.": "fs_n_tempt",
    "Fresh bait!": "fs_n_fresh",
}
# The same with a name in front: what follows it, and the words.
define EUI_FISH_NAMED = [("! One bait lost.", "fs_n_bait"), ("! Your fish slipped away.", "fs_n_fish"), (" hooked! Raise it above the water.", "fs_n_hooked")]

init python:

    def eui_number(value):
        """A whole number with the interface language's thousands mark."""
        mark = {"de_de": ".", "es_es": ".", "pt_br": ".", "fr_fr": "\u202f"}.get(get_ui_lang(), ",")
        return "{:,}".format(value).replace(",", mark)

    def eui_fish_notice(text):
        """What the lake says, in the interface language. Fish keep their names; anything new is shown as the game says it."""
        if text in EUI_FISH_NOTICES:
            return L(EUI_FISH_NOTICES[text])
        for end, key in EUI_FISH_NAMED:
            if text.endswith(end):
                name = text[:-len(end)]
                hazard = next((h for h, spec in ELL_FISHING_HAZARDS.items() if spec["name"] == name), None)
                return L(key).format(name=L("fs_h_" + hazard) if hazard else eui_plain(name))
        return eui_plain(text)

    def eui_fish_scene(period=None):
        return "images/minigames/fishing/backgrounds/" + (period or ell_fishing_period()) + ".png"

    def eui_fish_collect():
        """Puts the fish the lake kept into the inventory, and says what happened: also when nothing fitted."""
        added = ell_fishing_deliver()
        left = sum(ell_fishing_pending.values())
        renpy.current_screen().scope["fs_told"] = " ".join(([L("fs_collected").format(count=added)] if added else []) + ([L("fs_full").format(count=left)] if left else []))
        if not left:
            eui_focus_keys("fishing_play")
        renpy.restart_interaction()

    def eui_fish_lesson():
        return [("pin", L("fs_l_hook"), None, L("fs_l_hook_body")), ("leaf", L("fs_l_land"), None, L("fs_l_land_body")),
                ("star", L("fs_l_goal"), None, L("fs_l_goal_body")), ("bubbles", L("fs_l_hazards"), None, L("fs_l_hazards_body")),
                ("moon", L("fs_l_secret"), None, L("fs_l_secret_body")), ("mug", L("fs_l_pause"), None, L("fs_l_pause_body"))]

    def eui_fish_over(lake, overlay):
        """Opens help, the pause or a question over the lake, which rests; None goes on fishing."""
        return [Function(lake.set_pause, overlay is not None), SetScreenVariable("overlay", overlay), Function(eui_fish_focus, overlay)]

    def eui_fish_focus(overlay):
        """The keyboard and the controller begin at the safe answer. On the lake no button has the focus: Enter must not press one."""
        if overlay is None:
            renpy.display.focus.clear_focus()
        else:
            renpy.set_focus("ell_fishing_play", "fishing_resume")

    def eui_fish_facts(result):
        """[(label, value)] of a finished session."""
        got = result["rewards"]
        rows = [(L("fs_landed"), result["caught"]), (L("fs_longest"), result["longest_streak"]), (L("fs_rare"), result["rare_caught"]), (L("fs_added"), got["inventory"])]
        if got.get("earlier"):
            rows.append((L("fs_earlier"), got["earlier"]))
        rows.append((L("fs_stored"), got["stored"]))
        if not result.get("new_best"):
            rows.append((L("mm_best"), result["personal_best"]))
        return [(label, eui_number(value)) for label, value in rows]

    def eui_fish_times(spec):
        return ", ".join(L("fs_" + t) for t in spec["times"])

################################################################################
## Before the first cast
################################################################################

screen ell_fishing_setup():
    modal True
    zorder 250
    default selected_rod = ell_fishing_rod
    default fs_told = ""
    default fs_adj = ui.adjustment()
    $ _large = eui_world_large()
    $ _period = ell_fishing_period()
    $ _h = 830 if _large else 660
    key "game_menu" action Return(None)
    key pad_config.get_event("cancel") action Return(None)
    add Transform(eui_fish_scene(_period), xysize=(1920, 1080))
    add EuiContrast(Solid("#1c142859"), Solid("#120c1ce0"))
    hbox:
        pos ((60, 40) if _large else (150, 90))
        spacing 30
        frame:
            style "empty"
            background eui_frame("shadow")
            xysize ((890 if _large else 780), _h)
            padding ((28, 16, 20, 20) if _large else (30, 22, 22, 24))
            # The button for the stored fish stays below the words, which scroll when large text needs it.
            $ _told = (150 if _large else 34) if fs_told else 0
            $ _low = (16 if ell_fishing_pending or fs_told else 0) + ((76 if _large else 50) if ell_fishing_pending else 0) + (10 + _told if fs_told else 0)
            use eui_details("ell_fishing_setup", "fs_view", fs_adj, None, _h - (36 if _large else 46) - _low):
                vbox:
                    xfill True
                    text L("place_forest_lake") style "eui_title_text" size eui_title_size(50)
                    null height max(2, 8 - eui_line_extra(50))
                    text L("fs_intro") style "eui_muted_text" size EUI_SIZE_BODY
                    null height max(4, 14 - eui_line_extra(EUI_SIZE_BODY))
                    add eui_line(EUI_LINE) xysize (1.0, 2)
                    null height 14
                    vbox:
                        spacing max(4, 14 - eui_line_extra(EUI_SIZE_BODY))
                        for _icon, _words in ((dict(day="sun", twilight="sparkle", night="moon")[_period], L("fs_at_" + _period)),
                                ("heart", L("fs_goal").format(fish=ELL_FISHING_CONFIG["target"], bait=ELL_FISHING_CONFIG["bait"])),
                                ("star", L("fs_best").format(score=eui_number(persistent.ell_fishing_best or 0))),
                                ("book", L("fs_species").format(count=len(ell_fishing_journal), total=len(ELL_FISHING_SPECIES)))):
                            hbox:
                                spacing 18
                                add eui_icon(_icon, 36) yoffset (6 if _large else 0)
                                text _words style "eui_body_text" xmaximum (770 if _large else 660)
                    null height 16
                    frame:
                        style "eui_hint_frame"
                        xfill True
                        padding (20, 14, 20, 16)
                        text L("fs_bag") style "eui_text" size EUI_SIZE_LABEL
            if _low:
                vbox:
                    yalign 1.0
                    spacing 10
                    if ell_fishing_pending:
                        $ _label = L("fs_collect").format(count=sum(ell_fishing_pending.values()))
                        # At the largest text as wide as the panel, so that it lies above the buttons and the direction keys find it.
                        use eui_button(_label, Function(eui_fish_collect), icon="leaf", xsize=(842 if _large else eui_button_width(_label, "md", 700, "leaf")), button_id="fishing_collect")
                    if fs_told:
                        text fs_told style "eui_accent_text" size EUI_SIZE_LABEL
        frame:
            style "empty"
            background eui_frame("shadow")
            xysize ((880 if _large else 810), _h)
            padding ((28, 16, 28, 20) if _large else (30, 24, 30, 24))
            vbox:
                xfill True
                text L("fs_rods") style "eui_heading_text" size eui_fit_size(L("fs_rods"), "eui_heading_text", eui_title_size(40), 740)
                null height max(4, 12 - eui_line_extra(40))
                vbox:
                    spacing 12
                    for rod_id, rod_spec in ELL_FISHING_RODS.items():
                        $ _own = rod_id in ell_fishing_rods
                        $ _on = selected_rod == rod_id
                        $ _words = L("fs_rod_" + rod_id) if _own else L("fs_rod_later")
                        button:
                            id ("fishing_rod_" + rod_id)
                            style "eui_card_button"
                            xfill True
                            yminimum (98 if _large else 78)
                            padding (24, 8)
                            action SetScreenVariable("selected_rod", rod_id)
                            selected _on
                            sensitive _own
                            alt eui_spoken(eui_plain(rod_spec["name"]), _words, L("pc_wp_chosen") if _on else None)
                            at eui_lift
                            side "l c r":
                                xfill True
                                yalign 0.5
                                spacing 20
                                fixed:
                                    xysize (32, 32)
                                    yalign 0.5
                                    if not _own:
                                        add eui_icon("lock", 30, alpha=0.6) align (0.5, 0.5)
                                    elif _on:
                                        add eui_icon("check", 32, "rose") align (0.5, 0.5)
                                text eui_plain(rod_spec["name"]) style "eui_card_button_text" instance "extrabold" yalign 0.5 yoffset eui_label_nudge(EUI_SIZE_BODY)
                                text _words style "eui_muted_text" text_align 1.0 yalign 0.5 yoffset eui_label_nudge(EUI_SIZE_SMALL) xmaximum int((880 if _large else 810) - 160 - eui_text_size(eui_plain(rod_spec["name"]), "eui_card_button_text")[0] * 1.15)
    hbox:
        xalign 0.5
        ypos (918 if _large else 800)
        spacing 26
        use eui_button(L("fs_cast"), [SetVariable("ell_fishing_rod", selected_rod), Return("play")], kind="primary", size="lg", default_focus=True, button_id="fishing_play")
        use eui_button(L("fs_journal"), Show("ell_fishing_journal_screen"), size="lg", icon="book", button_id="fishing_journal")
        use eui_button(L("fs_return"), Return(None), size="lg", icon="close", button_id="fishing_return")

screen ell_fishing_tutorial():
    modal True
    zorder 270
    default lesson_adj = ui.adjustment()
    key "game_menu" action Return(True)
    key pad_config.get_event("cancel") action Return(True)
    add Transform(eui_fish_scene(), xysize=(1920, 1080), blur=26)
    add EuiContrast(Solid("#1c142880"), Solid("#120c1ce0"))
    use eui_lesson("ell_fishing_tutorial", L("fs_lesson"), L("fs_lesson_body"), eui_fish_lesson(), lesson_adj, L("fs_l_go"), Return(True), "fishing_tutorial_start")

################################################################################
## The lake
################################################################################

screen ell_fishing_play(period, rod):
    modal True
    zorder 250
    default lake = EllFishingDisplayable(period, rod)
    default overlay = None
    default lesson_adj = ui.adjustment()
    add lake id "fishing_lake"
    use eui_fish_bar(lake, overlay is None)
    if overlay is None:
        use eui_fish_hint(lake)
        key "game_menu" action eui_fish_over(lake, "pause")
        key "K_SPACE" action eui_fish_over(lake, "pause")
        key pad_config.get_event("cancel") action eui_fish_over(lake, "pause")
    else:
        key "game_menu" action eui_fish_over(lake, None)
        key "K_SPACE" action eui_fish_over(lake, None)
        key pad_config.get_event("cancel") action eui_fish_over(lake, None)
        add EuiContrast(Solid("#1c1428b8"), Solid("#120c1ce0"))
        if overlay == "help":
            use eui_lesson("ell_fishing_play", L("fs_lesson"), L("fs_lesson_body"), eui_fish_lesson(), lesson_adj, L("fs_resume"), eui_fish_over(lake, None), "fishing_resume")
        elif overlay == "exit":
            use eui_game_prompt("?", L("fs_leave_title"), L("fs_leave_body"), [(L("fs_resume"), eui_fish_over(lake, None), "soft", "fishing_resume"), (L("fs_leave_yes"), Function(lake.leave), "normal", "fishing_exit_confirm")])
        elif overlay == "restart":
            use eui_game_prompt("!", L("fs_again_title"), L("fs_again_body"), [(L("fs_resume"), eui_fish_over(lake, None), "soft", "fishing_resume"), (L("fs_again_yes"), Return("restart"), "danger", "fishing_restart_confirm")])
        else:
            use eui_game_prompt("pause", L("fs_paused"), L("fs_paused_body"), [
                (L("fs_resume"), eui_fish_over(lake, None), "primary", "fishing_resume"),
                (L("mm_help"), eui_fish_over(lake, "help"), "normal", "fishing_pause_help"),
                (L("fs_start_again"), eui_fish_over(lake, "restart"), "normal", "fishing_restart"),
                (L("fs_to_shore"), eui_fish_over(lake, "exit"), "normal", "fishing_pause_exit")], stack=True)

## The bar at the top. Its values come from the session; the lake has the screen drawn again when one of them changes.
screen eui_fish_bar(lake, tools):
    $ m = lake.model
    $ _large = eui_world_large()
    $ _h = 134 if _large else 104
    $ _rod = L("fs_" + m.period) + " · " + eui_plain(ELL_FISHING_RODS[m.rod_id]["name"])
    frame:
        style "eui_frame"
        background eui_frame("plain")
        pos (28, 20)
        xysize (1864, _h)
        padding (26, 0)
        hbox:
            yalign 0.5
            yoffset (eui_line_extra(EUI_SIZE_BODY) // 2)
            spacing (28 if _large else 52)
            vbox:
                xminimum (300 if _large else 380)
                spacing (-4 - eui_line_extra(EUI_SIZE_LEAD))
                text L("place_forest_lake") style "eui_lead_text" size eui_fit_size(L("place_forest_lake"), "eui_lead_text", EUI_SIZE_LEAD, 380)
                text _rod style "eui_caption_text" size eui_fit_size(_rod, "eui_caption_text", EUI_SIZE_CAPTION, 380)
            for _label, _value, _room, _hearts in ((L("fs_catch"), "{} / {}".format(m.caught, m.config["target"]), "30 / 30", 0),
                    (L("fs_bait"), "{} / {}".format(m.bait, m.config["max_bait"]), "5 / 5", 1 if _large else m.bait),
                    (L("fs_score"), eui_number(m.score), "88,888", 0), (L("fs_streak"), "{} · ×{}".format(m.streak, m.multiplier), "30 · ×5", 0)):
                vbox:
                    # As wide as the longest value: the others stay where they are while it grows.
                    xminimum int(max(eui_text_size(_room, "eui_row_text")[0] * 1.12 + (0 if _label != L("fs_bait") else 40 if _large else 158), eui_text_size(_label, "eui_caption_text")[0]))
                    spacing (-4 - eui_line_extra(EUI_SIZE_CAPTION))
                    text _label style "eui_caption_text"
                    hbox:
                        spacing 5
                        for _i in range(_hearts):
                            add eui_icon("heart", 26) yalign 0.5 yoffset -eui_label_nudge(EUI_SIZE_BODY)
                        text _value style "eui_row_text" instance "extrabold"
    if tools:
        hbox:
            pos (1870, 20 + _h // 2)
            anchor (1.0, 0.5)
            spacing 14
            if _large:
                use eui_button(L("fs_pause"), eui_fish_over(lake, "pause"), button_id="fishing_pause")
                use eui_button(L("fs_help"), eui_fish_over(lake, "help"), button_id="fishing_help")
            else:
                use eui_world_button(L("fs_pause"), "mug", eui_fish_over(lake, "pause"), "fishing_pause", L("st_kn_space"))
                use eui_button(L("fs_help"), eui_fish_over(lake, "help"), icon="note", button_id="fishing_help")
            use eui_button(L("mm_leave"), eui_fish_over(lake, "exit"), button_id="fishing_exit")

## What to do, or what just happened.
screen eui_fish_hint(lake):
    $ m = lake.model
    $ _words = eui_fish_notice(m.notice) if m.notice_time else L("fs_hint")
    $ _left = lake.listening()
    if _left is not None:
        fixed:
            pos (960, 168)
            xanchor 0.5
            fit_first True
            use eui_tag(L("fs_listening").format(count=_left), icon="moon")
    frame:
        style "empty"
        background eui_frame("ctl_normal")
        align (0.5, 1.0)
        yoffset -24
        padding (30, 10, 30, 12)
        text _words style "eui_label_text" instance "extrabold" text_align 0.5 xmaximum 1700 yoffset eui_label_nudge(EUI_SIZE_LABEL)

################################################################################
## Afterwards
################################################################################

screen ell_fishing_results(result):
    modal True
    zorder 250
    default fr_facts = ui.adjustment()
    default fr_fish = ui.adjustment()
    $ _large = eui_world_large()
    $ _h = 830 if _large else 660
    $ _ends = dict(target="fs_end_target", no_bait="fs_end_bait")
    $ _why = L(_ends.get(result["reason"], "fs_end_shore"))
    $ _score = eui_number(result["score"])
    key "game_menu" action Return("return")
    key pad_config.get_event("cancel") action Return("return")
    add Transform(eui_fish_scene(result.get("period")), xysize=(1920, 1080), blur=26)
    add EuiContrast(Solid("#1c142880"), Solid("#120c1ce0"))
    hbox:
        pos ((60, 40) if _large else (150, 90))
        spacing 30
        frame:
            style "empty"
            background eui_frame("shadow")
            xysize ((890 if _large else 780), _h)
            padding ((28, 16, 20, 20) if _large else (30, 24, 22, 24))
            use eui_details("ell_fishing_results", "fr_view", fr_facts):
                vbox:
                    xfill True
                    text L("fs_result") style "eui_heading_text" size eui_title_size(40)
                    null height max(0, 4 - eui_line_extra(40))
                    text _why style "eui_muted_text"
                    hbox:
                        spacing 18
                        text _score style "eui_display_text" size eui_title_size(80) color eui_color(EUI_ACCENT_TEXT)
                        text L("fs_points") style "eui_muted_text" size EUI_SIZE_BODY yalign 0.5 yoffset eui_label_nudge(EUI_SIZE_BODY)
                        if result.get("new_best"):
                            fixed:
                                fit_first True
                                yalign 0.5
                                use eui_tag(L("mm_new_best"), fill="#f6e3b8", color="#6b4a12", icon="star")
                    null height max(2, 6 - eui_line_extra(80))
                    for _label, _value in eui_fish_facts(result):
                        use eui_result_row(_label, _value, 820 if _large else 706)
        frame:
            style "empty"
            background eui_frame("shadow")
            xysize ((880 if _large else 810), _h)
            padding ((28, 16, 20, 20) if _large else (30, 24, 22, 24))
            vbox:
                text L("fs_basket") style "eui_heading_text" size eui_title_size(40)
                null height max(4, 12 - eui_line_extra(40))
                use eui_details("ell_fishing_results", "fr_basket", fr_fish, None, None):
                    vbox:
                        spacing 14
                        xfill True
                        for fish_id, count in result["catches"].items():
                            $ _spec = ELL_FISHING_SPECIES[fish_id]
                            frame:
                                style "eui_card_frame"
                                xfill True
                                yminimum 114
                                padding (24, 10)
                                side "l c r":
                                    xfill True
                                    yalign 0.5
                                    spacing 26
                                    add Transform(_spec["art"], xysize=(140, 90), fit="contain") yalign 0.5
                                    vbox:
                                        yalign 0.5
                                        yoffset (eui_line_extra(EUI_SIZE_SMALL) // 2)
                                        spacing (-eui_line_extra(EUI_SIZE_BODY))
                                        text eui_plain(_spec["name"]) style "eui_row_text" instance "extrabold"
                                        text L(EUI_FISH_RARITY[_spec["rarity"]]) style "eui_muted_text"
                                    hbox:
                                        yalign 0.5
                                        spacing 14
                                        use eui_tag("× {}".format(count))
                                        if _spec["name"] in result["rewards"]["discoveries"]:
                                            use eui_tag(L("fs_new"), fill="#f6e3b8", color="#6b4a12")
                        if not result["catches"]:
                            text L("fs_empty") style "eui_muted_text" size EUI_SIZE_BODY
    hbox:
        xalign 0.5
        ypos (918 if _large else 800)
        spacing 26
        use eui_button(L("mm_again"), Return("again"), kind="primary", size="lg", default_focus=True, alt=eui_spoken(L("fs_result"), _why, _score + " " + L("fs_points"), L("mm_new_best") if result.get("new_best") else None) + " " + L("mm_again"), button_id="fishing_again")
        use eui_button(L("fs_journal"), Show("ell_fishing_journal_screen"), size="lg", icon="book", button_id="fishing_results_journal")
        use eui_button(L("fs_return"), Return("return"), size="lg", icon="close", button_id="fishing_results_return")

################################################################################
## The Lakekeeper's Journal
################################################################################

screen ell_fishing_journal_screen():
    modal True
    zorder 290
    default selected = "goldenfin"
    default fj_adj = ui.adjustment()
    default fj_words = ui.adjustment()
    $ _large = eui_world_large()
    use eui_page(L("fs_j_title"), "journal", L("fs_j_close"), Hide("ell_fishing_journal_screen"), back_id="fishing_journal_close", scene=eui_fish_scene(), back_kind="primary")
    fixed:
        pos (131, 156)
        xysize (1658, 880)
        use eui_journal(1658, 880)
        vbox:
            pos (34, 24)
            xsize 756
            text L("fs_j_species") style "eui_heading_text" size eui_title_size(40)
            null height max(0, 4 - eui_line_extra(40))
            text L("mg_fishing_state").format(count=len(ell_fishing_journal), total=len(ELL_FISHING_SPECIES)) style "eui_muted_text"
            null height max(4, 12 - eui_line_extra(EUI_SIZE_SMALL))
            use eui_list("fj_list", fj_adj, 756, 880 - 24 - 34 - (150 if _large else 100)):
                vbox:
                    spacing 14
                    $ _fish = list(ELL_FISHING_SPECIES.items())
                    for _n in range(0, len(_fish), 2):
                        hbox:
                            spacing 14
                            for fish_id, spec in _fish[_n:_n + 2]:
                                use eui_fish_entry(fish_id, spec, fish_id in ell_fishing_journal, selected == fish_id, _large)
        fixed:
            pos (872, 24)
            xysize (752, 822)
            use eui_details("ell_fishing_journal_screen", "fj_view", fj_words):
                use eui_fish_page(ELL_FISHING_SPECIES[selected], ell_fishing_journal.get(selected))
    add eui_fish_journal_keys

screen eui_fish_entry(fish_id, spec, known, chosen, large):
    $ _name = eui_plain(spec["name"]) if known else L("gl_undiscovered")
    button:
        id ("fishing_entry_" + fish_id)
        style "eui_card_button"
        xysize (352, 190 if large else 164)
        padding (12, 10)
        action [SetScreenVariable("selected", fish_id), Function(renpy.current_screen().scope["fj_words"].change, 0)]
        selected chosen
        default_focus chosen
        alt _name
        at eui_lift
        vbox:
            align (0.5, 0.5)
            spacing max(0, 8 - eui_line_extra(EUI_SIZE_LABEL))
            if known:
                add Transform(spec["art"], xysize=(150, 86), fit="contain") xalign 0.5
            else:
                fixed:
                    xysize (150, 86)
                    xalign 0.5
                    add eui_icon("lock", 40) align (0.5, 0.5)
            text _name style ("eui_label_text" if known else "eui_muted_text") size eui_fit_size(_name, "eui_label_text", EUI_SIZE_LABEL, 320) xalign 0.5

screen eui_fish_page(spec, entry):
    vbox:
        xfill True
        # A fish nobody has caught yet is only a shape.
        fixed:
            xysize (720, 260)
            if entry:
                add Transform(spec["art"], xysize=(440, 248), fit="contain") align (0.5, 0.5)
            else:
                add Transform(spec["silhouette"], xysize=(440, 248), fit="contain") align (0.5, 0.5)
        null height 8
        if entry:
            hbox:
                spacing 18
                box_wrap True
                text eui_plain(spec["name"]) style "eui_heading_text" size eui_title_size(40)
                fixed:
                    fit_first True
                    yalign 0.5
                    use eui_tag(L(EUI_FISH_RARITY[spec["rarity"]]))
            null height max(4, 12 - eui_line_extra(40))
            text eui_plain(spec["description"]) style "eui_body_text"
            null height max(6, 14 - eui_line_extra(EUI_SIZE_BODY))
            add eui_line(EUI_LINE) xysize (720, 2)
            null height 12
            for _label, _value in ((L("fs_j_caught"), eui_number(entry["count"])), (L("fs_j_waters"), ", ".join(L("place_" + k) for k in spec["locations"])),
                    (L("fs_j_when"), eui_fish_times(spec)), (L("fs_j_first"), L("save_day").format(day=entry["first_day"]) + " ({})".format(entry["first_discovery"]))):
                text _label + ("\u00a0: " if get_ui_lang() == "fr_fr" else ": ") + "{instance=extrabold}" + _value + "{/instance}" style "eui_body_text"
                null height max(4, 12 - eui_line_extra(EUI_SIZE_BODY))
        else:
            text L("fs_j_none") style "eui_heading_text" size eui_title_size(40) xalign 0.5 text_align 0.5
            null height max(4, 12 - eui_line_extra(40))
            text L("fs_j_none_body") style "eui_muted_text" size EUI_SIZE_BODY xalign 0.5 text_align 0.5 xmaximum 600
