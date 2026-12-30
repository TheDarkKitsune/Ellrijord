# custom_extra_menu.rpy
# Extra menu hub + destination pages.
#
# FULL FILE (as requested) with the following upgrades applied:
# - Gallery hub cards are more solid (less washed out)
# - Bigger thumbnail area, tighter bottom plate
# - Locked badge integrated into thumbnail
# - Empty categories are CLICKABLE (only locked disables interaction)
# - Back button has premium hover + press micro-interaction
#
# NOTE: Everything else from your original file is preserved as-is.

default persistent.gallery_unlocked_images = set()
default persistent.secret_unlocked = False

init -2 python:
    import os
    CHARACTER_GALLERY_DEV_UNLOCK_ALL = False


    def _gallery_items_from_list(paths):
        items = []
        for entry in paths:
            if isinstance(entry, dict):
                p = entry.get("path")
                if not p or not renpy.loadable(p):
                    continue
                name = entry.get("name") or os.path.splitext(os.path.basename(p))[0].replace("_", " ")
                unlock_key = entry.get("unlock_key", p)
                unlocked = entry.get("unlocked")
                if unlocked is None:
                    unlocked = gallery_image_unlocked(unlock_key)
                elif callable(unlocked):
                    try:
                        unlocked = bool(unlocked())
                    except Exception:
                        unlocked = False
                else:
                    unlocked = bool(unlocked)
                items.append({"name": name, "path": p, "unlocked": unlocked})
            else:
                p = entry
                if renpy.loadable(p):
                    name = os.path.splitext(os.path.basename(p))[0].replace("_", " ")
                    items.append({"name": name, "path": p, "unlocked": True})
        return items

    def _gallery_unlock_key(path):
        return path.lower()

    def gallery_image_unlocked(path):
        if CHARACTER_GALLERY_DEV_UNLOCK_ALL:
            return True
        return _gallery_unlock_key(path) in unlock_set("gallery_unlocked_images")

    def unlock_gallery_image(path):
        unlock_add("gallery_unlocked_images", _gallery_unlock_key(path))

    def _character_name_for_path(path):
        # Preferred: folder-per-character, e.g. gui/gallery/characters/Aurora/img01.png
        parent = os.path.basename(os.path.dirname(path))
        if parent and parent.lower() not in ("characters", "gallery", "gui"):
            return parent.replace("_", " ")

        # Fallback: prefix before first "_" in filename.
        base = os.path.splitext(os.path.basename(path))[0]
        if "_" in base:
            return base.split("_", 1)[0].replace("-", " ")
        if "-" in base:
            return base.split("-", 1)[0].replace("_", " ")
        return base.replace("_", " ")


# -------------------------
# Transforms
# -------------------------




