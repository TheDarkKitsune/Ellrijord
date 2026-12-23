## Ellrijord UI kit (UI Pass 2, Phase C, C4): achievements, the list and the card that says one was earned.
##
## After the board "awards" and the concept "popup_quest". Players see the achievements of EUI_ACHIEVEMENTS. The 25 others in
## game/achievements.rpy are samples; they keep their definitions, ids and stored values, and a developer build still lists them.
##
## HOW TO SHOW A NEW ACHIEVEMENT (for the owner): define it in game/achievements.rpy and add its id to EUI_ACHIEVEMENTS.
## The board has bronze, silver and gold medals. No achievement has a medal yet, so none is shown.

define EUI_ACHIEVEMENTS = ["ell_fishing_first", "ell_fishing_full", "ell_fishing_legend", "picture_frame_hunter_25"]
# What it takes isn't decided yet, so it isn't counted and isn't shown as something to earn.
define EUI_ACHIEVEMENTS_LATER = ["platinum_achievement"]

define eui_ach_keys = EuiScrollKeys("achievement_gallery", ["ac_list"])

init -2 python:

    def eui_achievements(show="all"):
        """[(achievement, state)] with state "unlocked", "locked" or "later"; what is unlocked comes first, the newest at the top."""
        known = Achievement.achievement_dict
        rv = [(known[i], "unlocked" if known[i].has() else "locked") for i in EUI_ACHIEVEMENTS if i in known]
        rv += [(known[i], "unlocked" if known[i].has() else "later") for i in EUI_ACHIEVEMENTS_LATER if i in known]
        rv.sort(key=lambda p: (0, -(p[0]._timestamp or 0)) if p[1] == "unlocked" else (1 if p[1] == "locked" else 2, 0))
        return [p for p in rv if show == "all" or p[1] == show]

    def eui_achievement_count():
        """(unlocked, all that can be unlocked)"""
        found = eui_achievements()
        return sum(1 for a, s in found if s == "unlocked"), sum(1 for a, s in found if s != "later")

    def eui_achievement_date(a):
        try:
            return a.get_timestamp("%d/%m/%Y")
        except (TypeError, ValueError, OSError):
            return ""       # unlocked before the game wrote down when

    def eui_achievement_words(a, state):
        """(name, description)"""
        name = L("ach_hidden") if a.hide_name is True and state != "unlocked" else a.name
        if state == "later":
            return name, L("ach_later_body")
        return name, L("ach_hidden_body") if a.hide_description is True and state != "unlocked" else a.description

    def eui_achievement_bar(a, state):
        """(progress, all) when there is something to count."""
        return (min(a.stat_progress, a.stat_max), a.stat_max) if state == "locked" and a.stat_max and a.show_progress_bar else None

screen eui_achievement_picture(a, state, size):
    fixed:
        xysize (size, size)
        add eui_circle(size, "#f6e5bc" if state == "unlocked" else EUI_PAPER_2)
        if state == "unlocked" and a.unlocked_image:
            add Transform(a.unlocked_image, xysize=(int(size * 0.66), int(size * 0.66)), fit="contain") align (0.5, 0.5)
        elif state == "later":
            add eui_icon("moon", int(size * 0.5)) align (0.5, 0.5)
        else:
            add eui_icon("lock", int(size * 0.5), alpha=0.8) align (0.5, 0.5)

screen achievement_gallery():
    tag menu
    modal True

    default ac_show = "all"
    default ac_id = None
    default ac_adj = ui.adjustment()
    default ac_words = ui.adjustment()
    $ ac_back = eui_extras_back()
    $ ac_large = eui_settings_large()
    $ ac_items = eui_achievements(ac_show)
    $ ac_now = next((p for p in ac_items if p[0].id == ac_id), ac_items[0] if ac_items else None)
    $ ac_have, ac_all = eui_achievement_count()

    use eui_page(L("ex_ach"), "ribbon", ac_back[0], ac_back[1], back_id="ac_back")

    frame:
        style "eui_frame"
        pos (65, 155)
        xysize (690, 860)
        padding (30, 28, 24, 24)
        side "t c b":
            spacing 20
            vbox:
                spacing 14
                text L("ach_title") style "eui_heading_text" size eui_word_size(L("ach_title"), "eui_heading_text", eui_title_size(40), 630) xmaximum 630
                text L("ach_count").format(count=ac_have, total=ac_all) style "eui_body_text"
                use eui_progress(ac_have, ac_all, xsize=630, ysize=14)
                add eui_line() xysize (630, 1)
            # What is chosen in the list. The board's medals would be here.
            use eui_details("achievement_gallery", "ac_words", ac_words):
                vbox:
                    xsize 620
                    spacing 12
                    if ac_now:
                        $ ac_name, ac_text = eui_achievement_words(*ac_now)
                        $ ac_bar = eui_achievement_bar(*ac_now)
                        fixed:
                            xysize (170, 170)
                            use eui_achievement_picture(ac_now[0], ac_now[1], 170)
                        text eui_plain(ac_name) style "eui_subheading_text" size eui_title_size(EUI_SIZE_SUBHEADING)
                        hbox:
                            spacing 12
                            if ac_now[1] == "unlocked":
                                use eui_tag(L("ach_unlocked"), "#dcefe5", "#2c6a4c", "check")
                            elif ac_now[1] == "later":
                                use eui_tag(L("coll_later"))
                            else:
                                use eui_tag(L("ach_locked"), EUI_PAPER_2, EUI_COCOA, "lock")
                        text eui_plain(ac_text) style "eui_body_text"
                        if ac_bar:
                            use eui_progress(ac_bar[0], ac_bar[1], xsize=560)
                            text L("coll_of").format(count=ac_bar[0], total=ac_bar[1]) style "eui_accent_text"
                        if ac_now[1] == "unlocked" and eui_achievement_date(ac_now[0]):
                            text L("ach_date").format(date=eui_achievement_date(ac_now[0])) style "eui_muted_text"
            if config.developer:
                # Never in a game players get.
                use eui_button("Developer: all %d definitions" % Achievement.num_total(), ShowMenu("achievement_gallery_legacy"), size="sm", button_id="ac_dev")
            else:
                null

    frame:
        style "eui_frame"
        pos (778, 155)
        xysize (1075, 860)
        padding (20, 24, 12, 18)
        side "t c":
            spacing 12
            vbox:
                xpos 8
                spacing 14
                use eui_filters([(L("gl_show_" + s), [SetScreenVariable("ac_show", s), Function(ac_adj.change, 0)], ac_show == s) for s in ("all", "unlocked", "locked")], 1000, "ac_show")
            use eui_list("ac_list", ac_adj):
                vbox:
                    spacing 10
                    if not ac_items:
                        null height 60
                        fixed:
                            xysize (1010, 300)
                            vbox:
                                align (0.5, 0.0)
                                use eui_empty_state("ribbon", L("ach_none_" + ac_show), None, xsize=800)
                    for _a, _state in ac_items:
                        $ _name, _text = eui_achievement_words(_a, _state)
                        $ _bar = eui_achievement_bar(_a, _state)
                        $ _right = {"unlocked": eui_achievement_date(_a) or L("ach_unlocked"), "later": L("coll_later")}.get(_state) or ("%d / %d" % _bar if _bar else L("ach_locked"))
                        button:
                            style "eui_row_button"
                            id ("ac_" + _a.id)
                            xsize 1015
                            yminimum 124
                            padding (24, 12)
                            action [SetScreenVariable("ac_id", _a.id), Function(ac_words.change, 0)]
                            selected _a is ac_now[0]
                            default_focus _a is ac_now[0]
                            alt eui_spoken(_name, _text, L("ach_unlocked") if _state == "unlocked" else None, _right)
                            side "l c r":
                                spacing 20
                                xfill True
                                yalign 0.5
                                fixed:
                                    xysize (84, 84)
                                    yalign 0.5
                                    use eui_achievement_picture(_a, _state, 84)
                                vbox:
                                    yalign 0.5
                                    yoffset eui_label_nudge(EUI_SIZE_SMALL)
                                    spacing 2 - eui_line_extra(EUI_SIZE_BODY)
                                    text eui_plain(_name) style "eui_row_button_text"
                                    if not ac_large:
                                        text eui_plain(_text) style "eui_muted_text"
                                hbox:
                                    yalign 0.5
                                    spacing 8
                                    if _state == "unlocked":
                                        add eui_icon("check_rose", 24) yalign 0.5
                                    text _right style "eui_accent_text" size EUI_SIZE_CAPTION yalign 0.5 yoffset eui_label_nudge(EUI_SIZE_CAPTION)
    add eui_ach_keys

################################################################################
## An achievement was earned
################################################################################

transform eui_achievement_in():
    on show:
        alpha 0.0 xoffset (0 if eui_reduced_motion() else -420)
        easein eui_motion(0.45) alpha 1.0 xoffset 0
    on hide, replaced:
        easeout eui_motion(0.3) alpha 0.0 xoffset (0 if eui_reduced_motion() else -420)

## Called by the achievements themselves (achievement_backend.rpy). num: how many are on the screen above it.
screen achievement_popup(a, tag, num):
    zorder 190
    fixed:
        pos (48, 41 + num * (150 if eui_settings_large() else 96))
        fit_first True
        at eui_achievement_in()
        use eui_notice_card(L("ach_popup") + ": " + eui_plain(a.name), sign="star", item=("ach_popup", a.name, None), seconds=5.0)
    # The time may change, the action must not: it frees the place for the next one.
    timer 5.0 action [Hide("achievement_popup"), Show("finish_animating_achievement", num=num, _tag=tag + "1")]
