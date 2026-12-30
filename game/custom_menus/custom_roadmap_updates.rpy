# custom_roadmap_updates.rpy
# Dedicated roadmap screen opened from the Roadmap news tile.

init -2 python:
    def _roadmap_l(key, fallback):
        txt = L(key)
        return txt if txt != key else fallback


    ROADMAP_PHASES = [
        {
            "title_key": "roadmap_phase_1_title",
            "title": "Chapter I — Where the Void First Whispers",
            "width": 548,
            "columns": 1,
            "items": [
                {"key": "roadmap_phase_1_item_1", "text": "Within the academy and its surrounding city, new bonds form and destinies begin to intertwine."},
                {"key": "roadmap_phase_1_item_2", "text": "✨ 3 Main Romance Routes"},
                {"key": "roadmap_phase_1_item_3", "text": "✨ 1 Hidden Unlockable Route"},
                {"key": "roadmap_phase_1_item_4", "text": "✨ 6–8 Hours of Story-Driven Content"},
                {"key": "roadmap_phase_1_item_5", "text": "✨ School, City & Forest Exploration"},
                {"key": "roadmap_phase_1_item_6", "text": "✨ Branching Relationship Paths"},
                {"key": "roadmap_phase_1_item_7", "text": "✨ Emotional Confessions & Route-Specific Endings"},
                {"key": "roadmap_phase_1_item_8", "text": "This chapter introduces the core cast, the fragile warmth of budding romance, and the first quiet signs that something unseen is stirring beyond the veil of ordinary life."},
            ],
        },
        {
            "title_key": "roadmap_phase_2_title",
            "title": "Chapter II — When Hearts Deepen and Shadows Stir",
            "width": 548,
            "columns": 1,
            "items": [
                {"key": "roadmap_phase_2_item_1", "text": "The world grows wider. The forest darkens. The consequences of choice begin to take shape."},
                {"key": "roadmap_phase_2_item_2", "text": "✨ 3 New Romance Routes"},
                {"key": "roadmap_phase_2_item_3", "text": "✨ Expanded Forest & Night Exploration"},
                {"key": "roadmap_phase_2_item_4", "text": "✨ Void Corruption System"},
                {"key": "roadmap_phase_2_item_5", "text": "✨ Dream Sequence Events"},
                {"key": "roadmap_phase_2_item_6", "text": "✨ New City Locations & Hidden Underground Areas"},
                {"key": "roadmap_phase_2_item_7", "text": "✨ Deeper Emotional & Supernatural Arcs"},
                {"key": "roadmap_phase_2_item_8", "text": "As relationships strengthen and secrets surface, the balance between light and Void becomes increasingly fragile. New paths open — and with them, new risks."},
            ],
        },
        {
            "title_key": "roadmap_phase_3_title",
            "title": "Chapter III — When Ellrijord Steps Forward",
            "width": 548,
            "columns": 1,
            "items": [
                {"key": "roadmap_phase_3_item_1", "text": "The hidden forces behind the story step into full view."},
                {"key": "roadmap_phase_3_item_2", "text": "✨ Full Lady Ender Route"},
                {"key": "roadmap_phase_3_item_3", "text": "✨ Major Story-Altering Decisions"},
                {"key": "roadmap_phase_3_item_4", "text": "✨ Supernatural & Political Intrigue Routes"},
                {"key": "roadmap_phase_3_item_5", "text": "✨ Expanded Supporting Cast"},
                {"key": "roadmap_phase_3_item_6", "text": "✨ Multiple Route Outcomes"},
                {"key": "roadmap_phase_3_item_7", "text": "✨ High-Impact, World-Shaping Consequences"},
                {"key": "roadmap_phase_3_item_8", "text": "This chapter marks a turning point. Long-held mysteries unravel, loyalties are tested, and the choices made along the way will shape the fate of more than just a single heart."},
            ],
        },
    ]







