# Desktop-only presentation and window state. Actual activities stay in script.
# The desktop itself is drawn in ui_kit/screens/eui_pc.rpy.
default persistent.ell_pc_wallpaper = "moonlight"

init -3 python:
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
        dict(id="daylight", name="Daylight", image="images/minigames/fishing/backgrounds/day.png", description="A little sunlight, a quiet lake, a fresh beginning."),
        dict(id="twilight", name="Twilight", image="images/minigames/fishing/backgrounds/twilight.png", description="The last warm light, before the stars come out."),
        dict(id="moonlight", name="Moonlight", image="images/minigames/fishing/backgrounds/night.png", description="Moonlit water and a moment of stillness."),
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
