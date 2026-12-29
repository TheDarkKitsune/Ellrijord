default ell_active_quests = set()
default ell_completed_quests = set()
default ell_quest_progress = {}

init -5 python:
    # How many pieces a finished set is planned to have (the owner's decision 12), for every set.
    ELL_COLLECTIBLES_PLANNED = 15
    # The pieces that can be found in the game today. Add the id of a new one here when it gets its place in the story.
    ELL_COLLECTIBLES_AVAILABLE = {
        "plushies": ("cat_plush_1",),
        "picture_frames": ("picture1",),
    }

    def ell_collectibles_available(collection, found=()):
        """How many pieces of a set are in the game now. What was already found always counts."""
        return min(ELL_COLLECTIBLES_PLANNED, len(set(ELL_COLLECTIBLES_AVAILABLE.get(collection, ())) | set(found)))

    # The id picture_frames_25 is stored in saves and stays, though a set has 15 pieces.
    ELL_QUESTS = {
        "tsuki_lost_plushies": {
            "title": "Tsuki's Lost Plushies",
            "giver": "Tsuki",
            "description": "Find all 15 of Tsuki's missing plushies scattered around the world.",
            "target": ELL_COLLECTIBLES_PLANNED,
            "kind": "collection",
            "collection": "plushies",
        },
        "picture_frames_25": {
            "title": "Picture Frame Collection",
            "giver": "Unknown",
            "description": "Discover all 15 hidden picture frames.",
            "target": ELL_COLLECTIBLES_PLANNED,
            "kind": "collection",
            "collection": "picture_frames",
        },
        "first_day_settle_in": {
            "title": "First Day, First Steps",
            "giver": "System",
            "description": "Make it through your first morning and arrive at school.",
            "target": 1,
            "kind": "story",
        },
        "meet_the_upperclassmen": {
            "title": "Familiar Faces",
            "giver": "System",
            "description": "Reconnect with the Year 3 trio.",
            "target": 1,
            "kind": "story",
        },
        "family_tradition": {
            "title": "Family Tradition",
            "giver": "System",
            "description": "Deal with whatever trouble Rika brings your way.",
            "target": 1,
            "kind": "story",
        },
    }

    def ell_get_quest(quest_id):
        return ELL_QUESTS.get(quest_id, None)

    def ell_accept_quest(quest_id):
        if quest_id not in ELL_QUESTS:
            return False

        active = set(getattr(renpy.store, "ell_active_quests", set()))
        completed = set(getattr(renpy.store, "ell_completed_quests", set()))
        progress = dict(getattr(renpy.store, "ell_quest_progress", {}))

        if quest_id in active or quest_id in completed:
            return False

        active.add(quest_id)
        progress.setdefault(quest_id, 0)

        renpy.store.ell_active_quests = active
        renpy.store.ell_quest_progress = progress
        return True

    def ell_set_quest_progress(quest_id, value):
        if quest_id not in ELL_QUESTS:
            return False

        ell_accept_quest(quest_id)

        active = set(getattr(renpy.store, "ell_active_quests", set()))
        completed = set(getattr(renpy.store, "ell_completed_quests", set()))
        progress = dict(getattr(renpy.store, "ell_quest_progress", {}))

        target = int(ELL_QUESTS[quest_id].get("target", 1))
        progress[quest_id] = max(0, min(int(value), target))

        if progress[quest_id] >= target:
            active.discard(quest_id)
            completed.add(quest_id)

        renpy.store.ell_active_quests = active
        renpy.store.ell_completed_quests = completed
        renpy.store.ell_quest_progress = progress
        return True

    def ell_add_quest_progress(quest_id, amount=1):
        current = dict(getattr(renpy.store, "ell_quest_progress", {})).get(quest_id, 0)
        return ell_set_quest_progress(quest_id, current + amount)

    def ell_sync_collectible_quests():
        plushies_found = len(unlock_set("plushies_found"))
        picture_frames_found = len(unlock_set("picture_frames_found"))

        if "tsuki_lost_plushies" in set(getattr(renpy.store, "ell_active_quests", set())) or "tsuki_lost_plushies" in set(getattr(renpy.store, "ell_completed_quests", set())):
            ell_set_quest_progress("tsuki_lost_plushies", plushies_found)

        # A frame starts this quest. Frames are remembered for all playthroughs, so one found before starts it too (bug #85).
        if picture_frames_found or "picture_frames_25" in set(getattr(renpy.store, "ell_active_quests", set())) or "picture_frames_25" in set(getattr(renpy.store, "ell_completed_quests", set())):
            ell_set_quest_progress("picture_frames_25", picture_frames_found)
