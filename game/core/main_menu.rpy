# main_menu.rpy
# Uses:
#   gui/menu/mainmenu_bg.png
#   gui/menu/logo.png
#   gui/button/btn_idle.png
#   gui/button/btn_hover.png

default persistent.mm_mode = "light"
default persistent.mm_alt = False
default main_menu_last_announced_track = None
default main_menu_force_announce_track = None

init -2 python:


    # Social links shown on main menu (left of mode toggle).
    SOCIAL_URL_ITCH = "https://enderfall.itch.io/"
    SOCIAL_URL_DISCORD = "https://discord.gg/YxXJpZK7nv"
    SOCIAL_URL_PATREON = "https://www.patreon.com/c/EnderFall/home"
    SOCIAL_URL_WEBSITE = "https://www.enderfall.co.uk/"

    # Compatibility alias in case cached bytecode references MatrixColor.
    MatrixColor = im.MatrixColor

    if not hasattr(persistent, "mm_mode"):
        persistent.mm_mode = "dark" if bool(getattr(persistent, "mm_alt", False)) else "light"

    if getattr(persistent, "mm_mode", "light") not in ("light", "dark", "twilight"):
        persistent.mm_mode = "light"

    persistent.mm_alt = (persistent.mm_mode != "light")

    def get_main_menu_mode():
        mode = getattr(persistent, "mm_mode", "light")
        if mode not in ("light", "dark", "twilight"):
            mode = "dark" if bool(getattr(persistent, "mm_alt", False)) else "light"
            persistent.mm_mode = mode
        persistent.mm_alt = (mode != "light")
        return mode


    def get_track_for_mode(mode):
        if mode == "twilight":
            if renpy.loadable("audio/unspoken_language.wav"):
                return "audio/unspoken_language.wav"
            if renpy.loadable("audio/rooftop_universe.wav"):
                return "audio/rooftop_universe.wav"
            return "audio/academy_window.wav"
        if mode == "dark":
            if renpy.loadable("audio/rooftop_universe.wav"):
                return "audio/rooftop_universe.wav"
            return "audio/academy_window.wav"
        if renpy.loadable("audio/academy_window.wav"):
            return "audio/academy_window.wav"
        return "audio/rooftop_universe.wav"

    def get_main_menu_track():
        return get_track_for_mode(get_main_menu_mode())

    def get_main_menu_bg_path():
        mode = get_main_menu_mode()
        if mode == "dark":
            preferred = "gui/menu/mainmenu_bg2.png"
        elif mode == "twilight":
            preferred = "gui/menu/mainmenu_bg3.png"
        else:
            preferred = "gui/menu/mainmenu_bg.png"

        if renpy.loadable(preferred):
            return preferred
        return pref_window_icon_path() if "pref_window_icon_path" in globals() else "gui/window_icon.png"


    def get_main_menu_toggle_tooltip():
        mode = get_main_menu_mode()
        if mode == "light":
            return L("mm_tip_dark_mode")
        if mode == "dark":
            return L("mm_tip_twilight_mode")
        return L("mm_tip_light_mode")

    def get_main_menu_current_mode_label():
        mode = get_main_menu_mode()
        if mode == "dark":
            return L("mm_dark_mode")
        if mode == "twilight":
            return L("mm_twilight_mode")
        return L("mm_light_mode")


    def get_track_label_from_path(path):
        if path == "audio/unspoken_language.wav":
            return "Unspoken Language"
        if path == "audio/rooftop_universe.wav":
            return "Rooftop Universe"
        if path == "audio/academy_window.wav":
            return "Academy Window"
        return str(path)


    def get_main_menu_toggle_icon():
        mode = get_main_menu_mode()
        if mode == "light":
            return "gui/logos/sun_icon.png"
        if mode == "twilight":
            preferred = "gui/logos/twilight_logo.png"
            if renpy.loadable(preferred):
                return preferred
            return "gui/logos/sun_icon.png"
        return "gui/logos/dark_icon.png"

    def cycle_main_menu_mode():
        modes = ("light", "dark", "twilight")
        current = get_main_menu_mode()
        idx = modes.index(current)
        next_mode = modes[(idx + 1) % len(modes)]
        next_track = get_track_for_mode(next_mode)
        persistent.mm_mode = next_mode
        persistent.mm_alt = (next_mode != "light")
        renpy.music.play(next_track, channel="music", loop=True, if_changed=True, fadeout=0.0, fadein=0.0)
        main_menu_force_announce_track = next_track
        main_menu_last_announced_track = None
        renpy.save_persistent()
        renpy.restart_interaction()

# Backward-compat alias.
    def toggle_mm_alt():
        cycle_main_menu_mode()


# ------------------------------------------------------------
# Falling petals (pictures: gui/main_menu/petals, drawn by tools/build_main_menu_assets.py)
# ------------------------------------------------------------
init -2 python:
    import math as _petal_math

    MENU_PETAL_ART = ["blush", "painted", "rose", "cream", "slim", "blush", "painted", "flower"]

    class MenuPetals(renpy.Displayable):
        """Petals drifting down the screen, each swaying and tilting in its own time.

        Everything comes from the time alone and is drawn at exact positions, not at whole pixels, so slow petals
        glide instead of stepping."""

        def __init__(self, count=15, **properties):
            super(MenuPetals, self).__init__(**properties)
            self.art = [Image("gui/main_menu/petals/" + n + ".png", oversample=2) for n in MENU_PETAL_ART]
            self.count = count

        def visit(self):
            return self.art

        def petal(self, i, st):
            """Petal i at a time: (picture, x, y, angle, size, tilt, alpha)."""
            sin, turn = _petal_math.sin, 2 * _petal_math.pi
            # Spread evenly but without a visible pattern (steps of the golden ratio and its like).
            a, b, c = (i * 0.618034 + 0.05) % 1, (i * 0.754878 + 0.3) % 1, (i * 0.569840 + 0.6) % 1
            near = c                                                    # 0 far away .. 1 close
            falls, part = divmod(st / (19.0 - 6.5 * near + 2 * b) + b, 1)
            x = ((a + falls * 0.381966) % 1) * 2020 - 130               # each fall starts somewhere else
            x += part * (90 + 110 * a) + (26 + 30 * near) * sin(turn * (st / (5.2 + 2.6 * a) + b))
            y = -60 + part * 1200 + 9 * sin(turn * (st / (2.6 + 1.3 * a) + a))
            angle = 360 * c + (150 + 120 * a) * part * (-1 if i % 2 else 1) + 24 * sin(turn * (st / (5.2 + 2.6 * a) + b + 0.2))
            picture = (i + int(falls)) % len(self.art)
            size = 0.62 + 0.38 * near
            tilt = 0.74 + 0.26 * sin(turn * (st / (3.4 + 2.2 * b) + c))  # turned away from us, and back
            if MENU_PETAL_ART[picture] == "flower":
                size, tilt = size * 0.85, 0.86 + 0.14 * tilt
            return picture, x, y, angle, size, tilt, 0.72 + 0.28 * near

        def render(self, width, height, st, at):
            rv = renpy.Render(width, height)
            for i in sorted(range(self.count), key=lambda i: (i * 0.569840 + 0.6) % 1):     # the near ones over the far ones
                picture, x, y, angle, size, tilt, alpha = self.petal(i, st)
                art = renpy.render(self.art[picture], width, height, st, at)
                w, h = art.get_size()
                r = _petal_math.radians(angle)
                co, si = _petal_math.cos(r) * size, _petal_math.sin(r) * size
                one = renpy.Render(w, h)
                one.reverse = renpy.display.matrix.Matrix2D(co * tilt, -si, si * tilt, co)
                one.forward = one.reverse.inverse()
                one.alpha = alpha
                one.subpixel_blit(art, (-w / 2.0, -h / 2.0))
                rv.subpixel_blit(one, (x, y))
            renpy.redraw(self, 0)
            return rv


screen menu_petals():
    # behind UI elements in this file
    zorder 2

    add MenuPetals()

