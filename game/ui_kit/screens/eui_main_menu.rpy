## UI Pass 2, B1: the main menu (design_pass2/screens/main.png).
##
## Built from kit components with live data. Every entry of the previous main menu is kept:
##   * Continue (new, decision D-B1): loads the newest valid save. Without one, New game is the main action.
##   * New game, Load game, Settings, News, Extras, Quit, and Credits (the existing credits screen).
##   * itch.io, Website and Discord, and the light / dark / twilight mode toggle, in a small bottom strip.
## The menu art, the logo with its bob, the light-mode petals, the mode music, the music-room unlock and the
## "now playing" note all stay. The version is config.version (decision D-B3).
## The previous screen is kept as main_menu_legacy in custom_menus/custom_main_menu.rpy.

init -15 python:
    # Saves Continue may load: manual slots (page-slot), autosaves and quick saves.
    EUI_CONTINUE_SLOTS = r"(\d+-\d+|auto-\d+|quick-\d+)$"

    def eui_continue_slot():
        """The newest save that can be loaded and whose metadata reads correctly, or None."""
        try:
            slots = renpy.list_saved_games(regexp=EUI_CONTINUE_SLOTS, fast=True)
        except Exception:
            return None
        dated = []
        for slot in slots:
            try:
                mtime = renpy.slot_mtime(slot)
            except Exception:
                mtime = None
            if mtime is not None:
                dated.append((mtime, slot))
        for _mtime, slot in sorted(dated, reverse=True):
            try:
                if renpy.can_load(slot) and renpy.slot_json(slot) is not None:
                    return slot
            except Exception:
                continue
        return None

    def eui_main_menu_music():
        """Play the current mode's track (if it isn't already playing) and return it."""
        track = get_main_menu_track()
        if not renpy.predicting():
            renpy.music.play(track, channel="music", loop=True, if_changed=True, fadeout=0.0, fadein=0.0)
            if "unlock_music_track" in globals():
                # Marks the main-menu track as discovered for the music room.
                unlock_music_track(track)
        return track

    def eui_now_playing_text(track):
        return L("mm_now_playing").format(track=get_track_label_from_path(track))

    def eui_announce_track(track):
        # Only while the main menu is really on screen: the menu screen is also evaluated when another screen
        # (Settings, with its "Main menu" button) predicts it, and the note would then sit over that screen.
        if renpy.get_screen("main_menu") is None:
            return
        renpy.hide_screen("eui_now_playing")
        renpy.show_screen("eui_now_playing", text=eui_now_playing_text(track))

    def eui_mode_icon(mode=None):
        return {"light": "gui/logos/sun_icon.png", "dark": "gui/logos/dark_icon.png"}.get(
            mode or get_main_menu_mode(), get_main_menu_toggle_icon())

init -15:
    # The logo bob of the previous main menu (10 px over 1.6 s each way); still when motion is reduced.
    transform eui_logo_bob:
        yoffset 0
        linear 1.6 yoffset -10
        linear 1.6 yoffset 0
        repeat

    # Text on the menu art: a soft plum shadow keeps cream text readable on the bright light-mode art.
    style eui_menu_byline_text is eui_text:
        size EUI_SIZE_LABEL
        instance "extrabold"
        color EUI_ON_DARK
        outlines [(2, "#20182b66", 0, 1)]
        xalign 0.5
        text_align 0.5

    style eui_menu_version_text is eui_menu_byline_text:
        size EUI_SIZE_CAPTION
        instance "semibold"
        color EUI_ON_DARK_MUTED

## "Now playing: ..." for the main-menu track (the previous menu showed it top left for 4 seconds).
screen eui_now_playing(text):
    zorder 150
    fixed:
        pos (EUI_PAGE_MARGIN, 40)
        fit_first True
        at eui_toast_motion
        use eui_toast(text, "default", "music")
    timer 4.0 action Hide("eui_now_playing")

## One entry of the plum strip: icon and label.
screen eui_strip_entry(label, icon, action, tooltip=None):
    button:
        style "eui_strip_button"
        action action
        tooltip tooltip
        alt label
        at eui_lift
        hbox:
            spacing 12
            align (0.5, 0.5)
            add eui_icon(icon, 33) yalign 0.5
            text label style "eui_strip_button_text" yalign 0.5 yoffset eui_label_nudge(EUI_SIZE_LABEL)

## A round button with a brand logo or mode icon, for the small strip of links.
screen eui_strip_logo(image, action, label):
    button:
        style "eui_strip_icon_button"
        action action
        tooltip label
        alt label
        at eui_lift
        add Transform(image, xysize=(30, 30), fit="contain") align (0.5, 0.5)

screen eui_strip_divider(height=37):
    add Solid("#e8c27a55") xysize (1, height) yalign 0.5

screen main_menu():
    tag menu

    default mm_slot = eui_continue_slot()
    default mm_announced = None
    $ mm_mode = get_main_menu_mode()
    $ mm_track = eui_main_menu_music()
    if mm_announced != mm_track and not renpy.predicting():
        # Announce once per visit to the menu, and again when the mode changes the track.
        $ eui_announce_track(mm_track)
        $ mm_announced = mm_track
    $ mm_still = eui_reduced_motion()
    $ mm_tip = GetTooltip()
    $ mm_mode_tip = get_main_menu_current_mode_label() + " \u00b7 " + get_main_menu_toggle_tooltip()
    $ mm_named = (L("mm_tip_itch"), L("mm_tip_website"), L("mm_tip_discord"), mm_mode_tip)

    add im.Scale(get_main_menu_bg_path(), 1920, 1080)
    if mm_mode == "light" and not mm_still:
        use menu_petals
    # Board #fade: a plum fade behind the buttons, gentler on the bright light-mode art.
    add Transform(eui_image("derived/vfade"), xysize=(1920, 620), matrixcolor=TintMatrix("#20182b"),
                  alpha=(0.55 if mm_mode == "light" else 0.8)) ypos 460

    if mm_still:
        add Transform("gui/menu/logo.png", xysize=(560, 455)) xalign 0.5 ypos 26
    else:
        add Transform("gui/menu/logo.png", xysize=(560, 455)) xalign 0.5 ypos 26 at eui_logo_bob

    # Main actions (board: Continue 587 x 75 at y 612; New game and Load game 284 x 64 below).
    vbox:
        xalign 0.5
        ypos 612
        spacing 14
        if mm_slot is not None:
            fixed:
                xysize (587, 75)
                use eui_button(L("mm_continue"), FileLoad(mm_slot, confirm=False, slot=True), kind="primary",
                               size="xl", xsize=587, tooltip=L("mm_tip_continue"))
            hbox:
                xalign 0.5
                spacing 19
                use eui_button(L("mm_new_game"), Start(), size="lg", xsize=284, tooltip=L("mm_tip_new_game"))
                use eui_button(L("mm_load_game"), ShowMenu("load"), size="lg", xsize=284, tooltip=L("mm_tip_load_game"))
        else:
            fixed:
                xysize (587, 75)
                use eui_button(L("mm_new_game"), Start(), kind="primary", size="xl", xsize=587,
                               tooltip=L("mm_tip_new_game"))
            hbox:
                xalign 0.5
                use eui_button(L("mm_load_game"), ShowMenu("load"), size="lg", xsize=284, tooltip=L("mm_tip_load_game"))

    # The plum strip (board: 896 x 84 at y 825): Settings, News, Extras, Quit.
    frame:
        background eui_frame("menu_strip")
        xalign 0.5
        ypos 825
        ysize 84
        xminimum 896
        padding (14, 14)
        hbox:
            align (0.5, 0.5)
            spacing 0
            use eui_strip_entry(L("mm_settings"), "gear_rose", ShowMenu("preferences"), L("mm_tip_settings"))
            use eui_strip_divider()
            use eui_strip_entry(L("mm_news"), "note", ShowMenu("news_updates"), L("mm_tip_news"))
            use eui_strip_divider()
            use eui_strip_entry(L("mm_extra"), "sparkle", ShowMenu("extra_menu"), L("mm_tip_extra"))
            use eui_strip_divider()
            use eui_strip_entry(L("mm_exit"), "close_rose", Quit(confirm=True), L("mm_tip_exit"))

    # Bottom left: the existing links and the mode toggle.
    frame:
        background eui_frame("menu_strip", scale=64 / 84.0)
        pos (EUI_PAGE_MARGIN, 982)
        ysize 64
        padding (10, 6)
        hbox:
            yalign 0.5
            spacing 8
            use eui_strip_logo("gui/logos/itch_logo.png", OpenURL(SOCIAL_URL_ITCH), L("mm_tip_itch"))
            use eui_strip_logo("gui/logos/enderfall_logo.png", OpenURL(SOCIAL_URL_WEBSITE), L("mm_tip_website"))
            use eui_strip_logo("gui/logos/discord_logo.png", OpenURL(SOCIAL_URL_DISCORD), L("mm_tip_discord"))
            use eui_strip_divider(30)
            use eui_strip_logo(eui_mode_icon(mm_mode), Function(cycle_main_menu_mode), mm_mode_tip)

    # Names for the icon-only buttons, just above them.
    if mm_tip in mm_named:
        frame:
            background eui_frame("pill", scale=40 / 36.0, tint=EUI_PLUM)
            pos (EUI_PAGE_MARGIN, 970)
            yanchor 1.0
            ysize 40
            padding (18, 0)
            text mm_tip style "eui_on_dark_text" size EUI_SIZE_CAPTION yalign 0.5

    # Bottom centre: the studio byline and the real version string, centred on the footer row (y 1014,
    # the middle of the two plum footer controls), so larger accessibility text grows evenly up and down
    # and keeps clear of the strip above (bottom at 909) and the screen edge.
    vbox:
        xalign 0.5
        ypos 1014
        yanchor 0.5
        spacing 0
        text "Enderfall" style "eui_menu_byline_text" yoffset eui_label_nudge(EUI_SIZE_LABEL)
        text L("mm_version").format(version=config.version) style "eui_menu_version_text" yoffset eui_label_nudge(EUI_SIZE_CAPTION)

    # Bottom right: Credits, a plum-and-gold footer control matching the link strip opposite (same frame,
    # height and row). Cream label (12:1 on plum), gold when hovered or focused, the kit focus ring.
    frame:
        background eui_frame("menu_strip", scale=64 / 84.0)
        pos (1856, 982)
        xanchor 1.0
        yminimum 64
        padding (4, 4)
        use eui_strip_entry(L("mm_credits"), "heart", ShowMenu("extra_credits_board"), L("mm_tip_credits"))
