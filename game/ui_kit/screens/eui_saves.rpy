## UI Pass 2, B3: save and load, in the kit style (design_pass2/screens/save.png and load.png). It replaces the screens in
## custom_menus/custom_save_files.rpy, which stay there as custom_file_slots for reference.
##
## No save is renamed, moved or rewritten:
##   * Manual saves keep their names, 1-1 to 1-11 and on. A page shows six of them. When every slot is used, the save screen
##     has one page more, so there is always room for another save.
##   * Quick saves (quick-1 to quick-10) and autosaves (auto-1 to auto-10) have always been written; now they can be seen,
##     loaded and deleted (the first half of bug #7).
##   * New saves also note the day, the time of day, the place, the character and the DLC (decision D-B4), beside what
##     Ren'Py notes itself. Older saves show their number and date instead.
##   * Overwriting, deleting and loading over a running story ask first, over this screen, and name the save. They ask even
##     when a player turned prompts off (EUI_CONFIRM_ALWAYS).
##   * What a save doesn't hold is shown as not recorded, never guessed.
## The play time comes from the save file, where Ren'Py has always put it. The older table in persistent data
## (save_slot_playtime) is only read for a save without one. It changes after a save or a deletion has worked, never before
## (bug #7). A save or deletion that fails says so, and changes nothing.

define EUI_SV_KINDS = [("manual", "save_manual", "pin"), ("quick", "save_quick", "sparkle"), ("auto", "save_auto", "moon")]
define EUI_SV_PREFIX = {"manual": "1-", "quick": "quick-", "auto": "auto-"}
define EUI_SV_LEAST = 12            # manual slots, at the least
define EUI_SV_PAGE = 6
define EUI_SV_LAST = 9996           # above this a number is a time stamp from an old tool, not a slot: listed, never counted up to

init -15 python:
    import types as _eui_sv_types
    import re as _eui_re
    import time as _eui_sv_time

    # Which slot was last chosen; kept while the game runs, never saved.
    _eui_sv = _eui_sv_types.SimpleNamespace(slot={}, about=None, details=None, scrolls=False)

    # ------------------------------------------------------------------ what a new save notes about itself

    def eui_story_dlc():
        """The DLC that is being played ("summer_festival"), or None."""
        node = renpy.game.script.namemap.get(renpy.game.contexts[0].current)
        path = str(node.filename).replace("\\", "/") if node is not None else ""
        return _eui_re.sub(r"_dlc$", "", path.rsplit("/", 1)[-1].split(".")[0]) if "dlc_scripts/" in path else None

    def eui_save_note(data):
        """config.save_json_callbacks: a few plain facts for the save's card. A save must never fail because of them."""
        try:
            note = dict(day=int(store.ell_day), time=str(store.ell_time_of_day), route=str(store.mc_gender),
                        name=eui_name_clean(store.mc_first_name))
            if note["day"] >= 2 and store.ell_world_location in ELL_WORLD_LOCATIONS:
                note["place"] = str(store.ell_world_location)
            dlc = eui_story_dlc()
            if dlc:
                note["dlc"] = dlc
            data["ell"] = note
        except Exception:
            data.pop("ell", None)

    # ------------------------------------------------------------------ reading saves

    def eui_save_number(slot):
        return int(slot.rsplit("-", 1)[1])

    def eui_save_kind(slot):
        return "quick" if slot.startswith("quick-") else "auto" if slot.startswith("auto-") else "manual"

    def eui_save_slots(kind, mode="load"):
        """The slots of a kind, in order. Manual: every number up to 12, or to the end of the last page with a save on it;
        to save, one page more when all of those are used. The others: those that exist, newest (1) first."""
        found = sorted(eui_save_number(s) for s in renpy.list_slots() if _eui_re.match(_eui_re.escape(EUI_SV_PREFIX[kind]) + r"\d+$", s))
        if kind == "manual":
            used = [n for n in found if 1 <= n <= EUI_SV_LAST]
            last = -(-max([EUI_SV_LEAST] + used) // EUI_SV_PAGE) * EUI_SV_PAGE
            if mode == "save" and len(used) >= last:
                last += EUI_SV_PAGE
            found = list(range(1, last + 1)) + [n for n in found if n > EUI_SV_LAST]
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

    def eui_save_facts(info, newest, on_card=False):
        """[(label, value)] for the details of a used slot. on_card: its card is in sight, so what stands there is left out."""
        unknown = L("save_unknown")
        rv = []
        if not (on_card and info.title):
            rv.append((L("save_where"), info.title or unknown))
        rv.append((L("save_place"), info.place or unknown))
        rv.append((L("save_who"), info.name or unknown))
        if not on_card:
            rv.append((L("save_time_label"), info.when))
        rv.append((L("play_time_label"), info.played or unknown))
        rv.append((L("save_state"), L("save_state_newest") if newest else L("save_state_ok")))
        return rv

    def eui_save_spoken(info, chosen, newest):
        state = {"empty": L("save_empty_slot"), "broken": L("save_broken")}.get(info.state)
        return eui_spoken(info.label, state, info.title, info.place, info.when, L("save_newest") if newest else None, L("save_chosen") if chosen else None)

    def eui_save_newest():
        """The newest save of any kind that can be read."""
        return eui_continue_slot()

    # ------------------------------------------------------------------ doing things

    def eui_save_actions(slot, mode):
        """(main action or None, delete action or None) for a slot."""
        about = Function(eui_save_about, slot)
        delete = [about, Confirm(layout.DELETE_SAVE, Function(eui_save_delete, slot))] if renpy.can_load(slot) else None
        if mode == "load":
            main = [about, FileLoad(slot, slot=True)] if eui_save_info(slot).state == "used" else None
        elif eui_save_kind(slot) != "manual" or main_menu or _in_replay or not config.save:
            main = None
        elif renpy.can_load(slot):
            # Anything in the slot is asked about, a damaged file too. (Ren'Py's own FileSave replaces those without asking.)
            main = [about, Confirm(layout.OVERWRITE_SAVE, Function(eui_save_write, slot))]
        else:
            main = Function(eui_save_write, slot)
        return main, delete

    def eui_save_failed(message):
        renpy.display.log.write("eui_saves: %s", message)
        renpy.display.log.exception()
        pm_notify(message, sound_type="error")
        renpy.restart_interaction()

    def eui_save_write(slot):
        """Saves. The engine writes beside the old file and swaps them at the end, so one that fails leaves the old save."""
        try:
            renpy.save(slot, extra_info=save_name)
        except Exception:
            return eui_save_failed(L("save_failed").format(slot=eui_save_label(slot)))
        _record_slot_playtime(eui_save_number(slot))
        eui_save_done(slot)
        renpy.restart_interaction()

    def eui_save_delete(slot):
        try:
            renpy.unlink_save(slot)
            if renpy.can_load(slot):
                raise IOError("still there: " + slot)
        except Exception:
            return eui_save_failed(L("save_delete_failed").format(slot=eui_save_label(slot)))
        if eui_save_kind(slot) == "manual":
            _clear_slot_playtime(eui_save_number(slot))
        renpy.restart_interaction()

    def eui_save_about(slot):
        """The save the next prompt is about; the prompt names it."""
        info = eui_save_info(slot)
        _eui_sv.about = ", ".join(p for p in (info.label, info.title, info.when) if p)

    def eui_save_done(slot):
        renpy.notify(L("save_done").format(slot=eui_save_label(slot)))

    def eui_save_choose(mode, kind, slot):
        _eui_sv.slot[mode, kind] = slot
        if _eui_sv.details is not None:
            _eui_sv.details.change(0)       # its details from the top
        renpy.restart_interaction()

    def eui_save_ranged(adjustment):
        """The details began or stopped needing a scroll bar: draw the screen again with or without it."""
        if (adjustment.range > 0) != _eui_sv.scrolls:
            _eui_sv.scrolls = adjustment.range > 0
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

    class EuiDetailsKeys(renpy.Displayable):
        """Up and Down for the details, when they are what is chosen, with an outline then. Ren'Py's own arrowkeys would take these
        keys from the whole screen for as long as there is something to scroll."""

        def __init__(self, screen, viewport, **properties):
            super(EuiDetailsKeys, self).__init__(**properties)
            self.screen, self.viewport, self.shown = screen, viewport, False

        def render(self, width, height, st, at):
            rv = renpy.Render(width, height)
            if self.shown:
                rv.blit(renpy.render(eui_frame("focus_round"), width, height, st, at), (0, 0))
            return rv

        def event(self, ev, x, y, st):
            view = renpy.get_widget(self.screen, self.viewport)
            chosen = view is not None and renpy.display.focus.get_focused() is view
            shown = chosen and renpy.display.focus.focus_type == "keyboard"
            if shown != self.shown:
                self.shown = shown
                renpy.redraw(self, 0)
            if chosen:
                for name, step in (("focus_up", -80), ("focus_down", 80)):
                    if renpy.map_event(ev, name):
                        at = view.yadjustment.value
                        view.yadjustment.change(max(0, min(view.yadjustment.range, at + step)))
                        if view.yadjustment.value != at:
                            raise renpy.IgnoreEvent()
            return None

init 1 python:
    if eui_save_note not in config.save_json_callbacks:
        config.save_json_callbacks.append(eui_save_note)
    EUI_CONFIRM_IN_PLACE.update((layout.OVERWRITE_SAVE, layout.DELETE_SAVE, layout.LOADING))
    EUI_CONFIRM_ALWAYS.update((layout.OVERWRITE_SAVE, layout.DELETE_SAVE, layout.LOADING))
    # Ren'Py's questions about a save from another computer are about safety: never answered for the player.
    EUI_CONFIRM_ALWAYS.update((gui.UNKNOWN_TOKEN, gui.TRUST_TOKEN))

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
                    if info.state == "broken":
                        add EuiContrast(Solid("#f2d9dd"), Solid("#ffffff"))
                        add eui_circle(76, eui_color(EUI_ROSE_DEEP)) align (0.5, 0.5)
                        add eui_icon("close_white", 40) align (0.5, 0.5)
                    else:
                        # Empty: an outline to be filled.
                        add eui_frame("hint") xysize (_pw, _ph)
                        add eui_icon("bow", 56, alpha=0.55) align (0.5, 0.5)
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
                        color eui_color(EUI_ACCENT_TEXT if info.state == "broken" else EUI_TEXT_MUTED)
                if info.state == "broken" or info.state == "used" and info.title:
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
    $ sv_slots = eui_save_slots(sv_kind, mode)
    $ sv_slot = eui_save_first(mode, sv_kind, sv_slots)
    $ sv_each = EUI_SV_PAGE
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
    $ sv_state = sv_info.state if sv_info else "empty"
    $ sv_do = (L("save_now") if sv_state == "empty" else L("save_overwrite")) if mode == "save" else L("save_cant_load") if sv_state == "broken" else L("confirm_load_yes")
    # The details take the room between the kinds and the buttons. They scroll when large text needs more; the buttons stay in sight.
    default sv_adj = ui.adjustment(ranged=eui_save_ranged)
    $ _eui_sv.details = sv_adj
    # What is drawn now, for eui_save_ranged(): a new adjustment starts with a range, and must be put right when it has none.
    $ sv_scrolls = _eui_sv.scrolls = sv_adj.range > 0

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
        side "t c b":
            spacing 16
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
                                action [SetScreenVariable("sv_kind", _kind), SetScreenVariable("sv_page", None), Function(sv_adj.change, 0)]
                                selected sv_kind == _kind
                                alt L(_key)
                                hbox:
                                    spacing 14
                                    yalign 0.5
                                    add eui_icon(_icon, 28) yalign 0.5
                                    text L(_key) style "eui_nav_button_text" size eui_fit_size(L(_key), "eui_nav_button_text", EUI_SIZE_BODY, 280) yalign 0.5 yoffset eui_label_nudge(EUI_SIZE_BODY)
                    add eui_line() xysize (384, 1)
            fixed:
                xsize 402
                viewport:
                    id "sv_details"
                    xsize 384
                    yfill True
                    yadjustment sv_adj
                    mousewheel "change"
                    draggable sv_scrolls
                    properties {"keyboard_focus": sv_scrolls}
                    vbox:
                        xsize 384
                        spacing 10
                        if sv_info is not None:
                            text sv_info.label style "eui_lead_text" size eui_title_size(EUI_SIZE_LEAD)
                            if sv_info.state == "used":
                                for _label, _value in eui_save_facts(sv_info, sv_slot == sv_newest, sv_slot in sv_shown):
                                    use eui_save_fact(_label, _value, 376)
                            elif sv_info.state == "broken":
                                text L("save_broken_body") style "eui_muted_text" xmaximum 376
                            else:
                                text (L("save_empty_body") if mode == "save" else L("save_empty_load")) style "eui_muted_text" xmaximum 376
                            if mode == "save":
                                text L("save_others_note") style "eui_muted_text" size EUI_SIZE_CAPTION xmaximum 376
                add EuiDetailsKeys(mode, "sv_details") xpos -12 xysize (396, 1.0)
                if sv_scrolls:
                    vbar:
                        adjustment sv_adj
                        style "eui_vscrollbar"
                        xpos 388
                        yfill True
            vbox:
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
