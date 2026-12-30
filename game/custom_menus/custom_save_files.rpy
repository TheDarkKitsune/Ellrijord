# custom_save_files.rpy
# Custom save/load layout.

default save_ui_selected_slot = 1
default persistent.save_slot_playtime = {}

init -2 python:
    def _save_playtime_map():
        raw = getattr(persistent, "save_slot_playtime", None)
        if not isinstance(raw, dict):
            raw = {}
        persistent.save_slot_playtime = raw
        return raw

    def _record_slot_playtime(slot):
        m = _save_playtime_map()
        try:
            s = int(slot)
        except Exception:
            return
        m[s] = int(max(0, renpy.get_game_runtime()))
        persistent.save_slot_playtime = m
        renpy.save_persistent()

    def _clear_slot_playtime(slot):
        m = _save_playtime_map()
        try:
            s = int(slot)
        except Exception:
            return
        if s in m:
            del m[s]
            persistent.save_slot_playtime = m
            renpy.save_persistent()


