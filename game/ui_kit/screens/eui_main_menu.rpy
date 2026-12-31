## The main menu (after the owner's design of 30 December 2026, art_source/main_menu/reference.png).
##
## The screen is a stack of independent layers, from the back:
##   1. mm_scene_layer       the background picture
##   2. mm_character_layer   empty; for characters of their own
##   3. mm_effects_layer     petals; for particles
##   4. mm_logo              the logo
##   5. mm_navigation        the panel and its buttons
##   6. mm_shortcuts         Credits, Extras and News, top right
##   7. mm_links, mm_version links, theme, studio and version
## The first three get the theme and whether motion is reduced, and know nothing of the others. A new scene, a character that moves
## or a parallax goes into one of them, and the interface above stays as it is.
##
## What the menu does is what it did before:
##   * Continue loads the newest valid save. It is only there when there is one; without it, New game is the main action.
##   * New game, Load game, Settings and Quit in the panel; Credits, Extras and News top right, with a mark on News while there is
##     something to read (eui_news_unread); itch.io, Website, Discord; the light, dark and twilight theme.
##   * The theme's music, its unlock in the music room and the "now playing" note, in the theme's colours.
## The version is config.version. The art is drawn by tools/build_main_menu_assets.py.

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

    # ------------------------------------------------------------------ the look of each theme

    EUI_MENU_LOOKS = {
        "light": dict(ink="#4a2a2a", icon="#b04069", quiet="#64202f", line="#d98594"),
        "dark": dict(ink="#fff1ea", icon="#f3a3bd", quiet="#ffeadb", line="#d9ab72"),
        "twilight": dict(ink="#43234f", icon="#8d4396", quiet="#4d2060", line="#a56bb4"),
    }
    EUI_MENU_BUTTON = (404, 59)
    EUI_MENU_STEP = 68          # from one button to the next

    def eui_menu_look(mode):
        """The colours of words and icons. In high contrast they are the same in every theme."""
        if eui_high_contrast():
            return dict(ink=EUI_HC_INK, icon=EUI_HC_ACCENT, quiet=EUI_HC_INK, line=EUI_HC_INK)
        return EUI_MENU_LOOKS[mode]

    def eui_menu_art(name):
        """A picture of the menu at its size on the canvas."""
        return Image("gui/main_menu/" + name + ".png", oversample=2)

    def _eui_menu_frame(mode, name):
        borders, tile, outset = {
            "panel": ((294, 180, 294, 180), False, 26),     # its waves and the point in the middle never stretch
            "capsule": ((53, 52, 53, 52), "integer", 10),   # whole stitches
        }.get(name, ((40, 39, 40, 39), False, 10))
        make = lambda folder, file: Frame(eui_menu_art(folder + "/" + file), *borders, tile=tile)
        high = "button_on" if name == "button_on_hover" else name
        return EuiOutset(EuiContrast(make(mode, name), make("high_contrast", high)), outset)

    # Made once, while the game starts, so that they never become part of a save.
    EUI_MENU_FRAMES = {(mode, name): _eui_menu_frame(mode, name) for mode in EUI_MENU_LOOKS
                       for name in ("panel", "capsule", "button", "button_on", "button_on_hover")}
    # The square buttons and the mark on News are drawn at one size: 60 and 28 across, with 10 around a button for its shadow.
    EUI_MENU_TILES = {(mode, name): EuiContrast(eui_menu_art(mode + "/" + name), eui_menu_art("high_contrast/" + name))
                      for mode in EUI_MENU_LOOKS for name in ("tile", "tile_on", "badge")}

    def eui_menu_frame(mode, name):
        """The panel, the capsule or a button: a nine-slice in the theme's colours, with its high-contrast version."""
        return EUI_MENU_FRAMES[mode, name]

    def eui_menu_icon(name, color, size=40):
        return Transform(eui_menu_art("icons/" + name), xysize=(size, size), fit="contain", matrixcolor=TintMatrix(color))

    def eui_menu_logo_icon(path, color):
        """One of the link icons: the shape of the gold picture, filled with the theme's colour."""
        r, g, b = Color(color).rgb
        return Transform(path, xysize=(30, 30), fit="contain", matrixcolor=Matrix([0, 0, 0, r, 0, 0, 0, g, 0, 0, 0, b, 0, 0, 0, 1]))

    def eui_menu_label(label, size=26):
        """(left edge, size) of a button's label: where the design has it, closer to the edge and then smaller when it is long."""
        width = eui_text_size(label, "eui_menu_button_text")[0]
        if width <= 220:
            return 144, size
        return 84, size if width <= 296 else int(size * 296 / float(width))

    class EuiMenuFirstFocus(renpy.Displayable):
        """The first press of an arrow key or the d-pad goes to the main button, although the buttons in the corner are higher up."""

        def render(self, width, height, st, at):
            return renpy.Render(0, 0)

        def event(self, ev, x, y, st):
            focus = renpy.display.focus
            if focus.get_focused() is not None or not any(renpy.map_event(ev, "focus_" + way) for way in ("up", "down", "left", "right")):
                return None
            for f in focus.focus_list:
                if f.x is not None and isinstance(f.widget, renpy.display.behavior.Button):     # in the order of the screen
                    focus.pending_focus_type = "keyboard"
                    focus.change_focus(f)
                    raise renpy.IgnoreEvent()

    class EuiThemeFade(renpy.display.transition.Dissolve):
        """A fade between two themes. The menu takes clicks and keys while it runs."""

        def event(self, ev, x, y, st):
            return self.new_widget.event(ev, x, y, st)

    def eui_menu_next_theme():
        """The next theme. The old one fades into it, unless motion is reduced."""
        if not eui_reduced_motion():
            renpy.transition(renpy.curry(EuiThemeFade)(0.6), layer="screens")
        cycle_main_menu_mode()

init -15:
    # The logo appears, then moves very little (6 px over 2.6 s each way). Neither with Reduce motion on.
    transform eui_menu_logo_in(duration):
        alpha 0.0
        easeout duration alpha 1.0

    transform eui_logo_bob:
        # So slow that whole pixels would show as hops.
        subpixel True
        yoffset 0.0
        ease 2.6 yoffset -6.0
        ease 2.6 yoffset 0.0
        repeat

    # The panel and the two capsules come in after it.
    transform eui_menu_in(duration, delay=0.0, dy=18):
        alpha 0.0 yoffset (dy if duration else 0)
        pause (delay if duration else 0.0)
        easein_cubic duration alpha 1.0 yoffset 0

    # The filled look of a button over its plain one.
    transform eui_menu_fill(duration):
        alpha 0.0
        on idle, selected_idle, insensitive:
            linear duration alpha 0.0
        on hover, selected_hover:
            linear duration alpha 1.0

    # The sparkles on the main button: slow and never fully out, so that nothing flashes.
    transform eui_menu_sparkle(delay=0.0):
        subpixel True
        transform_anchor True
        alpha 0.95 zoom 1.0
        pause delay
        block:
            ease 1.9 alpha 0.45 zoom 0.8
            ease 1.9 alpha 0.95 zoom 1.0
            repeat

    style eui_menu_button is empty:
        xysize EUI_MENU_BUTTON
        focus_mask None
        hover_foreground EuiHoverSkin(Null(), Null(), EuiOutset(EuiContrast(
            Frame(eui_menu_art("ring"), 40, 39, 40, 39), Frame(eui_menu_art("high_contrast/ring"), 40, 39, 40, 39)), 10))

    style eui_menu_button_text is eui_text:
        size 26
        instance "extrabold"
        layout "nobreak"

    style eui_menu_link is empty:
        xysize (52, 52)
        focus_mask None
        hover_foreground EuiHoverSkin(Null(), Null(), EuiOutset(Transform(eui_art("derived/icon_focus_ring", "icon_focus_ring"), xysize=(66, 66)), 7))

    style eui_menu_tile is empty:
        xysize (60, 60)
        focus_mask None
        hover_foreground EuiHoverSkin(Null(), Null(), EuiOutset(EuiContrast(
            eui_menu_art("tile_ring"), eui_menu_art("high_contrast/tile_ring")), 10))

    style eui_menu_note_text is eui_text:
        size EUI_SIZE_LABEL
        instance "extrabold"
        layout "nobreak"

    style eui_menu_version_text is eui_text:
        size 24
        instance "semibold"
        layout "nobreak"

## "Now playing: ..." for the main-menu track, top left for 4 seconds, in the colours of the theme.
screen eui_now_playing(text):
    zorder 150
    $ mode = get_main_menu_mode()
    $ look = eui_menu_look(mode)
    # Never as far as the logo.
    $ tsize = eui_fit_size(text, "eui_menu_note_text", EUI_SIZE_LABEL, 430)
    frame:
        background eui_menu_frame(mode, "button")
        pos (31, 31)
        yminimum 59
        padding (22, 0, 28, 0)
        at eui_toast_motion
        hbox:
            spacing 10
            yalign 0.5
            add eui_menu_icon("music", look["icon"], 30) yalign 0.5
            text text style "eui_menu_note_text" size tsize color look["ink"] yalign 0.5 yoffset eui_label_nudge(tsize) + 1
    timer 4.0 action Hide("eui_now_playing")

# ---------------------------------------------------------------------- layers behind the interface

screen mm_scene_layer(mode, still):
    add im.Scale(get_main_menu_bg_path(), 1920, 1080)

screen mm_character_layer(mode, still):
    # The characters are still part of the background pictures.
    null

screen mm_effects_layer(mode, still):
    if mode == "light" and not still:
        use menu_petals

# ---------------------------------------------------------------------- interface

screen mm_logo(mode, still):
    # game/gui/main_menu/<theme>/logo.png: 760 x 306 here, twice that in the file.
    fixed:
        xysize (760, 306)
        xalign 0.5
        at eui_menu_logo_in(eui_motion(0.8))
        if still:
            add eui_menu_art(mode + "/logo")
        else:
            add eui_menu_art(mode + "/logo") at eui_logo_bob

## One entry of the panel. `main` is the filled button with the sparkles.
screen mm_button(label, icon, action, mode, main=False, tooltip=None, still=False):
    $ look = eui_menu_look(mode)
    $ on = action is not None and renpy.is_sensitive(action)
    $ lx, lsize = eui_menu_label(label)
    $ ix = 92 if lx > 100 else 48
    $ ly = eui_label_nudge(lsize) + 2
    button:
        style "eui_menu_button"
        action action
        tooltip tooltip
        alt label
        at eui_lift
        fixed:
            at (Transform() if on else Transform(alpha=0.5, matrixcolor=SaturationMatrix(0.3)))
            add eui_menu_frame(mode, "button_on" if main else "button")
            if not main:
                add eui_menu_icon(icon, look["icon"]) xcenter ix yalign 0.5
                text label style "eui_menu_button_text" size lsize color look["ink"] xpos lx yalign 0.5 yoffset ly
            # The filled look fades in for the mouse, the keyboard and a controller.
            fixed:
                at eui_menu_fill(eui_motion(0.18))
                add eui_menu_frame(mode, "button_on_hover" if main else "button_on")
                if not main:
                    add eui_menu_icon(icon, "#ffffff") xcenter ix yalign 0.5
                    text label style "eui_menu_button_text" size lsize color "#ffffff" xpos lx yalign 0.5 yoffset ly
            if main:
                add eui_menu_icon(icon, "#ffffff") xcenter ix yalign 0.5
                text label style "eui_menu_button_text" size lsize color "#ffffff" xpos lx yalign 0.5 yoffset ly
                # Sparkles, unless a long label needs their place.
                if on and lx > 100 and lx + eui_text_size(label, "eui_menu_button_text")[0] < 326:
                    for sx, sy, ssize, wait in ((35, 31, 19, 0.0), (342, 30, 15, 1.3), (369, 31, 18, 0.6)):
                        if still:
                            add eui_menu_icon("sparkle", "#ffffff", ssize) xycenter (sx, sy)
                        else:
                            add eui_menu_icon("sparkle", "#ffffff", ssize) xycenter (sx, sy) at eui_menu_sparkle(wait)

screen mm_navigation(slot, mode, still):
    $ entries = [(L("mm_continue"), "bookmark", FileLoad(slot, confirm=False, slot=True), L("mm_tip_continue"))] if slot is not None else []
    $ entries += [
        (L("mm_new_game"), "play", Start(), L("mm_tip_new_game")),
        (L("mm_load_game"), "folder", ShowMenu("load"), L("mm_tip_load_game")),
        (L("mm_settings"), "gear", ShowMenu("preferences"), L("mm_tip_settings")),
        (L("mm_exit"), "power", Quit(confirm=True), L("mm_tip_exit")),
    ]
    $ tall = 146 + EUI_MENU_STEP * len(entries)
    fixed:
        xysize (538, tall)
        xalign 0.5
        ypos 302
        at eui_menu_in(eui_motion(0.45), 0.15)
        add eui_menu_frame(mode, "panel")
        if not eui_high_contrast():
            add eui_menu_art(mode + "/divider") xalign 0.5 ypos -42
            for side in (0, 1):
                add Transform(eui_menu_art(mode + "/sprig_top"), xzoom=(-1.0 if side else 1.0)) xalign (0.945 if side else 0.055) ypos 22
                add Transform(eui_menu_art(mode + "/sprig_bottom"), xzoom=(-1.0 if side else 1.0)) xalign (0.93 if side else 0.07) ypos (tall - 72)
        vbox:
            xalign 0.5
            ypos 66
            spacing EUI_MENU_STEP - EUI_MENU_BUTTON[1]
            for n, (label, icon, action, tip) in enumerate(entries):
                use mm_button(label, icon, action, mode, main=(n == 0), tooltip=tip, still=still)
        if not eui_high_contrast():
            add eui_menu_art(mode + "/blossom") xalign 0.5 ypos (tall - 62)

## A square button with an icon. `label` is the hint next to it, `spoken` what self-voicing reads.
screen mm_tile(icon, action, label, spoken, mode, mark=False):
    $ look = eui_menu_look(mode)
    fixed:
        xysize (60, 60)
        button:
            style "eui_menu_tile"
            action action
            tooltip label
            alt spoken
            at eui_lift
            fixed:
                add EUI_MENU_TILES[mode, "tile"] pos (-10, -10)
                add eui_menu_icon(icon, look["icon"], 38) align (0.5, 0.5)
                fixed:
                    at eui_menu_fill(eui_motion(0.18))
                    add EUI_MENU_TILES[mode, "tile_on"] pos (-10, -10)
                    add eui_menu_icon(icon, "#ffffff", 38) align (0.5, 0.5)
        if mark:
            # Over the ring of the focus.
            add EUI_MENU_TILES[mode, "badge"] xycenter (56, 4)

## Top right: Credits, Extras and News.
screen mm_shortcuts(mode, tips, unread):
    hbox:
        pos (1889, 31)
        xanchor 1.0
        spacing 16
        at eui_menu_in(eui_motion(0.45), 0.3, 0)
        use mm_tile("people", ShowMenu("extra_credits_board"), tips[0], eui_spoken(tips[0], L("mm_tip_credits")), mode)
        use mm_tile("book", ShowMenu("extra_menu"), tips[1], eui_spoken(tips[1], L("mm_tip_extra")), mode)
        use mm_tile("envelope", ShowMenu("news_updates"), tips[2], eui_spoken(tips[2], L("mm_tip_news")), mode, mark=bool(unread))

## The name of an icon-only button, while it is pointed at or has the focus.
screen mm_hint(tip, place, anchor):
    frame:
        background eui_frame("pill", scale=40 / 36.0, tint=EUI_PLUM)
        pos place
        anchor anchor
        yminimum 40
        xmaximum 640
        padding (18, 4)
        text tip style "eui_on_dark_text" size EUI_SIZE_CAPTION yalign 0.5

screen mm_link(image, action, label, mode):
    $ look = eui_menu_look(mode)
    button:
        style "eui_menu_link"
        action action
        tooltip label
        alt label
        at eui_lift
        fixed:
            add eui_menu_logo_icon(image, look["icon"]) align (0.5, 0.5)
            fixed:
                at eui_menu_fill(eui_motion(0.18))
                add Transform(eui_image("derived/mask_circle"), xysize=(52, 52), matrixcolor=TintMatrix("#a53b66" if mode == "dark" and not eui_high_contrast() else look["icon"]))
                add eui_menu_logo_icon(image, "#ffffff") align (0.5, 0.5)

screen mm_divider(mode):
    add Solid(eui_menu_look(mode)["line"]) xysize (2, 38) yalign 0.5

## Bottom left: the links and the theme.
screen mm_links(mode, tips):
    frame:
        background eui_menu_frame(mode, "capsule")
        pos (31, 962)
        ysize 86
        padding (28, 0)
        at eui_menu_in(eui_motion(0.45), 0.3, 0)
        hbox:
            yalign 0.5
            spacing 6
            use mm_link("gui/logos/itch_logo.png", OpenURL(SOCIAL_URL_ITCH), tips[0], mode)
            use mm_link("gui/logos/enderfall_logo.png", OpenURL(SOCIAL_URL_WEBSITE), tips[1], mode)
            use mm_link("gui/logos/discord_logo.png", OpenURL(SOCIAL_URL_DISCORD), tips[2], mode)
            null width 4
            use mm_divider(mode)
            null width 4
            use mm_link(eui_mode_icon(mode), Function(eui_menu_next_theme), tips[3], mode)

## Bottom right: the studio and the game's version. It grows to the left when the words need more room.
screen mm_version(mode):
    $ look = eui_menu_look(mode)
    frame:
        background eui_menu_frame(mode, "capsule")
        pos (1889, 962)
        xanchor 1.0
        ysize 86
        xminimum 404
        padding (31, 0)
        at eui_menu_in(eui_motion(0.45), 0.3, 0)
        hbox:
            align (0.5, 0.5)
            spacing 17
            add eui_menu_icon("enderfall", look["icon"], 38) yalign 0.5
            text "Enderfall" style "eui_menu_version_text" color look["quiet"] yalign 0.5 yoffset eui_label_nudge(24) + 1
            null width 1
            use mm_divider(mode)
            null width 1
            text L("mm_version").format(version=config.version) style "eui_menu_version_text" color look["quiet"] yalign 0.5 yoffset eui_label_nudge(24) + 1

screen main_menu():
    tag menu

    default mm_slot = eui_continue_slot()
    default mm_announced = None
    $ mm_mode = get_main_menu_mode()
    $ mm_track = eui_main_menu_music()
    if mm_announced != mm_track and not renpy.predicting():
        # Announce once per visit to the menu, and again when the theme changes the track.
        $ eui_announce_track(mm_track)
        $ mm_announced = mm_track
    $ mm_still = eui_reduced_motion()
    $ mm_tip = GetTooltip()
    $ mm_tips = (L("mm_tip_itch"), L("mm_tip_website"), L("mm_tip_discord"),
                 get_main_menu_current_mode_label() + " \u00b7 " + get_main_menu_toggle_tooltip())

    $ mm_unread = len(eui_news_unread())
    $ mm_names = (L("mm_credits"), L("mm_extra"),
                  L("mm_news") + (" \u00b7 " + L("nw_unread").format(count=mm_unread) if mm_unread else ""))

    add EuiMenuFirstFocus()
    use mm_scene_layer(mm_mode, mm_still)
    use mm_character_layer(mm_mode, mm_still)
    use mm_effects_layer(mm_mode, mm_still)

    use mm_logo(mm_mode, mm_still)
    use mm_navigation(mm_slot, mm_mode, mm_still)
    use mm_shortcuts(mm_mode, mm_names, mm_unread)
    use mm_links(mm_mode, mm_tips)
    use mm_version(mm_mode)

    if mm_tip in mm_tips:
        use mm_hint(mm_tip, (31, 948), (0.0, 1.0))
    elif mm_tip in mm_names:
        use mm_hint(mm_tip, (1889, 107), (1.0, 0.0))
