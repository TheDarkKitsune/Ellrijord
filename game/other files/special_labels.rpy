## Special Labels ##############################################################
##
## These are special labels that Ren'Py automatically recognizes if they
## are included with the game. Read more here:
## https://www.renpy.org/doc/html/label.html#special-labels
##

## Splash Screen ###############################################################
##
## Put the splash screen code here. It runs when the game is launched.
##


## A transform which becomes semi-transparent and opaque in a loop.

init -1 python:
    def play_unmuted_launch_video(filename):
        prefs = renpy.game.preferences
        previous_mutes = {}

        for mixer in ("main", "music"):
            try:
                previous_mutes[mixer] = prefs.get_mute(mixer)
            except Exception:
                previous_mutes[mixer] = None

        try:
            for mixer in ("main", "music"):
                try:
                    prefs.set_mute(mixer, False)
                except Exception:
                    pass

            renpy.movie_cutscene(filename)
        finally:
            for mixer, muted in previous_mutes.items():
                if muted is None:
                    continue
                try:
                    prefs.set_mute(mixer, muted)
                except Exception:
                    pass

label splashscreen():
    $ launch_video = "movies/Launch.webm" if renpy.loadable("movies/Launch.webm") else ("Launch.webm" if renpy.loadable("Launch.webm") else None)
    if launch_video:
        $ play_unmuted_launch_video(launch_video)
    return

## After Load ##################################################################
##
## Adjust any variables etc in the after_load label
## Also consider: define config.after_load_callbacks = [ ... ]
##
label after_load():
    return

## Before Main Menu ############################################################
##
## This label is called before the main menu is displayed when the game is
## started up or the game is restarted.
## Here, it is used to ensure the previous focus while on the main menu is
## reset.
##
label before_main_menu():
    $ pad_config.clear_managed_focus("main_menu")
    if unlock_notice():
        # Unlocks that couldn't be read are kept, and never lost in silence (components/unlock_data.rpy).
        scene expression im.Scale(get_main_menu_bg_path(), config.screen_width, config.screen_height)
        call screen confirm(unlock_notice(), Return(True))
        $ unlock_notice_done()
    return
