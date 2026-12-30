init -5 python:


    def ell_inventory_items():
        items = getattr(renpy.store, "ell_inventory_items", [])
        if callable(items):
            return []
        return list(items)


    def ell_inventory_collectible_items():
        plushies_found = unlock_set("plushies_found")
        picture_frames_found = unlock_set("picture_frames_found")
        paw_prints_found = unlock_set("foxfire_paw_prints_found")
        dream_fragments_found = unlock_set("dream_fragments_found")

        return [
            {
                "id": "plushies",
                "tab_label": "Plushies",
                "tab_icon": "🦊",
                "title": "Tsuki's Plushies",
                "type": "Collection",
                "found": len(plushies_found) > 0,
                "found_count": len(plushies_found),
                "total_count": ELL_COLLECTIBLES_PLANNED,
                "status": "{}/{} found".format(len(plushies_found), ELL_COLLECTIBLES_PLANNED),
                "desc": "Hidden plushies scattered through the story.",
                "display_image": "gui/inventory_system/collectibles/tsuki_plushies.png",
            },
            {
                "id": "picture_frames",
                "tab_label": "Frames",
                "tab_icon": "🖼",
                "title": "Picture Frames",
                "type": "Collection",
                "found": len(picture_frames_found) > 0,
                "found_count": len(picture_frames_found),
                "total_count": ELL_COLLECTIBLES_PLANNED,
                "status": "{}/{} found".format(len(picture_frames_found), ELL_COLLECTIBLES_PLANNED),
                "desc": "Secret picture frames tied to exploration.",
                "display_image": "gui/inventory_system/collectibles/picture_frames.png",
            },
            {
                "id": "foxfire_paw_prints",
                "tab_label": "Paw Prints",
                "tab_icon": "🐾",
                "title": "Foxfire Paw Prints",
                "type": "Collection",
                "found": len(paw_prints_found) > 0,
                "found_count": len(paw_prints_found),
                "total_count": ELL_COLLECTIBLES_PLANNED,
                "status": "{}/{} found".format(len(paw_prints_found), ELL_COLLECTIBLES_PLANNED),
                "desc": "These appear at night.",
                "display_image": "",
            },
            {
                "id": "dream_fragments",
                "tab_label": "Dreams",
                "tab_icon": "💎",
                "title": "Dream Fragments",
                "type": "Collection",
                "found": len(dream_fragments_found) > 0,
                "found_count": len(dream_fragments_found),
                "total_count": ELL_COLLECTIBLES_PLANNED,
                "status": "{}/{} found".format(len(dream_fragments_found), ELL_COLLECTIBLES_PLANNED),
                "desc": "Pieces of lost dreams from Ellrijord scattered around Midgard.",
                "display_image": "",
            },
            {
                "id": "mystic_relics",
                "tab_label": "Relics",
                "tab_icon": "🎭",
                "title": "Mystic Relics",
                "type": "Collection",
                "found": False,
                "found_count": 0,
                "total_count": ELL_COLLECTIBLES_PLANNED,
                "status": "0/{} found".format(ELL_COLLECTIBLES_PLANNED),
                "desc": "Placeholder collectible entry for future content.",
                "display_image": "",
            },
        ]

    def ell_collectible_thumbnail_path(collectible_id, entry_id):
        plush_map = {
            "cat_plush_1": "secrets/plushies/kittycat_plush.png",
        }
        frame_map = {
            "picture1": "gui/inventory_system/collectibles/picture_frame1.png",
        }

        if collectible_id == "plushies":
            return plush_map.get(entry_id, None)
        if collectible_id == "picture_frames":
            return frame_map.get(entry_id, None)
        return None

    def ell_collectible_full_path(collectible_id, entry_id):
        plush_map = {
            "cat_plush_1": "secrets/plushies/kittycat_plush.png",
        }
        frame_map = {
            "picture1": "secrets/Picture Frames/picture1.png",
        }

        if collectible_id == "plushies":
            return plush_map.get(entry_id, None)
        if collectible_id == "picture_frames":
            return frame_map.get(entry_id, None)
        return None


    def ell_inventory_character_portrait(*candidates):
        for candidate in candidates:
            if renpy.loadable(candidate):
                return candidate
        return pref_window_icon_path() if "pref_window_icon_path" in globals() else "gui/window_icon.png"

    def ell_inventory_character_items():
        typed_name = getattr(renpy.store, "mc_first_name", "")
        female_name = typed_name if (getattr(renpy.store, "mc_gender", None) == "female" and typed_name) else "Akari"
        male_name = typed_name if (getattr(renpy.store, "mc_gender", None) == "male" and typed_name) else "Kaito"

        out = [
            {
                "id": "akari",
                "name": female_name,
                "role": "Protagonist",
                "affinity": "Light",
                "desc": "Female player route lead.",
                "portrait": ell_inventory_character_portrait("gui/characters/Akari.png"),
                "accent": "#ff88d8",
                "accent_soft": "#ff88d824",
                "card_bg": "#3b1d4f4a",
                "card_bg_2": "#20163766",
                "frame_glow": "#ff9be2",
                "role_icon": "*",
                "affinity_icon": "o",
                "meta_icon": "-",
                "meta_left": "Year 3",
                "meta_right": "Route Lead",
                "subtitle": "The Quiet Light",
                "year": "3",
                "route_status": "Route Active",
                "traits": ["Determined", "Warm", "Observant", "Stubborn"],
                "personality": "Determined, warm, observant, quietly stubborn.",
                "description_long": "A calm and determined soul who guides the story with quiet strength.",
                "overview": "A calm and determined soul who guides the story with quiet strength. Akari carries the lighter emotional cadence of the route and keeps other people anchored when the world starts to lean toward the uncanny.",
                "lore": "Akari stands at the center of the Kuzunoha route and is closely tied to the more hopeful side of Ellrijord's mysteries. Her scenes usually frame trust, emotional warmth, and the idea that connection can be a force strong enough to push back against fear.",
                "relationships": [
                    {
                        "name": "Tsuki",
                        "role": "Younger Sister",
                        "summary": "Protective but teasing",
                        "hearts": 5,
                        "portrait": ell_inventory_character_portrait("game/Ellrijord Characters/Family/MC Family/Tsuki Kuzunoha.png", "Ellrijord Characters/Family/MC Family/Tsuki Kuzunoha.png"),
                    },
                    {
                        "name": "Hana",
                        "role": "Mother",
                        "summary": "Gentle support",
                        "hearts": 5,
                        "portrait": ell_inventory_character_portrait("game/Ellrijord Characters/Family/MC Family/Hana Kuzunoha.png", "Ellrijord Characters/Family/MC Family/Hana Kuzunoha.png"),
                    },
                    {
                        "name": "Rika",
                        "role": "Family / School Link",
                        "summary": "Growing trust",
                        "hearts": 4,
                        "portrait": ell_inventory_character_portrait("game/Ellrijord Characters/Year 2s/Rika Kuzunoha.png", "game/Ellrijord Characters/Family/Aunt-Cousins/Rika Kuzunoha.png", "Ellrijord Characters/Year 2s/Rika Kuzunoha.png"),
                    },
                ],
                "routine_locations": [
                    {"time": "Morning", "place": "Home bedroom"},
                    {"time": "After Classes", "place": "School grounds"},
                    {"time": "Evening", "place": "Family living room"},
                ],
                "favorite_spots": ["Home bedroom in the morning", "School grounds after classes"],
                "storyline": "Her route focuses on connection, trust, and the brighter side of Ellrijord's mysteries.",
                "default_tab": "relationships",
            },
            {
                "id": "kaito",
                "name": male_name,
                "role": "Protagonist",
                "affinity": "Void",
                "desc": "Male player route lead.",
                "portrait": ell_inventory_character_portrait("gui/characters/Kaito.png"),
                "accent": "#b57cff",
                "accent_soft": "#b57cff24",
                "card_bg": "#24184e4a",
                "card_bg_2": "#17123366",
                "frame_glow": "#ca99ff",
                "role_icon": "*",
                "affinity_icon": "o",
                "meta_icon": "-",
                "meta_left": "Year 3",
                "meta_right": "Route Lead",
                "subtitle": "The Quiet Shadow",
                "year": "3",
                "route_status": "Route Active",
                "traits": ["Dry", "Resilient", "Introspective", "Protective"],
                "personality": "Dry, resilient, introspective, quietly protective.",
                "description_long": "A stoic and mysterious figure who walks the path of shadows and questions.",
                "overview": "A stoic and mysterious figure who walks the path of shadows and questions. Kaito's route leans harder into suspicion, guarded emotion, and the unsettling edges of Ellrijord's hidden systems.",
                "lore": "Kaito is positioned closer to the stranger and more dangerous branches of the setting. His interactions tend to stress distance, survival, and the cost of understanding things that are easier to leave buried.",
                "relationships": [
                    {
                        "name": "Tsuki",
                        "role": "Younger Sister",
                        "summary": "Protective, sarcastic, dependable",
                        "hearts": 5,
                        "portrait": ell_inventory_character_portrait("game/Ellrijord Characters/Family/MC Family/Tsuki Kuzunoha.png", "Ellrijord Characters/Family/MC Family/Tsuki Kuzunoha.png"),
                    },
                    {
                        "name": "Hana",
                        "role": "Mother",
                        "summary": "Quiet care beneath the tension",
                        "hearts": 4,
                        "portrait": ell_inventory_character_portrait("game/Ellrijord Characters/Family/MC Family/Hana Kuzunoha.png", "Ellrijord Characters/Family/MC Family/Hana Kuzunoha.png"),
                    },
                    {
                        "name": "Rika",
                        "role": "School Connection",
                        "summary": "Measured trust and curiosity",
                        "hearts": 3,
                        "portrait": ell_inventory_character_portrait("game/Ellrijord Characters/Year 2s/Rika Kuzunoha.png", "game/Ellrijord Characters/Family/Aunt-Cousins/Rika Kuzunoha.png", "Ellrijord Characters/Year 2s/Rika Kuzunoha.png"),
                    },
                ],
                "routine_locations": [
                    {"time": "Morning", "place": "Home bedroom"},
                    {"time": "Late Afternoon", "place": "School rooftop edge"},
                    {"time": "Night", "place": "Any place tied to the unknown"},
                ],
                "favorite_spots": ["Home bedroom in the morning", "School grounds after classes"],
                "storyline": "His route leans more heavily into tension, distance, and the stranger corners of the story.",
            },
            {
                "id": "tsuki",
                "name": "Tsuki",
                "role": "Younger Sister",
                "affinity": "Home",
                "desc": "Central to the plushie collection quest.",
                "portrait": ell_inventory_character_portrait("game/Ellrijord Characters/Family/MC Family/Tsuki Kuzunoha.png", "Ellrijord Characters/Family/MC Family/Tsuki Kuzunoha.png"),
                "accent": "#ffb14f",
                "accent_soft": "#ffb14f24",
                "card_bg": "#4f2b2a4a",
                "card_bg_2": "#2e1d2466",
                "frame_glow": "#ffc97a",
                "role_icon": "*",
                "affinity_icon": "o",
                "meta_icon": "-",
                "meta_left": "Year 1",
                "meta_right": "Family",
                "subtitle": "The Bright Spark",
                "year": "1",
                "route_status": "Always Present",
                "traits": ["Teasing", "Energetic", "Affectionate", "Honest"],
                "personality": "Teasing, energetic, affectionate, impossible to ignore.",
                "description_long": "Central to the plushie collection quest. Bright, energetic, and full of warmth.",
                "overview": "Bright, energetic, and impossible to ignore, Tsuki brings constant movement into scenes that might otherwise stay too quiet. She often acts like a pressure release valve for the heavier parts of the story.",
                "lore": "Tsuki sits close to the emotional center of the family dynamic and doubles as a recurring link to side discoveries like the plushie hunt. Even when the story turns serious, she keeps the world feeling lived in and personal.",
                "relationships": [
                    {
                        "name": female_name,
                        "role": "Older Sibling",
                        "summary": "Constant banter with real warmth",
                        "hearts": 5,
                        "portrait": ell_inventory_character_portrait("gui/characters/Akari.png"),
                    },
                    {
                        "name": "Hana",
                        "role": "Mother",
                        "summary": "Comfort and structure at home",
                        "hearts": 5,
                        "portrait": ell_inventory_character_portrait("game/Ellrijord Characters/Family/MC Family/Hana Kuzunoha.png", "Ellrijord Characters/Family/MC Family/Hana Kuzunoha.png"),
                    },
                    {
                        "name": male_name,
                        "role": "Older Sibling",
                        "summary": "Reliable even when distant",
                        "hearts": 4,
                        "portrait": ell_inventory_character_portrait("gui/characters/Kaito.png"),
                    },
                ],
                "routine_locations": [
                    {"time": "Before School", "place": "Home kitchen"},
                    {"time": "Afternoon", "place": "Shared family spaces"},
                    {"time": "Evening", "place": "Wherever attention is easiest to steal"},
                ],
                "favorite_spots": ["Home kitchen before school", "Shared family spaces"],
                "storyline": "She is one of the first characters to shape the player's daily rhythm and side discoveries.",
            },
            {
                "id": "rika",
                "name": "Rika",
                "role": "Year 2",
                "affinity": "Mystery",
                "desc": "Mentioned in the opening school route.",
                "portrait": ell_inventory_character_portrait("game/Ellrijord Characters/Year 2s/Rika Kuzunoha.png", "Ellrijord Characters/Year 2s/Rika Kuzunoha.png"),
                "accent": "#72c8ff",
                "accent_soft": "#72c8ff24",
                "card_bg": "#172c5a4a",
                "card_bg_2": "#131d3e66",
                "frame_glow": "#93d8ff",
                "role_icon": "*",
                "affinity_icon": "o",
                "meta_icon": "-",
                "meta_left": "Year 2",
                "meta_right": "School",
                "subtitle": "The Distant Echo",
                "year": "2",
                "route_status": "Side Presence",
                "traits": ["Reserved", "Observant", "Intriguing", "Guarded"],
                "personality": "Reserved, intriguing, hard to place at first glance.",
                "description_long": "Mentioned in the opening school route. Intelligent, reserved, and always observant.",
                "overview": "Rika reads like someone who notices more than she says. She enters the story with a deliberate distance that makes every small piece of trust feel important.",
                "lore": "She currently works best as a mystery-forward school connection. Rika's scenes imply wider family ties, careful judgment, and a role that will matter more once the story starts exposing deeper layers of Ellrijord.",
                "relationships": [
                    {
                        "name": female_name,
                        "role": "School Connection",
                        "summary": "Respect built through observation",
                        "hearts": 3,
                        "portrait": ell_inventory_character_portrait("gui/characters/Akari.png"),
                    },
                    {
                        "name": male_name,
                        "role": "School Connection",
                        "summary": "Tension mixed with curiosity",
                        "hearts": 3,
                        "portrait": ell_inventory_character_portrait("gui/characters/Kaito.png"),
                    },
                    {
                        "name": "Tsuki",
                        "role": "Family Link",
                        "summary": "Warmth that cuts through distance",
                        "hearts": 2,
                        "portrait": ell_inventory_character_portrait("game/Ellrijord Characters/Family/MC Family/Tsuki Kuzunoha.png", "Ellrijord Characters/Family/MC Family/Tsuki Kuzunoha.png"),
                    },
                ],
                "routine_locations": [
                    {"time": "Morning", "place": "School corridors"},
                    {"time": "After Classes", "place": "Quiet campus corners"},
                    {"time": "Late Day", "place": "Anywhere secrets start surfacing"},
                ],
                "favorite_spots": ["School corridors", "Anywhere the story starts hinting at secrets"],
                "storyline": "She currently sits in the story as a mystery hook that suggests more is coming later.",
            },
        ]

        return out
