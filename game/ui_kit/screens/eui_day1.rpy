## UI Pass 2, Phase C, Stage 3: the bedroom of Day 1, and the two popups of the story, after the concepts day1_room, popup_quest
## and popup_found (docs/ui_pass2/phase-C/concepts).
##
## They replace the screens of the same names in scripts/day1_intro.rpy, which are kept there as ..._legacy. What can be used in the
## room, where it is in the picture, when it is there and where it leads are unchanged. New: names for what can be used in the
## picture, and the way to the pause menu, as in every other room.

# What can be used in the picture: (label it jumps to, (x, y, width, height), icon, language key). The bar at the bottom has the same.
define EUI_DAY1_SPOTS = [
    ("day1_dresser", (520, 360, 260, 240), "ribbon", "wr_dresser"),
    ("day1_bedroom_door", (0, 240, 240, 500), "map", "wr_door"),
    ("day1_bed", (1250, 300, 420, 420), "bed", "wr_bed"),
    ("day1_desk", (260, 760, 360, 220), "book", "wr_desk"),
]

init -1 python:

    # What the story passes to its popup, in capitals -> (language key of the line above the words, icon, colour of the badge).
    EUI_POPUP_KINDS = {
        "NEW QUEST OBTAINED": ("pp_new_quest", "journal", EUI_LAVENDER_2),
        "NEW ROUTES AVAILABLE": ("pp_new_routes", "map", EUI_BADGE_MINT),
        "PLUSHIE FOUND": ("pp_plushie", "paw", EUI_BADGE_ROSE),
    }
    # Titles and words of popups that explain the game. Names of quests and things, and what the story says, stay as written.
    EUI_POPUP_TEXT = {
        "Library and Riverside Park": "pp_routes_title",
        "You can reach the library through the school corridor and the park from your map.": "pp_routes_body",
        "You've discovered a secret.": "pp_secret",
    }

    def eui_popup_words(text):
        return L(EUI_POPUP_TEXT[text]) if text in EUI_POPUP_TEXT else eui_plain(text)

    def eui_day1_map():
        """The picture of the room: with the clothes on the dresser, without them, and without the plushie."""
        if bedroom_clothes_taken and "cat_plush_1" in unlock_set("plushies_found") and renpy.loadable("gui/maps/collectibles_gone.png"):
            return "gui/maps/collectibles_gone.png"
        return "gui/maps/bedroom2.png" if bedroom_clothes_taken else "gui/maps/bedroom1.png"

    def eui_day1_finds():
        """The small things to find in the room now: [(label, rectangle, language key)]"""
        rv = [("day1_secret_picture1", (1570, 360, 90, 120), "wr_look_frame")]
        if day1_plushie_system_introduced and bedroom_clothes_taken and "cat_plush_1" not in unlock_set("plushies_found"):
            rv.append(("day1_secret_plushie1", (860, 400, 70, 180), "wr_look_wardrobe"))
        return rv

screen bedroom_day1_screen():
    tag room
    # Over the quick menu, as the rooms of free roam are: the bar stands in its place, and Menu has everything it has.
    zorder 250
    modal True
    on "show" action Function(renpy.stop_skipping)
    key "game_menu" action ShowMenu("showmenu")
    add eui_picture(eui_day1_map(), (1920, 1080), "cover") or Solid(EUI_PLUM)

    for _label, _rect, _icon, _key in EUI_DAY1_SPOTS + [(l, r, "sparkle", k) for l, r, k in eui_day1_finds()]:
        button:
            id ("day1_spot_" + _label)
            style "empty"
            pos (_rect[0], _rect[1])
            xysize (_rect[2], _rect[3])
            hover_background eui_frame("hotspot")
            action [Function(renpy.stop_skipping), Jump(_label)]
            tooltip ("spot", L(_key), _icon, _rect)
            alt L(_key)

    use eui_world_top("sun", EUI_SKY, L("save_day").format(day=1), L("place_bedroom")):
        use eui_world_button(L("wr_menu"), "gear", ShowMenu("showmenu"), "day1_menu", "Esc")
    use eui_world_dock():
        for _label, _rect, _icon, _key in EUI_DAY1_SPOTS:
            use eui_world_button(L(_key), _icon, [Function(renpy.stop_skipping), Jump(_label)], "day1_action_" + _label)

    $ _tip = GetTooltip()
    if _tip:
        use eui_world_name(_tip[1], _tip[2], _tip[3])

################################################################################
## Popups
################################################################################

## A stitched card with a badge, over the scene. The one button and Esc, Enter or the controller's B go on.
screen eui_story_popup(icon, fill, title, label, words, picture=None):
    $ _large = eui_world_large()
    $ _w = 1240 if _large else 928
    $ _say = eui_spoken(label, title, words)
    add EuiContrast(Solid("#1c1428b8"), Solid("#120c1ce0")) at eui_backdrop_fade
    frame:
        background eui_frame("stitched_shadow")
        align (0.5, 0.5)
        xsize _w
        padding (62, (28 if _large else 42), 62, (32 if _large else 46))
        at eui_pop_in
        vbox:
            xfill True
            fixed:
                xysize (80, 80)
                xalign 0.5
                use eui_badge(icon, 80, fill)
            null height 12
            text title style "eui_title_text" size eui_word_size(title, "eui_title_text", eui_title_size(EUI_SIZE_TITLE), _w - 124) xalign 0.5 text_align 0.5
            if label:
                null height max(2, 10 - eui_line_extra(EUI_SIZE_TITLE))
                text label style "eui_group_text" size EUI_SIZE_LABEL xalign 0.5
            if picture and renpy.loadable(picture):
                null height max(8, 18 - eui_line_extra(EUI_SIZE_TITLE))
                add eui_popup_picture(picture, (_w - 124, 330 if _large else 470)) xalign 0.5
            if words:
                null height max(6, 18 - (0 if picture else eui_line_extra(EUI_SIZE_LABEL)))
                text words style "eui_muted_text" size EUI_SIZE_BODY xalign 0.5 text_align 0.5
            null height max(14, 34 - eui_line_extra(EUI_SIZE_BODY))
            hbox:
                xalign 0.5
                use eui_button(L("pp_continue"), Return(), kind="primary", size="lg", xsize=eui_pill_width(L("pp_continue"), "lg", 300), default_focus=True, alt=eui_spoken(_say, L("pp_continue")), button_id="popup_continue")
    key "game_menu" action Return()
    key pad_config.get_event("cancel") action Return()
    # Also when the mouse was used last, and so nothing has the focus.
    key ["K_RETURN", "K_KP_ENTER", "pad_a_press"] action Return()

init -1 python:

    def eui_popup_picture(path, room):
        """The found picture, whole, with round corners."""
        w, h = renpy.image_size(path)
        k = min(room[0] / float(w), room[1] / float(h))
        size = (int(w * k), int(h * k))
        return eui_picture_card(path, size, "cover")

screen day1_game_ui_popup(title, subtitle="", body=""):
    modal True
    zorder 350
    $ _kind = EUI_POPUP_KINDS.get(title, (None, "sparkle", EUI_LAVENDER_2))
    $ _label = L(_kind[0]) if _kind[0] else eui_plain(title)
    use eui_story_popup(_kind[1], _kind[2], eui_popup_words(subtitle) if subtitle else _label, _label if subtitle else None, eui_popup_words(body) if body else None)

screen day1_secret_discovered_popup(image_path, message="You've discovered a secret."):
    modal True
    zorder 300
    key "dismiss" action Return()
    use eui_story_popup("frame", "#f6e5bc", eui_popup_words(message), None, L("pp_secret_body"), image_path)
