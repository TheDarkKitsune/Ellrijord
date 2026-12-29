# Desktop-only presentation and window state. Actual activities stay in script.
# UI Pass 2 Phase C, Stage 3: the game shows the new desktop, in ui_kit/screens/eui_pc.rpy. The state and the commands here are
# in use; the screens and styles below them are the old look, kept until Stage 5 decides about old screens.
default persistent.ell_pc_wallpaper = "moonlight"

init -3 python:
    ELL_PC_ART = "gui/pc/"
    ELL_PC_TASKBAR_Y = 984
    ELL_PC_APPS = (
        ("bulletin", "School Bulletin"),
        ("routine", "Daily Routines"),
        ("journal", "Journal"),
        ("minigames", "Minigames"),
        ("personalise", "Personalise"),
    )
    # Append entries here. An optional unlock is a side-effect-free callable;
    # locked entries remain visible in the picker with their unlock_hint.
    ELL_PC_WALLPAPERS = (
        dict(id="daylight", name="Daylight", image="gui/pc/wallpapers/daylight.png", description="A little sunlight, a quiet lake, a fresh beginning."),
        dict(id="twilight", name="Twilight", image="gui/pc/wallpapers/twilight.png", description="The last warm light, before the stars come out."),
        dict(id="moonlight", name="Moonlight", image="gui/pc/wallpapers/moonlight.png", description="Moonlit water and a moment of stillness."),
    )

    def ell_pc_wallpaper_entry(wallpaper_id):
        return next((entry for entry in ELL_PC_WALLPAPERS if entry["id"] == wallpaper_id), None)

    def ell_pc_wallpaper_unlocked(entry):
        return bool(entry and (entry.get("unlock") is None or entry["unlock"]()))

    def ell_pc_applied_wallpaper():
        entry = ell_pc_wallpaper_entry(persistent.ell_pc_wallpaper)
        if ell_pc_wallpaper_unlocked(entry):
            return entry
        return next(entry for entry in ELL_PC_WALLPAPERS if ell_pc_wallpaper_unlocked(entry))

    def ell_pc_icon(app):
        return ELL_PC_ART + "icons/" + app + ".svg"

    def ell_pc_app_available(app):
        return app != "minigames" or (ell_day >= 2 and not ell_world_tutorial_active)

    def ell_pc_window_size(app):
        # Larger text gets larger windows (UI Pass 2, Stage 3). The usual size is as it was.
        if _preferences.font_size > 1.2:
            return (1500, 880)
        return (1080, 750 if app == "personalise" else 700)

    def ell_pc_clamp(app, x, y):
        width, height = ell_pc_window_size(app)
        return (max(16, min(int(x), 1920 - width - 16)), max(16, min(int(y), ELL_PC_TASKBAR_Y - height - 16)))

    class EllPCDesktop(renpy.python.RevertableObject):
        # Whose day the routines show. On the class, so that a desktop from an older save has it too.
        person = "hana"

        def __init__(self, initial_app=None):
            self.opened = ()
            self.minimised = ()
            self.positions = {}
            self.preview = ell_pc_applied_wallpaper()["id"]
            if initial_app in dict(ELL_PC_APPS):
                self.open(initial_app)

        @property
        def visible(self):
            return tuple(app for app in self.opened if app not in self.minimised)

        @property
        def active(self):
            return self.visible[-1] if self.visible else None

        def open(self, app):
            if app not in dict(ELL_PC_APPS) or not ell_pc_app_available(app):
                return
            if app == "personalise" and app not in self.opened:
                self.preview = ell_pc_applied_wallpaper()["id"]
            self.opened = tuple(a for a in self.opened if a != app) + (app,)
            self.minimised = tuple(a for a in self.minimised if a != app)

        def close(self, app):
            self.opened = tuple(a for a in self.opened if a != app)
            self.minimised = tuple(a for a in self.minimised if a != app)

        def minimise(self, app):
            if app in self.opened and app not in self.minimised:
                self.minimised += (app,)

        def position(self, app):
            index = tuple(a for a, title in ELL_PC_APPS).index(app)
            return ell_pc_clamp(app, *self.positions.get(app, (380 + index * 90, 104 + index * 28)))

        def move(self, app, x, y):
            self.positions = dict(self.positions, **{app: ell_pc_clamp(app, x, y)})
            self.open(app)

    def ell_pc_session(desktop=None, legacy_tab=None):
        # Old saves may resume at the call screen with no new label parameter.
        return desktop if isinstance(desktop, EllPCDesktop) else EllPCDesktop(legacy_tab)

    def ell_pc_command(desktop, event):
        """Called only by the label, giving each change a save/rollback boundary."""
        if not isinstance(event, tuple) or len(event) != 3 or event[0] != "pc":
            return None
        command, target = event[1:]
        if command == "open":
            desktop.open(target)
        elif command == "close":
            desktop.close(target)
        elif command == "minimise":
            desktop.minimise(target)
        elif command == "move":
            desktop.move(*target)
        elif command == "cycle" and desktop.visible:
            desktop.open(desktop.visible[0])
        elif command == "select":
            if ell_pc_wallpaper_unlocked(ell_pc_wallpaper_entry(target)):
                desktop.open("personalise")
                desktop.preview = target
        elif command == "apply":
            if ell_pc_wallpaper_unlocked(ell_pc_wallpaper_entry(desktop.preview)):
                persistent.ell_pc_wallpaper = desktop.preview
                renpy.save_persistent()
                desktop.open("personalise")
        elif command == "bulletin" and "bulletin" in desktop.visible:
            desktop.open("bulletin")
            return "bulletin"
        elif command == "minigames" and ell_pc_app_available("minigames"):
            desktop.open("minigames")
            return "minigames"
        return None

    def ell_pc_dragged(drags, drop):
        drag = drags[0]
        return ("pc", "move", (drag.drag_name, drag.x, drag.y))

    def ell_pc_window_clicked(drag):
        return ("pc", "open", drag.drag_name)


style ell_pc_text is text:
    font "DejaVuSans.ttf"
    size 23
    color "#f8eddf"
    outlines []

style ell_pc_heading is ell_pc_text:
    font "fonts/cinzel/Cinzel-Bold.otf"
    size 32
    color "#ffe6b5"

style ell_pc_caption is ell_pc_text:
    size 19
    color "#cab6da"

style ell_pc_button_text is ell_pc_text:
    size 22
    hover_color "#ffffff"
    insensitive_color "#9c90a6"

style ell_pc_shortcut_text is ell_pc_text:
    font "fonts/cinzel/Cinzel-Bold.otf"
    size 24
    text_align 0.5
    outlines [(2, "#171025d9", 0, 2)]

style ell_pc_vscrollbar is vscrollbar:
    xsize 10
    base_bar Solid("#493656")
    thumb Solid("#bc9bd1")
    hover_thumb Solid("#f0d3a0")
    unscrollable "hide"


screen ell_pc_button_legacy(caption, action, width=330, button_id=None, enabled=True):
    button:
        if button_id:
            id button_id
        xysize (width, 60)
        padding (18, 10)
        background Frame(ELL_PC_ART + "button.svg", 24, 24)
        hover_background Frame(ELL_PC_ART + "button_hover.svg", 24, 24)
        action action
        sensitive enabled
        text caption style "ell_pc_button_text" align (0.5, 0.5)


screen ell_world_pc_legacy(initial_tab=None, desktop=None):
    modal True
    zorder 250
    tag world_pc
    default pc = ell_pc_session(desktop, initial_tab)
    key "game_menu" action Return("cancel")
    key "K_F1" action ShowMenu("showmenu")
    key "ctrl_K_TAB" action Return(("pc", "cycle", None))
    add Transform(ell_pc_applied_wallpaper()["image"], xysize=(1920, 1080), fit="cover")
    # A quiet backing keeps shortcut labels legible on replacement paintings.
    add Solid("#160f2c35") xsize 232 ysize ELL_PC_TASKBAR_Y

    for index, (app, title) in enumerate(ELL_PC_APPS[:4]):
        button:
            id ("world_pc_minigames" if app == "minigames" else "world_pc_tab_" + app)
            xpos 38
            ypos (36 + index * 212)
            xysize (160, 196)
            padding (8, 6)
            background None
            hover_background Frame(ELL_PC_ART + "tile_hover.svg", 24, 24)
            action Return(("pc", "open", app))
            sensitive ell_pc_app_available(app)
            tooltip (title if ell_pc_app_available(app) else "Minigames are available after the tutorial, from Day 2.")
            alt title
            vbox:
                spacing 9
                xalign 0.5
                add Transform(ell_pc_icon(app), xysize=(112, 112)) xalign 0.5
                text title style "ell_pc_shortcut_text" xsize 144 xalign 0.5

    draggroup:
        xysize (1920, ELL_PC_TASKBAR_Y)
        for app in pc.visible:
            $ _pc_w, _pc_h = ell_pc_window_size(app)
            $ _pc_x, _pc_y = pc.position(app)
            drag:
                id ("pc_window_" + app)
                drag_name app
                xpos _pc_x
                ypos _pc_y
                drag_handle (0, 0, _pc_w - 142, 66)
                drag_offscreen (16, -16, 16, -16)
                droppable False
                dragged ell_pc_dragged
                clicked ell_pc_window_clicked
                fixed:
                    xysize (_pc_w, _pc_h)
                    add Frame(ELL_PC_ART + ("window_active.svg" if pc.active == app else "window.svg"), 28, 28)
                    # Consume clicks in the body so covered windows cannot act.
                    button:
                        ypos 66
                        xysize (_pc_w, _pc_h - 66)
                        background None
                        action Return(("pc", "open", app))
                        keyboard_focus False
                    add Transform(ell_pc_icon(app), xysize=(44, 44)) xpos 23 ypos 10
                    text dict(ELL_PC_APPS)[app] style "ell_pc_heading" size 27 xpos 82 ypos 18
                    add Solid("#d4ac7a88") xpos 24 ypos 65 xsize (_pc_w - 48) ysize 1
                    for control, tip, x in (("minimise", "Minimise", _pc_w - 138), ("close", "Close", _pc_w - 74)):
                        button:
                            id ("pc_" + control + "_" + app)
                            xpos x
                            ypos 8
                            xysize (58, 48)
                            padding (11, 6)
                            background None
                            hover_background Frame(ELL_PC_ART + "tile_hover.svg", 20, 20)
                            action Return(("pc", control, app))
                            tooltip (tip + " " + dict(ELL_PC_APPS)[app])
                            alt (tip + " " + dict(ELL_PC_APPS)[app])
                            add ell_pc_icon(control)
                    fixed:
                        xpos 38
                        ypos 96
                        xysize (_pc_w - 76, _pc_h - 124)
                        if app == "personalise":
                            use ell_pc_personalise_legacy(pc)
                        else:
                            use ell_pc_content_legacy(app)

    # Drawn last, outside the drag area: windows can never cover the taskbar.
    fixed:
        ypos ELL_PC_TASKBAR_Y
        xysize (1920, 96)
        add ELL_PC_ART + "taskbar.svg"
        button:
            id "world_pc_close"
            xpos 28
            ypos 15
            xysize (254, 66)
            padding (14, 14)
            background None
            hover_background Frame(ELL_PC_ART + "tile_hover.svg", 20, 20)
            action Return("cancel")
            alt "Shut down and return to the room"
            hbox:
                spacing 18
                yalign 0.5
                add ell_pc_icon("power") yalign 0.5
                text "Shut down" style "ell_pc_text" size 26 yalign 0.5
        add Solid("#d4ac7a66") xpos 306 ypos 20 xsize 1 ysize 56
        hbox:
            align (0.5, 0.5)
            spacing 28
            for app, title in ELL_PC_APPS:
                fixed:
                    xysize (72, 82)
                    button:
                        id ("pc_taskbar_" + app)
                        xysize (72, 72)
                        padding (3, 3)
                        background None
                        hover_background Frame(ELL_PC_ART + "tile_hover.svg", 20, 20)
                        action Return(("pc", "open", app))
                        sensitive ell_pc_app_available(app)
                        tooltip title
                        alt (title + (", active" if pc.active == app else ", minimised" if app in pc.minimised else ", open" if app in pc.opened else ""))
                        add Transform(ell_pc_icon(app), xysize=(66, 66))
                    if app in pc.opened:
                        add Solid("#ffe3a0" if pc.active == app else "#ac8ac4") xpos 12 ypos 77 xsize 48 ysize (3 if pc.active == app else 2)
        add Solid("#d4ac7a66") xpos 1590 ypos 20 xsize 1 ysize 56
        hbox:
            xpos 1620
            yalign 0.5
            spacing 17
            add ell_pc_icon("moon" if ell_time_of_day == "night" else "sun") yalign 0.5
            vbox:
                text ell_world_clock() id "pc_clock" style "ell_pc_text" size 28 xalign 0.5
                text "Day [ell_day]" style "ell_pc_caption" size 16 xalign 0.5
        button:
            id "pc_menu"
            xpos 1824
            ypos 17
            xysize (76, 62)
            background None
            hover_background Frame(ELL_PC_ART + "tile_hover.svg", 20, 20)
            action ShowMenu("showmenu")
            tooltip "Game menu (F1)"
            alt "Game menu"
            text "Menu" style "ell_pc_caption" align (0.5, 0.5) size 19

    $ _pc_tip = GetTooltip()
    if _pc_tip:
        frame:
            xpos 300
            ypos 937
            xmaximum 1280
            padding (14, 8)
            background "#20162fee"
            text _pc_tip style "ell_pc_caption"


screen ell_pc_content_legacy(app):
    if app == "bulletin":
        vbox:
            spacing 25
            text "New term notices" style "ell_pc_heading"
            text "The school library is open before and after classes. The riverside park path has reopened following maintenance." style "ell_pc_text" xmaximum 990
            frame:
                xfill True
                padding (22, 18)
                background "#9b76b125"
                vbox:
                    spacing 12
                    text "School hours" style "ell_pc_heading" size 24
                    text "Morning classes end at 12:00. Lunch is 12:00-13:00; afternoon classes end at 15:00." style "ell_pc_text" xmaximum 930
            if not ell_world_bulletin_read:
                use ell_pc_button_legacy("Read notice - 5 min", Return(("pc", "bulletin", None)), width=390, button_id="world_pc_read")
            else:
                text "Read. The library and park are available on your routes." style "ell_pc_text" color "#f0d49c"
    elif app == "routine":
        vbox:
            spacing 18
            text "Your friends' usual day" style "ell_pc_heading"
            text "A little planning makes it easier to cross paths." style "ell_pc_caption"
            viewport:
                id "pc_routine_scroll"
                xsize 1004
                ysize 466
                mousewheel True
                draggable True
                arrowkeys True
                pagekeys True
                scrollbars "vertical"
                style_prefix "ell_pc"
                vbox:
                    spacing 18
                    for npc, slots in ELL_WORLD_SCHEDULES.items():
                        text ELL_WORLD_NPCS[npc]["name"] style "ell_pc_heading" size 25
                        for start, end, location in slots:
                            text "{:02d}:{:02d}-{:02d}:{:02d}  {}".format(start // 60, start % 60, end // 60, end % 60, ELL_WORLD_LOCATIONS[location]["name"]) style "ell_pc_text" size 21
    elif app == "journal":
        vbox:
            spacing 27
            text "A few things to remember" style "ell_pc_heading"
            if mc_gender == "female" and day1_akari_dream_seen:
                text "Sunlight through branches. Someone humming. Hands that didn't look like mine." style "ell_pc_text" xmaximum 990
                text ("Mum suggested writing down the details before they fade." if day2_hana_dream_discussed else "Maybe I should ask Mum about that dream when we have a quiet moment.") style "ell_pc_text" xmaximum 990
            else:
                text "A new term. Familiar faces. Find a rhythm and make time for the people around me." style "ell_pc_text" xmaximum 990
            text "Tsuki's lost plushies are still out there. Keep an eye out in the rooms I visit." style "ell_pc_text" xmaximum 990
    elif app == "minigames":
        vbox:
            spacing 25
            text "A little time to play" style "ell_pc_heading"
            text "Visit your game library to choose a game, check the instructions, or try another difficulty." style "ell_pc_text" xmaximum 990
            for minigame_id, entry in ELL_MINIGAMES.items():
                frame:
                    xfill True
                    padding (22, 18)
                    background "#9b76b125"
                    vbox:
                        spacing 12
                        text entry["title"] style "ell_pc_heading" size 25
                        text entry["description"] style "ell_pc_text" xmaximum 930
            use ell_pc_button_legacy("Open game library", Return(("pc", "minigames", None)), width=390, button_id="pc_open_game_library", enabled=ell_pc_app_available("minigames"))


screen ell_pc_personalise_legacy(pc):
    $ _preview = ell_pc_wallpaper_entry(pc.preview) or ell_pc_applied_wallpaper()
    $ _applied = ell_pc_applied_wallpaper()
    text "Desktop wallpaper" style "ell_pc_heading"
    text "Choose a view for your own little corner of Ellrijord." style "ell_pc_caption" ypos 52
    viewport:
        id "pc_wallpaper_scroll"
        ypos 103
        xsize 1004
        ysize 254
        mousewheel True
        draggable True
        arrowkeys True
        pagekeys True
        scrollbars "vertical"
        style_prefix "ell_pc"
        vpgrid:
            cols 3
            spacing 20
            for entry in ELL_PC_WALLPAPERS:
                $ _chosen = pc.preview == entry["id"]
                $ _unlocked = ell_pc_wallpaper_unlocked(entry)
                vbox:
                    spacing 8
                    button:
                        id ("pc_wallpaper_" + entry["id"])
                        xysize (316, 184)
                        padding (4, 4)
                        background Frame(ELL_PC_ART + ("window_active.svg" if _chosen else "window.svg"), 20, 20)
                        hover_background Frame(ELL_PC_ART + "button_hover.svg", 20, 20)
                        action Return(("pc", "select", entry["id"]))
                        sensitive _unlocked
                        tooltip (entry["name"] if _unlocked else entry.get("unlock_hint", "Not unlocked yet."))
                        alt (entry["name"] + (", selected" if _chosen else "") + (", applied" if entry["id"] == _applied["id"] else "") + ("" if _unlocked else ", locked"))
                        fixed:
                            xysize (308, 176)
                            add Transform(entry["image"], xysize=(308, 176), fit="cover")
                            if _chosen:
                                add ell_pc_icon("check") xpos 262 ypos 8
                            if not _unlocked:
                                add Solid("#20132baa")
                                text "Locked" style "ell_pc_text" align (0.5, 0.5)
                    text entry["name"] style "ell_pc_text" xalign 0.5
                    text ("Applied" if entry["id"] == _applied["id"] else "Selected" if _chosen else " ") style "ell_pc_caption" size 16 xalign 0.5
    add Solid("#d4ac7a55") ypos 378 xsize 1004 ysize 1
    add Transform(_preview["image"], xysize=(310, 174), fit="cover") xpos 0 ypos 405
    vbox:
        xpos 340
        ypos 409
        spacing 12
        text _preview["name"] style "ell_pc_heading" size 27
        text _preview["description"] style "ell_pc_caption" xmaximum 625
        text ("Your current wallpaper." if pc.preview == _applied["id"] else "Preview only. Apply to change your desktop.") style "ell_pc_caption" size 18
    fixed:
        xpos 656
        ypos 559
        use ell_pc_button_legacy("Apply wallpaper", Return(("pc", "apply", None)), width=348, button_id="pc_apply_wallpaper", enabled=ell_pc_wallpaper_unlocked(_preview))
