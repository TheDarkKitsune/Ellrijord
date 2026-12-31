## UI Pass 2, B2: what the Settings screens read and change (the screens are in eui_settings.rpy).
##
## Everything here works on the game's existing preferences: Ren'Py's own preferences, the persistent pref_*
## values in core/preferences.rpy, and the controller backend (pad_remap, pad_config). Nothing
## here touches saves, achievements, collectibles, gallery or music unlocks, DLC data or the story.
##
## Decisions applied (UI_PASS2_PLAN.md, D-B6 and D-B7):
##   * Master volume is the engine's "main" mixer. Mute game audio uses the engine's own mute (all mixers and main).
##   * Reset to defaults asks first and uses the engine's own reset (see reset_preferences).
##   * Scene transitions (Display) is the engine's transitions preference; Reduce motion (Accessibility) is the
##     game's menu-animations setting, which the kit's animations follow. They are separate, so neither one
##     shows a state the other changed.
##   * Settings that did nothing stay hidden, with their saved values kept: Loop music, the four look-alike
##     pointers, the retired Interface tab, stick inversion, stick sensitivity and dead zones (no game screen
##     reads them; see BUG_REGISTER #34), and the old second input test and icon-set cycle (duplicates).
##   * Keyboard shortcuts are read from config.keymap, so the list shows the bindings the game really uses.

init -14 python:

    EUI_SETTINGS_TABS = [
        # (id, icon, language key)
        ("display", "sun", "st_tab_display"),
        ("audio", "music", "st_tab_audio"),
        ("text", "book", "st_tab_text"),
        ("gameplay", "sign:controller", "st_tab_gameplay"),
        ("controls", "gear_rose", "st_tab_controls"),
        ("access", "heart", "st_tab_access"),
    ]
    EUI_SETTINGS_TAB_IDS = [t[0] for t in EUI_SETTINGS_TABS]

    def eui_settings_initial_tab():
        """The page Settings opens on: Display, or the last one used when the player has turned that on."""
        ensure_visual_pref_defaults()
        if pref_visual_bool("pref_reopen_last_tab", False):
            tab = persistent.pref_last_settings_tab
            if tab == "visuals":
                # The retired Interface tab: its working options now live in Display.
                tab = "display"
            if tab in EUI_SETTINGS_TAB_IDS:
                return tab
        return "display"

    def eui_settings_remember(tab):
        # Always noted, so turning the setting on works from the page it is turned on from.
        persistent.pref_last_settings_tab = tab

    EUI_CONTROLS_PAGES = ("keyboard", "buttons", "setup")

    def eui_settings_initial_controls():
        """The Controls subpage to open on, remembered together with the page."""
        if pref_visual_bool("pref_reopen_last_tab", False) and persistent.pref_last_controls_page in EUI_CONTROLS_PAGES:
            return persistent.pref_last_controls_page
        return "keyboard"

    def eui_settings_go_controls(sub):
        return [SetScreenVariable("st_controls", sub), Function(eui_settings_remember_controls, sub)]

    def eui_settings_remember_controls(sub):
        persistent.pref_last_controls_page = sub

    def eui_settings_go_text():
        """Open Story & text with the Text size slider focused and in view."""
        return eui_settings_go("text") + [Function(eui_focus_on, "st_text_size")]

    def eui_settings_large():
        """True when the player's text is large enough that pages use one wide column instead of two. OpenDyslexic
        is about 15 % wider than the default font."""
        prefs = _preferences
        return prefs.font_size * (1.15 if prefs.font_transform == "opendyslexic" else 1.0) > 1.2

    def eui_wrap_rows(widths, room, gap):
        """How many rows a wrapping line of these widths needs."""
        rows, used = 1, 0
        for w in widths:
            if used and used + gap + w > room:
                rows, used = rows + 1, 0
            used += w + (gap if used else 0)
        return rows

    def eui_settings_opened():
        eui_input_test_clear()

    def eui_settings_step(tab, delta):
        ids = EUI_SETTINGS_TAB_IDS
        index = ids.index(tab) if tab in ids else 0
        return ids[(index + delta) % len(ids)]

    def eui_settings_go(tab):
        return [SetScreenVariable("st_tab", tab), Function(eui_settings_remember, tab)]

    def eui_settings_title(tab):
        for tab_id, _icon, key in EUI_SETTINGS_TABS:
            if tab_id == tab:
                return L(key)
        return L("st_title")

    def eui_settings_rail():
        return [(L(key), icon, eui_settings_go(tab_id)) for tab_id, icon, key in EUI_SETTINGS_TABS]

    # ------------------------------------------------------------------ prompts

    # Prompts Settings asks. The confirm screen shows them from the language tables, with the warning
    # treatment, because each one replaces the player's own choices.
    EUI_PROMPT_RESET_SETTINGS = "Reset every setting to its default?"
    EUI_PROMPT_RESET_BUTTONS = "Restore the default controller buttons?"
    EUI_PROMPT_RESET_PAD_SETUP = "Restore the default controller setup?"
    EUI_CONFIRM_TEXT[EUI_PROMPT_RESET_SETTINGS] = ("st_reset_title", "st_reset_body", "st_reset_yes", "confirm_cancel")
    EUI_CONFIRM_TEXT[EUI_PROMPT_RESET_BUTTONS] = ("st_reset_buttons_title", "st_reset_buttons_body", "st_reset_buttons_yes", "confirm_cancel")
    EUI_CONFIRM_TEXT[EUI_PROMPT_RESET_PAD_SETUP] = ("st_reset_setup_title", "st_reset_setup_body", "st_reset_setup_yes", "confirm_cancel")
    EUI_CONFIRM_NOTE[EUI_PROMPT_RESET_SETTINGS] = "st_reset_keep"
    EUI_CONFIRM_DANGER.update([EUI_PROMPT_RESET_SETTINGS, EUI_PROMPT_RESET_BUTTONS, EUI_PROMPT_RESET_PAD_SETUP])
    # Asked over the Settings page itself, dimmed, rather than over the exit art.
    EUI_CONFIRM_IN_PLACE.update([EUI_PROMPT_RESET_SETTINGS, EUI_PROMPT_RESET_BUTTONS, EUI_PROMPT_RESET_PAD_SETUP])

    def eui_reset_settings(remapper=None):
        reset_preferences(remapper)
        persistent.pref_last_controls_page = None
        renpy.notify(L("st_reset_done"))

    # ------------------------------------------------------------------ Display

    def eui_screen_mode_label():
        return L("st_mode_fullscreen") if preferences.fullscreen else L("st_mode_window")

    EUI_WINDOW_STYLES = [("ellrijord", "st_window_ellrijord"), ("classic", "st_window_classic"), ("komic", "st_window_komic")]
    # Retired in Pass 2 (decision D3). A player who already uses one still sees it, selected, until they choose
    # another; the B3 migration decides what happens to it.
    EUI_WINDOW_RETIRED = {"bright": "st_window_bright", "fantasy": "st_window_fantasy", "minimal": "st_window_minimal"}

    def eui_window_style_options():
        current = pref_dialogue_window_style_key()
        options = list(EUI_WINDOW_STYLES)
        if current in EUI_WINDOW_RETIRED:
            options.append((current, EUI_WINDOW_RETIRED[current]))
        return options

    def eui_window_style_pills():
        current = pref_dialogue_window_style_key()
        return [(L(key), Function(eui_set_window_style, style), style == current) for style, key in eui_window_style_options()]

    def eui_window_style_name():
        return L(dict(eui_window_style_options()).get(pref_dialogue_window_style_key(), "st_window_classic"))

    def eui_set_window_style(key):
        pref_set_visual_value("pref_dialogue_window_style", key)
        renpy.restart_interaction()

    def eui_portrait_pills():
        """Where the Ellrijord style shows who speaks."""
        current = pref_dialogue_portrait_position()
        return [(L("st_portrait_" + key), Function(eui_set_portrait, key), key == current) for key in ("left", "right", "hidden")]

    def eui_set_portrait(key):
        pref_set_visual_value("pref_dialogue_portrait", key)
        renpy.restart_interaction()

    def eui_window_opacity_adjustable():
        """Ellrijord and KOMIC draw their window at the chosen opacity. Classic, and the retired styles that the story draws
        as Classic, have a fixed look; the saved opacity is kept for when KOMIC is chosen again."""
        return pref_uses_komic_ui() or eui_story_style()

    def eui_textbox_opacity():
        return float(pref_visual_value("pref_textbox_opacity", 0.8) or 0.0)

    def eui_textbox_opacity_value():
        # 40-100 %: the windows that honour it never draw below about 40 %.
        return FieldValue(persistent, "pref_textbox_opacity", range=0.6, offset=0.4, step=0.05,
                          action=Function(apply_visual_preferences))

    def eui_has_feather_pointer():
        return bool(config.mouse) and "feather" in config.mouse

    def eui_pointer_pills():
        feather = pref_cursor_style_key() == "feather"
        return [(L("st_pointer_arrow"), Function(eui_set_pointer, "arrow"), not feather),
                (L("st_pointer_feather"), Function(eui_set_pointer, "feather"), feather)]

    def eui_menu_scene_pills():
        current = get_main_menu_mode()
        return [(L("st_scene_" + mode), Function(eui_set_menu_mode, mode), mode == current)
                for mode in ("light", "dark", "twilight")]

    def eui_set_pointer(key):
        pref_set_visual_value("pref_cursor_style", key)
        renpy.restart_interaction()

    def eui_set_menu_mode(mode):
        """The main menu scene (light, dark or twilight), as the main menu's own toggle sets it."""
        if mode == get_main_menu_mode():
            return
        persistent.mm_mode = mode
        persistent.mm_alt = (mode != "light")
        if main_menu:
            # Only the main menu plays the menu music; in the story the current music carries on.
            renpy.music.play(get_track_for_mode(mode), channel="music", loop=True, if_changed=True, fadeout=0.0, fadein=0.0)
        renpy.save_persistent()
        renpy.restart_interaction()

    def eui_scene_transitions_on():
        return preferences.transitions != 0 and pref_visual_bool("pref_scene_transitions", True)

    def eui_set_scene_transitions(on):
        preferences.transitions = 2 if on else 0
        pref_set_visual_value("pref_scene_transitions", bool(on))
        renpy.restart_interaction()

    # ------------------------------------------------------------------ Audio

    EUI_TEST_SOUND = "gui/sounds/notify.ogg"

    def eui_volume_cards():
        """(language key, icon, bar value, current fraction) for each volume card."""
        cards = [
            ("st_vol_master", "gear", MixerValue("main"), preferences.get_mixer("main")),
            ("st_vol_music", "music", MixerValue("music"), preferences.get_mixer("music")),
            ("st_vol_ambience", "leaf",
             # In steps of 10 %, as the game plays it (pref_ambient_volume), so the number is what is heard.
             FieldValue(persistent, "pref_ambient_volume", range=1.0, step=0.1, force_step=True, action=Function(apply_ambient_volume)),
             pref_ambient_volume()),
            ("st_vol_effects", "sparkle", MixerValue("sfx"), preferences.get_mixer("sfx")),
        ]
        if config.has_voice:
            cards.append(("st_vol_voice", "heart", MixerValue("voice"), preferences.get_mixer("voice")))
        return cards

    EUI_MIXER_NAMES = [("main", "st_vol_master"), ("music", "st_vol_music"), ("sfx", "st_vol_effects"), ("voice", "st_vol_voice")]

    def eui_audio_muted():
        """True when nothing can be heard: Mute game audio, or the Master mixer muted."""
        return bool(_preferences.get_mute("main")) or is_all_muted()

    def eui_mute_text():
        """What to say above the mixer while something is muted, or None. The sliders keep their levels. Only some
        mixers muted can come from Settings before Pass 2, whose Mute all left Effects on (bug #14)."""
        if eui_audio_muted():
            return L("st_muted_note")
        muted = [L(key) for mixer, key in EUI_MIXER_NAMES if _preferences.get_mute(mixer)]
        return L("st_muted_some").format(names=", ".join(muted)) if muted else None

    def eui_mixer_note():
        # Phones use the system's own speech volume, so there the Voice slider doesn't set it.
        return L("st_mixer_note") + ("" if renpy.mobile else " " + L("st_mixer_note_voice"))

    def eui_test_sound_problem():
        """Why the test sound can't be heard now, or None. The button is off for that reason and says so."""
        if eui_audio_muted() or _preferences.get_mute("sfx"):
            return L("st_test_muted")
        if _preferences.get_volume("main") <= 0 or _preferences.get_volume("sfx") <= 0:
            return L("st_test_zero")
        return None

    def eui_volume_cards_fit(cards, width):
        """True when every volume name fits a card of this width at the player's text size."""
        return all(eui_text_size(L(c[0]), "eui_label_text")[0] <= width for c in cards)

    # ------------------------------------------------------------------ Story & text

    def eui_text_speed_text():
        cps = preferences.text_cps
        if not cps:
            return L("st_speed_instant")
        return L("st_speed_cps").format(n=int(cps))

    def eui_afm_text():
        # Ren'Py waits (afm_bonus + characters) / afm_characters * afm_time; shown for a line of 60 characters.
        seconds = (config.afm_bonus + 60) / float(config.afm_characters or 250) * (preferences.afm_time or 0)
        return L("st_afm_seconds").format(n=eui_decimal(seconds))

    # (font transform, label or language key). Font names are names, so they stay as written.
    EUI_FONTS = [(None, "st_font_default"), ("dejavusans", "DejaVu Sans"), ("opendyslexic", "OpenDyslexic"),
                 ("cinzel", "Cinzel"), ("water_lemon", "Water Lemon")]

    def eui_font_label(transform):
        if not eui_font_there(transform):
            transform = None
        for key, label in EUI_FONTS:
            if key == transform:
                return L(label) if label.startswith("st_") else label
        return str(transform)

    def eui_font_there(key):
        """Water Lemon's licence is open (docs/FONT_LICENCES.md). Without its files the game's own
        fonts are used, and it isn't offered."""
        return key != "water_lemon" or any(renpy.loadable("fonts/water_lemon/Water Lemon" + end) for end in (".otf", ".ttf"))

    def eui_font_options():
        now = preferences.font_transform if eui_font_there(preferences.font_transform) else None
        return [(eui_font_label(key), Preference("font transform", key), now == key)
                for key, label in EUI_FONTS if eui_font_there(key)]

    
    _eui_say_cache = {}

    def eui_say_preview_line(line, replay=None):
        """A line drawn as screen say draws it for the chosen window style (font, size, colour, outline, position).
        With replay (Story & text), it types out at the player's text speed; a new one only when the speed, the
        style, the language or Replay changes, so hovering the screen doesn't restart it."""
        komic, story = pref_uses_komic_ui(), eui_story_style()
        hc = pref_custom_high_contrast_enabled()
        cps = preferences.text_cps if replay is not None else 0
        key = (line, replay, cps, komic, story, hc, pref_dialogue_portrait_position())
        rv = _eui_say_cache.get(key)
        if rv is None:
            if len(_eui_say_cache) > 12:
                _eui_say_cache.clear()
            # Characters give the line the say_dialogue style, over the screen's own style; the screen's
            # properties then apply on top (checked against the real window by tools/test_ui_b2.py).
            speaker = L("st_preview_speaker")
            props = eui_words_look(speaker, line)
            props["xmaximum"] = EuiSayLayout(speaker, line).width
            props["style"] = "say_dialogue"
            rv = Text(line, slow=bool(cps),
                      slow_cps=(cps or None), **props)
            _eui_say_cache[key] = rv
        return rv

    # ------------------------------------------------------------------ Gameplay

    EUI_LANGS = ["en_gb", "es_es", "fr_fr", "de_de", "pt_br"]

    def eui_language_options():
        current = get_ui_lang()
        return [(get_ui_lang_label(code), Function(set_ui_lang, code), code == current) for code in EUI_LANGS]

    # ------------------------------------------------------------------ Accessibility

    def eui_set_reduced_motion(on):
        pref_set_visual_value("pref_menu_animations", not on)
        renpy.restart_interaction()

    # ------------------------------------------------------------------ Keyboard and mouse (decision D-B7)

    EUI_KEY_NAMES = {
        "RETURN": "st_kn_enter", "SPACE": "st_kn_space", "ESCAPE": "st_kn_esc", "TAB": "st_kn_tab",
        "PAGEUP": "st_kn_pageup", "PAGEDOWN": "st_kn_pagedown", "LCTRL": "st_kn_ctrl", "RCTRL": "st_kn_ctrl",
        "PAUSE": "st_kn_pause", "PERIOD": ".", "LEFT": "st_kn_left", "RIGHT": "st_kn_right",
    }
    # Keypad copies and media or device keys most keyboards don't have; the main key is listed instead.
    EUI_KEY_SKIP = set(["KP_ENTER", "KP_PAGEUP", "KP_PAGEDOWN", "SELECT", "AC_BACK", "MENU"])
    EUI_MOUSE_NAMES = {
        "mouseup_1": "st_kn_click_left", "mouseup_2": "st_kn_click_middle", "mouseup_3": "st_kn_click_right",
        "mousedown_4": "st_kn_wheel_up", "mousedown_5": "st_kn_wheel_down",
    }
    EUI_KEY_PREFIXES = ("anyrepeat", "repeat", "noshift", "anymod", "keydown", "keyup")
    EUI_KEY_MODIFIERS = ("alt", "shift", "ctrl", "meta")

    def eui_key_label(keysym):
        """How a keymap entry reads on a keycap, or None for entries players don't press (keypad copies,
        Mac-only shortcuts, device keys)."""
        token = str(keysym)
        if token == "arrows":
            return L("st_kn_arrows")
        if token in EUI_MOUSE_NAMES:
            return L(EUI_MOUSE_NAMES[token])
        if token.startswith("mouse"):
            return None
        if token == ">":
            return ">"
        parts = token.split("_")
        mods = []
        while parts and (parts[0] in EUI_KEY_PREFIXES or parts[0] in EUI_KEY_MODIFIERS):
            part = parts.pop(0)
            if part in EUI_KEY_MODIFIERS:
                mods.append(part)
        if len(parts) < 2 or parts[0] != "K" or "meta" in mods:
            return None
        name = "_".join(parts[1:])
        if name in EUI_KEY_SKIP:
            return None
        if name == "PERIOD" and "shift" in mods:
            return ">"
        if name in EUI_KEY_NAMES:
            label = EUI_KEY_NAMES[name]
            label = L(label) if label.startswith("st_") else label
        elif len(name) == 1:
            label = name.upper()
        else:
            label = name.replace("_", " ").title()
        for mod in reversed(mods):
            label = L("st_kn_" + mod) + "+" + label
        return label

    def eui_keys_for(action):
        """Up to two keys (shortest first) and one mouse button for a keymap action, from config.keymap."""
        keys, mouse = [], []
        for keysym in config.keymap.get(action, []):
            label = eui_key_label(keysym)
            if not label:
                continue
            target = mouse if str(keysym).startswith("mouse") else keys
            if label not in target:
                target.append(label)
        keys.sort(key=len)
        return keys[:2] + mouse[:1]

    EUI_KEY_ROWS = {
        # group: [(language key, keymap action)]
        "story": [("st_key_advance", "dismiss"), ("st_key_skip_hold", "skip"), ("st_key_skip_toggle", "toggle_skip"),
                  ("st_key_fast_skip", "fast_skip"), ("st_key_auto", "toggle_afm"), ("st_key_rollback", "rollback"),
                  ("st_key_rollforward", "rollforward"), ("st_key_hide", "hide_windows")],
        "system": [("st_key_menu", "game_menu"), ("st_key_screenshot", "screenshot"), ("st_key_fullscreen", "toggle_fullscreen"),
                   ("st_key_self_voicing", "self_voicing"), ("st_key_access_menu", "accessibility")],
    }
    # Keys that screens catch themselves rather than through config.keymap: free roam
    # (components/exploration.rpy, screen world_explore) and the Settings pages (this screen).
    EUI_SCREEN_KEYS = {
        "roam": [("st_key_roam_map", ["K_m"]), ("st_key_roam_inventory", ["K_i"]),
                 ("st_key_roam_wait", ["K_w"]), ("st_key_roam_help", ["K_h"])],
        "settings": [("st_key_settings_pages", ["K_q", "K_e"]), ("st_key_settings_move", ["arrows"]),
                     ("st_key_settings_choose", ["K_RETURN"]), ("st_key_settings_back", ["K_ESCAPE"])],
    }

    def eui_key_rows(group):
        """(label, [key labels]) for a group, leaving out actions with no key the player can press."""
        rows = []
        if group in EUI_KEY_ROWS:
            for label_key, action in EUI_KEY_ROWS[group]:
                if action == "fast_skip" and not (config.fast_skipping or config.developer):
                    continue  # fast skip only works in developer mode unless config.fast_skipping is set
                keys = eui_keys_for(action)
                if keys:
                    rows.append((L(label_key), keys))
        else:
            for label_key, keysyms in EUI_SCREEN_KEYS[group]:
                rows.append((L(label_key), [eui_key_label(k) for k in keysyms]))
        return rows

    # ------------------------------------------------------------------ Controller buttons (remapping)

    EUI_REMAP_GROUPS = [
        ("st_ctl_group_story", ["dismiss", "toggle_afm", "toggle_skip", "fast_skip", "rollback", "rollforward", "hide_windows"]),
        ("st_ctl_group_menus", ["button_select", "cancel", "game_menu"]),
        ("st_ctl_group_system", ["screenshot", "save_delete"]),
    ]

    def eui_remap_title(action):
        if action == "toggle_skip" and persistent.hold_to_skip:
            return L("st_key_skip_hold")    # Controller setup > Hold to skip changes what this button does
        label = L("st_act_" + action)
        if label != "st_act_" + action:
            return label
        for title, act, _priority in pad_remap.REMAPPABLE_EVENTS:
            if act == action:
                return renpy.translate_string(title).split("{#")[0]
        return action.replace("_", " ").capitalize()

    def eui_remap_actions():
        return [act for _title, act, _priority in sorted(pad_remap.REMAPPABLE_EVENTS, key=lambda e: e[2])]

    def eui_remap_groups():
        """(group label, [actions]) in the order shown; any remappable action not listed goes under System."""
        remappable = eui_remap_actions()
        seen = set()
        groups = []
        for label_key, actions in EUI_REMAP_GROUPS:
            present = [a for a in actions if a in remappable]
            seen.update(present)
            groups.append([L(label_key), present])
        groups[-1][1].extend(a for a in remappable if a not in seen)
        return [(label, actions) for label, actions in groups if actions]

    def eui_action_keysyms(action, remapper, limit=3):
        out = []
        for keysym in remapper.get_current_bindings().get(action, []):
            keysym = str(keysym or "")
            if keysym and not keysym.startswith("repeat_") and keysym not in out:
                out.append(keysym)
        return out[:limit] if limit else out

    def eui_pad_glyph(keysym):
        """(image name or None, readable name) for a controller keysym, in the chosen prompt style."""
        image, label = pref_controls_binding_display(keysym)
        if image and not renpy.has_image(image):
            image = None
        return image, eui_pad_button_name(label)

    # The backend names buttons in English ("A Button", "Left Bumper"). The letter or symbol is a name and stays;
    # the words around it come from the language tables.
    EUI_PAD_WORDS = {
        "Cross Button": "st_pad_cross", "Circle Button": "st_pad_circle", "Square Button": "st_pad_square",
        "Triangle Button": "st_pad_triangle", "Left Bumper": "st_pad_left_bumper", "Right Bumper": "st_pad_right_bumper",
        "Left Shoulder": "st_pad_left_bumper", "Right Shoulder": "st_pad_right_bumper",
        "Left Trigger": "st_pad_left_trigger", "Right Trigger": "st_pad_right_trigger",
        "Press Left Stick": "st_pad_left_stick", "Press Right Stick": "st_pad_right_stick",
        "Left": "st_pad_left", "Right": "st_pad_right", "Up": "st_pad_up", "Down": "st_pad_down",
        "Left Stick": "st_pad_stick_left", "Right Stick": "st_pad_stick_right", "Minus Button": "st_pad_minus", "Plus Button": "st_pad_plus",
    }

    def eui_pad_button_name(label):
        name = (label or "").strip().title()
        for original in ("L1", "L2", "R1", "R2", "ZL", "ZR", "PS"):
            name = name.replace(original.title() + " ", original + " ")
        if name in EUI_PAD_WORDS:
            return L(EUI_PAD_WORDS[name])
        for ending in (" Button", " Trigger"):
            if name.endswith(ending):
                return L("st_pad_button").format(name=name[:-len(ending)])
        return name

    def eui_remap_names(keysyms):
        return ", ".join(eui_pad_glyph(k)[1] for k in keysyms) or L("st_ctl_empty")

    def eui_remap_defaults(action):
        out = []
        for keysym, actions in pad_remap.DEFAULT_BINDINGS.items():
            if action in actions and not keysym.startswith("repeat_") and keysym not in out:
                out.append(keysym)
        for keysym in pad_remap.CUSTOM_EVENTS.get(action, []):
            if not keysym.startswith("repeat_") and keysym not in out:
                out.append(keysym)
        return out

    def eui_remap_edited(action, remapper):
        return set(eui_action_keysyms(action, remapper, limit=None)) != set(eui_remap_defaults(action))

    def eui_remap_can_clear(action, slot, remapper):
        keysyms = eui_action_keysyms(action, remapper, limit=None)
        if slot < 0 or slot >= len(keysyms):
            return False
        return not (action in pad_remap.REQUIRED_EVENTS and len(keysyms) <= 1)

    def _eui_remap_saved():
        renpy.save_persistent()
        renpy.restart_interaction()

    def _eui_dedupe(action, remapper):
        bindings = remapper.get_current_bindings().get(action)
        if bindings:
            unique = []
            for keysym in bindings:
                if keysym not in unique:
                    unique.append(keysym)
            bindings[:] = unique

    EUI_REMAP_WAIT = 10.0       # seconds the prompt waits for a button
    EUI_REMAP_GUARD = 0.3       # seconds in which a press can still belong to opening the prompt

    # What the remap prompt is doing: stage "listen" waits for a button, "check" shows it and asks.
    eui_remap_now = {"stage": None}

    def _eui_remap_targets(action):
        return [action] + list(pad_remap.COMBO_ACTIONS.get(action, []))

    def eui_remap_effects(action, slot, keysym, remapper):
        """What putting a button in a slot would do, without doing it:
        same: the slot of this action that already has the button, or None
        moved: remappable actions that would lose it, because both would answer it at the same time
        fixed: fixed controls (page left and right) that would be left without any button; this can't be allowed,
               because they can't be given another one
        empty: required actions that would be left without a button
        Buttons that two actions may share (Confirm in menus, Advance dialogue in the story) are in none of them."""
        bindings = remapper.get_current_bindings()
        own = eui_action_keysyms(action, remapper, limit=None)
        targets = _eui_remap_targets(action)
        remappable = eui_remap_actions()
        moved, fixed, empty = [], [], []
        for other, keysyms in bindings.items():
            if keysym not in keysyms or other in targets:
                continue
            if all(other in pad_remap.EVENT_COMPATIBILITY.get(t, []) for t in targets):
                continue
            left = [k for k in keysyms if k != keysym and not k.startswith("repeat_")]
            if other in remappable:
                moved.append(other)
                if not left and other in pad_remap.REQUIRED_EVENTS:
                    empty.append(other)
            elif other in EUI_FIXED_REQUIRED:
                if not left:
                    fixed.append(other)
            elif other == "accessibility":
                moved.append(other)     # not remappable here, but the player should know the shortcut goes
        order = lambda a: remappable.index(a) if a in remappable else 99
        return dict(same=own.index(keysym) if keysym in own else None, moved=sorted(moved, key=order),
                    empty=sorted(empty, key=order), fixed=sorted(fixed))

    # Required controls that can't be remapped but have a name the player knows.
    EUI_FIXED_REQUIRED = ("page_left", "page_right")

    def eui_remap_change(action, slot, remapper):
        """Open the prompt for one slot. Nothing changes until the player confirms the button they pressed."""
        import time
        if time.time() - _eui_remap_closed[0] < EUI_REMAP_GUARD:
            return      # the second press of a quick double press on "Use this button"
        eui_remap_now.clear()
        eui_remap_now.update(stage="listen", action=action, slot=slot, remapper=remapper, keysym=None, had_pad=eui_pad_connected())
        eui_remap_capture.start()
        renpy.show_screen("eui_remap_listen")
        renpy.restart_interaction()

    def eui_remap_slot_label(slot):
        return L("st_ctl_slot").format(n=slot + 1)

    _eui_remap_closed = [0]

    def eui_remap_close(message=None):
        import time
        _eui_remap_closed[0] = time.time()
        eui_remap_now["stage"] = None
        renpy.hide_screen("eui_remap_listen")
        if message:
            renpy.notify(message)
        renpy.restart_interaction()

    def eui_remap_again():
        eui_remap_now.update(stage="listen", keysym=None)
        eui_remap_capture.start()
        renpy.restart_interaction()

    def eui_remap_captured(keysym):
        now = eui_remap_now
        now.update(stage="check", keysym=keysym, effects=eui_remap_effects(now["action"], now["slot"], keysym, now["remapper"]))
        # The focus starts on the answer that changes nothing, so a button pressed twice by accident isn't assigned.
        renpy.set_focus("eui_remap_listen", "rl_cancel" if eui_remap_allowed() else "rl_again")
        renpy.restart_interaction()

    def eui_remap_allowed():
        e = eui_remap_now.get("effects")
        return bool(e) and e["same"] is None and not e["fixed"]

    def eui_remap_check_lines():
        """[(text, is a warning)] about the pressed button, in plain words."""
        now, e = eui_remap_now, eui_remap_now["effects"]
        name = eui_pad_glyph(now["keysym"])[1]
        titles = lambda actions: ", ".join(eui_remap_title(a) for a in actions)
        if e["same"] is not None:
            return [(L("st_listen_same").format(button=name, slot=eui_remap_slot_label(e["same"])), False)]
        if e["fixed"]:
            return [(L("st_listen_fixed").format(button=name, actions=titles(e["fixed"])), True)]
        lines = []
        if e["moved"]:
            lines.append((L("st_listen_taken").format(actions=titles(e["moved"])), True))
        if e["empty"]:
            lines.append((L("st_listen_needed").format(actions=titles(e["empty"])), True))
        return lines

    def eui_remap_assign(action, slot, keysym, remapper):
        """Put a button in a slot, replacing what was there and keeping the order of the other slots."""
        before = eui_action_keysyms(action, remapper, limit=None)
        old = before[slot] if 0 <= slot < len(before) else None
        remapper.add_button(keysym, action)
        if old and old != keysym:
            remapper.remove_button(old, action)
        for target in _eui_remap_targets(action):
            _eui_dedupe(target, remapper)
        # The backend adds at the end; put the button where the player asked for it.
        bindings = remapper.get_current_bindings().get(action)
        if bindings and old and keysym in bindings:
            bindings.remove(keysym)
            bindings.insert(min(slot, len(bindings)), keysym)
        _eui_remap_saved()

    def eui_remap_commit():
        now = eui_remap_now
        if now.get("stage") != "check" or not eui_remap_allowed():
            return
        action, keysym, moved = now["action"], now["keysym"], now["effects"]["moved"]
        eui_remap_assign(action, now["slot"], keysym, now["remapper"])
        name = eui_pad_glyph(keysym)[1]
        message = L("st_remap_done").format(button=name, action=eui_remap_title(action))
        if moved:
            message += " " + L("st_remap_moved").format(button=name, action=", ".join(eui_remap_title(a) for a in moved))
        eui_remap_close(message)

    def eui_remap_leave(remapper):
        """Leaving Settings: a layout that lacks a required button is dropped, and says so."""
        missing = eui_remap_missing(remapper) if remapper.temporary_bindings else None
        remapper.finalize_keymap()
        eui_remap_now["stage"] = None
        renpy.hide_screen("eui_remap_listen")
        if missing:
            renpy.notify(L("st_remap_dropped").format(actions=missing))

    class EuiRemapCapture(renpy.Displayable):
        """Waits for one fresh controller press in the remap prompt. Held buttons only send repeats, which don't
        count, and every controller event stays here while it waits, so nothing behind the prompt reacts. Gives up
        by itself after EUI_REMAP_WAIT seconds, or when the controller is unplugged; nothing has changed then."""

        def __init__(self, **properties):
            super(EuiRemapCapture, self).__init__(**properties)
            self.began = None

        def start(self):
            import time
            self.began = time.time()
            self.shown = None
            renpy.redraw(self, 0)

        def left(self):
            import time
            return max(0.0, EUI_REMAP_WAIT - (time.time() - (self.began or time.time())))

        def render(self, width, height, st, at):
            """The time left, as a line with a knob that moves back to its start."""
            if eui_remap_now["stage"] != "listen":
                return renpy.Render(1, 1)
            width, knob, thick = int(width), 34, 12
            rv = renpy.Render(width, knob)
            line = lambda color, w: renpy.render(eui_frame("pill", scale=thick / 36.0, tint=eui_color(color)), w, thick, st, at)
            rv.blit(line(EUI_LINE, width), (0, (knob - thick) // 2))
            x = int((width - knob) * self.left() / EUI_REMAP_WAIT)
            rv.blit(line(EUI_ROSE, x + knob // 2 + 6), (0, (knob - thick) // 2))
            rv.blit(renpy.render(eui_circle(knob, eui_color(EUI_ROSE), ring=False), knob, knob, st, at), (x, 0))
            rv.blit(renpy.render(eui_circle(knob - 6, EUI_PAPER, ring=False), knob, knob, st, at), (x + 3, 3))
            renpy.redraw(self, 0.05)
            return rv

        def event(self, ev, x, y, st):
            now = eui_remap_now
            if now.get("stage") is None:
                return None
            if now.get("had_pad") and not eui_pad_connected():
                eui_remap_close(L("st_listen_unplugged"))
                raise renpy.IgnoreEvent()
            if now["stage"] != "listen":
                return None
            if self.left() <= 0:
                eui_remap_close(L("st_listen_timeout"))
                raise renpy.IgnoreEvent()
            renpy.timeout(0.2)
            if getattr(ev, "controller", None) is None:
                return None
            if EUI_REMAP_WAIT - self.left() >= EUI_REMAP_GUARD:
                for keysym in pad_remap.RemapKey.POSSIBLE_KEYS:
                    if renpy.map_event(ev, keysym):
                        eui_remap_captured(keysym)
                        break
            raise renpy.IgnoreEvent()

    eui_remap_capture = EuiRemapCapture()

    def _eui_remap_seconds(st, at):
        n = max(1, int(eui_remap_capture.left() + 0.999))
        text = L("st_listen_left_one") if n == 1 else L("st_listen_left").format(n=n)
        return Text(text, style="eui_muted_text", size=EUI_SIZE_LABEL), 0.2

    eui_remap_seconds = DynamicDisplayable(_eui_remap_seconds)

    def eui_remap_slot_keysym():
        """The button the slot in the prompt has now, or None."""
        now = eui_remap_now
        keysyms = eui_action_keysyms(now["action"], now["remapper"], limit=None)
        return keysyms[now["slot"]] if now["slot"] < len(keysyms) else None

    def eui_remap_slot_name():
        keysym = eui_remap_slot_keysym()
        return eui_pad_glyph(keysym)[1] if keysym else L("st_ctl_empty")

    def eui_remap_clear(action, slot, remapper):
        if eui_remap_can_clear(action, slot, remapper):
            remapper.remove_button(eui_action_keysyms(action, remapper, limit=None)[slot], action)
            _eui_remap_saved()

    def eui_remap_restore(action, remapper):
        """Restore one action's default buttons (the old RESTORE DEFAULT removed them all: bug #30)."""
        defaults = eui_remap_defaults(action)
        current = eui_action_keysyms(action, remapper, limit=None)
        moved = []
        for keysym in defaults:
            if keysym not in current:
                moved += [(keysym, a) for a in eui_remap_effects(action, 0, keysym, remapper)["moved"]]
        for keysym in defaults:
            if keysym not in current:
                remapper.add_button(keysym, action)
        for keysym in current:
            if keysym not in defaults:
                remapper.remove_button(keysym, action)
        if moved:
            renpy.notify(" ".join(L("st_remap_moved").format(button=eui_pad_glyph(k)[1], action=eui_remap_title(a)) for k, a in moved))
        _eui_remap_saved()

    def eui_remap_restore_all(remapper):
        pad_remap.reset_to_default(remapper)
        _eui_remap_saved()

    def eui_remap_missing(remapper):
        """The required actions without a button in an unfinished layout, by the names this page uses, or None."""
        names = []
        for action in remapper.missing_events or []:
            if action in eui_remap_actions() and eui_remap_title(action) not in names:
                names.append(eui_remap_title(action))
        return ", ".join(names) if names else None

    def eui_remap_hint(action, slot, remapper):
        """Why a command for this slot is off, or how to go on."""
        lines = []
        keysyms = eui_action_keysyms(action, remapper, limit=None)
        if not eui_pad_connected():
            lines.append(L("st_ctl_no_pad"))
        if slot < len(keysyms) and not eui_remap_can_clear(action, slot, remapper):
            lines.append(L("st_ctl_need_one"))
        return " ".join(lines) or L("st_ctl_change_hint")

    # ------------------------------------------------------------------ Controller setup

    EUI_PAD_LAYOUTS = ["playstation", "xbox", "nintendo", "steam", "generic"]

    def eui_layout_label(name=None):
        name = str(name or getattr(persistent, "controller_layout", "generic") or "generic").lower()
        return L("st_layout_generic") if name == "generic" else pref_controls_layout_label(name)

    def eui_layout_options():
        current = str(getattr(persistent, "controller_layout", "generic") or "generic").lower()
        return [(eui_layout_label(name), Function(pref_controls_set_layout, name), name == current)
                for name in EUI_PAD_LAYOUTS]

    def eui_set_hold_to_skip(on):
        persistent.hold_to_skip = bool(on)
        # Rebuild the live controller keymap now; before B2 the change waited for the next remap or launch.
        pad_remap.update_keymap()
        _eui_remap_saved()

    def eui_restore_pad_setup():
        pref_controls_restore_layout()
        pref_controls_restore_tuning()
        pad_remap.update_keymap()
        _eui_remap_saved()

    # ------------------------------------------------------------------ Input test (one, for every device)

    EUI_TEST_ACTIONS = [
        ("dismiss", "st_act_dismiss"), ("button_select", "st_act_button_select"), ("game_menu", "st_act_game_menu"),
        ("rollback", "st_act_rollback"), ("rollforward", "st_act_rollforward"), ("skip", "st_key_skip_hold"),
        ("toggle_skip", "st_act_toggle_skip"), ("toggle_afm", "st_act_toggle_afm"), ("hide_windows", "st_act_hide_windows"),
        ("screenshot", "st_act_screenshot"), ("toggle_fullscreen", "st_key_fullscreen"), ("self_voicing", "st_key_self_voicing"),
        ("focus_up", "st_nav_up"), ("focus_down", "st_nav_down"), ("focus_left", "st_nav_left"), ("focus_right", "st_nav_right"),
    ]
    EUI_TEST_DPAD = ["pad_dpup_press", "pad_dpdown_press", "pad_dpleft_press", "pad_dpright_press"]
    # SDL key names (lower case) -> language keys.
    EUI_TEST_KEY_NAMES = {"return": "st_kn_enter", "keypad enter": "st_kn_enter", "space": "st_kn_space",
                          "escape": "st_kn_esc", "tab": "st_kn_tab", "pageup": "st_kn_pageup", "pagedown": "st_kn_pagedown",
                          "left ctrl": "st_kn_ctrl", "right ctrl": "st_kn_ctrl", "pause": "st_kn_pause",
                          "left shift": "st_kn_shift", "right shift": "st_kn_shift", "left alt": "st_kn_alt", "right alt": "st_kn_alt"}
    EUI_TEST_MOUSE = {1: "st_kn_click_left", 2: "st_kn_click_middle", 3: "st_kn_click_right",
                      4: "st_kn_wheel_up", 5: "st_kn_wheel_down"}
    # lang: the language the names were written in; the page shows them only while it is still the chosen one.
    eui_input_test_state = {"input": None, "glyph": None, "actions": [], "lang": None, "pad": None}

    def eui_input_test_clear(*_args):
        eui_input_test_state.update(input=None, glyph=None, actions=[], pad=None)

    def eui_input_test_unplugged(*_args):
        """A controller was unplugged: its last press no longer describes anything that is connected."""
        if eui_input_test_state["pad"]:
            eui_input_test_clear()

    # Shortcuts that would leave the test or change the computer's screen; they are named but don't act there.
    EUI_TEST_HELD_BACK = ("screenshot", "toggle_fullscreen", "hide_windows")

    class EuiInputTest(renpy.Displayable):
        """Shows what the last key, mouse button or controller button pressed does in the game. It reads the
        same keymaps the game uses (config.keymap and config.pad_bindings), so a remapped controller button
        shows its new action. Movement, Confirm, Back and the accessibility shortcuts still work, so nobody gets
        stuck; a screenshot, full screen and hiding the interface are named but held back."""

        def render(self, width, height, st, at):
            return renpy.Render(0, 0)

        def event(self, ev, x, y, st):
            import pygame_sdl2 as pygame
            name = glyph = pad = None
            if ev.type == pygame.KEYDOWN:
                raw = pygame.key.name(ev.key)
                if isinstance(raw, bytes):
                    raw = raw.decode("utf-8", "replace")
                key = EUI_TEST_KEY_NAMES.get(raw.lower())
                name = L(key) if key else (raw.upper() if len(raw) == 1 else raw)
                if not name:
                    return None
            elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button in EUI_TEST_MOUSE:
                name = L(EUI_TEST_MOUSE[ev.button])
            else:
                # The buttons the remap prompt accepts (pad_remap is set up after this block runs), and the d-pad.
                for keysym in list(pad_remap.RemapKey.POSSIBLE_KEYS) + EUI_TEST_DPAD:
                    if renpy.map_event(ev, keysym):
                        glyph, name = eui_pad_glyph(keysym)
                        pad = keysym
                        break
            if name is None:
                return None
            done = []
            if pad:
                # A controller button: what the saved bindings (the ones Controller buttons shows) give it.
                labels = dict(EUI_TEST_ACTIONS)
                remappable = eui_remap_actions()
                for action, keysyms in (persistent.pad_bindings or {}).items():
                    if pad not in keysyms:
                        continue
                    if action in remappable:
                        label = eui_remap_title(action)
                    elif action in labels:
                        label = L(labels[action])
                    else:
                        continue
                    if label not in done:
                        done.append(label)
            for action, label_key in EUI_TEST_ACTIONS:
                try:
                    if renpy.map_event(ev, action) and L(label_key) not in done:
                        done.append(L(label_key))
                except Exception:
                    pass
            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button in (1, 2, 3):
                # Clicks act on release; read the same button's release binding.
                up = "mouseup_%d" % ev.button
                for action, label_key in EUI_TEST_ACTIONS:
                    if up in config.keymap.get(action, []) and L(label_key) not in done:
                        done.append(L(label_key))
            eui_input_test_state.update(input=name, glyph=glyph, actions=done, lang=get_ui_lang(), pad=pad)
            renpy.restart_interaction()
            if any(renpy.map_event(ev, action) for action in EUI_TEST_HELD_BACK):
                raise renpy.IgnoreEvent()
            return None

    eui_input_test = EuiInputTest()

    def eui_pad_connected():
        return pref_controls_has_gamepad()

# The page the player was on in Controls, reopened with the page (Gameplay > Reopen Settings on the last page).
default persistent.pref_last_controls_page = None

init 5 python:
    pad_config.CONTROLLER_DISCONNECT_CALLBACKS.append(eui_input_test_unplugged)
