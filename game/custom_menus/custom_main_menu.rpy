# custom_main_menu.rpy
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
# Falling petals/leaves (put image at: gui/menu/petal.png)
# ------------------------------------------------------------
init -2:
    transform petal_fall(xstart=0.5, t=12.0, s=0.06, r=220, drift=0.06, delay=0.0):

        xalign xstart
        yalign -0.15
        zoom s
        rotate 0

        pause delay

        parallel:
            linear t yalign 1.15

        parallel:
            linear t xalign (xstart + drift)

        parallel:
            linear t rotate r

        repeat


screen menu_petals():
    # behind UI elements in this file
    zorder 2

    add "gui/menu/petal.png" at petal_fall(xstart=0.05, t=11.0, s=0.055, r=220,  drift=0.06, delay=0.0)
    add "gui/menu/petal.png" at petal_fall(xstart=0.12, t=13.0, s=0.050, r=-260, drift=0.07, delay=1.0)
    add "gui/menu/petal.png" at petal_fall(xstart=0.20, t=12.0, s=0.060, r=240,  drift=0.06, delay=2.0)
    add "gui/menu/petal.png" at petal_fall(xstart=0.28, t=14.0, s=0.052, r=280,  drift=0.08, delay=3.0)
    add "gui/menu/petal.png" at petal_fall(xstart=0.36, t=10.5, s=0.060, r=-230, drift=0.06, delay=0.6)
    add "gui/menu/petal.png" at petal_fall(xstart=0.44, t=12.8, s=0.050, r=300,  drift=0.07, delay=1.7)
    add "gui/menu/petal.png" at petal_fall(xstart=0.52, t=11.5, s=0.062, r=-280, drift=0.06, delay=2.6)
    add "gui/menu/petal.png" at petal_fall(xstart=0.60, t=15.0, s=0.052, r=260,  drift=0.08, delay=3.6)
    add "gui/menu/petal.png" at petal_fall(xstart=0.68, t=10.8, s=0.058, r=230,  drift=0.06, delay=1.2)
    add "gui/menu/petal.png" at petal_fall(xstart=0.76, t=13.5, s=0.050, r=-300, drift=0.08, delay=2.2)
    add "gui/menu/petal.png" at petal_fall(xstart=0.84, t=12.3, s=0.058, r=290,  drift=0.06, delay=3.2)
    add "gui/menu/petal.png" at petal_fall(xstart=0.92, t=14.5, s=0.052, r=-250, drift=0.07, delay=4.0)

