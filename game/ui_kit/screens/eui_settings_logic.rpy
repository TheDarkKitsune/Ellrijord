## UI Pass 2, B2: what the Settings screens read and change (the screens are in eui_settings.rpy).
##
## Everything here works on the game's existing preferences: Ren'Py's own preferences, the persistent pref_*
## values in custom_menus/custom_preferences.rpy, and the controller backend (pad_remap, pad_config). Nothing
## here touches saves, achievements, collectibles, gallery or music unlocks, DLC data or the story.
##
## Decisions applied (UI_PASS2_PLAN.md, D-B6 and D-B7):
##   * Master volume is the engine's "main" mixer. Mute all uses the engine's own mute (all mixers and main).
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
        ("gameplay", "cards", "st_tab_gameplay"),
        ("controls", "gear_rose", "st_tab_controls"),
        ("access", "heart", "st_tab_access"),
    ]
    EUI_SETTINGS_TAB_IDS = [t[0] for t in EUI_SETTINGS_TABS]

    def eui_settings_initial_tab():
        """The page Settings opens on: the last one used when the player keeps that on, else Display."""
        ensure_visual_pref_defaults()
        if pref_visual_bool("pref_remember_last_tab", True):
            tab = persistent.pref_last_settings_tab
            if tab == "visuals":
                # The retired Interface tab: its working options now live in Display.
                tab = "display"
            if tab in EUI_SETTINGS_TAB_IDS:
                return tab
        return "display"

    def eui_settings_remember(tab):
        if pref_visual_bool("pref_remember_last_tab", True):
            persistent.pref_last_settings_tab = tab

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
    EUI_CONFIRM_DANGER.update([EUI_PROMPT_RESET_SETTINGS, EUI_PROMPT_RESET_BUTTONS, EUI_PROMPT_RESET_PAD_SETUP])

    def eui_reset_settings(remapper=None):
        reset_preferences(remapper)
        renpy.notify(L("st_reset_done"))

    # ------------------------------------------------------------------ Display

    def eui_screen_mode_label():
        return L("st_mode_fullscreen") if preferences.fullscreen else L("st_mode_window")

    EUI_WINDOW_STYLES = [("classic", "st_window_classic"), ("komic", "st_window_komic")]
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

    EUI_TEST_SOUND = "gui/clean_ui/audio/notify.ogg"

    def eui_volume_cards():
        """(language key, icon, bar value, current fraction) for each volume card."""
        cards = [
            ("st_vol_master", "gear", MixerValue("main"), preferences.get_mixer("main")),
            ("st_vol_music", "music", MixerValue("music"), preferences.get_mixer("music")),
            ("st_vol_ambience", "leaf",
             FieldValue(persistent, "pref_ambient_volume", range=1.0, step=0.05, action=Function(apply_ambient_volume)),
             pref_ambient_volume()),
            ("st_vol_effects", "sparkle", MixerValue("sfx"), preferences.get_mixer("sfx")),
        ]
        if config.has_voice:
            cards.append(("st_vol_voice", "heart", MixerValue("voice"), preferences.get_mixer("voice")))
        return cards

    # ------------------------------------------------------------------ Story & text

    def eui_text_speed_text():
        cps = preferences.text_cps
        if not cps:
            return L("st_speed_instant")
        return L("st_speed_cps").format(n=int(cps))

    def eui_afm_text():
        # Ren'Py waits (afm_bonus + characters) / afm_characters * afm_time; shown for a line of 60 characters.
        seconds = (config.afm_bonus + 60) / float(config.afm_characters or 250) * (preferences.afm_time or 0)
        return L("st_afm_seconds").format(n=("%.1f" % seconds).rstrip("0").rstrip("."))

    # (font transform, label or language key). Font names are names, so they stay as written.
    EUI_FONTS = [(None, "st_font_default"), ("dejavusans", "DejaVu Sans"), ("opendyslexic", "OpenDyslexic"),
                 ("cinzel", "Cinzel"), ("water_lemon", "Water Lemon")]

    def eui_font_label(transform):
        for key, label in EUI_FONTS:
            if key == transform:
                return L(label) if label.startswith("st_") else label
        return str(transform)

    def eui_font_options():
        return [(eui_font_label(key), Preference("font transform", key), preferences.font_transform == key)
                for key, label in EUI_FONTS]

    
    _eui_say_cache = {}

    def eui_say_preview_line(line, replay=None):
        """A line drawn as screen say draws it for the chosen window style (font, size, colour, outline, position).
        With replay (Story & text), it types out at the player's text speed; a new one only when the speed, the
        style, the language or Replay changes, so hovering the screen doesn't restart it."""
        komic = pref_uses_komic_ui()
        hc = pref_custom_high_contrast_enabled()
        cps = preferences.text_cps if replay is not None else 0
        key = (line, replay, cps, komic, hc)
        rv = _eui_say_cache.get(key)
        if rv is None:
            if len(_eui_say_cache) > 12:
                _eui_say_cache.clear()
            # Characters give the line the say_dialogue style, over the screen's own style; the screen's
            # properties then apply on top (checked against the real window by tools/test_ui_b2.py).
            if komic:
                props = dict(font="DejaVuSans.ttf", size=24, xalign=0.5, xsize=1040, yoffset=-39,
                             outlines=[(2, "#000000f2" if hc else "#15394fb0", 0, 0)])
            else:
                props = dict(font=gui.text_font, size=gui.text_size, xalign=0.0, ypos=-8,
                             outlines=[(2, "#000000f2" if hc else "#000000b0", 0, 0)])
            props["style"] = "say_dialogue"
            rv = Text(line, color=pref_dialogue_text_color(), adjust_spacing=False, slow=bool(cps),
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
        "PAUSE": "st_kn_pause", "PERIOD": ".",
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
        "settings": [("st_key_settings_pages", ["K_q", "K_e"])],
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
        return image, (label or "").title()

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

    def eui_remap_change(action, slot, remapper):
        """Ask for a controller button and put it in the slot (replacing what was there). The listening prompt
        has a Cancel button and Esc, so a player without a controller can always get out."""
        before = eui_action_keysyms(action, remapper, limit=None)
        others = dict((a, eui_action_keysyms(a, remapper, limit=None)) for a in eui_remap_actions() if a != action)
        existing = before[slot] if 0 <= slot < len(before) else None
        renpy.call_in_new_context("eui_listen_for_remap", eui_remap_title(action), action, remapper)
        after = eui_action_keysyms(action, remapper, limit=None)
        added = [k for k in after if k not in before]
        if existing and added and existing in after:
            remapper.remove_button(existing, action)
        _eui_dedupe(action, remapper)
        if added:
            # The backend moves a button off any action it would clash with; say so instead of doing it quietly.
            for other, keysyms in others.items():
                if added[0] in keysyms and added[0] not in eui_action_keysyms(other, remapper, limit=None):
                    renpy.notify(L("st_remap_moved").format(button=eui_pad_glyph(added[0])[1], action=eui_remap_title(other)))
                    break
        _eui_remap_saved()

    def eui_remap_clear(action, slot, remapper):
        if eui_remap_can_clear(action, slot, remapper):
            remapper.remove_button(eui_action_keysyms(action, remapper, limit=None)[slot], action)
            _eui_remap_saved()

    def eui_remap_restore(action, remapper):
        """Restore one action's default buttons (the old RESTORE DEFAULT removed them all: bug #30)."""
        defaults = eui_remap_defaults(action)
        current = eui_action_keysyms(action, remapper, limit=None)
        for keysym in defaults:
            if keysym not in current:
                remapper.add_button(keysym, action)
        for keysym in current:
            if keysym not in defaults:
                remapper.remove_button(keysym, action)
        _eui_remap_saved()

    def eui_remap_restore_all(remapper):
        pad_remap.reset_to_default(remapper)
        _eui_remap_saved()

    def eui_remap_missing(remapper):
        names = remapper.get_missing_events_text() if remapper.missing_events else []
        return ", ".join(names) if names else None

    # ------------------------------------------------------------------ Controller setup

    EUI_PAD_LAYOUTS = ["playstation", "xbox", "nintendo", "steam", "generic"]

    def eui_layout_options():
        current = str(getattr(persistent, "controller_layout", "generic") or "generic").lower()
        return [(pref_controls_layout_label(name), Function(pref_controls_set_layout, name), name == current)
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
    eui_input_test_state = {"input": None, "glyph": None, "actions": [], "lang": None}

    def eui_volume_label_size(cards, width):
        """One label size for all the volume cards, at which the longest name fits its card."""
        return min(eui_fit_size(L(c[0]), "eui_label_text", EUI_SIZE_LABEL, width) for c in cards)

    class EuiInputTest(renpy.Displayable):
        """Shows what the last key, mouse button or controller button pressed does in the game. It reads the
        same keymaps the game uses (config.keymap and config.pad_bindings), so a remapped controller button
        shows its new action. It only looks: every press still does what it normally does."""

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
            eui_input_test_state.update(input=name, glyph=glyph, actions=done, lang=get_ui_lang())
            renpy.restart_interaction()
            return None

    eui_input_test = EuiInputTest()

    def eui_pad_connected():
        return pref_controls_has_gamepad()

label eui_listen_for_remap(title, action, remapper):
    call screen eui_remap_listen(title, action, remapper)
    return
