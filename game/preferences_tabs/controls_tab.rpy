# preferences_tabs/controls_tab.rpy

default pref_controls_section_tab = "bindings"
default pref_controls_binding_category = "all"
default pref_controls_binding_search = ""
default pref_controls_selected_action = "button_select"
default pref_controls_selected_slot = 0

init -1 python:
    import math

    try:
        import pygame_sdl2 as pref_controls_pygame
        from pygame_sdl2.controller import get_string_for_axis as pref_controls_axis_name
        from pygame_sdl2.controller import get_string_for_button as pref_controls_button_name
    except Exception:
        import pygame as pref_controls_pygame

        def pref_controls_axis_name(axis):
            return str(axis)

        def pref_controls_button_name(button):
            return str(button)

    from renpy.store import Null, config, pad_config, persistent


    def pref_controls_layout_label(layout=None):
        current = str(layout or getattr(persistent, "controller_layout", "generic") or "generic").lower()
        return {
            "playstation": "PlayStation",
            "xbox": "Xbox",
            "nintendo": "Nintendo",
            "steam": "Steam",
            "generic": "Generic",
        }.get(current, current.replace("_", " ").title())

    def pref_controls_controller_count():
        try:
            return len(getattr(renpy.store, "renpy_controllers", {}) or {})
        except Exception:
            return 0

    def pref_controls_has_gamepad():
        return pref_controls_controller_count() > 0

    def _pref_controls_refresh_layout_redraw():
        try:
            pad_config.refresh_redrawables(0, 1, None, force=True)
        except Exception:
            pass

    def pref_controls_ensure_toggle_defaults():
        changed = False

        if not hasattr(persistent, "controller_vibration_enabled"):
            persistent.controller_vibration_enabled = True
            changed = True

        if not hasattr(persistent, "controller_trigger_effects_enabled"):
            persistent.controller_trigger_effects_enabled = True
            changed = True

        if changed:
            try:
                renpy.save_persistent()
            except Exception:
                pass

    def _pref_controls_save_and_refresh():
        try:
            renpy.save_persistent()
        except Exception:
            pass
        renpy.restart_interaction()

    def pref_controls_set_layout(layout):
        layout = str(layout or "generic").lower()
        if not hasattr(persistent, "controller_guid_to_type") or persistent.controller_guid_to_type is None:
            persistent.controller_guid_to_type = {}

        persistent.controller_layout = layout

        try:
            for controller in (getattr(renpy.store, "renpy_controllers", {}) or {}).values():
                guid = controller.get_guid_string()
                persistent.controller_guid_to_type[guid] = layout
        except Exception:
            pass

        _pref_controls_refresh_layout_redraw()
        _pref_controls_save_and_refresh()


    def pref_controls_deadzone_ratio(stick="left"):
        try:
            current = float(pad_config.get_stick_dead_zone(stick=stick))
            maximum = float(pad_config.get_stick_max(stick=stick))
        except Exception:
            current = float(getattr(pad_config, "DEFAULT_DEADZONE", 4096))
            maximum = float(getattr(pad_config, "STICK_MAX", 32767))

        if maximum <= 0.0:
            return 0.0

        return max(0.0, min(1.0, current / maximum))


    def pref_controls_normalize_key_label(label):
        if isinstance(label, bytes):
            try:
                label = label.decode("utf-8")
            except Exception:
                label = str(label)
        else:
            label = str(label or "")

        stripped = label.strip()
        if (len(stripped) >= 3) and (stripped[0:2].lower() == "b'") and stripped.endswith("'"):
            stripped = stripped[2:-1]
        elif (len(stripped) >= 4) and (stripped[0:2].lower() == 'b"') and stripped.endswith('"'):
            stripped = stripped[2:-1]

        normalized = stripped.replace("_", " ").replace("-", " ").strip().lower()
        mapping = {
            "return": "Enter",
            "kp enter": "Num Enter",
            "escape": "Esc",
            "space": "Space",
            "backspace": "Backspace",
            "tab": "Tab",
            "capslock": "Caps Lock",
            "pageup": "Page Up",
            "pagedown": "Page Down",
            "backquote": "`",
            "left ctrl": "Ctrl",
            "right ctrl": "Ctrl",
            "left shift": "Shift",
            "right shift": "Shift",
            "left alt": "Alt",
            "right alt": "Alt",
            "left super": "Super",
            "right super": "Super",
            "menu": "Menu",
            "left": "Left Arrow",
            "right": "Right Arrow",
            "up": "Up Arrow",
            "down": "Down Arrow",
            "wheelup": "Mouse Wheel Up",
            "wheeldown": "Mouse Wheel Down",
        }
        return mapping.get(normalized, normalized.title())

    def pref_controls_key_name(code):
        code = str(code or "")
        constant = getattr(pref_controls_pygame, "K_" + code, None)
        if constant is not None:
            try:
                label = pref_controls_pygame.key.name(constant)
            except Exception:
                label = code
        else:
            label = code
        return pref_controls_normalize_key_label(label).upper()

    def pref_controls_key_event_label(key, mod=0):
        try:
            base = pref_controls_pygame.key.name(key)
        except Exception:
            base = str(key)

        key_label = pref_controls_normalize_key_label(base).upper()
        modifiers = []

        if (mod & getattr(pref_controls_pygame, "KMOD_CTRL", 0)) and key_label != "CTRL":
            modifiers.append("CTRL")
        if (mod & getattr(pref_controls_pygame, "KMOD_ALT", 0)) and key_label != "ALT":
            modifiers.append("ALT")
        if (mod & getattr(pref_controls_pygame, "KMOD_SHIFT", 0)) and key_label != "SHIFT":
            modifiers.append("SHIFT")

        if modifiers:
            return " + ".join(modifiers + [key_label])
        return key_label

    def pref_controls_mouse_label(button):
        mapping = {
            "1": "LEFT CLICK",
            "2": "MIDDLE CLICK",
            "3": "RIGHT CLICK",
            "4": "WHEEL UP",
            "5": "WHEEL DOWN",
            "6": "MOUSE 6",
            "7": "MOUSE 7",
        }
        return mapping.get(str(button), "MOUSE " + str(button))

    def pref_controls_token_text(token):
        if token is None:
            return ""
        if isinstance(token, bytes):
            try:
                return token.decode("utf-8")
            except Exception:
                try:
                    return token.decode("latin-1")
                except Exception:
                    return ""
        token = str(token)
        stripped = token.strip()
        if (len(stripped) >= 3) and (stripped[0:2].lower() == "b'") and stripped.endswith("'"):
            return stripped[2:-1]
        if (len(stripped) >= 4) and (stripped[0:2].lower() == 'b"') and stripped.endswith('"'):
            return stripped[2:-1]
        return token

    def pref_controls_token_label(token):
        token = pref_controls_token_text(token)
        if (not token) or token.startswith("pad_") or token.startswith("repeat_pad_"):
            return None

        if token.startswith("mouseup_") or token.startswith("mousedown_"):
            return pref_controls_mouse_label(token.split("_", 1)[1]).upper()

        parts = token.split("_")
        modifiers = []
        key_code = None
        index = 0

        while index < len(parts):
            part = parts[index]

            if part in ("keydown", "keyup", "repeat", "anyrepeat", "noshift"):
                index += 1
                continue

            if part in ("alt", "ctrl", "shift", "meta", "command", "oscmd"):
                modifiers.append({
                    "alt": "ALT",
                    "ctrl": "CTRL",
                    "shift": "SHIFT",
                    "meta": "META",
                    "command": "CMD",
                    "oscmd": "CMD",
                }[part])
                index += 1
                continue

            if part == "K":
                key_code = "_".join(parts[index + 1:])
                break

            if part.startswith("K"):
                key_code = part[2:] if part.startswith("K_") else part[1:]
                tail = "_".join(parts[index + 1:])
                if tail:
                    key_code = (key_code + "_" + tail) if key_code else tail
                break

            index += 1

        if key_code is None:
            cleaned = token.replace("_", " ").strip()
            return cleaned.upper() if cleaned else None

        key_label = pref_controls_key_name(key_code)
        if modifiers:
            return " + ".join(modifiers + [key_label])
        return key_label


    def pref_controls_icon_for_button(button_name):
        return {
            "a": "pad_a",
            "b": "pad_b",
            "x": "pad_x",
            "y": "pad_y",
            "back": "pad_select",
            "start": "pad_start",
            "guide": "pad_home",
            "leftshoulder": "pad_l1",
            "rightshoulder": "pad_r1",
            "lefttrigger": "pad_l2",
            "righttrigger": "pad_r2",
            "leftstick": "pad_l3",
            "rightstick": "pad_r3",
            "dpup": "pad_up",
            "dpdown": "pad_down",
            "dpleft": "pad_left",
            "dpright": "pad_right",
        }.get(str(button_name or "").lower())

    def pref_controls_label_for_button(button_name):
        icon_name = pref_controls_icon_for_button(button_name)
        if icon_name:
            try:
                return pad_config.get_alt_text([icon_name.replace("pad_", "")], as_list=False, is_event=False, alt_tag=False).upper()
            except Exception:
                pass
        return str(button_name or "button").replace("_", " ").upper()


    def _pref_controls_reset_tuning_state():
        pref_controls_ensure_toggle_defaults()

        for field, value in (
            ("hold_to_skip", False),
            ("controller_vibration_enabled", True),
            ("controller_trigger_effects_enabled", True),
            ("left_stick_invert_x", False),
            ("left_stick_invert_y", False),
            ("right_stick_invert_x", False),
            ("right_stick_invert_y", False),
            ("left_stick_sensitivity", getattr(pad_config, "DEFAULT_SENSITIVITY", 1.0)),
            ("right_stick_sensitivity", getattr(pad_config, "DEFAULT_SENSITIVITY", 1.0)),
            ("left_stick_dead_zone_fallback", getattr(pad_config, "DEFAULT_DEADZONE", 4096)),
            ("right_stick_dead_zone_fallback", getattr(pad_config, "DEFAULT_DEADZONE", 4096)),
        ):
            setattr(persistent, field, value)

        for field in (
            "left_stick_dead_zone",
            "right_stick_dead_zone",
            "left_stick_max",
            "right_stick_max",
        ):
            setattr(persistent, field, {})

    def pref_controls_restore_tuning():
        _pref_controls_reset_tuning_state()
        _pref_controls_save_and_refresh()

    def pref_controls_restore_layout():
        persistent.controller_layout = "generic"
        persistent.controller_guid_to_type = {}
        _pref_controls_refresh_layout_redraw()
        _pref_controls_save_and_refresh()


    def pref_controls_binding_display(keysym):
        token = str(keysym or "")
        if not token:
            return (None, "Empty")

        if token.startswith("repeat_"):
            token = token[len("repeat_"):]

        if not token.startswith("pad_"):
            return (None, pref_controls_token_label(token) or token.upper())

        button_name = token[4:]
        for suffix in ("_press", "_release", "_pos", "_neg", "_zero"):
            if button_name.endswith(suffix):
                button_name = button_name[:-len(suffix)]
                break

        return (
            pref_controls_icon_for_button(button_name),
            pref_controls_label_for_button(button_name),
        )


    class PrefControlsInputProbe(Null):
        def __init__(self):
            self.reset()
            super(PrefControlsInputProbe, self).__init__()

        def reset(self):
            self.left_x = 0.0
            self.left_y = 0.0
            self.right_x = 0.0
            self.right_y = 0.0
            self.last_input = "NONE"
            self.last_controller_icon = None

        def current_input_text(self):
            return self.last_input or "NONE"

        def _clamp_axis(self, value):
            return max(-1.0, min(1.0, float(value)))

        def _apply_axis_preview(self, stick, axis, value):
            value = self._clamp_axis(value)

            deadzone = pref_controls_deadzone_ratio(stick)
            if abs(value) <= deadzone:
                value = 0.0
            else:
                remainder = (abs(value) - deadzone) / max(0.0001, 1.0 - deadzone)
                value = math.copysign(remainder, value)

            if getattr(persistent, "{}_stick_invert_{}".format(stick, axis), False):
                value *= -1.0

            sensitivity = float(getattr(persistent, "{}_stick_sensitivity".format(stick), getattr(pad_config, "DEFAULT_SENSITIVITY", 1.0)))
            default = float(getattr(pad_config, "DEFAULT_SENSITIVITY", 1.0)) or 1.0
            value *= (sensitivity / default)

            return self._clamp_axis(value)

        def _set_axis(self, attr, value):
            current = getattr(self, attr, 0.0)
            if abs(current - value) < 0.01:
                return False
            setattr(self, attr, value)
            return True

        def _set_current_input(self, label, icon_name=None):
            label = str(label or "NONE").upper()
            changed = False

            if self.last_input != label:
                self.last_input = label
                changed = True

            if self.last_controller_icon != icon_name:
                self.last_controller_icon = icon_name
                changed = True

            return changed

        def event(self, ev, x, y, st):
            changed = False

            try:
                if ev.type == pref_controls_pygame.CONTROLLERAXISMOTION:
                    axis_name = str(pref_controls_axis_name(ev.axis) or "").lower()
                    raw_value = float(getattr(ev, "value", 0.0)) / float(max(1, getattr(pad_config, "STICK_MAX", 32767)))

                    if axis_name in ("leftx", "lefty", "rightx", "righty"):
                        stick = "left" if axis_name.startswith("left") else "right"
                        axis = "x" if axis_name.endswith("x") else "y"
                        preview = self._apply_axis_preview(stick, axis, raw_value)
                        changed = self._set_axis(stick + "_" + axis, preview) or changed

                    elif axis_name in ("lefttrigger", "triggerleft"):
                        if abs(raw_value) > 0.1:
                            changed = self._set_current_input(pref_controls_label_for_button("lefttrigger"), "pad_l2") or changed

                    elif axis_name in ("righttrigger", "triggerright"):
                        if abs(raw_value) > 0.1:
                            changed = self._set_current_input(pref_controls_label_for_button("righttrigger"), "pad_r2") or changed

                elif ev.type == pref_controls_pygame.CONTROLLERBUTTONDOWN:
                    button_name = str(pref_controls_button_name(ev.button) or ev.button).lower()
                    changed = self._set_current_input(
                        pref_controls_label_for_button(button_name),
                        pref_controls_icon_for_button(button_name),
                    ) or changed

                elif ev.type == pref_controls_pygame.KEYDOWN:
                    changed = self._set_current_input(pref_controls_key_event_label(ev.key, getattr(ev, "mod", 0))) or changed

                elif ev.type == pref_controls_pygame.MOUSEBUTTONDOWN:
                    changed = self._set_current_input(pref_controls_mouse_label(getattr(ev, "button", 0))) or changed
            except Exception:
                return None

            if changed:
                renpy.restart_interaction()

            return None


