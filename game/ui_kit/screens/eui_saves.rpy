## UI Pass 2, B3: save and load, in the kit style (design_pass2/screens/save.png and load.png). It replaces the screens in
## custom_menus/custom_save_files.rpy, which stay there as custom_file_slots for reference.
##
## No save is renamed, moved or rewritten:
##   * Manual saves keep their names, 1-1 to 1-11 and on. A page shows six of them.
##   * Quick saves (quick-1 to quick-10) and autosaves (auto-1 to auto-10) have always been written; now they can be seen,
##     loaded and deleted (the first half of bug #7).
##   * New saves also note the day, the time of day, the place, the character and the DLC (decision D-B4), beside what
##     Ren'Py notes itself. Older saves show their number and date instead.
##   * Overwriting, deleting and loading over a running story ask first, over this screen, and name the save.
## The play time comes from the save file, where Ren'Py has always put it. The older table in persistent data
## (save_slot_playtime) is still kept up to date in the same order as before; its fix waits for the owner (bug #7).

define EUI_SV_KINDS = [("manual", "save_manual", "pin"), ("quick", "save_quick", "sparkle"), ("auto", "save_auto", "moon")]
define EUI_SV_PREFIX = {"manual": "1-", "quick": "quick-", "auto": "auto-"}
define EUI_SV_LEAST = 12            # manual slots, at the least

init -15 python:
    import types as _eui_sv_types
    import re as _eui_re
    import time as _eui_sv_time

    # Which slot was last chosen; kept while the game runs, never saved.
    _eui_sv = _eui_sv_types.SimpleNamespace(slot={}, about=None)

    # ------------------------------------------------------------------ what a new save notes about itself

    def eui_save_note(data):
        """config.save_json_callbacks: a few plain facts for the save's card. A save must never fail because of them."""
        try:
            note = dict(day=int(store.ell_day), time=str(store.ell_time_of_day), route=str(store.mc_gender),
                        name=eui_name_clean(store.mc_first_name))
            if note["day"] >= 2 and store.ell_world_location in ELL_WORLD_LOCATIONS:
                note["place"] = str(store.ell_world_location)
            context = renpy.game.contexts[0]
            node = renpy.game.script.namemap.get(context.current)
            if node is not None and "dlc_scripts/" in str(node.filename).replace("\\", "/"):
                note["dlc"] = _eui_re.sub(r"_dlc$", "", str(node.filename).replace("\\", "/").rsplit("/", 1)[-1].split(".")[0])
            data["ell"] = note
        except Exception:
            data.pop("ell", None)

    # ------------------------------------------------------------------ reading saves

    def eui_save_number(slot):
        return int(slot.rsplit("-", 1)[1])

    def eui_save_kind(slot):
        return "quick" if slot.startswith("quick-") else "auto" if slot.startswith("auto-") else "manual"

    def eui_save_slots(kind):
        """The slots of a kind, in order. Manual: every number up to 12, or as far as there are saves. The others: those
        that exist, newest (1) first."""
        found = sorted(eui_save_number(s) for s in renpy.list_slots() if _eui_re.match(_eui_re.escape(EUI_SV_PREFIX[kind]) + r"\d+$", s))
        if kind == "manual":
            found = range(1, max([EUI_SV_LEAST] + found) + 1)
        return [EUI_SV_PREFIX[kind] + str(n) for n in found]

    def eui_save_label(slot):
        return L({"manual": "save_n", "quick": "save_quick_n", "auto": "save_auto_n"}[eui_save_kind(slot)]).format(n=eui_save_number(slot))

    def eui_save_info(slot):
        """What a card and the details show. state: "empty", "used", or "broken" (a file is there but can't be read)."""
        rv = _eui_sv_types.SimpleNamespace(slot=slot, label=eui_save_label(slot), state="empty", title=None, place=None, name=None,
                                           when=None, played=None, picture=None)
        rv.mtime = renpy.slot_mtime(slot)
        if not rv.mtime:
            return rv
        rv.when = _eui_sv_time.strftime("%d/%m/%Y - %H:%M", _eui_sv_time.localtime(rv.mtime))
        try:
            data = renpy.slot_json(slot)
        except Exception:
            data = None
        if not isinstance(data, dict):
            rv.state = "broken"
            return rv
        rv.state = "used"
        rv.picture = renpy.slot_screenshot(slot)
        note = data.get("ell")
        note = note if isinstance(note, dict) else {}
        if note.get("dlc"):
            rv.title = str(note["dlc"]).replace("_", " ").title()
        elif note.get("day"):
            time = note.get("time")
            rv.title = L("save_day").format(day=note["day"])
            if time in ("morning", "midday", "afternoon", "evening", "night"):
                rv.title += " · " + L("save_time_" + time)
        if note.get("place") in ELL_WORLD_LOCATIONS and not note.get("dlc"):
            rv.place = L("place_" + note["place"])
        rv.name = str(note.get("name") or "") or None
        # A name given to the save itself, when the game sets one.
        rv.title = rv.title or str(data.get("_save_name") or "").strip() or None
        seconds = data.get("_game_runtime")
        if not isinstance(seconds, (int, float)) and eui_save_kind(slot) == "manual":
            seconds = (getattr(persistent, "save_slot_playtime", None) or {}).get(eui_save_number(slot))
        if isinstance(seconds, (int, float)) and seconds > 0:
            seconds = int(seconds)
            rv.played = "{:02d}:{:02d}:{:02d}".format(seconds // 3600, seconds % 3600 // 60, seconds % 60)
        return rv

    def eui_save_spoken(info, chosen, newest):
        state = {"empty": L("save_empty_slot"), "broken": L("save_broken")}.get(info.state)
        return eui_spoken(info.label, state, info.title, info.place, info.when, L("save_newest") if newest else None, L("save_chosen") if chosen else None)

    def eui_save_newest():
        """The newest save of any kind that can be read."""
        return eui_continue_slot()

    # ------------------------------------------------------------------ doing things

    def eui_save_actions(slot, mode):
        """(main action or None, delete action or None) for a slot. The play-time table is written before the prompt, as it
        always was (bug #7)."""
        kind, number = eui_save_kind(slot), eui_save_number(slot)
        manual = kind == "manual"
        delete = None
        if renpy.can_load(slot):
            delete = [Function(eui_save_about, slot)] + ([Function(_clear_slot_playtime, number)] if manual else []) + [FileDelete(slot, slot=True)]
        if mode == "save":
            main = [Function(eui_save_about, slot), Function(_record_slot_playtime, number), FileSave(slot, slot=True, action=Function(eui_save_done, slot))] if manual else None
        else:
            main = [Function(eui_save_about, slot), FileLoad(slot, slot=True)] if eui_save_info(slot).state == "used" else None
        return main, delete

    def eui_save_about(slot):
        """The save the next prompt is about; the prompt names it."""
        info = eui_save_info(slot)
        _eui_sv.about = ", ".join(p for p in (info.label, info.title, info.when) if p)

    def eui_save_done(slot):
        renpy.notify(L("save_done").format(slot=eui_save_label(slot)))

    def eui_save_choose(mode, kind, slot):
        _eui_sv.slot[mode, kind] = slot
        renpy.restart_interaction()

    def eui_save_first(mode, kind, slots):
        """The slot that is chosen when a page opens: the last one used, or the newest save (load), or the first free one."""
        slot = _eui_sv.slot.get((mode, kind))
        if slot in slots:
            return slot
        used = [s for s in slots if renpy.can_load(s)]
        if mode == "load" and used:
            return max(used, key=lambda s: renpy.slot_mtime(s) or 0)
        free = [s for s in slots if s not in used]
        return (free or slots or [None])[0]

    def eui_save_first_kind(mode):
        newest = eui_save_newest() if mode == "load" else None
        return eui_save_kind(newest) if newest else "manual"

init 1 python:
    if eui_save_note not in config.save_json_callbacks:
        config.save_json_callbacks.append(eui_save_note)
    EUI_CONFIRM_IN_PLACE.update((layout.OVERWRITE_SAVE, layout.DELETE_SAVE, layout.LOADING))

## A slot: its picture, what it is, and when it was made. At large text the words go beside the picture.
screen eui_save_card(info, mode, kind, chosen, newest, size, default):
    $ _main, _delete = eui_save_actions(info.slot, mode)
    $ _w, _h, _pw, _ph = size
    $ _beside = _pw < _w - 24
    $ _room = _w - 24 - _pw - 18 if _beside else _w - 36
    $ _title = (info.title or info.when) if info.state == "used" else L("save_broken") if info.state == "broken" else L("save_empty_slot")
    button:
        style "eui_card_button"
        id ("sv_" + info.slot)
        xysize (_w, _h)
        padding (12, 12)
        # The first press chooses the slot; pressing the chosen one again saves or loads.
        action (_main if chosen and _main else Function(eui_save_choose, mode, kind, info.slot))
        selected chosen
        default_focus default
        alt eui_save_spoken(info, chosen, newest)
        at eui_lift
        fixed:
            fixed:
                xysize (_pw, _ph)
                yalign (0.5 if _beside else 0.0)
                clipping True
                if info.picture is not None:
                    add Transform(info.picture, xysize=(_pw, _ph), fit="cover") align (0.5, 0.5)
                else:
                    add EuiContrast(Solid("#f6e9e3"), Solid("#ffffff"))
                    add eui_icon("close_rose" if info.state == "broken" else "bow", 56, alpha=(1.0 if info.state == "broken" else 0.55)) align (0.5, 0.5)
                if newest:
                    fixed:
                        fit_first True
                        pos (8, 8)
                        use eui_ribbon(L("save_newest"))
            vbox:
                pos ((_pw + 18, 0.5) if _beside else (6, _ph + 8))
                yanchor (0.5 if _beside else 0.0)
                xsize _room
                text info.label style "eui_accent_text" size eui_fit_size(info.label, "eui_accent_text", EUI_SIZE_CAPTION, _room)
                text _title style "eui_body_text" instance ("extrabold" if info.state == "used" else None) size eui_fit_size(_title, "eui_ribbon_text", EUI_SIZE_BODY, int(_room * 0.8)) substitute False:
                    if info.state != "used":
                        color eui_color(EUI_TEXT_MUTED)
                if info.state == "used" and info.title:
                    text info.when style "eui_muted_text" size EUI_SIZE_CAPTION
        if _delete:
            key "save_delete" action _delete

screen eui_save_fact(label, value, wide):
    vbox:
        xsize wide
        spacing 0
        text label style "eui_muted_text" size EUI_SIZE_CAPTION
        text value style "eui_body_text" instance "bold" substitute False

screen eui_saves(mode, sv_kind, sv_page):
    $ sv_large = eui_settings_large()
    $ sv_slots = eui_save_slots(sv_kind)
    $ sv_slot = eui_save_first(mode, sv_kind, sv_slots)
    $ sv_each = 6
    $ sv_pages = max(1, -(-len(sv_slots) // sv_each))
    # Opens at the page with the chosen slot. Changing the page doesn't change the choice.
    $ sv_at = min(sv_pages - 1, sv_page if sv_page is not None else (sv_slots.index(sv_slot) // sv_each if sv_slot else 0))
    $ sv_shown = sv_slots[sv_at * sv_each:(sv_at + 1) * sv_each]
    $ sv_newest = eui_save_newest()
    $ sv_info = eui_save_info(sv_slot) if sv_slot else None
    $ sv_main, sv_delete = eui_save_actions(sv_slot, mode) if sv_slot else (None, None)
    # Width and height of a card, then of its picture.
    $ sv_card = (644, 246, 256, 144) if sv_large else (424, 350, 400, 224)
    $ sv_out = ShowMenu("main_menu") if main_menu else Return()
    $ sv_out_label = L("st_back_main_menu") if main_menu else L("st_back_game")
    $ sv_out_w = eui_pill_width(sv_out_label, "md", 268)
    $ sv_do = L("save_now") if mode == "save" else L("confirm_load_yes")

    # The main menu's "Now playing" note would sit over the title. From there this screen replaces the menu.
    on "show" action Hide("eui_now_playing")
    on "replace" action Hide("eui_now_playing")
    use eui_backdrop()
    use eui_chrome(L("pause_save") if mode == "save" else L("pause_load"), "journal")
    fixed:
        pos (1853, 48)
        xanchor 1.0
        xysize (sv_out_w, 56)
        use eui_button(sv_out_label, sv_out, xsize=sv_out_w, button_id="sv_out")

    # Left: what kind of save, and what the chosen one holds.
    frame:
        style "eui_frame"
        pos (65, 155)
        xysize (440, 860)
        padding (28, 24)
        fixed:
            vbox:
                xsize 384
                spacing 16
                if mode == "load":
                    vbox:
                        xsize 384
                        spacing 6
                        for _kind, _key, _icon in EUI_SV_KINDS:
                            button:
                                style "eui_nav_button"
                                yminimum 58
                                id ("sv_kind_" + _kind)
                                action [SetScreenVariable("sv_kind", _kind), SetScreenVariable("sv_page", None)]
                                selected sv_kind == _kind
                                alt L(_key)
                                hbox:
                                    spacing 14
                                    yalign 0.5
                                    add eui_icon(_icon, 28) yalign 0.5
                                    text L(_key) style "eui_nav_button_text" size eui_fit_size(L(_key), "eui_nav_button_text", EUI_SIZE_BODY, 280) yalign 0.5 yoffset eui_label_nudge(EUI_SIZE_BODY)
                    add eui_line() xysize (384, 1)
                if sv_info is not None:
                    text sv_info.label style "eui_lead_text" size eui_title_size(EUI_SIZE_LEAD)
                    if sv_info.state == "used" and sv_large:
                        # Short of room: what the card doesn't say.
                        vbox:
                            for _fact in (sv_info.title, sv_info.place, sv_info.played):
                                if _fact:
                                    text _fact style "eui_body_text" size eui_fit_size(_fact, "eui_body_text", EUI_SIZE_BODY, 384) substitute False
                    elif sv_info.state == "used":
                        vbox:
                            spacing 10
                            if sv_info.title:
                                use eui_save_fact(L("save_where"), sv_info.title + (("\n" + sv_info.place) if sv_info.place else ""), 384)
                            if sv_info.name:
                                use eui_save_fact(L("save_who"), sv_info.name, 384)
                            use eui_save_fact(L("save_time_label"), sv_info.when, 384)
                            if sv_info.played:
                                use eui_save_fact(L("play_time_label"), sv_info.played, 384)
                    elif sv_info.state == "broken":
                        text L("save_broken_body") style "eui_muted_text" xmaximum 384
                    else:
                        text (L("save_empty_body") if mode == "save" else L("save_empty_load")) style "eui_muted_text" xmaximum 384
                    if mode == "save" and not (sv_large and sv_info.state == "used"):
                        text L("save_others_note") style "eui_muted_text" size EUI_SIZE_CAPTION xmaximum 384
            vbox:
                yalign 1.0
                xsize 384
                spacing 14
                use eui_button(L("save_action_delete_short"), sv_delete, kind="danger", icon="close_rose", xsize=384, sensitive=bool(sv_delete), button_id="sv_delete")
                use eui_button(sv_do, sv_main, kind="primary", xsize=384, sensitive=bool(sv_main), button_id="sv_main")

    # Right: the slots.
    frame:
        style "eui_frame"
        pos (525, 155)
        xysize (1328, 860)
        padding (0, 0)
        fixed:
            if sv_shown:
                for _i, _slot in enumerate(sv_shown):
                    $ _cols = 2 if sv_large else 3
                    fixed:
                        xysize (sv_card[0], sv_card[1])
                        pos (((1328 - _cols * sv_card[0] - (_cols - 1) * 12) // 2) + (_i % _cols) * (sv_card[0] + 12), (18 if sv_large else 22) + (_i // _cols) * (sv_card[1] + (8 if sv_large else 14)))
                        use eui_save_card(eui_save_info(_slot), mode, sv_kind, _slot == sv_slot, _slot == sv_newest, sv_card, (_slot == sv_slot))
            else:
                vbox:
                    align (0.5, 0.42)
                    use eui_empty_state("moon" if sv_kind == "auto" else "sparkle", L("save_none"), L("save_none_" + sv_kind), xsize=900)
            hbox:
                xalign 0.5
                yanchor 0.5
                ypos 812
                spacing 26
                $ _prev, _next = L("save_prev"), L("save_next")
                use eui_button(_prev, SetScreenVariable("sv_page", sv_at - 1), size="sm", xsize=eui_pill_width(_prev, "sm", 190), sensitive=(sv_at > 0), button_id="sv_prev")
                text L("save_page").format(page=sv_at + 1, pages=sv_pages) style "eui_body_text" yalign 0.5 yoffset eui_label_nudge(EUI_SIZE_BODY)
                use eui_button(_next, SetScreenVariable("sv_page", sv_at + 1), size="sm", xsize=eui_pill_width(_next, "sm", 190), sensitive=(sv_at < sv_pages - 1), button_id="sv_next")

    key "game_menu" action sv_out
    key pad_config.get_event("cancel") action sv_out
    if sv_at > 0:
        key ["save_page_prev", "K_PAGEUP"] action SetScreenVariable("sv_page", sv_at - 1)
        key pad_config.get_event("page_left") action SetScreenVariable("sv_page", sv_at - 1)
    if sv_at < sv_pages - 1:
        key ["save_page_next", "K_PAGEDOWN"] action SetScreenVariable("sv_page", sv_at + 1)
        key pad_config.get_event("page_right") action SetScreenVariable("sv_page", sv_at + 1)

screen save():
    tag menu
    modal True
    default sv_kind = "manual"
    default sv_page = None
    use eui_saves("save", sv_kind, sv_page)

screen load():
    tag menu
    modal True
    default sv_kind = eui_save_first_kind("load")
    default sv_page = None
    use eui_saves("load", sv_kind, sv_page)
