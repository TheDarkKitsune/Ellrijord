## UI Pass 2, Phase C, Stage 3: free roam. The room, Mini Tsuki's tutorial, the town map, waiting and the reminders, after the
## concepts room_*, town_map, wait and help (docs/ui_pass2/phase-C/concepts).
##
## They replace the screens of components/exploration.rpy, which are kept there as ..._legacy. The rules, the clock, the places
## and what each button returns to day2_free_roam (scripts/exploration.rpy, scripts/day2_intro.rpy) are unchanged, and so are the
## keys (M, I, W, H, Esc). Two things are new for the player:
##   * a place that can't be reached yet says why, also in the room and with the keyboard;
##   * on the map a place is chosen first, and then travelled to (the button, or the same place again).

define EUI_WORLD_GOLD = "#f6d3a4"

# (command, target) of a room's actions -> (icon, language key). A way to another room is an action "travel".
define EUI_WORLD_ACTIONS = {
    ("pc", None): ("cards", "wr_pc"), ("look", "dresser"): ("ribbon", "wr_dresser"), ("rest", None): ("bed", "wr_rest"), ("look", "room"): ("sparkle", "wr_look"),
    ("breakfast", None): ("mug", "wr_breakfast"), ("fishing", None): ("bubbles", "wr_fish"), ("fishing_journal", None): ("journal", "wr_fish_journal"),
}

# What can be used in the picture of the bedroom: (command, target, (x, y, width, height), icon, language key).
define EUI_WORLD_SPOTS = [
    ("travel", "hallway", (35, 260, 340, 510), "map", "wr_room_door"),
    ("pc", None, (160, 790, 470, 250), "cards", "wr_use_pc"),
    ("look", "dresser", (620, 330, 270, 270), "ribbon", "wr_dresser"),
    ("rest", None, (1110, 300, 520, 330), "bed", "wr_rest"),
]
# The small things to find, once each: (id, target, the set they are remembered in, rectangle, language key).
define EUI_WORLD_FINDS = [
    ("picture1", "picture1", "picture_frames_found", (1570, 360, 90, 120), "wr_look_frame"),
    ("cat", "cat_plush_1", "plushies_found", (860, 400, 70, 180), "wr_look_wardrobe"),
]
# On the town map (1536 x 1024): where the name of each place goes, as shares of its width and height.
define EUI_WORLD_PINS = {
    "hallway": (0.44, 0.80), "school_gate": (0.36, 0.475), "town_centre": (0.81, 0.55), "park": (0.17, 0.335), "forest": (0.26, 0.145), "forest_lake": (0.49, 0.195),
}

define eui_room_keys = EuiScrollKeys("ell_world_room", ["wr_people"])
define eui_map_keys = EuiScrollKeys("ell_world_map", ["tm_list"], below="world_map_travel")

init -1 python:

    def eui_world_large():
        return _preferences.font_size > 1.2

    def eui_world_time(minutes):
        return "{:02d}:{:02d}".format(minutes // 60, minutes % 60)

    def eui_world_when():
        return " · ".join((L("save_day").format(day=ell_day), L("save_time_" + ell_time_of_day), ell_world_clock()))

    def eui_world_sky():
        """(icon, colour) of the badge for the time of day."""
        return ("moon", EUI_PLUM_2) if ell_time_of_day == "night" else ("sun", EUI_WORLD_GOLD if ell_time_of_day == "evening" else EUI_SKY)

    def eui_world_place(location):
        return L("place_" + location)

    def eui_world_key(cap):
        """The key cap, or None while the player uses a controller: these keys have no controller button."""
        return None if pad_config.is_using_controller() else cap

    def eui_world_cap(cap):
        """(width, height) of a key cap on a button. Its height leaves out the extra room between lines."""
        w, h = eui_text_size(cap, "eui_keycap_text")
        return int(max(58 if len(cap) > 2 else 32, w + 18)), int(max(30, h - eui_line_extra(EUI_SIZE_CAPTION)))

    def eui_world_hours(location):
        """(opens, closes) in minutes, read from the game's own rule, or None for a place that is always open."""
        day = [m for m in range(0, 1440, 15) if ell_world_open_at(location, m)]
        if not day or len(day) == 96:
            return None
        return day[0], day[-1] + (15 if ell_world_open_at(location, day[-1] + 1) else 0)

    def eui_world_reason(location):
        """Why the player can't go there now, or "". The same as ell_world_travel_reason, in the player's language."""
        if not ell_world_travel_reason(location):
            return ""
        if not ell_world_location_unlocked(location):
            return L("wr_why_forest" if location == "forest" else "wr_why_bulletin")
        hours = eui_world_hours(location)
        return L("wr_why_hours").format(opens=eui_world_time(hours[0]), closes=eui_world_time(hours[1])) if hours else L("wr_locked")

    def eui_world_actions():
        """[(label, command, target, icon)] of the room, from the game's own list."""
        rv = []
        for caption, cmd, target in ell_world_room_actions():
            if cmd == "travel":
                rv.append((eui_world_place(target), cmd, target, "map"))
            elif cmd == "class":
                rv.append((L("wr_class_morning" if ell_world_minutes < 720 else "wr_class_afternoon"), cmd, target, "book"))
            else:
                icon, key = EUI_WORLD_ACTIONS.get((cmd, target), ("sparkle", None))
                rv.append((L(key) if key else caption, cmd, target, icon))
        return rv

    def eui_world_tutorial():
        """(step, words, number, total) of the step that is shown."""
        step = ELL_WORLD_TUTORIAL[ell_world_tutorial_step][0]
        return step, L("wt_" + step).format(hub=L("hub_title"), place=L("place_hallway")), ell_world_tutorial_step + 1, len(ELL_WORLD_TUTORIAL)

    def eui_map_places():
        """What the town map shows of every place. ok: the player can go there now."""
        rv = []
        for i, _caption, _x, _y in ELL_WORLD_MAP_DESTINATIONS:
            known, ok = ell_world_location_unlocked(i), not ell_world_travel_reason(i)
            here = ELL_WORLD_LOCATIONS[i]["area"] == ELL_WORLD_LOCATIONS[ell_world_location]["area"] and (i == ell_world_location or ell_world_location not in EUI_WORLD_PINS)
            cost, hours = ell_world_travel_cost(i), eui_world_hours(i)
            opened = (L("tm_until").format(time=eui_world_time(hours[1])) if hours else L("tm_always")) if ok else L("tm_opens").format(time=eui_world_time(hours[0])) if known and hours else L("wr_locked")
            rv.append(dict(id=i, name=L({"hallway": "hub_home", "school_gate": "hub_school"}.get(i, "place_" + i)), ok=ok, known=known, here=here,
                           state=L("tm_here") if here else opened, cost=(L("tm_minutes").format(count=cost) if cost else L("tm_free")) if ok else "",
                           words=eui_world_reason(i) if not known else " · ".join([L("tm_here")] * here + [opened] + ([L("tm_away").format(count=cost)] if ok and cost else []))))
        return rv

    def eui_map_first():
        """The place that is chosen when the map opens: where the player is."""
        return next((p["id"] for p in eui_map_places() if p["here"]), "hallway")

    def eui_help_height(cards, width):
        """The height of a row of cards: that of the one with the most words."""
        title = eui_text_size("Tg", "eui_row_text")[1]
        return int(max(112, 34 + title + max(0, 4 - eui_line_extra(EUI_SIZE_BODY)) + max(Text(c[3], style="eui_muted_text").size(width - 108)[1] for c in cards)))

    def eui_focus_keys(widget_id):
        """For the keyboard and the controller: starts at this control, also when the list has to scroll to it."""
        if renpy.display.focus.focus_type == "keyboard":
            eui_focus_on(widget_id)

    def eui_wait_rows():
        """[(value, label, icon, until)]"""
        after = ell_world_next_period()
        next_icon = "moon" if after >= 1260 else "sun"
        return [(15, L("wa_15"), "mug", min(1380, ell_world_minutes + 15)), (60, L("wa_60"), "book", min(1380, ell_world_minutes + 60)), ("next", L("wa_next"), next_icon, after)]

    def eui_help_cards():
        """[(icon, title, key, words)]"""
        return [("map", L("wr_map"), "M", L("hl_map")), ("journal", L("hub_title"), "I", L("hl_hub")), ("moon", L("wr_wait"), "W", L("hl_wait")),
                ("heart", L("hl_people"), None, L("hl_people_body")), ("book", L("hl_class"), None, L("hl_class_body")), ("bed", L("hl_home"), None, L("hl_home_body"))]

    def eui_world_status_width(when, place):
        """The width of the card with the time and the place."""
        return 66 + 18 + 48 + int(max(eui_text_size(when, "eui_muted_text")[0], eui_text_size(place, "eui_lead_text")[0]))

################################################################################
## Parts
################################################################################

## When and where: top left in every room.
screen eui_world_status(icon, fill, when, place, target=False):
    frame:
        style "empty"
        background eui_frame("shadow")
        if target:
            foreground eui_frame("target")
        padding (18, 12, 30, 12 - eui_line_extra(EUI_SIZE_LEAD))
        hbox:
            spacing 18
            use eui_badge(icon, 66, fill)
            vbox:
                yalign 0.5
                spacing 0 - eui_line_extra(EUI_SIZE_SMALL)
                text when style "eui_muted_text"
                text place style "eui_lead_text"

## A round button with a sign, a label and the key that does the same.
screen eui_world_button(label, icon, action, button_id, cap=None, sensitive=True, target=False, tooltip=None, alt=None, locked=False, default_focus=False):
    button:
        id button_id
        style "eui_button_md"
        action action
        sensitive sensitive
        tooltip tooltip
        default_focus default_focus
        alt (alt or label)
        if target:
            foreground eui_frame("target")
        at eui_lift
        # Without its cap a button stays as wide, and the label moves to the middle. Otherwise the buttons would move away under the
        # mouse at its first click after a controller, and the click would land on another one.
        $ _cap = eui_world_cap(cap) if cap else None
        $ _shown = bool(cap and eui_world_key(cap))
        hbox:
            spacing 10
            align (0.5, 0.5)
            xoffset ((_cap[0] + 10) // 2 if _cap and not _shown else 0)
            add eui_icon("lock" if locked else icon, 28, alpha=(None if sensitive else 0.5)) yalign 0.5
            text label style "eui_button_md_text" size EUI_BUTTON_SIZES["md"][1] yalign 0.5 yoffset eui_label_nudge(EUI_BUTTON_SIZES["md"][1]):
                if locked:
                    color eui_color(EUI_MUTED)
            if _shown:
                fixed:
                    xysize _cap
                    yalign 0.5
                    use eui_keycap(cap, wide=len(cap) > 2, ysize=_cap[1])
            elif _cap:
                null width _cap[0] height _cap[1]

## The bar at the bottom: what can be done here.
screen eui_world_dock():
    frame:
        style "empty"
        background eui_frame("shadow")
        padding (32, 18, 32, 20)
        align (0.5, 1.0)
        yoffset -28
        hbox:
            spacing 28
            text L("wr_around") style "eui_lead_text" yalign 0.5 yoffset eui_label_nudge(EUI_SIZE_LEAD)
            hbox:
                # A whole number: a fraction would be a share of the room there is.
                xmaximum int(1560 - 92 - eui_text_size(L("wr_around"), "eui_lead_text")[0])
                yalign 0.5
                box_wrap True
                spacing 14
                box_wrap_spacing 12
                transclude

## The name of something in the room, by its outline. It stands below it, or above it near the bar.
screen eui_world_name(label, icon, rect):
    $ _nm_w = eui_text_size(label, "eui_button_md_text")[0] + 38 + 52
    $ _nm_low = rect[1] + rect[3] > 900
    frame:
        style "empty"
        background eui_frame("ctl_normal")
        padding (26, 11)
        xpos int(max(20, min(1900 - _nm_w, rect[0] + rect[2] / 2.0 - _nm_w / 2.0)))
        ypos (rect[1] - 14 if _nm_low else rect[1] + rect[3] + 14)
        yanchor (1.0 if _nm_low else 0.0)
        at eui_fade_in(EUI_MOTION_FAST)
        hbox:
            spacing 10
            add eui_icon(icon, 28) yalign 0.5
            text label style "eui_label_text" size EUI_BUTTON_SIZES["md"][1] instance "extrabold" yalign 0.5 yoffset eui_label_nudge(EUI_BUTTON_SIZES["md"][1])

## The time and the place, and the way to the pause menu: what every room has. The caller adds the buttons between them.
screen eui_world_top(icon, fill, when, place, target=False):
    fixed:
        pos (28, 24)
        fit_first True
        use eui_world_status(icon, fill, when, place, target)
    vbox:
        pos (1892, 30)
        xanchor 1.0
        spacing 26
        hbox:
            xalign 1.0
            xmaximum (1864 - 40 - eui_world_status_width(when, place))
            box_wrap True
            box_align 1.0
            spacing 12
            box_wrap_spacing 12
            transclude

################################################################################
## The room
################################################################################

screen ell_world_room():
    tag room
    zorder 250
    modal True
    default wr_told = None              # a locked place whose reason was asked for
    default wr_adj = ui.adjustment()
    add ell_world_background()
    on "show" action Function(renpy.stop_skipping)
    key "game_menu" action ShowMenu("showmenu")
    if ell_world_tutorial_action_allowed("map"):
        key "K_m" action Return(("map", None))
    if ell_world_tutorial_action_allowed("inventory"):
        key "K_i" action Return(("inventory", None))
    if not ell_world_tutorial_active:
        key "K_w" action Return(("wait", None))
        key "K_h" action Return(("help", None))
    else:
        # Without this, H would hide the whole interface, which is what the engine does with it.
        key "K_h" action NullAction()

    $ wr_step = ELL_WORLD_TUTORIAL[ell_world_tutorial_step][0] if ell_world_tutorial_active else None
    $ wr_free = not ell_world_tutorial_active
    $ wr_tip = GetTooltip()

    if wr_step:
        add EuiContrast(Solid("#2a1f3240"), Solid("#120c1c80"))

    if ell_world_location == "bedroom":
        for _cmd, _target, _rect, _icon, _key in EUI_WORLD_SPOTS:
            button:
                id ("world_hotspot_" + _cmd)
                style "empty"
                pos (_rect[0], _rect[1])
                xysize (_rect[2], _rect[3])
                hover_background eui_frame("hotspot")
                if wr_step in ("pc", "door") and ell_world_tutorial_action_allowed(_cmd, _target):
                    foreground eui_frame("target")
                action Return((_cmd, _target))
                sensitive ell_world_tutorial_action_allowed(_cmd, _target)
                tooltip ("spot", L(_key), _icon, _rect)
                alt L(_key)
        if wr_free:
            for _id, _target, _known, _rect, _key in EUI_WORLD_FINDS:
                if _target not in unlock_set(_known):
                    button:
                        id ("world_collect_" + _id)
                        style "empty"
                        pos (_rect[0], _rect[1])
                        xysize (_rect[2], _rect[3])
                        hover_background eui_frame("hotspot")
                        action Return(("collect", _target))
                        tooltip ("spot", L(_key), "sparkle", _rect)
                        alt L(_key)

    $ wr_sky = eui_world_sky()
    use eui_world_top(wr_sky[0], wr_sky[1], eui_world_when(), eui_world_place(ell_world_location), wr_step == "time"):
        use eui_world_button(L("wr_map"), "map", Return(("map", None)), "world_map", "M", ell_world_tutorial_action_allowed("map"), wr_step == "map", default_focus=(wr_step == "map"))
        use eui_world_button(L("hub_title"), "journal", Return(("inventory", None)), "world_inventory", "I", ell_world_tutorial_action_allowed("inventory"), wr_step == "inventory", default_focus=(wr_step == "inventory"))
        use eui_world_button(L("wr_wait"), "moon", Return(("wait", None)), "world_wait", "W", wr_free)
        use eui_world_button(L("wr_help"), "note", Return(("help", None)), "world_help", "H", wr_free)
        use eui_world_button(L("wr_menu"), "gear", ShowMenu("showmenu"), "world_pause", "Esc")

    if wr_free:
        use eui_world_people(wr_adj)

    use eui_world_dock():
        for _label, _cmd, _target, _icon in eui_world_actions():
            $ _why = eui_world_reason(_target) if _cmd == "travel" and wr_free else ""
            $ _open = ell_world_tutorial_action_allowed(_cmd, _target)
            if _why:
                # A place that is closed stays in the list and says why. Pressing it goes nowhere.
                use eui_world_button(_label, _icon, SetScreenVariable("wr_told", _target), "world_action_{}_{}".format(_cmd, _target), locked=True, tooltip=("why", _label, _why), alt=eui_spoken(_label, L("wr_locked"), _why))
            else:
                use eui_world_button(_label, _icon, Return((_cmd, _target)), "world_action_{}_{}".format(_cmd, _target), sensitive=_open, target=(wr_step in ("pc", "door") and _open), default_focus=(bool(wr_step) and _open))

    if wr_tip and wr_tip[0] == "spot":
        use eui_world_name(wr_tip[1], wr_tip[2], wr_tip[3])
    if wr_free:
        $ _told = ("why", eui_world_place(wr_told), eui_world_reason(wr_told)) if wr_told and wr_told in ELL_WORLD_LOCATIONS[ell_world_location]["links"] and eui_world_reason(wr_told) else None
        $ _why = wr_tip if wr_tip and wr_tip[0] == "why" else _told
        if _why:
            use eui_world_hint(_why[1], _why[2], (0.5, 1.0), (960, (800 if eui_world_large() else 930)))
    else:
        use eui_world_guide(wr_step)
    add eui_room_keys

## A small card with a rose line and what it means.
screen eui_world_hint(title, words, anchor, at_pos, xsize=400):
    frame:
        style "empty"
        background eui_frame("stitched_shadow")
        padding (28, 20, 28, 24)
        anchor anchor
        pos at_pos
        xsize (560 if eui_world_large() else xsize)
        at eui_fade_in(EUI_MOTION_FAST)
        vbox:
            spacing max(0, 4 - eui_line_extra(EUI_SIZE_GROUP))
            text title style "eui_group_text"
            text words style "eui_small_text"

screen eui_world_people(adj):
    $ _people = ell_world_occupants()
    $ _wide = eui_world_large()
    $ _tip = GetTooltip()
    # Below the buttons, which take a second line when large text needs it.
    $ _top = 232 if _wide else 120
    if not _people:
        frame:
            style "empty"
            background eui_frame("shadow")
            padding (24, 16, 30, 18)
            pos (1892, _top)
            xanchor 1.0
            hbox:
                spacing 14
                add eui_icon("heart", 32) yalign 0.5
                text L("wr_quiet") style "eui_muted_text" yalign 0.5 yoffset eui_label_nudge(EUI_SIZE_SMALL)
    else:
        $ _h = 60 if _wide else 74
        $ _rows = len(_people) if _wide else (len(_people) + 1) // 2
        frame:
            style "empty"
            background eui_frame("shadow")
            padding (22, 16, 14, 14)
            pos (1892, _top)
            xanchor 1.0
            xsize 470
            vbox:
                spacing 6
                text L("wr_whos_here") style "eui_lead_text" xpos EUI_FOCUS_PAD
                use eui_list("wr_people", adj, 434, min(_rows * (_h + 10) - 10 + 2 * EUI_FOCUS_PAD, 500 if _wide else 590)):
                    # Not a vpgrid: that cuts off the ring around the chosen one.
                    grid (1 if _wide else 2) _rows:
                        allow_underfull True
                        spacing 10
                        for _npc in _people:
                            $ _name = eui_plain(ELL_WORLD_NPCS[_npc]["name"])
                            button:
                                id ("world_npc_" + _npc)
                                style "eui_card_button"
                                xysize ((402 if _wide else 196), _h)
                                padding (5, 0, 12, 0)
                                action Return(("talk", _npc))
                                tooltip ("talk", _npc)
                                alt eui_spoken(L("wr_talk").format(name=_name), L("wr_talk_time"))
                                at eui_lift
                                hbox:
                                    spacing 10
                                    yalign 0.5
                                    add Transform(ELL_WORLD_NPCS[_npc]["portrait"], xysize=(_h - 10, _h - 10), fit="contain") yalign 0.5
                                    text _name style "eui_card_button_text" size eui_fit_size(_name, "eui_card_button_text", EUI_SIZE_LABEL, 300 if _wide else 104) yalign 0.5 yoffset eui_label_nudge(EUI_SIZE_LABEL)
        if _tip and _tip[0] == "talk":
            use eui_world_hint(L("wr_talk").format(name=eui_plain(ELL_WORLD_NPCS[_tip[1]]["name"])), L("wr_talk_time"), (1.0, 0.0), (1892 - 470 - 26, _top + 64))

## Mini Tsuki's tutorial, over the room.
screen eui_world_guide(step):
    $ _step, _words, _count, _total = eui_world_tutorial()
    $ _w = 1330 if eui_world_large() else 1080
    frame:
        style "empty"
        background eui_frame("stitched_shadow")
        padding (34, 30, 38, 32)
        # Clear of the door while it is the one to try.
        pos ((430 if step == "door" else 60), 772)
        yanchor 1.0
        xsize _w
        at eui_fade_in
        hbox:
            spacing 30
            add Transform(ELL_WORLD_NPCS["tsuki"]["portrait"], xysize=(170, 172), fit="contain")
            vbox:
                spacing 12
                xsize (_w - 72 - 200)
                text L("wt_guide") style "eui_lead_text"
                text _words style "eui_text"
                null height 4
                hbox:
                    spacing 14
                    if step in ("welcome", "time", "finish"):
                        use eui_button(L("wt_go" if step == "finish" else "wt_next"), Return(("tutorial_next", None)), kind="primary", default_focus=True, alt=eui_spoken(_words, L("wt_go" if step == "finish" else "wt_next")), button_id="world_tutorial_next")
                    use eui_button(L("wt_skip"), Return(("tutorial_skip", None)), button_id="world_tutorial_skip")
                    text L("wt_step").format(count=_count, total=_total) style "eui_caption_text" yalign 0.5 yoffset eui_label_nudge(EUI_SIZE_CAPTION)

################################################################################
## The town map
################################################################################

screen ell_world_map(tutorial=False):
    modal True
    zorder 250
    tag world_map
    default tm_place = eui_map_first()
    default tm_adj = ui.adjustment()
    on "show" action Function(eui_focus_keys, "tm_row_" + tm_place)
    use eui_page(L("tm_title"), "map", L("wr_back"), Return("cancel"), back_id="world_map_back", scene=ell_world_background())
    $ tm_places = eui_map_places()
    $ tm_now = next(p for p in tm_places if p["id"] == tm_place)
    $ tm_go = tm_now["ok"] and not tutorial and tm_place != ell_world_location

    frame:
        style "empty"
        background eui_frame("shadow")
        pos (64, 156)
        xysize (1210, 866)
        padding (16, 16)
        fixed:
            # The picture is 3:2 and fills the frame: its sides are cut by a few pixels.
            add eui_picture_card(ell_world_map_art(), (1178, 834), "cover")
            for _p in tm_places:
                $ _x, _y = EUI_WORLD_PINS[_p["id"]]
                $ _size = 21.0 / _preferences.font_size
                button:
                    id ("world_destination_" + _p["id"])
                    style "eui_button_md"
                    pos (int(589 + (_x - 0.5) * 1251), int(_y * 834))
                    anchor (0.5, 0.5)
                    xpadding 20
                    # Chosen first, then travelled to. The words don't grow with the player's text: the list beside the map does.
                    action (Return(_p["id"]) if tm_go and _p["id"] == tm_place else SetScreenVariable("tm_place", _p["id"]))
                    selected (_p["id"] == tm_place)
                    sensitive (_p["ok"] and not tutorial)
                    alt eui_spoken(_p["name"], _p["words"])
                    at eui_lift
                    hbox:
                        spacing 8
                        align (0.5, 0.5)
                        add eui_icon("map" if _p["known"] else "lock", 26, alpha=(None if _p["ok"] else 0.6)) yalign 0.5
                        text _p["name"] style "eui_button_md_text" size int(_size) yalign 0.5 yoffset int(eui_label_nudge(_size))
                if _p["here"]:
                    add eui_image("Map/player_marker") pos (int(589 + (_x - 0.5) * 1251), int(_y * 834) - 24) anchor (0.5, 1.0)

    frame:
        style "empty"
        background eui_frame("shadow")
        pos (1294, 156)
        xysize (562, 866)
        padding (30, 26, 18, 24)
        side "t c b":
            spacing 12
            vbox:
                spacing max(2, 10 - eui_line_extra(EUI_SIZE_CAPTION))
                hbox:
                    use eui_tag(eui_world_when(), EUI_PINK_2, EUI_TAG_ROSE)
                text tm_now["name"] style "eui_heading_text" size eui_fit_size(tm_now["name"], "eui_heading_text", eui_title_size(EUI_SIZE_HEADING), 500)
                text tm_now["words"] style "eui_muted_text" xmaximum 500
                if not eui_world_large():
                    # Large text needs the room for the list itself.
                    add eui_line() xysize (502, 1)
                    use eui_group_label(L("hub_places"))
            use eui_list("tm_list", tm_adj):
                vbox:
                    spacing 6
                    for _p in tm_places:
                        button:
                            id ("tm_row_" + _p["id"])
                            style "eui_card_button"
                            xsize 484
                            yminimum 70
                            padding (18, 8)
                            action (Return(_p["id"]) if tm_go and _p["id"] == tm_place else SetScreenVariable("tm_place", _p["id"]))
                            selected (_p["id"] == tm_place)
                            default_focus (_p["id"] == tm_place)
                            alt eui_spoken(_p["name"], _p["words"])
                            side "l c r":
                                xfill True
                                spacing 14
                                yalign 0.5
                                add eui_icon("map" if _p["known"] else "lock", 32) yalign 0.5
                                vbox:
                                    yalign 0.5
                                    spacing 0 - eui_line_extra(EUI_SIZE_LABEL)
                                    text _p["name"] style "eui_card_button_text" size eui_fit_size(_p["name"], "eui_card_button_text", EUI_SIZE_LABEL, 290)
                                    text _p["state"] style "eui_caption_text"
                                text _p["cost"] style "eui_label_text" size eui_fit_size(_p["cost"], "eui_label_text", EUI_SIZE_LABEL, 100) yalign 0.5 yoffset eui_label_nudge(EUI_SIZE_LABEL)
            vbox:
                xsize 502
                if tutorial:
                    text L("tm_tutorial") style "eui_small_text" text_align 0.5 xalign 0.5
                else:
                    fixed:
                        fit_first True
                        xalign 0.5
                        use eui_button(L("tm_travel").format(place=tm_now["name"]) if not tm_now["here"] or tm_go else L("tm_here"), Return(tm_place), kind="primary", icon="map", sensitive=tm_go, xsize=502, button_id="world_map_travel")
    add eui_map_keys

################################################################################
## Waiting, and the reminders
################################################################################

screen ell_world_wait():
    modal True
    zorder 250
    key "game_menu" action Return("cancel")
    key pad_config.get_event("cancel") action Return("cancel")
    $ _large = eui_world_large()
    $ _late = ell_world_minutes >= 1380
    $ _words = L("wa_late" if _late else "wa_body").format(time=ell_world_clock())
    add ell_world_background()
    add EuiContrast(Solid("#1c1428b8"), Solid("#120c1ce0"))
    frame:
        background eui_frame("stitched_shadow")
        align (0.5, 0.5)
        xsize (1240 if _large else 928)
        padding (62, (28 if _large else 42), 62, (32 if _large else 44))
        at eui_pop_in
        vbox:
            xfill True
            fixed:
                xysize (80, 80)
                xalign 0.5
                use eui_badge("moon", 80, EUI_LAVENDER_2)
            null height 12
            text L("wa_title") style "eui_title_text" size eui_title_size(EUI_SIZE_TITLE) xalign 0.5 text_align 0.5
            null height max(4, 12 - eui_line_extra(EUI_SIZE_TITLE))
            text _words style "eui_muted_text" size EUI_SIZE_BODY xalign 0.5 text_align 0.5
            null height max(12, 28 - eui_line_extra(EUI_SIZE_BODY))
            vbox:
                spacing 12
                for _value, _label, _icon, _until in eui_wait_rows():
                    button:
                        id ("world_wait_" + str(_value))
                        style "eui_card_button"
                        xfill True
                        yminimum 74
                        padding (24, 10)
                        action Return(_value)
                        sensitive not _late
                        default_focus (_value == 15)
                        alt eui_spoken(_words if _value == 15 else None, _label, L("wa_until").format(time=eui_world_time(_until)))
                        at eui_lift
                        side "l c r":
                            xfill True
                            spacing 18
                            yalign 0.5
                            add eui_icon(_icon, 40, alpha=(0.5 if _late else None)) yalign 0.5
                            text _label style "eui_card_button_text" yalign 0.5 yoffset eui_label_nudge(EUI_SIZE_BODY)
                            text ("" if _late else L("wa_until").format(time=eui_world_time(_until))) style "eui_muted_text" yalign 0.5 yoffset eui_label_nudge(EUI_SIZE_SMALL)
            null height 28
            hbox:
                xalign 0.5
                use eui_world_button(L("wr_back"), "close", Return("cancel"), "world_wait_back", "Esc", default_focus=_late)

screen ell_world_help():
    modal True
    zorder 250
    default hl_adj = ui.adjustment()
    key "game_menu" action Return("cancel")
    key pad_config.get_event("cancel") action Return("cancel")
    $ _large = eui_world_large()
    $ _w = 1680 if _large else 1360
    add ell_world_background()
    add EuiContrast(Solid("#1c1428b8"), Solid("#120c1ce0"))
    frame:
        background eui_frame("stitched_shadow")
        align (0.5, 0.5)
        xsize _w
        padding (52, (24 if _large else 36), 52, (28 if _large else 40))
        at eui_pop_in
        vbox:
            xfill True
            add Transform(ELL_WORLD_NPCS["tsuki"]["portrait"], xysize=((80, 81) if _large else (96, 97)), fit="contain") xalign 0.5
            null height 8
            text L("hl_title") style "eui_title_text" size eui_fit_size(L("hl_title"), "eui_title_text", eui_title_size(EUI_SIZE_TITLE), _w - 110) xalign 0.5
            null height max(2, 8 - eui_line_extra(EUI_SIZE_TITLE))
            text L("hl_save") style "eui_muted_text" xalign 0.5 text_align 0.5
            null height max(10, 24 - eui_line_extra(EUI_SIZE_SMALL))
            if _large:
                use eui_details("ell_world_help", "hl_view", hl_adj, _w - 104, 560):
                    use eui_help_grid((_w - 104 - 26 - 14) // 2)
            else:
                use eui_help_grid((_w - 104 - 14) // 2)
            null height 26
            hbox:
                xalign 0.5
                spacing 18
                if ell_world_location == "bedroom":
                    use eui_button(L("hl_replay"), Return("replay"), icon="fox", button_id="world_replay")
                use eui_world_button(L("wr_back"), "close", Return("cancel"), "world_help_back", "Esc", default_focus=True)

screen eui_help_grid(width):
    use eui_card_grid(eui_help_cards(), width)

## cards: (icon, title, key or None, words), two in a row. Also the lessons of the minigames.
screen eui_card_grid(cards, width):
    $ _cards = cards
    vbox:
        spacing 14
        for _n in range(0, len(_cards), 2):
            $ _high = eui_help_height(_cards[_n:_n + 2], width)
            hbox:
                spacing 14
                for _icon, _title, _cap, _words in _cards[_n:_n + 2]:
                    frame:
                        style "eui_card_frame"
                        padding (22, 16, 22, 18)
                        xysize (width, _high)
                        hbox:
                            spacing 18
                            add eui_icon(_icon, 44)
                            vbox:
                                spacing max(0, 4 - eui_line_extra(EUI_SIZE_BODY))
                                hbox:
                                    spacing 12
                                    text _title style "eui_row_text" yalign 0.5 yoffset eui_label_nudge(EUI_SIZE_BODY)
                                    if _cap and eui_world_key(_cap):
                                        fixed:
                                            fit_first True
                                            yalign 0.5
                                            use eui_keycap(_cap)
                                text _words style "eui_muted_text" xmaximum (width - 108)
