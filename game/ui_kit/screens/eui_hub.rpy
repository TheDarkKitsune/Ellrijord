## Ellrijord UI kit (UI Pass 2, Phase C, C8): the Player Hub, after the boards "hub" and "hub_*".
##
## Seven pages in one journal: Overview, Quests, Inventory, Collectibles, Characters, Achievements, Map.
##
## Everything here is read from the game: quests.rpy, inventory_core.rpy, exploration.rpy, achievements.rpy and the character notes
## in custom_inventory_menu.rpy. Nothing is stored by looking. Collectibles, Characters and Achievements are drawn by the same
## screens as in Extras (eui_extras.rpy, eui_achievements.rpy), so both always say the same.
##
## Left out on purpose, by the owner's decisions of 2026-12-25: quest pins and steps (the game has no such data), travelling from
## the map, and the hearts of a relationship. The hearts' numbers are still in ell_inventory_character_items().

define EUI_HUB_TABS = [
    ("overview", "sun", "hub_overview"), ("quests", "journal", "hub_quests"), ("inventory", "book", "hub_inventory"),
    ("collectibles", "paw", "hub_collectibles"), ("characters", "fox", "ex_char"), ("achievements", "star", "ex_ach"), ("map", "map", "hub_map"),
]
define EUI_HUB_QUEST_ICONS = {"story": "journal", "collection": "paw"}
define EUI_HUB_PARTS = ("overview", "lore", "relationships", "routine")

# The owner's plan of the house (gui/ellrijord/Map/house_blank.png, 737 x 790): where the rooms are that can be visited, as
# (x, y, width, height), then where the name goes. The other rooms are drawn faintly.
define EUI_HUB_HOUSE = {
    "kitchen": ([(203, 97, 344, 184)], (203, 97, 344, 184)),
    "hallway": ([(201, 285, 350, 70), (201, 354, 93, 233)], (201, 285, 350, 70)),
    "bedroom": ([(203, 610, 173, 153)], (203, 610, 173, 153)),
}
define EUI_HUB_HOUSE_CLOSED = [(27, 286, 171, 96), (27, 386, 171, 177), (298, 359, 190, 153), (551, 286, 49, 68), (555, 27, 156, 252), (608, 278, 103, 98)]
# On the town map (1536 x 1024): the middle of each place, as shares of its width and height.
define EUI_HUB_TOWN = {
    "hallway": (0.44, 0.78), "school_gate": (0.36, 0.475), "town_centre": (0.83, 0.55), "park": (0.16, 0.335), "forest": (0.29, 0.17), "forest_lake": (0.47, 0.17),
}

define eui_hub_keys = EuiScrollKeys("inventory_menu", ["hb_list", "hb_view"])

init -2 python:
    import types as _eui_hub_types

    # ------------------------------------------------------------------ now

    def eui_hub_now():
        """when: day and time, or the DLC's name. place: where the player is, once the game keeps track of it (Day 2)."""
        dlc = eui_story_dlc()
        time = ell_time_of_day if ell_time_of_day in ("morning", "midday", "afternoon", "evening", "night") else None
        when = dlc.replace("_", " ").title() if dlc else L("save_day").format(day=ell_day) + (" · " + L("save_time_" + time) if time else "")
        place = ell_world_location if not dlc and ell_day >= 2 and ell_world_location in ELL_WORLD_LOCATIONS else None
        return _eui_hub_types.SimpleNamespace(when=when, icon="moon" if time in ("evening", "night") and not dlc else "sun", dlc=dlc, place=place,
                                              name=eui_plain(" ".join(n for n in (eui_name_clean(mc_first_name), mc_last_name) if n)))

    def eui_hub_sync():
        """As the old hub did when it opened: quests count what was found, and a bag from an old save gets its places."""
        ell_sync_collectible_quests()
        inventory.ensure_size(28, 7)

    def eui_hub_tab_sizes(room):
        """(size of the names, with icons, [width of each tab]): each tab as wide as its name needs, and all of them in one row."""
        names = [L(t[2]) for t in EUI_HUB_TABS]
        widths = [eui_text_size(n, "eui_tab_text")[0] for n in names]
        room -= 8 * (len(names) - 1)
        icons = sum(widths) + 73 * len(names) <= room or not eui_settings_large()
        frame = 73 if icons else 36
        share = min(1.0, (room - frame * len(names)) / float(sum(widths)))
        spare = (room - share * sum(widths) - frame * len(names)) / len(names)
        return int(EUI_SIZE_LABEL * share), icons, [int(share * w + frame + spare) for w in widths]

    def eui_hub_next_tab(tab, step):
        ids = [t[0] for t in EUI_HUB_TABS]
        return ids[(ids.index(tab) + step) % len(ids)]

    # ------------------------------------------------------------------ quests

    def eui_hub_quests(view="all"):
        """[quest] in the order of the old hub: those being done, then those finished. view: active, completed, main or side."""
        rv = []
        for done, ids in ((False, ell_active_quests), (True, ell_completed_quests)):
            for i in sorted(ids):
                q = ELL_QUESTS.get(i)
                if q is None:
                    continue
                target = max(1, int(q.get("target", 1)))
                kind = q.get("kind", "side")
                giver = q.get("giver")
                rv.append(dict(id=i, title=q.get("title", i), body=q.get("description", ""), done=done, kind=kind, target=target,
                               count=target if done else max(0, min(target, int(ell_quest_progress.get(i, 0)))),
                               collection=q.get("collection"), giver=giver if giver not in (None, "", "System", "Unknown") else None))
        rv.sort(key=lambda q: (q["done"], q["kind"] != "story"))
        return [q for q in rv if view == "all" or {"active": not q["done"], "completed": q["done"], "main": q["kind"] == "story", "side": q["kind"] != "story"}[view]]

    def eui_hub_quest_kind(q):
        return L("hub_kind_" + (q["kind"] if q["kind"] in EUI_HUB_QUEST_ICONS else "side"))

    # ------------------------------------------------------------------ the bag

    def eui_hub_item_kind(item):
        return "clothes" if item.startswith("uniform_") else "fish" if item in ELL_FISHING_SPECIES else "other"

    def eui_hub_items(kind="all"):
        """[(slot, item, how many)]. A thing in a slot that was locked again is still there, so it is still shown."""
        return [(n, item, count) for n, slot in enumerate(inventory.slots) for item, count in slot.items() if kind in ("all", eui_hub_item_kind(item))]

    def eui_hub_item_art(item, size):
        spec = ELL_FISHING_SPECIES.get(item)
        for path in (([spec["art"]] if spec and size > 128 else []) + [inventory._icon_path(item)]):
            if renpy.loadable(path):
                return Transform(path, xysize=(size, size), fit="contain")
        return eui_icon("sparkle", int(size * 0.7))

    def eui_hub_item_name(item):
        spec = ELL_FISHING_SPECIES.get(item)
        return eui_plain(spec["name"] if spec else inventory._display_name(item))

    # ------------------------------------------------------------------ people

    def eui_hub_person_portrait(rel):
        """The game's own portrait of somebody in a character's notes."""
        known = {n["name"]: n["portrait"] for n in ELL_WORLD_NPCS.values()}
        path = known.get(rel["name"]) or {"gui/characters/Akari.png": EUI_CHARACTER_PORTRAITS["akari"], "gui/characters/Kaito.png": EUI_CHARACTER_PORTRAITS["kaito"]}.get(rel.get("portrait"))
        return path if path and renpy.loadable(path) else None

    # ------------------------------------------------------------------ places

    def eui_hub_places(now):
        """[place] of the map: the rooms of the house at home, else the places of the town. here: the player is there now."""
        rv = []
        home = now.place is None or ELL_WORLD_LOCATIONS[now.place]["area"] == "home"
        ids = [k for k in ("kitchen", "hallway", "bedroom")] if home else [d[0] for d in ELL_WORLD_MAP_DESTINATIONS]
        for i in ids:
            area = ELL_WORLD_LOCATIONS[i]["area"]
            here = i == now.place
            if not home and not here and now.place not in ids:
                here = area == ELL_WORLD_LOCATIONS[now.place]["area"]
            known = ell_world_location_unlocked(i)
            cost = ell_world_travel_cost(i) if now.place else 0
            state = "here" if here else None if home else "locked" if not known else "open" if ell_world_open_at(i, ell_world_minutes + cost) else "closed"
            name = L({"hallway": "hub_home", "school_gate": "hub_school"}.get(i, "place_" + i)) if not home else L("place_" + i)
            rv.append(dict(id=i, name=name, here=here, state=state, cost=cost, shown=now.place if here and now.place else i,
                           full=L("place_" + now.place) if here and now.place else name))
        return home, rv

    def eui_hub_place_art(location):
        """The picture of a place, or None while the game has none of its own (a room then shows the town map)."""
        return ell_world_background(location) if location == "forest_lake" or any(renpy.loadable(p) for p in ELL_WORLD_LOCATIONS[location]["backgrounds"]) else None

    def eui_hub_place_words(p):
        if p["state"] is None:
            return None
        if p["state"] == "open" and p["cost"]:
            return L("hub_minutes").format(count=p["cost"])
        return L("hub_" + p["state"])

################################################################################
## Parts
################################################################################

## The heading of a journal page, over a hairline.
screen eui_hub_title(label, xsize=740, size=EUI_SIZE_HEADING):
    vbox:
        spacing 10
        text label style "eui_heading_text" size eui_fit_size(label, "eui_heading_text", eui_title_size(size), xsize)
        add eui_line() xysize (xsize, 1)

## One of the three numbers of the journey. It leads to its page.
screen eui_hub_stat(icon, value, label, tab, height):
    button:
        style "eui_card_button"
        id ("hb_stat_" + tab)
        xysize (236, height)
        padding (18, 14)
        action SetScreenVariable("hb_tab", tab)
        alt eui_spoken(label, value)
        at eui_lift
        fixed:
            hbox:
                spacing 14
                add eui_icon(icon, 38) yalign 0.5
                text value style "eui_accent_text" size eui_title_size(EUI_SIZE_LEAD) yalign 0.5 yoffset eui_label_nudge(EUI_SIZE_LEAD)
            text label style "eui_label_text" size eui_fit_size(label, "eui_label_text", EUI_SIZE_CAPTION, 200) yalign 1.0 yoffset (2 * eui_label_nudge(EUI_SIZE_CAPTION))

screen eui_hub_quest_card(q, chosen, actions, xsize, button_id, focus=False):
    button:
        style "eui_card_button"
        id button_id
        xsize xsize
        padding (20, 16)
        action actions
        selected chosen
        default_focus focus
        alt eui_spoken(q["title"], eui_hub_quest_kind(q), L("hub_done") if q["done"] else L("hub_progress").format(count=q["count"], total=q["target"]))
        hbox:
            spacing 22
            fixed:
                xysize (72, 72)
                yalign 0.5
                use eui_badge(EUI_HUB_QUEST_ICONS.get(q["kind"], "note"), 72)
            vbox:
                yalign 0.5
                spacing 8
                vbox:
                    spacing 6 - eui_line_extra(EUI_SIZE_SMALL)
                    text eui_plain(q["title"]) style "eui_lead_text" size eui_fit_size(eui_plain(q["title"]), "eui_lead_text", eui_title_size(28), xsize - 150)
                    text eui_hub_quest_kind(q) style "eui_muted_text"
                use eui_progress(q["count"], q["target"], xsize=xsize - 150)
                hbox:
                    xsize (xsize - 150)
                    box_align 1.0
                    spacing 8
                    if q["done"]:
                        add eui_icon("check_rose", 24) yalign 0.5
                    text (L("hub_done") if q["done"] else L("hub_progress").format(count=q["count"], total=q["target"])) style "eui_accent_text" size EUI_SIZE_CAPTION

################################################################################
## Pages. Each is (left, right); the frame gives them their places.
################################################################################

screen eui_hub_overview_left(now, large):
    $ ov_picture = (740, 176 if large else 380)
    vbox:
        spacing (14 if large else 20)
        use eui_hub_title(now.when)
        if now.place:
            fixed:
                xysize ov_picture
                add eui_picture_card(ell_world_background(now.place), ov_picture, "cover", band=(0.45 if large else 0.21)) xysize ov_picture
                hbox:
                    pos (22, ov_picture[1] - 40)
                    yanchor 0.5
                    spacing 14
                    add eui_icon("map", 34) yalign 0.5
                    text L("place_" + now.place) style "eui_on_dark_text" size eui_fit_size(L("place_" + now.place), "eui_on_dark_text", 26, 380) yalign 0.5 yoffset eui_label_nudge(26)
                fixed:
                    pos (ov_picture[0] - 20, ov_picture[1] - 40)
                    anchor (1.0, 0.5)
                    fit_first True
                    use eui_button(L("hub_open_map"), SetScreenVariable("hb_tab", "map"), size="md", xsize=eui_button_width(L("hub_open_map"), "md", 270), button_id="hb_open_map")
        else:
            # Day 1 and DLCs: the game doesn't keep track of the place, so the player is shown instead.
            frame:
                style "empty"
                background eui_frame("card")
                xysize ov_picture
                add eui_icon("blossom", 52) pos (44, 36)
                add eui_icon("blossom", 52) pos (644, 36)
                add Transform(EUI_CHARACTER_PORTRAITS["akari" if mc_gender == "female" else "kaito"], xysize=(213, ov_picture[1] - 24), fit="contain") align (0.5, 0.5)
        vbox:
            spacing 2 - eui_line_extra(EUI_SIZE_SUBHEADING)
            text L("hub_journey") style "eui_subheading_text" size eui_title_size(EUI_SIZE_SUBHEADING)
            text now.name style "eui_muted_text" size eui_fit_size(now.name, "eui_muted_text", EUI_SIZE_SMALL, 730)
        hbox:
            spacing 16
            $ ov_have, ov_all = eui_achievement_count()
            use eui_hub_stat("paw", str(sum(c["found_count"] for c in eui_collections())), L("hub_collectibles"), "collectibles", 146 if large else 134)
            use eui_hub_stat("star", "%d / %d" % (ov_have, ov_all), L("ex_ach"), "achievements", 146 if large else 134)
            use eui_hub_stat("book", str(inventory.total_item_count()), L("hub_items"), "inventory", 146 if large else 134)

screen eui_hub_overview_right(now, large, adj):
    $ ov_quests = eui_hub_quests("active")
    side "t c b":
        spacing 14
        use eui_hub_title(L("hub_today"))
        if ov_quests:
            use eui_list("hb_list", adj):
                vbox:
                    spacing 14
                    for _n, _q in enumerate(ov_quests):
                        use eui_hub_quest_card(_q, False, [SetScreenVariable("hb_tab", "quests"), SetScreenVariable("hb_quests", "active"), SetScreenVariable("hb_quest", _q["id"])], 708, "hb_today_" + _q["id"])
        else:
            fixed:
                vbox:
                    align (0.5, 0.35)
                    use eui_empty_state("journal", L("hub_no_quests"), L("hub_no_quests_body"), xsize=640)
        vbox:
            spacing 14
            if ell_world_tutorial_active:
                frame:
                    style "empty"
                    background eui_frame("stitched")
                    xsize 740
                    padding (24, 18)
                    hbox:
                        spacing 22
                        add Transform(EUI_CHARACTER_PORTRAITS["tsuki"], xysize=(92, 94), fit="contain") yalign 0.5
                        vbox:
                            yalign 0.5
                            spacing 4 - eui_line_extra(EUI_SIZE_LEAD)
                            text L("hub_tip") style "eui_lead_text" size eui_title_size(EUI_SIZE_LEAD)
                            text L("hub_tip_body") style "eui_body_text" size EUI_SIZE_LABEL xmaximum 570
            fixed:
                xysize (740, 56)
                fixed:
                    align (1.0, 0.5)
                    fit_first True
                    use eui_button(L("hub_log"), SetScreenVariable("hb_tab", "quests"), kind="primary", size="md", xsize=eui_pill_width(L("hub_log"), "md", 226), button_id="hb_log")

screen eui_hub_quests_left(view, chosen, adj, words):
    side "t c":
        spacing 12
        vbox:
            spacing 16
            use eui_hub_title(L("hub_log"))
            use eui_filters([(L("hub_" + v).format(count=len(eui_hub_quests(v))), [SetScreenVariable("hb_quests", v), SetScreenVariable("hb_quest", None), Function(adj.change, 0), Function(words.change, 0)], v == view) for v in ("active", "completed", "main", "side")], 740, "hb_view")
        if chosen:
            use eui_list("hb_list", adj):
                vbox:
                    spacing 14
                    for _q in eui_hub_quests(view):
                        use eui_hub_quest_card(_q, _q["id"] == chosen["id"], [SetScreenVariable("hb_quest", _q["id"]), Function(words.change, 0)], 708, "hb_quest_" + _q["id"], _q["id"] == chosen["id"])
        else:
            fixed:
                vbox:
                    align (0.5, 0.35)
                    use eui_empty_state("journal", L("hub_none_" + view), L("hub_no_quests_body"), xsize=640)

screen eui_hub_quests_right(q, words):
    if q:
        side "t c b":
            spacing 18
            use eui_hub_title(eui_plain(q["title"]), 744)
            use eui_details("inventory_menu", "hb_words", words):
                vbox:
                    xsize 720
                    spacing 14
                    hbox:
                        xmaximum 720
                        box_wrap True
                        spacing 10
                        box_wrap_spacing 10
                        use eui_tag(eui_hub_quest_kind(q), EUI_PINK_2, EUI_TAG_ROSE)
                        if q["done"]:
                            use eui_tag(L("hub_done"), "#dcefe5", "#2c6a4c", "check")
                    null height 2
                    use eui_group_label(L("hub_objective"))
                    text eui_plain(q["body"]) style "eui_body_text"
                    if q["giver"]:
                        text L("hub_giver").format(name=q["giver"]) style "eui_muted_text"
                    if not q["done"] and eui_collection_note(q["collection"]):
                        text eui_collection_note(q["collection"]) style "eui_muted_text"
            vbox:
                spacing 14
                text (L("hub_done") if q["done"] else L("hub_progress").format(count=q["count"], total=q["target"])) style "eui_accent_text"
                use eui_progress(q["count"], q["target"], xsize=744, ysize=14)
                null height 2
                if q["kind"] == "collection":
                    use eui_button(L("hub_see_coll"), [SetScreenVariable("hb_coll", q["collection"]), SetScreenVariable("hb_tab", "collectibles")], kind="primary", size="md", xsize=eui_pill_width(L("hub_see_coll"), "md", 290), button_id="hb_quest_go")
                else:
                    use eui_button(L("hub_view_map"), SetScreenVariable("hb_tab", "map"), kind="primary", size="md", xsize=eui_pill_width(L("hub_view_map"), "md", 290), button_id="hb_quest_go")

screen eui_hub_bag_left(kind, items, chosen, adj, words, large):
    $ bg_kinds = ["all", "clothes", "fish"] + (["other"] if eui_hub_items("other") else [])
    $ bg_empty = max(0, inventory.unlocked_slots - len(eui_hub_items())) if kind == "all" else 0
    $ bg_columns, bg_cell = (2, (346, 170)) if large else (3, (226, 158))
    $ bg_cells = items + [None] * bg_empty
    side "t c":
        spacing 12
        vbox:
            spacing 16
            use eui_hub_title(L("hub_bag"))
            use eui_filters([(L("gl_show_all") if k == "all" else L("hub_" + k), [SetScreenVariable("hb_items", k), SetScreenVariable("hb_item", None), Function(adj.change, 0), Function(words.change, 0)], k == kind) for k in bg_kinds], 740, "hb_kind")
        if bg_cells:
            use eui_list("hb_list", adj):
                vbox:
                    spacing 14
                    for _row in range(0, len(bg_cells), bg_columns):
                        hbox:
                            spacing 14
                            for _it in bg_cells[_row:_row + bg_columns]:
                                if _it is None:
                                    # It can be focused, so that the arrow keys go over it and it is read aloud.
                                    button:
                                        style "empty"
                                        background eui_frame("hint")
                                        focus_mask None
                                        hover_foreground eui_frame("focus_round")
                                        xysize bg_cell
                                        action NullAction()
                                        alt L("hub_empty")
                                        text L("hub_empty") style "eui_caption_text" align (0.5, 0.5) yoffset eui_label_nudge(EUI_SIZE_CAPTION)
                                else:
                                    $ _name = eui_hub_item_name(_it[1])
                                    button:
                                        style "eui_card_button"
                                        id ("hb_slot%d" % _it[0])
                                        xysize bg_cell
                                        padding (12, 12)
                                        action [SetScreenVariable("hb_item", _it[0]), Function(words.change, 0)]
                                        selected (chosen is not None and _it[0] == chosen[0])
                                        default_focus (chosen is not None and _it[0] == chosen[0])
                                        alt eui_spoken(_name, L("hub_quantity").format(count=_it[2]))
                                        fixed:
                                            add eui_hub_item_art(_it[1], 78) xalign 0.5 ypos 4
                                            text "×%d" % _it[2] style "eui_muted_text" size EUI_SIZE_CAPTION xalign 1.0
                                            text _name style "eui_label_text" size eui_fit_size(_name, "eui_label_text", EUI_SIZE_CAPTION, bg_cell[0] - 28) xalign 0.5 yalign 1.0 yoffset (2 * eui_label_nudge(EUI_SIZE_CAPTION))
        else:
            fixed:
                vbox:
                    align (0.5, 0.35)
                    use eui_empty_state("book", L("hub_none_items"), None, xsize=640)

screen eui_hub_bag_right(chosen, words, large):
    $ bg_field = (726, 190 if large else 300)
    $ bg_circle = 160 if large else 230
    side "t c b":
        spacing 18
        use eui_hub_title(eui_hub_item_name(chosen[1]) if chosen else L("hub_none_items"), 744)
        use eui_details("inventory_menu", "hb_words", words):
            vbox:
                xsize 744
                spacing 16
                frame:
                    style "empty"
                    background eui_frame("round12", tint=EUI_PAPER_2)
                    xysize bg_field
                    fixed:
                        xysize (bg_circle, bg_circle)
                        align (0.5, 0.5)
                        add eui_circle(bg_circle, EUI_PAPER_2 if not chosen else EUI_PAPER)
                        if chosen:
                            add eui_hub_item_art(chosen[1], int(bg_circle * 0.68)) align (0.5, 0.5)
                        else:
                            add eui_icon("book", int(bg_circle * 0.5), alpha=0.6) align (0.5, 0.5)
                if chosen:
                    hbox:
                        xmaximum 720
                        box_wrap True
                        spacing 10
                        box_wrap_spacing 10
                        if eui_hub_item_kind(chosen[1]) != "other":
                            use eui_tag(L("hub_" + eui_hub_item_kind(chosen[1])))
                        use eui_tag(L("hub_quantity").format(count=chosen[2]), EUI_PINK_2, EUI_TAG_ROSE)
                    if chosen[1] in ELL_FISHING_SPECIES:
                        text eui_plain(ELL_FISHING_SPECIES[chosen[1]]["description"]) style "eui_body_text" xmaximum 720
                elif not eui_hub_items():
                    text L("hub_none_items_body") style "eui_body_text" xmaximum 720
        vbox:
            spacing 10
            for _label, _value in ((L("hub_items"), str(inventory.total_item_count())), (L("hub_slots"), L("hub_progress").format(count=inventory.unlocked_slots, total=inventory.slot_count)), (L("hub_stack"), str(inventory.max_items_per_slot))):
                add eui_line() xysize (744, 1)
                fixed:
                    xysize (744, int(32 * min(1.3, _preferences.font_size)))
                    text _label style "eui_label_text" yalign 0.5 yoffset eui_label_nudge(EUI_SIZE_LABEL)
                    text _value style "eui_accent_text" align (1.0, 0.5) yoffset eui_label_nudge(EUI_SIZE_LABEL)

screen eui_hub_coll_left(colls, now, adj, view, large):
    side "t c":
        spacing 8
        vbox:
            spacing 10
            use eui_hub_title(L("coll_title"))
            text L("coll_found").format(count=sum(c["found_count"] for c in colls)) style "eui_muted_text"
        use eui_list("hb_list", adj):
            vbox:
                spacing 12
                for _c in colls:
                    use eui_collection_button(_c, _c["id"] == now["id"], [SetScreenVariable("hb_coll", _c["id"]), Function(view.change, 0)], 708, "hb_coll_" + _c["id"], 134 if large else 110)

screen eui_hub_people_left(people, now, adj, words):
    side "t c":
        spacing 8
        vbox:
            use eui_hub_title(L("ex_char_line"))
        use eui_list("hb_list", adj):
            vbox:
                spacing 10
                for _c in people:
                    use eui_character_button(_c, _c["id"] == now["id"], [SetScreenVariable("hb_who", _c["id"]), Function(words.change, 0)], 708, "hb_who_" + _c["id"])

screen eui_hub_people_right(ch, part, words, large):
    $ pp_card = (744, 176)
    $ pp_you = ch["id"] == ("akari" if mc_gender == "female" else "kaito")
    side "t c":
        spacing 16
        vbox:
            spacing 14
            if not large:
                frame:
                    style "empty"
                    background eui_frame("card")
                    xysize pp_card
                    add eui_icon("blossom", 48) pos (44, 30)
                    add eui_icon("blossom", 48) pos (652, 30)
                    add Transform(EUI_CHARACTER_PORTRAITS.get(ch["id"], ch["portrait"]), xysize=(213, 160), fit="contain") align (0.5, 0.5)
            use eui_character_title(ch, 744, 40):
                use eui_tag(L("ch_affinity").format(name=ch["affinity"]))
                if pp_you:
                    use eui_tag(L("ch_you"), "#dcefe5", "#2c6a4c")
            use eui_filters([(L("hub_overview") if p == "overview" else L("ch_" + p), [SetScreenVariable("hb_part", p), Function(words.change, 0)], p == part) for p in EUI_HUB_PARTS], 744, "hb_part")
            add eui_line() xysize (744, 1)
        use eui_details("inventory_menu", "hb_words", words):
            vbox:
                xsize 720
                spacing 14
                if part == "overview":
                    text eui_plain(ch["subtitle"]) style "eui_lead_text" size eui_title_size(EUI_SIZE_LEAD)
                    text eui_plain(ch["overview"]) style "eui_body_text"
                    use eui_character_traits(ch, 720)
                    text L("ch_story") style "eui_accent_text"
                    text eui_plain(ch["storyline"]) style "eui_body_text"
                elif part == "lore":
                    text eui_plain(ch["lore"]) style "eui_body_text"
                    text L("ch_spots") style "eui_accent_text"
                    for _spot in ch["favorite_spots"]:
                        text eui_plain(_spot) style "eui_body_text"
                    text L("ch_notes") style "eui_accent_text"
                    text eui_plain(ch["description_long"]) style "eui_body_text"
                elif part == "relationships":
                    for _rel in ch["relationships"]:
                        $ _face = eui_hub_person_portrait(_rel)
                        hbox:
                            spacing 18
                            if _face:
                                add Transform(_face, xysize=(84, 84), fit="contain") yalign 0.5
                            vbox:
                                yalign 0.5
                                spacing 2 - eui_line_extra(EUI_SIZE_SMALL)
                                text eui_plain(_rel["name"]) style "eui_row_text" size eui_fit_size(eui_plain(_rel["name"]), "eui_row_text", EUI_SIZE_BODY, 600)
                                text eui_plain(_rel["role"]) style "eui_muted_text" xmaximum 600
                                text eui_plain(_rel["summary"]) style "eui_body_text" xmaximum 600
                        add eui_line() xysize (720, 1)
                else:
                    for _stop in ch["routine_locations"]:
                        vbox:
                            spacing 2 - eui_line_extra(EUI_SIZE_LABEL)
                            text eui_plain(_stop["time"]) style "eui_accent_text"
                            text eui_plain(_stop["place"]) style "eui_body_text"
                        add eui_line() xysize (720, 1)

screen eui_hub_ach_left(now, words):
    $ ha_have, ha_all = eui_achievement_count()
    side "t c b":
        spacing 18
        vbox:
            spacing 14
            use eui_hub_title(L("ach_title"))
            text L("ach_count").format(count=ha_have, total=ha_all) style "eui_body_text"
            use eui_progress(ha_have, ha_all, xsize=740, ysize=14)
        use eui_details("inventory_menu", "hb_words", words):
            vbox:
                xsize 716
                spacing 12
                if now:
                    use eui_achievement_details(now[0], now[1], 716)
        null

screen eui_hub_ach_right(items, now, show, adj, words):
    side "t c":
        spacing 12
        vbox:
            use eui_filters([(L("gl_show_" + s), [SetScreenVariable("hb_ach", s), SetScreenVariable("hb_ach_id", None), Function(adj.change, 0), Function(words.change, 0)], s == show) for s in ("all", "unlocked", "locked")], 744, "hb_show")
        use eui_list("hb_list", adj):
            vbox:
                spacing 10
                if not items:
                    null height 60
                    fixed:
                        xysize (700, 300)
                        vbox:
                            align (0.5, 0.0)
                            use eui_empty_state("ribbon", L("ach_none_" + show), None, xsize=640)
                for _a, _state in items:
                    use eui_achievement_row(_a, _state, _a is now[0], [SetScreenVariable("hb_ach_id", _a.id), Function(words.change, 0)], 712, "hb_ach_" + _a.id)

screen eui_hub_map_left(home, places, chosen, now):
    vbox:
        spacing 18
        use eui_hub_title(L("hub_house") if home else L("tm_title"))
        if home:
            # The plan is a picture, so the names on it don't grow with the player's text; the list beside it does.
            fixed:
                xysize (740, 632)
                fixed:
                    xysize (590, 632)
                    xalign 0.5
                    add Transform(eui_image("Map/house_blank"), xysize=(590, 632))
                    for _r in EUI_HUB_HOUSE_CLOSED:
                        add Solid("#f7efe8b8") pos (int(_r[0] * 0.8), int(_r[1] * 0.8)) xysize (int(_r[2] * 0.8), int(_r[3] * 0.8))
                    for _p in places:
                        $ _x, _y, _w, _h = [int(v * 0.8) for v in EUI_HUB_HOUSE[_p["id"]][1]]
                        $ _size = 22.0 / _preferences.font_size
                        fixed:
                            pos (_x, _y)
                            xysize (_w, _h)
                            text _p["name"] style "eui_label_text" size eui_word_size(_p["name"], "eui_label_text", int(_size), _w - 14) color EUI_COCOA text_align 0.5 align (0.5, (0.5 if _h < 90 else 0.72)) xmaximum (_w - 10)
                            if _p["here"]:
                                add eui_image("Map/player_marker") xalign (0.94 if _h < 90 else 0.5) yalign (0.5 if _h < 90 else 0.2)
        else:
            fixed:
                xysize (740, 493)
                add eui_picture_card(ell_world_map_art(), (740, 493), "cover") xysize (740, 493)
                for _n, _p in enumerate(places, 1):
                    $ _spot = EUI_HUB_TOWN[_p["id"]]
                    fixed:
                        pos (int(_spot[0] * 740), int(_spot[1] * 493))
                        anchor (0.5, 0.5)
                        xysize (44, 44)
                        add eui_circle(44, EUI_PINK if _p["here"] else EUI_PAPER)
                        text str(_n) style "eui_label_text" size int(22.0 / _preferences.font_size) color EUI_COCOA align (0.5, 0.5) yoffset int(eui_label_nudge(22.0 / _preferences.font_size))
                        if _p["here"]:
                            add eui_image("Map/player_marker") xalign 0.5 ypos 6 yanchor 1.0

screen eui_hub_map_right(home, places, chosen, now, adj, large):
    $ mp_picture = (744, 160 if large else 250)
    side "t c":
        spacing 16
        vbox:
            spacing 14
            use eui_hub_title(chosen["full"], 744)
            if eui_hub_place_words(chosen):
                use eui_tag(eui_hub_place_words(chosen), EUI_PINK_2 if chosen["here"] else EUI_LAVENDER_2, EUI_TAG_ROSE if chosen["here"] else EUI_PLUM_2)
            if chosen["state"] == "locked":
                frame:
                    style "empty"
                    background eui_frame("hint")
                    xysize mp_picture
                    add eui_icon("lock", 64, alpha=0.75) align (0.5, 0.5)
            elif eui_hub_place_art(chosen["shown"]):
                add eui_picture_card(eui_hub_place_art(chosen["shown"]), mp_picture, "cover") xysize mp_picture
            if now.place is None and not now.dlc:
                text L("hub_day1") style "eui_muted_text" xmaximum 744
            use eui_group_label(L("hub_rooms") if home else L("hub_places"))
        use eui_list("hb_list", adj):
            vbox:
                spacing 10
                $ _columns = 1 if large else 2
                for _row in range(0, len(places), _columns):
                    hbox:
                        spacing 12
                        for _n, _p in enumerate(places[_row:_row + _columns], _row + 1):
                            $ _words = eui_hub_place_words(_p)
                            $ _name = _p["name"] if home else "%d. %s" % (_n, _p["name"])
                            button:
                                style "eui_card_button"
                                id ("hb_place_" + _p["id"])
                                xsize (712 if large else 350)
                                yminimum 76
                                padding (24, 10)
                                action SetScreenVariable("hb_place", _p["id"])
                                selected _p["id"] == chosen["id"]
                                default_focus _p["id"] == chosen["id"]
                                alt eui_spoken(_name, _words)
                                vbox:
                                    yalign 0.5
                                    yoffset eui_label_nudge(EUI_SIZE_CAPTION)
                                    spacing 0 - eui_line_extra(EUI_SIZE_LABEL)
                                    text _name style "eui_card_button_text" size eui_fit_size(_name, "eui_card_button_text", EUI_SIZE_LABEL, 650 if large else 296)
                                    if _words:
                                        text _words style "eui_caption_text"

################################################################################
## The hub
################################################################################

## tab: the page to open. Opened from a room with call screen, and from the pause menu and the portrait button with ShowMenu.
screen inventory_menu(tab="overview"):
    tag menu
    modal True

    default hb_tab = tab
    default hb_quests = "active"
    default hb_quest = None
    default hb_items = "all"
    default hb_item = None
    default hb_coll = "plushies"
    default hb_who = "tsuki"
    default hb_part = "overview"
    default hb_ach = "all"
    default hb_ach_id = None
    default hb_place = None
    # Where each page was scrolled to: (list, words) of every tab.
    default hb_adj = dict((t[0], (ui.adjustment(), ui.adjustment())) for t in EUI_HUB_TABS)

    on "show" action Function(eui_hub_sync)
    on "replace" action Function(eui_hub_sync)

    $ hb_now = eui_hub_now()
    $ hb_large = eui_settings_large()
    $ hb_list_adj, hb_words_adj = hb_adj[hb_tab]
    $ hb_size, hb_icons, hb_widths = eui_hub_tab_sizes(1721)

    use eui_page(L("hub_title"), "paw", L("hub_back"), Return(), back_id="hb_back", scene=(ell_world_background(hb_now.place) if hb_now.place else None), back_kind="primary")
    key pad_config.get_event("page_left") action SetScreenVariable("hb_tab", eui_hub_next_tab(hb_tab, -1))
    key pad_config.get_event("page_right") action SetScreenVariable("hb_tab", eui_hub_next_tab(hb_tab, 1))

    # Day, time and player. The Overview says it in large letters as well; at the largest text it is only there.
    if not hb_large:
        hbox:
            pos (1772 - eui_pill_width(L("hub_back"), "md", 272), 75)
            anchor (1.0, 0.5)
            spacing 14
            add eui_icon(hb_now.icon, 36) yalign 0.5
            text hb_now.when style "eui_on_dark_text" yalign 0.5 yoffset eui_label_nudge(EUI_SIZE_BODY)
            null width 26
            text hb_now.name style "eui_on_dark_text" size eui_fit_size(hb_now.name, "eui_on_dark_text", EUI_SIZE_BODY, 330) yalign 0.5 yoffset eui_label_nudge(EUI_SIZE_BODY)

    hbox:
        pos (100, 168)
        spacing 8
        for (_id, _icon, _label), _w in zip(EUI_HUB_TABS, hb_widths):
            button:
                style "eui_tab"
                id ("hb_tab_" + _id)
                xysize (_w, 66)
                xpadding 10
                action SetScreenVariable("hb_tab", _id)
                selected _id == hb_tab
                default_focus (_id == hb_tab and _id in ("overview",))
                alt L(_label)
                hbox:
                    spacing 10
                    align (0.5, 0.5)
                    if hb_icons:
                        add eui_icon(_icon, 33) yalign 0.5
                    text L(_label) style "eui_tab_text" size hb_size yalign 0.5 yoffset eui_label_nudge(hb_size)

    fixed:
        pos (131, 233)
        xysize (1658, 800)
        use eui_journal(1658, 800)
        fixed:
            pos (26, 26)
            xysize (740, 744)
            if hb_tab == "overview":
                use eui_hub_overview_left(hb_now, hb_large)
            elif hb_tab == "quests":
                $ hb_all_quests = eui_hub_quests(hb_quests)
                $ hb_quest_now = next((q for q in hb_all_quests if q["id"] == hb_quest), hb_all_quests[0] if hb_all_quests else None)
                use eui_hub_quests_left(hb_quests, hb_quest_now, hb_list_adj, hb_words_adj)
            elif hb_tab == "inventory":
                $ hb_bag = eui_hub_items(hb_items)
                $ hb_item_now = next((i for i in hb_bag if i[0] == hb_item), hb_bag[0] if hb_bag else None)
                use eui_hub_bag_left(hb_items, hb_bag, hb_item_now, hb_list_adj, hb_words_adj, hb_large)
            elif hb_tab == "collectibles":
                $ hb_colls = eui_collections()
                $ hb_coll_now = next(c for c in hb_colls if c["id"] == hb_coll)
                use eui_hub_coll_left(hb_colls, hb_coll_now, hb_list_adj, hb_words_adj, hb_large)
            elif hb_tab == "characters":
                $ hb_people = ell_inventory_character_items()
                $ hb_person = next((c for c in hb_people if c["id"] == hb_who), hb_people[0])
                use eui_hub_people_left(hb_people, hb_person, hb_list_adj, hb_words_adj)
            elif hb_tab == "achievements":
                $ hb_achs = eui_achievements(hb_ach)
                $ hb_ach_now = next((p for p in hb_achs if p[0].id == hb_ach_id), hb_achs[0] if hb_achs else None)
                use eui_hub_ach_left(hb_ach_now, hb_words_adj)
            else:
                $ hb_home, hb_places = eui_hub_places(hb_now)
                $ hb_place_now = next((p for p in hb_places if p["id"] == hb_place), next((p for p in hb_places if p["here"]), hb_places[0]))
                use eui_hub_map_left(hb_home, hb_places, hb_place_now, hb_now)
        fixed:
            pos (871, 26)
            xysize (748, 744)
            if hb_tab == "overview":
                use eui_hub_overview_right(hb_now, hb_large, hb_list_adj)
            elif hb_tab == "quests":
                use eui_hub_quests_right(hb_quest_now, hb_words_adj)
            elif hb_tab == "inventory":
                use eui_hub_bag_right(hb_item_now, hb_words_adj, hb_large)
            elif hb_tab == "collectibles":
                use eui_collection_view(hb_coll_now, "hb_view", hb_words_adj, 744, (226, 170) if hb_large else (134, 160), 14 if hb_large else 10, 3 if hb_large else 5, line=(L("coll_line_" + hb_coll) if hb_coll != "mystic_relics" else None))
            elif hb_tab == "characters":
                use eui_hub_people_right(hb_person, hb_part, hb_words_adj, hb_large)
            elif hb_tab == "achievements":
                use eui_hub_ach_right(hb_achs, hb_ach_now, hb_ach, hb_list_adj, hb_words_adj)
            else:
                use eui_hub_map_right(hb_home, hb_places, hb_place_now, hb_now, hb_list_adj, hb_large)
    add eui_hub_keys
