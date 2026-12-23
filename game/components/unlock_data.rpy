## What a player has unlocked, for all saves together: gallery pictures, music, collectibles, codes and DLC (bugs #3 and #73).
##
## Everything reads and writes these entries of persistent data through this file:
##   * Looking never writes. An entry that can't be read counts as empty, or as the part that can be read, and stays as it is.
##   * When something new is unlocked, what couldn't be read is first put aside in persistent.unlock_data_kept.
##   * When the whole file of unlocks and settings can't be read, the engine starts with an empty one and later writes that over
##     it. A copy of the unreadable file is made before that, and the player is told.
##   * A reset (the developer codes FOGRESET and MUTEVAULT) can be undone.
## Nothing here is stored just by starting the game.

python early:

    def _unlock_watch_file():
        """Has the engine's own reader of that file make the copy, at the moment it can't read one. Init code would be too late:
        the engine has already written over the file by then."""
        import os
        import shutil
        import sys
        import time
        engine = sys.modules["renpy.persistent"]
        if hasattr(engine.load, "ellrijord"):       # the game was reloaded
            engine.load.ellrijord.update(read=False, copy=None)
            return
        read_file = engine.load
        found = dict(read=False, copy=None, seen=set())

        def load(path):
            rv = read_file(path)
            if rv is not None:
                found["read"] = True
                return rv
            try:
                facts = os.stat(path)
                seen = (path, facts.st_mtime_ns, facts.st_size)
                if not facts.st_size or seen in found["seen"]:
                    return rv
            except OSError:                             # there is no file: a new player
                return rv
            found["seen"].add(seen)
            folder, stem, number = os.path.dirname(path), "persistent-unreadable-" + time.strftime("%Y-%m-%d-%H%M%S"), 1
            copy = stem
            while os.path.exists(os.path.join(folder, copy)):
                number += 1
                copy = "{}-{}".format(stem, number)
            try:
                shutil.copy2(path, os.path.join(folder, copy))
            except OSError:
                # Nothing may be written over the only one there is.
                engine.should_save_persistent = False
                copy = ""
            if found["copy"] is None or not copy:
                found["copy"] = copy
            return rv

        load.ellrijord = found
        engine.load = load

    _unlock_watch_file()

init -1500 python:

    def _unlock_lost():
        """None when nothing was lost (the engine keeps this file in two places), else the copy's name, or "" when none could be made."""
        import sys
        found = sys.modules["renpy.persistent"].load.ellrijord
        return None if found["read"] else found["copy"]

    _unlock_lost_file = _unlock_lost()

init -3 python:
    import collections.abc as _unlock_abc

    UNLOCK_ENTRIES = ("gallery_unlocked_images", "music_room_unlocked_keys", "picture_frames_found", "plushies_found", "secret_codes_redeemed", "dlc_owned_ids")

    def _unlock_items(raw):
        """(what can be read, whether that is everything)"""
        if raw is None:
            return [], True
        if isinstance(raw, (str, bytes)) or not isinstance(raw, (_unlock_abc.Set, _unlock_abc.Sequence, _unlock_abc.Mapping)):
            return [], False
        items = [i for i in raw if isinstance(i, str)]
        return items, len(items) == len(raw) and not isinstance(raw, _unlock_abc.Mapping)

    def unlock_set(name):
        """What is unlocked, as a new set. Writes nothing."""
        return set(_unlock_items(getattr(persistent, name, None))[0])

    def unlock_write(name, items):
        raw = getattr(persistent, name, None)
        if not _unlock_items(raw)[1]:
            kept = dict(persistent.unlock_data_kept or {})
            kept[name] = list(kept.get(name, ())) + [raw]
            persistent.unlock_data_kept = kept
        setattr(persistent, name, set(items))
        renpy.save_persistent()

    def unlock_add(name, item):
        """True when it is new."""
        items = unlock_set(name)
        if item in items:
            return False
        items.add(item)
        unlock_write(name, items)
        return True

    # ---- resets

    UNLOCK_RESETS = {
        "FOGRESET": ("gallery_unlocked_images", "picture_frames_found", "plushies_found"),
        "MUTEVAULT": ("music_room_unlocked_keys",),
    }

    def unlock_secret_pictures():
        """[(file, unlock key)] of the pictures behind the Secret Images card."""
        rv = []
        for entry in GALLERY_SECRET_IMAGES:
            path = entry.get("path") if isinstance(entry, dict) else entry
            key = entry.get("unlock_key", path) if isinstance(entry, dict) else entry
            if path and renpy.loadable(path):
                rv.append((path, _gallery_unlock_key(key)))
        return rv

    def unlock_reset(code):
        """Locks again what this code names, and keeps what it locked."""
        backup = dict(persistent.unlock_reset_backup or {})
        for name in UNLOCK_RESETS[code]:
            items = unlock_set(name)
            locked = items
            if name == "gallery_unlocked_images":
                # Only the hidden pictures: those of characters and scenes stay.
                locked = items & set(key for _path, key in unlock_secret_pictures())
            backup[name] = set(backup.get(name, ())) | locked
            unlock_write(name, items - locked)
        if code == "FOGRESET":
            backup["secret_unlocked"] = bool(backup.get("secret_unlocked") or persistent.secret_unlocked)
            persistent.secret_unlocked = False
        persistent.unlock_reset_backup = backup
        renpy.save_persistent()

    def unlock_reset_undo():
        """Brings back everything that resets locked. What was found since stays."""
        backup = dict(persistent.unlock_reset_backup or {})
        if backup.pop("secret_unlocked", False):
            persistent.secret_unlocked = True
        for name, items in backup.items():
            unlock_write(name, unlock_set(name) | set(items))
        persistent.unlock_reset_backup = None
        renpy.save_persistent()

    # ---- telling the player, before the main menu

    def unlock_notice():
        """The message to show, or None. Unreadable entries are mentioned once."""
        if _unlock_lost_file is not None:
            return "unlock_lost_file" if _unlock_lost_file else "unlock_lost_file_no_copy"
        odd = [n for n in UNLOCK_ENTRIES if not _unlock_items(getattr(persistent, n, None))[1]]
        return "unlock_lost_entries" if set(odd) - set(persistent.unlock_notice_shown or ()) else None

    def unlock_notice_done():
        global _unlock_lost_file
        if _unlock_lost_file is None:
            persistent.unlock_notice_shown = sorted(n for n in UNLOCK_ENTRIES if not _unlock_items(getattr(persistent, n, None))[1])
        _unlock_lost_file = None

init 1 python:
    EUI_CONFIRM_TEXT.update({
        "unlock_lost_file": ("unlock_lost_title", "unlock_lost_body", "confirm_ok", "confirm_ok"),
        "unlock_lost_file_no_copy": ("unlock_lost_title", "unlock_lost_no_copy_body", "confirm_ok", "confirm_ok"),
        "unlock_lost_entries": ("unlock_part_title", "unlock_part_body", "confirm_ok", "confirm_ok"),
        # These two are only seen in developer builds, like the codes, so they are in English.
        "FOGRESET": ("Lock your finds again?", "The picture frames and plushies you have found, and their gallery pictures, will be locked for every save. You can undo this on the Secrets screen.", "Lock again", "confirm_cancel"),
        "MUTEVAULT": ("Lock the music again?", "Every track you have unlocked in the music room will be locked for every save. You can undo this on the Secrets screen.", "Lock again", "confirm_cancel"),
    })
    EUI_CONFIRM_FILL["unlock_lost_file"] = dict(name=_unlock_lost_file)
    EUI_CONFIRM_DANGER.update(UNLOCK_RESETS)
    for _codes in (EUI_CONFIRM_IN_PLACE, EUI_CONFIRM_ALWAYS):
        _codes.update(UNLOCK_RESETS)
        _codes.update(("unlock_lost_file", "unlock_lost_file_no_copy", "unlock_lost_entries"))
