## Ellrijord UI kit (UI Pass 2, Phase C, C2): Extras, and its two pages that only show something: Collections and Characters.
##
## After the board "extras". The Secrets Vault has the place of the World codex, which waits for the owner's texts, and Credits
## the place of Minigames, which are played in the story.

define EUI_EXTRAS_ART = "gui/extra/gameplay_images.png"

# (id, icon, title, line, badge colour)
define EUI_EXTRAS_SMALL = [
    ("achievements", "ribbon", "ex_ach", "ex_ach_line", "#f6e5bc"),
    ("collections", "paw", "ex_coll", "ex_coll_line", EUI_PINK_2),
    ("characters", "fox", "ex_char", "ex_char_line", EUI_LAVENDER_2),
    ("music", "music", "ex_music", "ex_music_line", "#cfe3f4"),
    ("credits", "heart", "ex_credits", "ex_credits_line", "#dcefe5"),
]

# Collections that have nothing to find in the game yet.
define EUI_COLLECTIONS_LATER = ("foxfire_paw_prints", "dream_fragments", "mystic_relics")
define EUI_COLLECTION_ICONS = {
    "plushies": ("fox", EUI_PINK_2), "picture_frames": ("frame", "#f6e5bc"), "foxfire_paw_prints": ("paw", "#cfe3f4"),
    "dream_fragments": ("sparkle", EUI_LAVENDER_2), "mystic_relics": ("star", "#dcefe5"),
}
define EUI_COLLECTION_DATA = {
    "plushies": "plushies_found", "picture_frames": "picture_frames_found", "foxfire_paw_prints": "foxfire_paw_prints_found",
    "dream_fragments": "dream_fragments_found",
}

# The game's own portraits, as free roam shows them.
define EUI_CHARACTER_PORTRAITS = {
    "akari": "gui/hud/portraits/Akari.png", "kaito": "gui/hud/portraits/Kaito.png", "tsuki": "gui/hud/portraits/tsuki.png",
    "rika": "gui/hud/portraits/Rika.png",
}

define eui_coll_keys = EuiScrollKeys("extra_collections", ["cl_sets", "cl_view"])
define eui_char_keys = EuiScrollKeys("extra_characters", ["ch_list"])

init -2 python:

    def eui_extras_open(page):
        return {
            "gallery": ShowMenu("extra_image_gallery"),
            "dlc": ShowMenu("extra_dlc_menu"),
            "vault": ShowMenu("secret_codes"),
            "achievements": ShowMenu("achievement_gallery"),
            "collections": ShowMenu("extra_collections"),
            "characters": ShowMenu("extra_characters"),
            "music": ShowMenu("music_room3", mr=music_room),
            "credits": ShowMenu("extra_credits_board", back="extra_menu"),
        }[page]

    def eui_collections():
        """The Player Hub's own collections, with whether there is anything to find in them yet."""
        rv = []
        for item in ell_inventory_collectible_items():
            name = L("coll_" + item["id"])
            rv.append(dict(item, name=name if name != "coll_" + item["id"] else item["title"],
                           later=item["id"] in EUI_COLLECTIONS_LATER and not item["found_count"]))
        return rv

    def eui_collection_entries(coll):
        """[(name, small picture, large picture)] of what was found, in a fixed order."""
        key = EUI_COLLECTION_DATA.get(coll["id"])
        names = {str(e["path"]).lower(): e["name"] for e in GALLERY_SECRET_IMAGES if isinstance(e, dict) and e.get("path") and e.get("name")}
        rv = []
        for number, entry in enumerate(sorted(unlock_set(key), key=str) if key else [], 1):
            full = ell_collectible_full_path(coll["id"], entry)
            rv.append((names.get(str(full).lower()) or "{} {}".format(L("coll_one"), number), ell_collectible_thumbnail_path(coll["id"], entry), full))
        return rv

## A card of the lower row. The whole card is the button. Large text: the line makes room and is only read aloud.
screen eui_extras_small(page, icon, title, line, fill, large):
    button:
        style "eui_card_button"
        id ("ex_" + page)
        xysize (338, 300)
        padding (26, 24)
        action eui_extras_open(page)
        alt eui_spoken(L(title), L(line))
        at eui_lift
        fixed:
            vbox:
                spacing 12
                use eui_badge(icon, 56, fill)
                text L(title) style "eui_lead_text" size eui_word_size(L(title), "eui_lead_text", eui_title_size(EUI_SIZE_LEAD) if large else EUI_SIZE_LEAD, 284)
                if not large:
                    text L(line) style "eui_muted_text" xmaximum 284
            text L("ex_open") style "eui_accent_text" yalign 1.0

screen eui_extras_side(page, icon, title, line, button_label, fill, y, large):
    button:
        style "eui_card_button"
        id ("ex_" + page)
        pos (1120, y)
        xysize (733, 248)
        padding (28, 24)
        action eui_extras_open(page)
        alt eui_spoken(L(title), L(line))
        at eui_lift
        fixed:
            hbox:
                spacing 22
                use eui_badge(icon, 76, fill)
                vbox:
                    spacing 6
                    text L(title) style "eui_subheading_text" size eui_title_size(EUI_SIZE_SUBHEADING) xmaximum 570
                    if not large:
                        text L(line) style "eui_muted_text" xmaximum 570
            fixed:
                xpos 98
                yalign 1.0
                fit_first True
                use eui_pill_look(L(button_label), "primary", "md")

screen extra_menu():
    tag menu
    modal True

    $ ex_back = eui_menu_back()
    $ ex_large = eui_settings_large()
    $ ex_art = (979, 456 if ex_large else 414)

    use eui_page(L("mm_extra"), "star", ex_back[0], ex_back[1], back_id="ex_back")

    button:
        style "eui_card_button"
        id "ex_gallery"
        pos (65, 158)
        xysize (1031, 510)
        padding (26, 26)
        action eui_extras_open("gallery")
        default_focus True
        alt eui_spoken(L("ex_gallery"), L("ex_gallery_line"))
        at eui_lift
        fixed:
            add eui_picture_card(EUI_EXTRAS_ART, ex_art, "cover", band=0.3) xysize ex_art
            fixed:
                xysize ex_art
                text L("ex_gallery") style "eui_title_text" color eui_color(EUI_ON_DARK) size eui_title_size(48) pos (30, ex_art[1] - int(ex_art[1] * 0.15)) yanchor 0.5 yoffset eui_label_nudge(48)
                fixed:
                    align (1.0, 1.0)
                    offset (-28, -int(ex_art[1] * 0.15) + 28)
                    fit_first True
                    use eui_pill_look(L("ex_gallery_open"), "primary", "md")
            if not ex_large:
                text L("ex_gallery_line") style "eui_muted_text" yalign 1.0

    use eui_extras_side("dlc", "moon", "ex_dlc", "ex_dlc_line", "ex_dlc_open", EUI_LAVENDER_2, 158, ex_large)
    use eui_extras_side("vault", "lock_rose", "ex_vault", "ex_vault_line", "ex_vault_open", EUI_PINK_2, 420, ex_large)

    hbox:
        pos (65, 693)
        spacing 24
        for _page, _icon, _title, _line, _fill in EUI_EXTRAS_SMALL:
            use eui_extras_small(_page, _icon, _title, _line, _fill, ex_large)

################################################################################
## Collections
################################################################################

screen eui_collection_cell(name, small, full, number):
    if name is None:
        frame:
            style "empty"
            background eui_frame("hint")
            xysize (212, 196)
            padding (10, 12)
            fixed:
                add eui_icon("lock", 44, alpha=0.75) xalign 0.5 ypos 40
                text L("coll_missing") style "eui_caption_text" size eui_title_size(EUI_SIZE_CAPTION) xalign 0.5 yalign 1.0 yoffset (2 * eui_label_nudge(EUI_SIZE_CAPTION))
    else:
        button:
            style "eui_card_button"
            xysize (212, 196)
            padding (10, 12)
            action (Show("extra_gallery_lightbox", image_path=full, image_list=[full], image_index=0, titles=[name], category=L("coll_one")) if full and renpy.loadable(full) else NullAction())
            alt name
            at eui_lift
            fixed:
                if small and renpy.loadable(small):
                    $ cc_size = (192, 112 if eui_settings_large() else 128)
                    add eui_small_picture(small, cc_size) xysize cc_size
                else:
                    add eui_icon("sparkle", 64) xalign 0.5 ypos 34
                text eui_plain(name) style "eui_label_text" size eui_fit_size(eui_plain(name), "eui_label_text", EUI_SIZE_CAPTION, 188) xalign 0.5 yalign 1.0 yoffset (2 * eui_label_nudge(EUI_SIZE_CAPTION))

screen extra_collections():
    tag menu
    modal True

    default cl_id = "plushies"
    default cl_adj = ui.adjustment()
    default cl_sets_adj = ui.adjustment()
    $ cl_back = eui_extras_back()
    $ cl_all = eui_collections()
    $ cl_now = next((c for c in cl_all if c["id"] == cl_id), cl_all[0])
    $ cl_entries = eui_collection_entries(cl_now)
    $ cl_cells = cl_entries + [(None, None, None)] * max(0, cl_now["total_count"] - len(cl_entries))

    use eui_page(L("ex_coll"), "paw", cl_back[0], cl_back[1], back_id="cl_back")

    frame:
        style "eui_frame"
        pos (65, 155)
        xysize (552, 860)
        padding (16, 26, 8, 18)
        side "t c":
            spacing 8
            vbox:
                xpos 8
                spacing 12 - eui_line_extra(40)
                text L("coll_title") style "eui_heading_text" size eui_title_size(40)
                text L("coll_found").format(count=sum(c["found_count"] for c in cl_all)) style "eui_muted_text"
            use eui_list("cl_sets", cl_sets_adj):
                vbox:
                    spacing 12
                    for _c in cl_all:
                        button:
                            style "eui_card_button"
                            id ("cl_" + _c["id"])
                            xysize (504, 118)
                            padding (14, 8)
                            action [SetScreenVariable("cl_id", _c["id"]), Function(cl_adj.change, 0)]
                            selected _c["id"] == cl_now["id"]
                            default_focus _c["id"] == cl_now["id"]
                            alt eui_spoken(_c["name"], L("coll_later") if _c["later"] else L("coll_of").format(count=_c["found_count"], total=_c["total_count"]))
                            hbox:
                                spacing 16
                                yalign 0.5
                                fixed:
                                    xysize (64, 64)
                                    yalign 0.5
                                    use eui_badge(EUI_COLLECTION_ICONS[_c["id"]][0], 64, EUI_COLLECTION_ICONS[_c["id"]][1])
                                vbox:
                                    yalign 0.5
                                    yoffset (eui_label_nudge(EUI_SIZE_CAPTION) if _c["later"] else 0)
                                    spacing 6 - eui_line_extra(EUI_SIZE_BODY)
                                    text _c["name"] style "eui_card_button_text" size eui_fit_size(_c["name"], "eui_card_button_text", EUI_SIZE_BODY, 390)
                                    if _c["later"]:
                                        text L("coll_later") style "eui_muted_text" size EUI_SIZE_CAPTION
                                    else:
                                        hbox:
                                            spacing 16
                                            fixed:
                                                xysize (270, 12)
                                                yalign 0.5
                                                use eui_progress(_c["found_count"], _c["total_count"], xsize=270)
                                            text "%d / %d" % (_c["found_count"], _c["total_count"]) style "eui_accent_text" size EUI_SIZE_CAPTION yalign 0.5 yoffset eui_label_nudge(EUI_SIZE_CAPTION)

    frame:
        style "eui_frame"
        pos (638, 155)
        xysize (1215, 860)
        padding (30, 26, 14, 20)
        side "t c":
            spacing 14
            vbox:
                spacing 12
                side "c r":
                    xsize 1155
                    xfill True
                    hbox:
                        spacing 16
                        add eui_icon(EUI_COLLECTION_ICONS[cl_now["id"]][0], 48) yalign 0.5
                        text cl_now["name"] style "eui_subheading_text" size eui_title_size(EUI_SIZE_SUBHEADING) yalign 0.5 yoffset eui_label_nudge(EUI_SIZE_SUBHEADING)
                    if not cl_now["later"]:
                        text L("coll_of").format(count=cl_now["found_count"], total=cl_now["total_count"]) style "eui_accent_text" yalign 0.5 yoffset eui_label_nudge(EUI_SIZE_LABEL)
                    else:
                        null
                add eui_line() xysize (1155, 1)
            if cl_now["later"]:
                fixed:
                    vbox:
                        align (0.5, 0.4)
                        use eui_empty_state(EUI_COLLECTION_ICONS[cl_now["id"]][0], L("coll_later"), L("coll_later_body"), xsize=900)
            else:
                use eui_list("cl_view", cl_adj):
                    vbox:
                        spacing 18
                        for _row in range(0, len(cl_cells), 5):
                            hbox:
                                spacing 18
                                for _i, (_name, _small, _full) in enumerate(cl_cells[_row:_row + 5]):
                                    use eui_collection_cell(_name, _small, _full, _row + _i)
    add eui_coll_keys

################################################################################
## Characters
################################################################################

screen extra_characters():
    tag menu
    modal True

    default ch_id = "tsuki"
    default ch_adj = ui.adjustment()
    default ch_words = ui.adjustment()
    $ ch_back = eui_extras_back()
    $ ch_large = eui_settings_large()
    $ ch_all = ell_inventory_character_items()
    $ ch_now = next((c for c in ch_all if c["id"] == ch_id), ch_all[0])

    use eui_page(L("ex_char"), "fox", ch_back[0], ch_back[1], back_id="ch_back")

    frame:
        style "eui_frame"
        pos (65, 155)
        xysize (690, 860)
        padding (24, 26, 14, 20)
        side "t c":
            spacing 12
            text L("ex_char_line") style "eui_heading_text" size eui_word_size(L("ex_char_line"), "eui_heading_text", eui_title_size(38), 640) xmaximum 640
            use eui_list("ch_list", ch_adj):
                vbox:
                    spacing 10
                    for _c in ch_all:
                        button:
                            style "eui_row_button"
                            id ("ch_" + _c["id"])
                            xsize 620
                            yminimum 118
                            padding (22, 12)
                            action [SetScreenVariable("ch_id", _c["id"]), Function(ch_words.change, 0)]
                            selected _c["id"] == ch_now["id"]
                            default_focus _c["id"] == ch_now["id"]
                            alt eui_spoken(_c["name"], _c["role"])
                            hbox:
                                spacing 20
                                yalign 0.5
                                add Transform(EUI_CHARACTER_PORTRAITS.get(_c["id"], _c["portrait"]), xysize=(88, 88), fit="contain") yalign 0.5
                                vbox:
                                    yalign 0.5
                                    yoffset eui_label_nudge(EUI_SIZE_SMALL)
                                    spacing 2 - eui_line_extra(EUI_SIZE_BODY)
                                    # A name the player typed: it can be long, and is shown as it is.
                                    text eui_plain(_c["name"]) style "eui_row_button_text" size eui_fit_size(eui_plain(_c["name"]), "eui_row_button_text", EUI_SIZE_BODY, 450)
                                    text _c["role"] style "eui_muted_text"

    frame:
        style "eui_frame"
        pos (776, 155)
        xysize (1077, 860)
        padding (30, 28)
        side "t c":
            spacing 20
            frame:
                style "empty"
                background eui_frame("card")
                xysize (1017, 246 if ch_large else 290)
                fixed:
                    add eui_icon("blossom", 60) pos (48, 40)
                    add eui_icon("blossom", 60) pos (909, 40)
                    add Transform(EUI_CHARACTER_PORTRAITS.get(ch_now["id"], ch_now["portrait"]), xysize=(213, 216), fit="contain") align (0.5, 0.5)
            use eui_details("extra_characters", "ch_words", ch_words):
                vbox:
                    xsize 985
                    spacing 14
                    text eui_plain(ch_now["name"]) style "eui_title_text" size eui_fit_size(eui_plain(ch_now["name"]), "eui_title_text", eui_title_size(46), 960)
                    hbox:
                        xmaximum 985
                        box_wrap True
                        spacing 10
                        box_wrap_spacing 10
                        use eui_tag(ch_now["role"], EUI_PINK_2, EUI_ROSE_DEEP)
                        use eui_tag(L("ch_year").format(year=ch_now["year"]))
                    text ch_now["overview"] style "eui_body_text" substitute False
                    add eui_line() xysize (985, 1)
                    text L("ch_traits") style "eui_accent_text"
                    hbox:
                        xmaximum 985
                        box_wrap True
                        spacing 10
                        box_wrap_spacing 10
                        for _t in ch_now["traits"]:
                            use eui_tag(_t, "#fdf1ea", EUI_COCOA)
    add eui_char_keys
