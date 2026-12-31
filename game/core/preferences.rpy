# preferences.rpy

init -2 python:

    VISUAL_PREF_DEFAULTS = {
        "pref_ui_opacity": 0.80,
        "pref_textbox_opacity": 0.80,
        "pref_menu_background_dim": 0.60,
        "pref_highlight_intensity": 0.70,
        "pref_particle_effects": True,
        "pref_screen_effects": True,
        "pref_scene_transitions": True,
        "pref_menu_animations": True,
        "pref_transition_speed": 0.55,
        "pref_cursor_style": "classic",
        # New players, and Reset to defaults. Players from before this style keep what they had (ui_kit/eui_story_style.rpy).
        "pref_dialogue_window_style": "ellrijord",
        # Where the Ellrijord style shows who speaks: "left", "right" or "hidden".
        "pref_dialogue_portrait": "left",
        "pref_theme_accent": "gold",
        "pref_button_glow": "low",
        "pref_panel_border_style": "simple",
        "pref_selected_highlight_style": "fill",
        "pref_custom_high_contrast": False,
        "pref_confirm_prompts": True,
        # Settings opens on its first page each time; the player can have it reopen the last one (Gameplay). An older version saved
        # "pref_remember_last_tab", on for everybody without being asked, so that value is no longer read.
        "pref_reopen_last_tab": False,
        "pref_last_settings_tab": "display",
    }

    UI_THEME_ASSET_PACKS = {
        "classic": {
            "window_icon": "gui/window_icon.png",
            "game_menu_background": "gui/menu/game_menu.png",
            "textbox": "gui/Classic/textbox.png",
            "namebox": "gui/Classic/namebox.png",
            "namebox_left": "gui/Classic/namebox_left.png",
            "namebox_right": "gui/Classic/namebox_right.png",
            "side_image_base": "gui/Classic/side_image_base.png",
            "side_image_frame": "gui/Classic/side_image_frame.png",
            "ctc": "gui/Classic/ctc.png",
            "choice_idle": "gui/Classic/button/choice_idle_background.png",
            "choice_hover": "gui/Classic/button/choice_hover_background.png",
            "slot_idle": "gui/button/slot_idle_background.png",
            "slot_hover": "gui/button/slot_hover_background.png",
        },
        "komic": {
            "window_icon": "gui/KOMIC/window_icon.png",
            "game_menu_background": "gui/KOMIC/Overlays/game_menu.png",
            "textbox": "gui/KOMIC/textbox.png",
            "textbox_overlay": "gui/KOMIC/textbox_transparent.png",
            "namebox": "gui/KOMIC/frame.png",
            "choice_idle": "gui/KOMIC/Buttons/choice_idle.png",
            "choice_hover": "gui/KOMIC/Buttons/choice_hover.png",
            "slot_idle": "gui/KOMIC/Buttons/slot_idle_background.png",
            "slot_hover": "gui/KOMIC/Buttons/slot_hover_background.png",
            "quick_continue_idle": "gui/KOMIC/QuickMenuButtons/btn_continue_idle.png",
            "quick_continue_hover": "gui/KOMIC/QuickMenuButtons/btn_continue_hover.png",
            "quick_history_idle": "gui/KOMIC/QuickMenuButtons/btn_history_idle.png",
            "quick_history_hover": "gui/KOMIC/QuickMenuButtons/btn_history_hover.png",
            "quick_load_idle": "gui/KOMIC/QuickMenuButtons/btn_load_idle.png",
            "quick_load_hover": "gui/KOMIC/QuickMenuButtons/btn_load_hover.png",
            "quick_options_idle": "gui/KOMIC/QuickMenuButtons/btn_options_idle.png",
            "quick_options_hover": "gui/KOMIC/QuickMenuButtons/btn_options_hover.png",
            "quick_save_idle": "gui/KOMIC/QuickMenuButtons/btn_save_idle.png",
            "quick_save_hover": "gui/KOMIC/QuickMenuButtons/btn_save_hover.png",
            "quick_skip_idle": "gui/KOMIC/QuickMenuButtons/btn_skip_idle.png",
            "quick_skip_hover": "gui/KOMIC/QuickMenuButtons/btn_skip_hover.png",
            "ctc_1": "gui/KOMIC/CTCs/ctc_1.png",
            "ctc_2": "gui/KOMIC/CTCs/ctc_2.png",
            "ctc_3": "gui/KOMIC/CTCs/ctc_3.png",
            "ctc_4": "gui/KOMIC/CTCs/ctc_4.png",
            "ctc_5": "gui/KOMIC/CTCs/ctc_5.png",
            "cursor_1": "gui/KOMIC/Cursors/cursor_1.png",
            "cursor_2": "gui/KOMIC/Cursors/cursor_2.png",
        },
    }

    DIALOGUE_SPEAKER_PORTRAITS = {
        "akari": {"path": "gui/characters/Akari.png"},
        "aria": {"path": "gui/hud/portraits/Aria.png"},
        "emi": {"path": "gui/hud/portraits/Emi.png"},
        "ender": {"path": "gui/hud/portraits/Lady_Ender.png"},
        "hana": {"path": "gui/hud/portraits/Hana.png"},
        "kaito": {"path": "gui/characters/Kaito.png"},
        "lady_ender": {"path": "gui/hud/portraits/Lady_Ender.png"},
        "lilith": {"path": "gui/hud/portraits/Lilith.png"},
        "mimi": {"path": "gui/hud/portraits/Mimi.png"},
        "poko": {"path": "gui/hud/portraits/Poko.png"},
        "reina": {"path": "gui/hud/portraits/Reina.png"},
        "rika": {"path": "gui/hud/portraits/Rika.png"},
        "tilly": {"path": "gui/hud/portraits/Tilly.png"},
        "tsuki": {"path": "gui/hud/portraits/tsuki.png"},
    }

    DIALOGUE_PORTRAIT_CROP_OVERRIDES = { }

    def water_lemon_font_transform(f):
        p_otf = "fonts/water_lemon/Water Lemon.otf"
        p_ttf = "fonts/water_lemon/Water Lemon.ttf"
        if renpy.loadable(p_otf):
            return p_otf
        if renpy.loadable(p_ttf):
            return p_ttf
        return f

    def cinzel_font_transform(f):
        p_otf = "fonts/cinzel/Cinzel-Bold.otf"
        return p_otf if renpy.loadable(p_otf) else f

    config.font_transforms["cinzel"] = cinzel_font_transform
    config.font_transforms["water_lemon"] = water_lemon_font_transform

    def _fix_mute_pref_type():
        prefdata = getattr(persistent, "_preferences", None)
        if isinstance(prefdata, dict) and isinstance(prefdata.get("mute"), bool):
            val = prefdata.get("mute")
            prefdata["mute"] = {"music": val, "sound": val, "voice": val}

    _fix_mute_pref_type()

    def ensure_visual_pref_defaults():
        changed = False
        for field, value in VISUAL_PREF_DEFAULTS.items():
            if (not hasattr(persistent, field)) or (getattr(persistent, field, None) is None):
                setattr(persistent, field, value)
                changed = True
        if changed:
            try:
                renpy.save_persistent()
            except Exception:
                pass

    def ensure_audio_pref_defaults():
        changed = False
        if (not hasattr(persistent, "pref_ambient_volume")) or (getattr(persistent, "pref_ambient_volume", None) is None):
            persistent.pref_ambient_volume = 1.0
            changed = True
        if (not hasattr(persistent, "pref_loop_music")) or (getattr(persistent, "pref_loop_music", None) is None):
            persistent.pref_loop_music = True
            changed = True
        if changed:
            try:
                renpy.save_persistent()
            except Exception:
                pass

    def _pref_clamp(value, low=0.0, high=1.0):
        if value is None:
            value = low
        return max(low, min(high, float(value)))

    def _pref_quantize_fraction(value, step=0.1, low=0.0, high=1.0):
        step = max(0.001, float(step or 0.1))
        clamped = _pref_clamp(value, low, high)
        snapped = round(clamped / step) * step
        return round(_pref_clamp(snapped, low, high), 4)


    def pref_ambient_volume():
        ensure_audio_pref_defaults()
        return _pref_quantize_fraction(getattr(persistent, "pref_ambient_volume", 1.0), 0.1)

    def apply_ambient_volume():
        ensure_audio_pref_defaults()
        try:
            renpy.music.set_volume(pref_ambient_volume(), channel="ambient")
        except Exception:
            pass


    def pref_disable_engine_high_contrast():
        prefs = renpy.game.preferences
        try:
            renpy.store.Preference("high contrast text", "disable")()
        except Exception:
            pass
        if hasattr(prefs, "high_contrast"):
            prefs.high_contrast = False

    def pref_custom_high_contrast_enabled():
        ensure_visual_pref_defaults()
        return bool(pref_visual_value("pref_custom_high_contrast", False))


    def pref_set_custom_high_contrast(value):
        persistent.pref_custom_high_contrast = bool(value)
        pref_disable_engine_high_contrast()
        try:
            renpy.save_persistent()
        except Exception:
            pass
        try:
            pref_refresh_accessibility_styles()
        except Exception:
            pass
        try:
            renpy.style.rebuild()
        except Exception:
            pass
        renpy.restart_interaction()


    def pref_visual_value(field, default=None):
        ensure_visual_pref_defaults()
        if default is None:
            default = VISUAL_PREF_DEFAULTS.get(field)
        value = getattr(persistent, field, default)
        if value is None:
            value = default
        return value

    def pref_set_visual_value(field, value):
        setattr(persistent, field, value)
        apply_visual_preferences()


    def pref_visual_bool(field, default=False):
        return bool(pref_visual_value(field, default))

    def pref_cursor_style_key():
        current = str(pref_visual_value("pref_cursor_style", "arrow") or "arrow").lower()
        return {
            "classic": "arrow",
            "glow": "feather",
            "star": "star",
            "ring": "moon",
            "petal": "paw",
            "arrow": "arrow",
            "feather": "feather",
            "paw": "paw",
            "moon": "moon",
            "crystal": "crystal",
        }.get(current, "arrow")


    def pref_mouse_cursor_name():
        preferred = "feather" if pref_cursor_style_key() == "feather" else "komic"

        if config.mouse is None:
            return "default"

        if preferred in config.mouse:
            return preferred

        return "default" if "default" in config.mouse else None

    def pref_dialogue_window_style_key(style_name=None):
        if style_name is None:
            current = pref_visual_value("pref_dialogue_window_style", "classic")
        else:
            current = style_name

        current = str(current or "classic").lower().replace(" ", "_")

        return {
            "classic": "classic",
            "ellrijord": "ellrijord",
            "soft": "komic",
            "dark_glass": "komic",
            "darkglass": "komic",
            "komic": "komic",
            "bright": "bright",
            "fantasy": "fantasy",
            "minimal": "minimal",
        }.get(current, "classic")

    def pref_dialogue_portrait_position():
        """"left", "right" or "hidden": the speaker's portrait in the Ellrijord dialogue style."""
        value = pref_visual_value("pref_dialogue_portrait", "left")
        return value if value in ("left", "right", "hidden") else "left"

    def pref_uses_komic_ui(style_name=None):
        return pref_dialogue_window_style_key(style_name) == "komic"

    def pref_ui_pack_key(style_name=None):
        return "komic" if pref_uses_komic_ui(style_name) else "classic"

    def pref_ui_asset(asset_key, style_name=None, fallback=None):
        pack_key = pref_ui_pack_key(style_name)
        path = UI_THEME_ASSET_PACKS.get(pack_key, {}).get(asset_key)
        classic = UI_THEME_ASSET_PACKS["classic"].get(asset_key)

        if path and renpy.loadable(path):
            return path
        if classic and renpy.loadable(classic):
            return classic
        if fallback and renpy.loadable(fallback):
            return fallback
        return fallback or classic or path

    def pref_window_icon_path(style_name=None):
        return pref_ui_asset("window_icon", style_name, fallback="gui/window_icon.png")


    def pref_dialogue_window_width(style_name=None):
        return 1920 if pref_uses_komic_ui(style_name) else 1905

    def pref_dialogue_window_height(style_name=None):
        return 302 if pref_uses_komic_ui(style_name) else 309

    def pref_dialogue_text_color(style_name=None):
        if pref_custom_high_contrast_enabled():
            return "#fffaf2"
        if pref_uses_komic_ui(style_name):
            return "#f8fcff"
        return "#f6f1ee"


    def pref_dialogue_speaker_key(who=None):
        """The name under which a speaker's portrait is filed ("Lady Ender": lady_ender), or None: nobody, or the player."""
        if not who:
            return None

        try:
            key = renpy.filter_text_tags(str(who), allow=[]).strip().lower()
        except Exception:
            key = str(who).strip().lower()

        if not key:
            return None

        key = "_".join(key.split())

        if eui_is_player(who):
            return None

        aliases = {
            "mc": None,
            "protagonist": None,
            "lady": "lady_ender",
        }
        key = aliases.get(key, key)

        return key

    def pref_dialogue_speaker_portrait(who=None):
        key = pref_dialogue_speaker_key(who)

        if key is None:
            return None

        # Prefer dedicated HUD portraits when a matching file exists.
        portrait_candidates = [
            "gui/hud/portraits/{}.png".format(part.capitalize()) for part in key.split("_")
        ]
        portrait_candidates.append("gui/hud/portraits/{}.png".format("_".join(part.capitalize() for part in key.split("_"))))
        portrait_candidates.append("gui/hud/portraits/{}.png".format(key))

        for candidate in portrait_candidates:
            if renpy.loadable(candidate):
                return candidate

        data = DIALOGUE_SPEAKER_PORTRAITS.get(key)

        if data is None and "_" in key:
            data = DIALOGUE_SPEAKER_PORTRAITS.get(key.split("_")[0])

        if data:
            candidate = data.get("path")
            if candidate and renpy.loadable(candidate):
                return candidate

        return None

    def pref_dialogue_speaker_portrait_displayable(who=None, size=194):
        path = pref_dialogue_speaker_portrait(who)

        if not path:
            return None

        if isinstance(size, (tuple, list)):
            target_width = int(size[0])
            target_height = int(size[1])
        else:
            target_width = int(size)
            target_height = int(size)

        if path.startswith("gui/hud/portraits/"):
            return Transform(
                path,
                xalign=0.5,
                yalign=0.5,
                xsize=target_width,
                ysize=target_height,
            )

        crop_override = DIALOGUE_PORTRAIT_CROP_OVERRIDES.get(path)

        if crop_override is not None:
            return Transform(
                path,
                crop=crop_override,
                xalign=0.5,
                yalign=0.5,
                xsize=target_width,
                ysize=target_height,
            )

        try:
            iw, ih = renpy.image_size(path)
        except Exception:
            iw, ih = target_width, target_height

        iw = max(1, int(iw or target_width))
        ih = max(1, int(ih or target_height))

        # Portrait assets include extra bust/empty space; crop tighter around the
        # upper face area so the circular side frame reads like the source art.
        side = max(1, int(min(iw, ih) * 0.82))
        xcrop = max(0, int((iw - side) / 2))
        ycrop = max(0, int((ih - side) * 0.10))

        if xcrop + side > iw:
            xcrop = max(0, iw - side)
        if ycrop + side > ih:
            ycrop = max(0, ih - side)

        return Transform(
            path,
            crop=(xcrop, ycrop, side, side),
            xalign=0.5,
            yalign=0.5,
            xsize=target_width,
            ysize=target_height,
        )


    def pref_theme_accent_key():
        current = str(pref_visual_value("pref_theme_accent", "violet") or "violet").lower()
        return current if current in ("gold", "violet", "blue", "mint", "rose") else "violet"


    def pref_theme_palette():
        key = pref_theme_accent_key()
        return {
            "gold": {"accent": "#d8b24f", "selected_bg": "#e2d39b", "selected_text": "#4e3912"},
            "violet": {"accent": "#d39bd2", "selected_bg": "#d8cff4", "selected_text": "#4a355f"},
            "blue": {"accent": "#88b8ff", "selected_bg": "#d4e3ff", "selected_text": "#27446b"},
            "mint": {"accent": "#8edcca", "selected_bg": "#d1f1e8", "selected_text": "#1f544e"},
            "rose": {"accent": "#df9ab2", "selected_bg": "#f0d3dd", "selected_text": "#673348"},
        }.get(key, {"accent": "#d39bd2", "selected_bg": "#d8cff4", "selected_text": "#4a355f"})


    def pref_dialogue_window_background(style_name=None, alpha=None, width=None, height=None):
        style_name = pref_dialogue_window_style_key(style_name)
        width = pref_dialogue_window_width(style_name) if width is None else width
        height = pref_dialogue_window_height(style_name) if height is None else height
        alpha = _pref_clamp(pref_visual_value("pref_textbox_opacity", 0.80) if alpha is None else alpha)
        base_asset = pref_ui_asset("textbox", style_name, fallback="gui/hud/msgbox_720p.png")
        base = Transform(base_asset, size=(width, height), xalign=0.5, yalign=0.0, alpha=alpha)

        if pref_custom_high_contrast_enabled():
            return Fixed(
                Transform(base_asset, size=(width, height), xalign=0.5, yalign=0.0, alpha=max(0.18, alpha * 0.28)),
                Transform(Solid("#04070ee4"), xsize=width, ysize=height),
                Transform(Solid("#f4f0dc"), xsize=width, ysize=2, ypos=0),
                Transform(Solid("#f4f0dc"), xsize=width, ysize=2, ypos=(height - 2)),
                xsize=width,
                ysize=height,
            )

        if style_name == "classic":
            return Fixed(
                Transform(eui_classic_window(), xysize=(width, height), xalign=0.5, yalign=0.0),
                Transform(Solid("#ffffff08"), xsize=width, ysize=height),
                xsize=width,
                ysize=height,
            )
        if style_name == "komic":
            return Transform(eui_komic_window(), xysize=(width, height), xalign=0.5, yalign=0.0)
        if style_name == "soft":
            return Fixed(
                base,
                Transform(Solid("#f3e6ff18"), xsize=width, ysize=height),
                xsize=width,
                ysize=height,
            )
        if style_name == "bright":
            return Fixed(
                base,
                Transform(Solid("#f2edf833"), xsize=width, ysize=height),
                Transform(Solid("#d8b24f66"), xsize=width, ysize=3, ypos=3),
                xsize=width,
                ysize=height,
            )
        if style_name == "fantasy":
            return Fixed(
                Transform(base_asset, size=(width, height), xalign=0.5, yalign=0.0, alpha=max(0.48, alpha * 0.78)),
                Transform(Solid("#2414347a"), xsize=width, ysize=height),
                Transform(Solid("#e0b5ff88"), xsize=width, ysize=2, ypos=2),
                Transform(Solid("#e0b5ff55"), xsize=width, ysize=2, ypos=(height - 4)),
                xsize=width,
                ysize=height,
            )
        if style_name == "minimal":
            return Fixed(
                Transform(base_asset, size=(width, height), xalign=0.5, yalign=0.0, alpha=max(0.42, alpha * 0.72)),
                Transform(Solid("#0d112488"), xsize=width, ysize=height),
                Transform(Solid("#c7d8ff55"), xsize=width, ysize=2, ypos=0),
                xsize=width,
                ysize=height,
            )
        return base


    def pref_transition_duration():
        if not pref_visual_value("pref_scene_transitions", True):
            return 0.0
        if not pref_visual_value("pref_menu_animations", True):
            return 0.0
        speed = _pref_clamp(pref_visual_value("pref_transition_speed", 0.55))
        return speed * 0.65


    def apply_visual_preferences():
        ensure_visual_pref_defaults()
        pref_disable_engine_high_contrast()
        duration = pref_transition_duration()
        transition = None if duration <= 0.01 else Dissolve(duration)
        config.window_show_transition = transition
        config.window_hide_transition = transition
        renpy.store.default_mouse = pref_mouse_cursor_name()
        try:
            pref_refresh_accessibility_styles()
        except Exception:
            pass

    ensure_visual_pref_defaults()
    ensure_audio_pref_defaults()
    try:
        renpy.music.register_channel("ambient", "sfx", True, True)
    except Exception:
        pass
    _feather_mouse_frames = [ ("gui/button/test.png", 2, 3) ] if renpy.loadable("gui/button/test.png") else None
    _komic_mouse_frames = [ ("gui/KOMIC/Cursors/cursor_1.png", 1, 1) ] if renpy.loadable("gui/KOMIC/Cursors/cursor_1.png") else None
    _default_mouse_frames = _komic_mouse_frames or _feather_mouse_frames

    if _default_mouse_frames:
        config.mouse = {
            "default": list(_default_mouse_frames),
        }

        if _feather_mouse_frames:
            config.mouse["feather"] = list(_feather_mouse_frames)

        if _komic_mouse_frames:
            config.mouse["komic"] = list(_komic_mouse_frames)
    else:
        config.mouse = None
    config.mouse_displayable = None
    apply_visual_preferences()
    apply_ambient_volume()

    class PersistentFloatAdjustment(BarValue):
        def __init__(self, field, default=0.0, step=0.1, changed=None):
            self.field = field
            self.default = float(default)
            self.step = step
            self._changed = changed
            self._adjustment = None
            super(PersistentFloatAdjustment, self).__init__()

        def current_value(self):
            return _pref_quantize_fraction(pref_visual_value(self.field, self.default), self.step)

        def get_adjustment(self):
            current = self.current_value()
            if abs(current - _pref_clamp(pref_visual_value(self.field, self.default))) > 0.0001:
                pref_set_visual_value(self.field, current)
            if self._adjustment is None:
                self._adjustment = ui.adjustment(
                    value=current,
                    range=1.0,
                    step=self.step,
                    adjustable=True,
                    changed=self.set_value,
                )
            elif abs(self._adjustment.value - current) > 0.0001:
                self._adjustment.value = current
            return self._adjustment

        def set_value(self, value):
            pref_set_visual_value(self.field, _pref_quantize_fraction(value, self.step))
            if self._changed is not None:
                self._changed()

    class QuantizedPreferenceAdjustment(BarValue):
        def __init__(self, pref_name, pref_attr, default=1.0, step=0.1):
            self.pref_name = pref_name
            self.pref_attr = pref_attr
            self.default = float(default)
            self.step = float(step)
            self._adjustment = None
            super(QuantizedPreferenceAdjustment, self).__init__()

        def current_value(self):
            prefs = renpy.game.preferences
            return _pref_quantize_fraction(getattr(prefs, self.pref_attr, self.default), self.step)

        def get_adjustment(self):
            current = _pref_clamp(getattr(renpy.game.preferences, self.pref_attr, self.default))
            snapped = self.current_value()
            if abs(snapped - current) > 0.0001:
                self.set_value(snapped)
            if self._adjustment is None:
                self._adjustment = ui.adjustment(
                    value=snapped,
                    range=1.0,
                    step=self.step,
                    adjustable=True,
                    changed=self.set_value,
                )
            elif abs(self._adjustment.value - snapped) > 0.0001:
                self._adjustment.value = snapped
            return self._adjustment

        def set_value(self, value):
            renpy.store.Preference(self.pref_name, _pref_quantize_fraction(value, self.step))()



    def _all_mute_mixers():
        return renpy.game.preferences.get_all_mixers() + ["main"]


    def is_all_muted():
        prefs = renpy.game.preferences
        return all(prefs.get_mute(mixer) for mixer in _all_mute_mixers())

    def reset_preferences(remapper=None):
        """Reset every setting to its default. UI Pass 2 B2 rebuilt this (bugs #13, #15, #36 and the stale
        sliders): it called renpy.reset_preferences(), which doesn't exist, so most engine preferences (master
        volume, transitions, mutes...) were never reset; it set text speed and auto-forward to None, reading
        aloud to full silence, and never reset controller buttons.

        Only settings change. Saves, achievements, collectibles, gallery and music unlocks, DLC data, the
        interface language and story progress are not touched."""

        # The engine's own reset (as Preference("reset") does): every engine preference back to its default,
        # then the game's own `default preferences.*` values (options.rpy: text speed 0, auto-forward 15).
        _preferences.reset()
        _preferences.init_mixers()
        persistent._preference_default = { }
        renpy.exports.execute_default_statement()
        _apply_default_preferences()
        if config.default_fullscreen is not None:
            _preferences.fullscreen = config.default_fullscreen

        persistent.pref_ambient_volume = 1.0
        persistent.pref_loop_music = True
        apply_ambient_volume()

        # Controller setup (prompt pictures, hold to skip, the hidden stick values), then the default buttons,
        # which also rebuilds the live controller keymap.
        for field, value in (
            ("hold_to_skip", False),
            ("left_stick_invert_x", False),
            ("left_stick_invert_y", False),
            ("right_stick_invert_x", False),
            ("right_stick_invert_y", False),
            ("left_stick_sensitivity", 1.0),
            ("right_stick_sensitivity", 1.0),
            ("left_stick_dead_zone_fallback", 4096),
            ("right_stick_dead_zone_fallback", 4096),
            ("controller_layout", "generic"),
        ):
            setattr(persistent, field, value)

        for field in (
            "left_stick_dead_zone",
            "right_stick_dead_zone",
            "left_stick_max",
            "right_stick_max",
            "controller_guid_to_type",
        ):
            setattr(persistent, field, dict())

        try:
            pad_remap.reset_to_default(remapper)
        except Exception:
            pass

        for field, value in VISUAL_PREF_DEFAULTS.items():
            setattr(persistent, field, value)

        apply_visual_preferences()

        try:
            renpy.style.rebuild()
        except Exception:
            pass

        renpy.save_persistent()
        renpy.restart_interaction()


    def pref_ui_text_color(role, accent=None):
        if pref_custom_high_contrast_enabled():
            return {
                "screen_title": accent or "#fff1c9",
                "screen_subtitle": "#f6f8fc",
                "section_title": "#fffaf0",
                "body": "#ffffff",
                "muted": "#dde4ee",
                "label": "#edf2f8",
                "sidebar_value": "#fff1c9",
                "setting_label": "#ffffff",
                "button": "#f5f7fb",
                "button_hover": accent or "#fff1c9",
                "selected_button": "#0d1117",
                "percent": "#fff1c9",
                "rule": accent or "#f3dfad",
            }.get(role, "#f5f7fb")

        return {
            "screen_title": "#f6f1e7",
            "screen_subtitle": "#d6deef",
            "section_title": accent or "#fcf7ee",
            "body": "#edf3ff",
            "muted": "#b9c5d8",
            "label": "#95a4bc",
            "sidebar_value": accent or "#edf3ff",
            "setting_label": "#edf3ff",
            "button": "#d8d1ea",
            "button_hover": accent or "#ffffff",
            "selected_button": "#1b2431",
            "percent": "#f1d08a",
            "rule": accent or "#fcf7ee",
        }.get(role, "#edf3ff")


    def pref_refresh_accessibility_styles():
        try:
            _body = pref_ui_text_color("body")
            _muted = pref_ui_text_color("muted")
            _label = pref_ui_text_color("label")
            _button = pref_ui_text_color("button")
            _selected = pref_ui_text_color("selected_button")
            _hover = pref_ui_text_color("button_hover", pref_theme_palette()["accent"])
            style.pref_screen_title.color = pref_ui_text_color("screen_title")
            style.pref_screen_subtitle.color = pref_ui_text_color("screen_subtitle")
            style.pref_section_title.color = pref_ui_text_color("section_title")
            style.pref_body_text.color = _body
            style.pref_muted_text.color = _muted
            style.pref_label_text.color = _label
            style.pref_sidebar_value_text.color = pref_ui_text_color("sidebar_value")
            style.pref_setting_label.color = pref_ui_text_color("setting_label")
            style.pref_sidebar_button_text.color = _body
            style.pref_sidebar_button_text.hover_color = _hover
            style.pref_sidebar_button_text.selected_color = _selected
            style.pref_setting_btn_text.color = _button
            style.pref_setting_btn_text.hover_color = _hover
            style.pref_setting_btn_text.selected_color = _selected
        except Exception:
            pass


style pref_sidebar_button_text:
    font "fonts/cinzel/Cinzel-Bold.otf"
    size 25
    color "#eef3ff"
    hover_color "#ffffff"
    selected_color "#1b2431"

style pref_screen_title is text:
    font "fonts/cinzel/Cinzel-Bold.otf"
    size 50
    color "#f6f1e7"

style pref_screen_subtitle is text:
    font "fonts/cinzel/Cinzel-Bold.otf"
    size 20
    color "#d6deef"

style pref_section_title is text:
    font "fonts/cinzel/Cinzel-Bold.otf"
    size 30
    color "#fcf7ee"

style pref_body_text is text:
    font "fonts/cinzel/Cinzel-Bold.otf"
    size 22
    color "#edf3ff"

style pref_muted_text is text:
    font "fonts/cinzel/Cinzel-Bold.otf"
    size 18
    color "#b9c5d8"

style pref_label_text is text:
    font "fonts/cinzel/Cinzel-Bold.otf"
    size 16
    color "#95a4bc"

style pref_sidebar_value_text is text:
    font "fonts/cinzel/Cinzel-Bold.otf"
    size 19
    color "#edf3ff"

style pref_setting_label is pref_body_text:
    size 20

style pref_setting_btn_text is text:
    font "fonts/cinzel/Cinzel-Bold.otf"
    size 18
    color "#d8d1ea"
    hover_color "#ffffff"
    selected_color "#1b2431"
    xalign 0.5
    yalign 0.5


## UI Pass 2 B2: replaced by the kit Settings screen (ui_kit/screens/eui_settings.rpy). Kept, unused, for reference.
