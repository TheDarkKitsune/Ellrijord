# custom_dlc_menu.rpy
# DLC menu with sidebar tabs and ownership display.

default persistent.dlc_owned_ids = set()

init -2 python:

    DLC_ITEMS = [
        {
            "id": "summer_festival_dlc",
            "name": "Summer Festival DLC",
            "type": "free",
            "desc": "Theme: romance-heavy. Adds 1 extra date per heroine, a fireworks confession variant, and yukata outfits.",
        },
        {
            "id": "starlit_paws_dlc",
            "name": "Starlit Paws",
            "type": "free",
            "desc": "Wholesome, bittersweet Aria route focused on grief, healing, and remembrance.",
        },
        {
            "id": "spring_festival_story",
            "name": "Spring Festival Story",
            "type": "free",
            "desc": "Festival-themed mini arc with extra dialogue and CG rewards.",
        },
        {
            "id": "halloween_event",
            "name": "Halloween Event",
            "type": "free",
            "desc": "Limited-time side story. One-night anomaly event, costumes, and light comedy.",
        },
        {
            "id": "void_chronicles_expansion",
            "name": "Void Chronicles Expansion",
            "type": "paid",
            "desc": "Major story expansion with new chapters, choices, and endings.",
        },
        {
            "id": "city_nights_pack",
            "name": "City Nights Pack",
            "type": "paid",
            "desc": "Additional late-night city events and character interactions.",
        },
        {
            "id": "lady_ender_route",
            "name": "Lady Ender Route",
            "type": "paid",
            "desc": "Emotional tragedy arc. Enter her memories, see Aurora before corruption,massive lore payoff.",
        },
        {
            "id": "founders_collection",
            "name": "Founder's Collection",
            "type": "supporter",
            "desc": "Supporter-exclusive artbook, soundtrack extras, and title badge.",
        },
        {
            "id": "supporter_route_bundle",
            "name": "Supporter Route Bundle",
            "type": "supporter",
            "desc": "Early access route variants and behind-the-scenes story notes.",
        },
    ]

    def _dlc_items_for(tab_id):
        return [x for x in DLC_ITEMS if x.get("type") == tab_id]

    DLC_OWNERSHIP_ALIASES = {
        "summer_festival_dlc": ["academy_window_pack"],
    }

    # The stories that exist. "finished": players can play it. A story without that says "Coming soon"; only a developer who
    # granted it in the panel below can start it. Saves made inside it load as always.
    DLC_PLAY_CONFIG = {
        "summer_festival_dlc": {
            "router": "dlc_summer_festival_router",
            "finished": True,
        },
        "starlit_paws_dlc": {
            "router": "dlc_starlit_paws_router",
            "finished": False,      # planned for the first public test of the game
        },
    }

    def dlc_coming_soon(item):
        """A free entry that players can't play yet."""
        return item.get("type") == "free" and not DLC_PLAY_CONFIG.get(item.get("id"), {}).get("finished")

    def dlc_is_owned(dlc_id):
        """Finished free stories belong to everybody. That is worked out here and never stored; only what the panel grants is."""
        key = str(dlc_id)
        if any(item.get("id") == key and item.get("type") == "free" and not dlc_coming_soon(item) for item in DLC_ITEMS):
            return True
        owned = unlock_set("dlc_owned_ids")
        if key in owned:
            return True
        for alias in DLC_OWNERSHIP_ALIASES.get(key, []):
            if str(alias) in owned:
                return True
        return False

    def dlc_set_owned(dlc_id, owned=True):
        s = unlock_set("dlc_owned_ids")
        key = str(dlc_id)
        if owned:
            s.add(key)
        else:
            s.discard(key)
        unlock_write("dlc_owned_ids", s)

    def dlc_item_action(item_id, item_owned):
        cfg = DLC_PLAY_CONFIG.get(str(item_id))
        if not cfg or not (cfg.get("finished") or (config.developer and item_owned)):
            return NullAction()
        if not item_owned:
            return Notify(L("dl_not_owned"))
        return Confirm(
            L("dl_ask").format(name=next((i["name"] for i in DLC_ITEMS if i["id"] == str(item_id)), "DLC")),
            yes=[Hide("extra_dlc_menu"), Start(cfg.get("router", "start"))],
            no=NullAction(),
        )




label dlc_summer_festival_router:
    if renpy.has_label("dlc_summer_festival_start"):
        jump dlc_summer_festival_start

    "Summer Festival DLC script could not be loaded."
    "Try restarting the game once so Ren'Py recompiles new script files."
    jump _main_menu


label dlc_starlit_paws_router:
    if renpy.has_label("dlc_starlit_paws_start"):
        jump dlc_starlit_paws_start

    "Starlit Paws DLC script could not be loaded."
    "Try restarting the game once so Ren'Py recompiles new script files."
    jump _main_menu
