## UI Pass 2, Phase C, Stage 3: the bedroom PC, after the concept pc and the owner's desktop designs
## (docs/ui_pass2/phase-C/concepts/pc.jpg, docs/ui_pass2/phase-C/supplied/pc-desktop-*.jpg).
##
## This replaces the screens of components/pc_desktop.rpy, which are kept there as ..._legacy. The state of the desktop
## (EllPCDesktop: which windows are open, small or in front, and where they are), the commands it takes, the wallpapers, the saved
## choice and what the apps lead to are unchanged, and so are the keys: Esc or the controller's B leaves, F1 is the pause menu,
## Ctrl + Tab brings the next window to the front.
##
## The picture of the desktop is the player's own wallpaper; the signs of the apps are drawn by tools/build_ui_kit_assets.py.

define eui_pc_keys = EuiScrollKeys("ell_world_pc", ["pc_people", "pc_walls"])

init -1 python:

    def eui_pc_sign(app, size):
        """The sign of an app (gui/ellrijord/derived/app_<name>.png)."""
        return Transform(eui_image("derived/app_" + app), xysize=(size, size), fit="contain")

    def eui_pc_name(app):
        return L("pc_app_" + app)

    def eui_pc_state(pc, app):
        """What the player hears about an app that is open: in front, open or minimised."""
        return L("pc_is_active") if pc.active == app else L("pc_is_small") if app in pc.minimised else L("pc_is_open") if app in pc.opened else None

    def eui_pc_paper(entry, part=""):
        """The name ("") or the words ("_body") of a wallpaper: from the language tables, or the entry's own for one added later."""
        key = "pc_wp_" + entry["id"] + part
        return L(key) if L(key) != key else eui_plain(entry["description" if part else "name"])

    def eui_pc_do(command, target=None):
        """What a control of the desktop returns to its label, which changes the desktop (a step to save and to roll back to)."""
        return Return(("pc", command, target))

    def eui_pc_choose(pc, npc):
        """Shows somebody's day. In a window that is behind another one, it also comes to the front."""
        return [SetField(pc, "person", npc)] + ([] if pc.active == "routine" else [eui_pc_do("open", "routine")])

    def eui_pc_first(pc):
        """Where the keyboard and the controller go on from when the desktop is shown again, which it is after every command:
        the first thing to do in the window that is in front."""
        if getattr(store, "_return", None) == ("pc", "apply", None):
            return "pc_apply_wallpaper"
        return dict(bulletin="pc_close_bulletin" if ell_world_bulletin_read else "world_pc_read", routine="pc_person_" + pc.person, journal="pc_close_journal",
                    minigames="pc_open_game_library", personalise="pc_wallpaper_" + pc.preview).get(pc.active, "world_pc_tab_bulletin")

    def eui_pc_adjustments():
        return dict((k, ui.adjustment()) for k in ("bulletin", "journal", "minigames", "personalise", "people", "routine"))

################################################################################
## Windows
##
## Arrow keys and the controller only go to the window that is in front, because what lies under it can't be seen: the controls
## of the others have keyboard_focus off. The mouse reaches every window; the bar and Ctrl + Tab bring any of them to the front.
################################################################################

screen eui_pc_window(pc, app, adj):
    $ _w, _h = ell_pc_window_size(app)
    $ _x, _y = pc.position(app)
    $ _front = pc.active == app
    $ _name = eui_pc_name(app)
    drag:
        id ("pc_window_" + app)
        drag_name app
        xpos _x
        ypos _y
        drag_handle (0, 0, _w - 142, 66)
        drag_offscreen (16, -16, 16, -16)
        droppable False
        dragged ell_pc_dragged
        clicked ell_pc_window_clicked
        fixed:
            xysize (_w, _h)
            # A window behind the front one is a little lighter; in high contrast it is not.
            at Transform(alpha=(1.0 if _front or eui_high_contrast() else 0.93))
            add eui_frame("shadow") xysize (_w, _h)
            # Takes the clicks on the window itself, so that nothing under it can be pressed.
            button:
                id ("pc_under_" + app)
                style "empty"
                ypos 66
                xysize (_w, _h - 66)
                action eui_pc_do("open", app)
                keyboard_focus False
                alt eui_pc_name(app)
            add eui_pc_sign(app, 42) pos (26, 13)
            text _name style "eui_row_text" size eui_fit_size(_name, "eui_row_text", 26, _w - 240) pos (84, 34) yanchor 0.5 yoffset eui_label_nudge(26)
            for _control, _sign, _cx in (("minimise", "minus", _w - 138), ("close", "close", _w - 74)):
                button:
                    id ("pc_" + _control + "_" + app)
                    style "eui_button_md"
                    pos (_cx, 10)
                    xysize (56, 46)
                    padding (0, 0)
                    action eui_pc_do(_control, app)
                    keyboard_focus _front
                    alt L("pc_" + _control).format(app=_name)
                    if _sign == "minus":
                        add eui_sign("minus", 22) align (0.5, 0.5)
                    else:
                        add eui_icon("close", 22) align (0.5, 0.5)
            # The line under the name is rose in the window that is in front.
            add eui_line(EUI_ROSE if _front else EUI_LINE_STRONG) pos (24, 66) xysize (_w - 48, 2 if _front else 1)
            fixed:
                pos (30, 84)
                xysize (_w - 48, _h - 84 - 24)
                if app == "bulletin":
                    use eui_pc_bulletin(adj["bulletin"], _front)
                elif app == "routine":
                    use eui_pc_routine(pc, adj, _front)
                elif app == "journal":
                    use eui_pc_journal(adj["journal"], _front)
                elif app == "minigames":
                    use eui_pc_minigames(adj["minigames"], _front)
                elif app == "personalise":
                    use eui_pc_personalise(pc, adj["personalise"], _front)

## Words that scroll when they need to, and under them what can be done.
screen eui_pc_bulletin(adj, front):
    side "c b":
        spacing 14
        use eui_details("ell_world_pc", "pc_view_bulletin", adj, keyboard=front):
            vbox:
                spacing max(8, 20 - eui_line_extra(EUI_SIZE_BODY))
                text L("pc_bl_title") style "eui_subheading_text"
                text L("pc_bl_body") style "eui_text"
                frame:
                    style "eui_card_frame"
                    background eui_frame("hint")
                    xfill True
                    vbox:
                        spacing max(0, 8 - eui_line_extra(EUI_SIZE_LEAD))
                        text L("pc_bl_hours") style "eui_lead_text"
                        text L("pc_bl_hours_body") style "eui_text"
        if ell_world_bulletin_read:
            hbox:
                spacing 12
                add eui_icon("check", 30) yalign 0.5
                text L("pc_bl_done") style "eui_label_text" color eui_color(EUI_GREEN_TEXT) yalign 0.5 yoffset eui_label_nudge(EUI_SIZE_LABEL)
        else:
            hbox:
                use eui_button(L("pc_bl_read"), eui_pc_do("bulletin"), kind="primary", size="lg", button_id="world_pc_read", keyboard=front)

screen eui_pc_routine(pc, adj, front):
    $ _npc = pc.person if pc.person in ELL_WORLD_SCHEDULES else list(ELL_WORLD_SCHEDULES)[0]
    $ _large = eui_world_large()
    $ _left = 400 if _large else 320
    side "l c":
        spacing 22
        use eui_list("pc_people", adj["people"], _left):
            vbox:
                spacing 8
                for _id in ELL_WORLD_SCHEDULES:
                    $ _name = eui_plain(ELL_WORLD_NPCS[_id]["name"])
                    button:
                        id ("pc_person_" + _id)
                        style "eui_card_button"
                        xysize (_left - 32, 66 if _large else 60)
                        padding (6, 0, 12, 0)
                        action eui_pc_choose(pc, _id)
                        keyboard_focus front
                        selected (_id == _npc)
                        alt _name
                        hbox:
                            spacing 14
                            yalign 0.5
                            add Transform(ELL_WORLD_NPCS[_id]["portrait"], xysize=(48, 48), fit="contain") yalign 0.5
                            text _name style "eui_card_button_text" size EUI_SIZE_LABEL yalign 0.5 yoffset eui_label_nudge(EUI_SIZE_LABEL)
        use eui_details("ell_world_pc", "pc_routine_scroll", adj["routine"], keyboard=front):
            vbox:
                xfill True
                spacing 12
                $ _title = L("pc_rt_title").format(name=eui_plain(ELL_WORLD_NPCS[_npc]["name"]))
                text _title style "eui_lead_text"
                text L("pc_rt_note") style "eui_muted_text"
                null height max(0, 12 - eui_line_extra(EUI_SIZE_SMALL))
                for _start, _end, _place in ELL_WORLD_SCHEDULES[_npc]:
                    vbox:
                        spacing 12 - eui_line_extra(EUI_SIZE_BODY)
                        hbox:
                            spacing 26
                            text (eui_world_time(_start) + "–" + eui_world_time(_end)) style "eui_row_text" min_width eui_text_size("00:00–00:00", "eui_row_text")[0]
                            text eui_world_place(_place) style "eui_text"
                        add eui_line() xsize 1.0 ysize 1

screen eui_pc_journal(adj, front):
    # What the journal says belongs to the story: it stays as it is written.
    use eui_details("ell_world_pc", "pc_view_journal", adj, keyboard=front):
        vbox:
            spacing max(10, 24 - eui_line_extra(EUI_SIZE_BODY))
            text L("pc_jr_title") style "eui_subheading_text"
            if mc_gender == "female" and day1_akari_dream_seen:
                text "Sunlight through branches. Someone humming. Hands that didn't look like mine." style "eui_text"
                text ("Mum suggested writing down the details before they fade." if day2_hana_dream_discussed else "Maybe I should ask Mum about that dream when we have a quiet moment.") style "eui_text"
            else:
                text "A new term. Familiar faces. Find a rhythm and make time for the people around me." style "eui_text"
            text "Tsuki's lost plushies are still out there. Keep an eye out in the rooms I visit." style "eui_text"

screen eui_pc_minigames(adj, front):
    side "c b":
        spacing 14
        use eui_details("ell_world_pc", "pc_view_minigames", adj, keyboard=front):
            vbox:
                spacing max(8, 18 - eui_line_extra(EUI_SIZE_BODY))
                text L("pc_mg_title") style "eui_subheading_text"
                text L("pc_mg_body") style "eui_text"
                for _id, _entry in ELL_MINIGAMES.items():
                    frame:
                        style "eui_card_frame"
                        background eui_frame("hint")
                        xfill True
                        vbox:
                            spacing max(0, 4 - eui_line_extra(EUI_SIZE_LEAD))
                            text eui_plain(_entry["title"]) style "eui_lead_text"
                            text eui_plain(_entry["description"]) style "eui_muted_text"
        hbox:
            use eui_button(L("pc_mg_open"), eui_pc_do("minigames"), kind="primary", size="lg", sensitive=ell_pc_app_available("minigames"), button_id="pc_open_game_library", keyboard=front)

screen eui_pc_personalise(pc, adj, front):
    $ _shown = ell_pc_wallpaper_entry(pc.preview) or ell_pc_applied_wallpaper()
    $ _applied = ell_pc_applied_wallpaper()
    $ _w = ell_pc_window_size("personalise")[0] - 48
    $ _tw = (_w - 14 - 16 - 2 * 16) // 3
    $ _large = eui_world_large()
    # At large text the button goes beside the words, and what the chosen card shows anyway is left out: so the cards are whole.
    $ _th = 200 if _large else int((_tw - 20) * 9 / 16.0)
    $ _room = _w - 12 - (22 + 420 if _large else 268 + 22)
    side "t c b":
        spacing 12
        vbox:
            spacing max(0, 4 - eui_line_extra(EUI_SIZE_SUBHEADING))
            text L("pc_wp_title") style "eui_subheading_text"
            if not _large:
                text L("pc_wp_body") style "eui_muted_text"
        use eui_list("pc_walls", adj):
            vbox:
                spacing 16
                for _row in range(0, len(ELL_PC_WALLPAPERS), 3):
                    hbox:
                        spacing 16
                        for _entry in ELL_PC_WALLPAPERS[_row:_row + 3]:
                            $ _free = ell_pc_wallpaper_unlocked(_entry)
                            $ _name = eui_pc_paper(_entry)
                            $ _state = L("wr_locked") if not _free else L("pc_wp_applied") if _entry["id"] == _applied["id"] else L("pc_wp_chosen") if pc.preview == _entry["id"] else None
                            button:
                                id ("pc_wallpaper_" + _entry["id"])
                                style "eui_card_button"
                                xsize _tw
                                padding (10, 10, 10, 8)
                                action eui_pc_do("select", _entry["id"])
                                keyboard_focus front
                                selected (pc.preview == _entry["id"])
                                sensitive _free
                                alt eui_spoken(_name, _state, None if _free else eui_plain(_entry.get("unlock_hint", "")))
                                vbox:
                                    spacing max(0, 6 - eui_line_extra(EUI_SIZE_LABEL))
                                    fixed:
                                        xysize (_tw - 20, _th + (6 if not eui_line_extra(EUI_SIZE_LABEL) else 10))
                                        add eui_picture_card(_entry["image"], (_tw - 20, _th), "cover")
                                        if not _free:
                                            add eui_icon("lock", 48) align (0.5, 0.5)
                                    text _name style "eui_card_button_text" size eui_fit_size(_name, "eui_card_button_text", EUI_SIZE_LABEL, _tw - 24) xalign 0.5
                                    text (_state or " ") style "eui_caption_text" xalign 0.5
        vbox:
            spacing 14
            add eui_line() xysize (_w - 12, 1)
            hbox:
                spacing 22
                if not _large:
                    add eui_picture_card(_shown["image"], (268, 151), "cover")
                vbox:
                    yalign 0.5
                    xsize _room
                    spacing max(0, 4 - eui_line_extra(EUI_SIZE_LEAD))
                    text eui_pc_paper(_shown) style "eui_lead_text"
                    text eui_pc_paper(_shown, "_body") style "eui_small_text"
                    text L("pc_wp_current" if pc.preview == _applied["id"] else "pc_wp_preview") style "eui_muted_text"
                    if not _large:
                        null height (8 + eui_line_extra(EUI_SIZE_SMALL))
                        use eui_pc_apply(_shown, front)
                if _large:
                    vbox:
                        yalign 0.5
                        use eui_pc_apply(_shown, front)

screen eui_pc_apply(entry, front):
    hbox:
        use eui_button(L("pc_wp_apply"), eui_pc_do("apply"), kind="primary", sensitive=ell_pc_wallpaper_unlocked(entry), button_id="pc_apply_wallpaper", keyboard=front)

################################################################################
## The desktop
################################################################################

screen ell_world_pc(initial_tab=None, desktop=None):
    modal True
    zorder 250
    tag world_pc
    default pc = ell_pc_session(desktop, initial_tab)
    default pc_adj = eui_pc_adjustments()
    key "game_menu" action Return("cancel")
    key pad_config.get_event("cancel") action Return("cancel")
    key "K_F1" action ShowMenu("showmenu")
    key "ctrl_K_TAB" action eui_pc_do("cycle")
    on "show" action Function(eui_focus_keys, eui_pc_first(pc))
    add Transform(ell_pc_applied_wallpaper()["image"], xysize=(1920, 1080), fit="cover")
    use eui_pc_apps(pc)
    draggroup:
        xysize (1920, ELL_PC_TASKBAR_Y)
        for _app in pc.visible:
            use eui_pc_window(pc, _app, pc_adj)
    # Last, and outside the area of the windows: a window never covers it.
    use eui_pc_taskbar(pc)
    add eui_pc_keys

## The apps on the desktop: a sign, and its name on a small label under it.
screen eui_pc_apps(pc):
    $ _large = eui_world_large()
    $ _size = 104 if _large else 118
    vbox:
        pos (30, 38)
        spacing (14 if _large else 18)
        for _app, _title in ELL_PC_APPS[:4]:
            $ _name = eui_pc_name(_app)
            $ _free = ell_pc_app_available(_app)
            button:
                id ("world_pc_minigames" if _app == "minigames" else "world_pc_tab_" + _app)
                style "empty"
                xsize (300 if _large else 190)
                action eui_pc_do("open", _app)
                selected (pc.active == _app)
                sensitive _free
                alt eui_spoken(_name, eui_pc_state(pc, _app), None if _free else L("pc_mg_later"))
                at eui_lift
                vbox:
                    xalign 0.5
                    spacing 8
                    frame:
                        style "eui_card_button"
                        xysize (_size, _size)
                        padding (0, 0)
                        xalign 0.5
                        add eui_pc_sign(_app, int(_size * 0.72)) align (0.5, 0.5)
                        if not _free:
                            add eui_icon("lock", 34) align (0.94, 0.94)
                    frame:
                        style "empty"
                        background eui_frame("plain")
                        padding (16, 5, 16, 6 - eui_line_extra(EUI_SIZE_CAPTION))
                        xalign 0.5
                        text _name style "eui_label_text" size (eui_fit_size(_name, "eui_label_text", EUI_SIZE_CAPTION, 262) if _large else eui_word_size(_name, "eui_label_text", EUI_SIZE_CAPTION, 150)) text_align 0.5 xalign 0.5 xmaximum (270 if _large else 154)

screen eui_pc_taskbar(pc):
    fixed:
        ypos ELL_PC_TASKBAR_Y
        xysize (1920, 96)
        frame:
            style "empty"
            background eui_frame("shadow")
            pos (6, 0)
            xysize (1908, 90)
        hbox:
            xpos 26
            yalign 0.47
            spacing 22
            use eui_pc_shut_down()
            add eui_line(EUI_LINE_STRONG) xysize (2, 56) yalign 0.5
        hbox:
            align (0.5, 0.47)
            spacing 16
            for _app, _title in ELL_PC_APPS:
                use eui_pc_task(pc, _app)
        hbox:
            xpos 1894
            xanchor 1.0
            yalign 0.47
            spacing 22
            add eui_line(EUI_LINE_STRONG) xysize (2, 56) yalign 0.5
            use eui_pc_clock()
            add eui_line(EUI_LINE_STRONG) xysize (2, 56) yalign 0.5
            vbox:
                yalign 0.5
                use eui_button(L("wr_menu"), ShowMenu("showmenu"), size="md", button_id="pc_menu")
    # The names of the signs in the bar, which have no label of their own.
    $ _tip = GetTooltip()
    if _tip:
        frame:
            style "empty"
            background eui_frame("plain")
            padding (22, 10, 22, 11)
            pos (960, ELL_PC_TASKBAR_Y - 12)
            anchor (0.5, 1.0)
            text _tip style "eui_label_text"

screen eui_pc_shut_down():
    button:
        id "world_pc_close"
        style "eui_row_button"
        xfill False
        # A fixed height: the largest text would make it taller than the bar.
        ysize (70 if eui_line_extra(EUI_SIZE_BODY) else 62)
        padding (16, 0, 22, 0)
        action Return("cancel")
        alt L("pc_shut_say")
        hbox:
            spacing 14
            yalign 0.5
            add eui_pc_sign("power", 40) yalign 0.5
            text L("pc_shut") style "eui_row_button_text" size EUI_SIZE_BODY yoffset eui_label_nudge(EUI_SIZE_BODY)

## An app in the bar. The line under it: rose and wide in front, short when it is open or minimised.
screen eui_pc_task(pc, app):
    $ _name = eui_pc_name(app)
    $ _free = ell_pc_app_available(app)
    button:
        id ("pc_taskbar_" + app)
        style "eui_card_button"
        xysize (70, 70)
        padding (0, 0)
        action eui_pc_do("open", app)
        selected (pc.active == app)
        sensitive _free
        tooltip _name
        alt eui_spoken(_name, eui_pc_state(pc, app), None if _free else L("pc_mg_later"))
        at eui_lift
        add eui_pc_sign(app, 48) align (0.5, 0.4) alpha (1.0 if _free else 0.45)
        if app in pc.opened:
            add eui_line(EUI_ROSE) align (0.5, 1.0) yoffset -5 xysize ((40, 5) if pc.active == app else (14, 5))

screen eui_pc_clock():
    hbox:
        spacing 16
        yalign 0.5
        add eui_icon("moon" if ell_time_of_day == "night" else "sun", 40) yalign 0.5
        vbox:
            yalign 0.5
            # Line spacing leaves its room under the last line.
            yoffset int(eui_line_extra(EUI_SIZE_CAPTION) / 2)
            spacing 0 - eui_line_extra(EUI_SIZE_BODY) - 4
            text ell_world_clock() id "pc_clock" style "eui_row_text" size eui_title_size(26) xalign 0.5
            text L("save_day").format(day=ell_day) style "eui_caption_text" size eui_title_size(EUI_SIZE_CAPTION) xalign 0.5
