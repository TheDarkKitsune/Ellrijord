## Ellrijord UI kit (UI Pass 2, Phase C, C3): the Gallery and the picture viewer.
##
## After the board "gallery" and the concept "gallery_picture". The pictures come from game/Gallery/gallery_*.rpy, as before. Only
## pictures that are listed there are shown: a category without any says so (bug #9: it used to show twelve made-up tiles).
##
## The three old ways in stay: extra_image_gallery (everything), extra_character_gallery and extra_image_gallery_grid(initial_tab).

# (id, name, name for one picture)
define EUI_GALLERY_KINDS = [("all", "gl_all", None), ("character", "gl_characters", "gl_one_character"), ("gameplay", "gl_gameplay", "gl_one_gameplay"),
                            ("secret", "gl_secret", "gl_one_secret"), ("extra", "gl_extra", "gl_one_extra")]
# What a small picture shows of a large one that is mostly empty: x, y, width, height.
define EUI_PICTURE_PARTS = {"secrets/plushies/kittycat_plush.png": (580, 130, 712, 650)}

init -2 python:

    def eui_gallery_pictures(kind="all", show="all"):
        """Every picture of a category: key, name, path, kind, unlocked."""
        rv = []
        lists = dict(character=GALLERY_CHARACTER_IMAGES, gameplay=GALLERY_GAMEPLAY_IMAGES, secret=GALLERY_SECRET_IMAGES, extra=GALLERY_EXTRA_IMAGES)
        for name in ("character", "gameplay", "secret", "extra"):
            if kind not in ("all", name):
                continue
            items = _gallery_items_from_list(lists[name])
            for number, item in enumerate(items):
                item = dict(item, kind=name, key="%s%d" % (name, number))
                if name == "character":
                    # A plain path in this list has always been locked until it is found.
                    if not any(isinstance(e, dict) and e.get("path") == item["path"] for e in lists[name]):
                        item["unlocked"] = gallery_image_unlocked(item["path"])
                    item["group"] = _character_name_for_path(item["path"]).strip()
                if show == "all" or item["unlocked"] == (show == "unlocked"):
                    rv.append(item)
            if name == "character":
                rv.sort(key=lambda i: (i["kind"] != "character", i.get("group", "").lower(), i["name"].lower()) if i["kind"] == "character" else (True, "", ""))
        return rv

    def eui_gallery_kind(kind):
        return next(L(one or many) for k, many, one in EUI_GALLERY_KINDS if k == kind)

    def eui_gallery_first(kind):
        """What is chosen when the page opens: the first picture the player has, or the first of all."""
        items = eui_gallery_pictures(kind)
        return next((i["key"] for i in items if i["unlocked"]), items[0]["key"] if items else None)

    def eui_gallery_view(item):
        """Opens the viewer with this picture, to page through every picture the player has in its category."""
        items = eui_gallery_pictures(item["kind"], "unlocked")
        at = next((n for n, i in enumerate(items) if i["key"] == item["key"]), 0)
        return Show("extra_gallery_lightbox", image_path=item["path"], image_list=[i["path"] for i in items], image_index=at,
                    titles=[i["name"] for i in items], category=eui_gallery_kind(item["kind"]))

    def eui_small_picture(path, size, fit="cover"):
        """A picture for a small tile, with round corners."""
        part = EUI_PICTURE_PARTS.get(path)
        if part and renpy.loadable(path):
            art = Transform(path, crop=part, xysize=size, fit="contain", align=(0.5, 0.5))
            return AlphaMask(Fixed(Solid(EUI_LAVENDER_2), art, xysize=size), Transform(eui_frame("round12", tint="#ffffff"), xysize=size))
        return eui_picture_card(path, size, fit)

    def eui_viewer_glyphs(event):
        """The controller buttons for an event of the viewer; the first one the player's own settings give."""
        found = [str(k) for k in (pad_config.get_event(event) or []) if str(k).startswith("pad_") and "repeat" not in str(k)]
        return found[:1]

define eui_gallery_keys = {name: EuiScrollKeys(name, ["gl_view"], below="gl_open") for name in ("extra_image_gallery", "extra_character_gallery", "extra_image_gallery_grid")}

screen extra_image_gallery():
    tag menu
    modal True
    default gl_kind = "all"
    default gl_show = "all"
    default gl_key = eui_gallery_first("all")
    use eui_gallery("extra_image_gallery", gl_kind, gl_show, gl_key)

screen extra_character_gallery():
    tag menu
    modal True
    default gl_kind = "character"
    default gl_show = "all"
    default gl_key = eui_gallery_first("character")
    use eui_gallery("extra_character_gallery", gl_kind, gl_show, gl_key)

screen extra_image_gallery_grid(initial_tab="gameplay"):
    tag menu
    modal True
    default gl_kind = initial_tab if initial_tab in ("character", "gameplay", "secret", "extra") else "all"
    default gl_show = "all"
    default gl_key = eui_gallery_first(gl_kind)
    use eui_gallery("extra_image_gallery_grid", gl_kind, gl_show, gl_key)

screen eui_gallery_tile(item, chosen):
    $ gt_name = item["name"] if item["unlocked"] else L("gl_undiscovered")
    button:
        style "eui_card_button"
        id ("gl_" + item["key"])
        xysize (230, 186)
        padding (8, 8)
        # The first press chooses the picture; pressing the chosen one opens it.
        action (eui_gallery_view(item) if chosen and item["unlocked"] else SetScreenVariable("gl_key", item["key"]))
        selected chosen
        default_focus chosen
        alt eui_spoken(gt_name, eui_gallery_kind(item["kind"]))
        at eui_lift
        fixed:
            if item["unlocked"]:
                add eui_small_picture(item["path"], (214, 124)) xysize (214, 124)
            else:
                add eui_frame("hint") xysize (214, 124)
                add eui_icon("lock", 44, alpha=0.75) xalign 0.5 ypos 42
            text eui_plain(gt_name) style "eui_label_text" size eui_fit_size(eui_plain(gt_name), "eui_label_text", EUI_SIZE_CAPTION, 204) xalign 0.5 ypos 149 yanchor 0.5 yoffset eui_label_nudge(EUI_SIZE_CAPTION)

screen eui_gallery(owner, gl_kind, gl_show, gl_key):
    default gl_adj = ui.adjustment()
    $ gl_back = eui_extras_back()
    $ gl_large = eui_settings_large()
    $ gl_everything = eui_gallery_pictures(gl_kind)
    $ gl_items = [i for i in gl_everything if gl_show == "all" or i["unlocked"] == (gl_show == "unlocked")]
    $ gl_have = sum(1 for i in gl_everything if i["unlocked"])
    $ gl_now = next((i for i in gl_items if i["key"] == gl_key), gl_items[0] if gl_items else None)
    $ gl_size = (1194, 655 if gl_large else 690)

    use eui_page(L("ex_gallery"), "camera", gl_back[0], gl_back[1], back_id="gl_back")

    frame:
        style "eui_frame"
        pos (65, 155)
        xysize (1246, 860)
        padding (26, 26, 26, 20)
        side "t c":
            spacing 14
            fixed:
                xysize gl_size
                if gl_now and gl_now["unlocked"]:
                    add eui_picture_card(gl_now["path"], gl_size) xysize gl_size
                else:
                    add eui_frame("hint") xysize gl_size
                    vbox:
                        align (0.5, 0.45)
                        if gl_now:
                            use eui_empty_state("lock", L("gl_undiscovered"), L("gl_locked_body"), xsize=900)
                        elif gl_everything:
                            use eui_empty_state("camera", L("gl_none_" + gl_show), None, xsize=900)
                        else:
                            use eui_empty_state("camera", L("gl_none"), L("gl_none_body"), xsize=900)
            side "c r":
                xfill True
                spacing 20
                vbox:
                    yalign 0.5
                    spacing 2 - eui_line_extra(EUI_SIZE_SUBHEADING)
                    if gl_now:
                        $ gl_name = eui_plain(gl_now["name"]) if gl_now["unlocked"] else L("gl_undiscovered")
                        text gl_name style "eui_subheading_text" size eui_fit_size(gl_name, "eui_subheading_text", eui_title_size(EUI_SIZE_SUBHEADING), 760)
                        text eui_gallery_kind(gl_now["kind"]) style "eui_muted_text"
                if gl_now and gl_now["unlocked"]:
                    use eui_button(L("gl_open"), eui_gallery_view(gl_now), kind="primary", size="menu", button_id="gl_open")
                else:
                    null

    frame:
        style "eui_frame"
        pos (1334, 155)
        xysize (519, 860)
        padding (12, 24, 6, 16)
        side "t c":
            spacing 10
            vbox:
                xpos 10
                spacing 12
                use eui_dropdown(L(next(m for k, m, o in EUI_GALLERY_KINDS if k == gl_kind)),
                    [(L(m), [SetScreenVariable("gl_kind", k), SetScreenVariable("gl_key", eui_gallery_first(k)), Function(gl_adj.change, 0)], k == gl_kind) for k, m, o in EUI_GALLERY_KINDS],
                    "gl_kinds", xsize=474, alt=L("gl_kind") + ": " + L(next(m for k, m, o in EUI_GALLERY_KINDS if k == gl_kind)))
                use eui_filters([(L("gl_show_" + s), SetScreenVariable("gl_show", s), gl_show == s) for s in ("all", "unlocked", "locked")], 480, "gl_show")
                if gl_everything:
                    text L("gl_count").format(count=gl_have, total=len(gl_everything)) style "eui_muted_text"
            use eui_list("gl_view", gl_adj):
                vbox:
                    spacing 8
                    if not gl_items:
                        text L("gl_none_" + gl_show if gl_everything else "gl_none") style "eui_muted_text" xmaximum 470
                    for _row in range(0, len(gl_items), 2):
                        hbox:
                            spacing 8
                            for _item in gl_items[_row:_row + 2]:
                                use eui_gallery_tile(_item, gl_now is not None and _item["key"] == gl_now["key"])
    add eui_gallery_keys[owner]

################################################################################
## One picture over the whole screen
################################################################################

## A key, or the controller's button while one is connected.
screen eui_viewer_cap(key, event):
    $ vc_pad = eui_viewer_glyphs(event) if eui_pad_connected() else []
    if vc_pad:
        use eui_settings_glyph(vc_pad[0], 40)
    else:
        use eui_keycap(eui_key_label(key), wide=len(eui_key_label(key)) > 2)

## titles: a name for each picture of image_list. Also opened by the Player Hub, without names.
screen extra_gallery_lightbox(image_path, image_list=None, image_index=0, titles=None, category=None):
    modal True
    zorder 300
    default lb_index = image_index
    $ lb_list = list(image_list or [image_path])
    $ lb_count = len(lb_list)
    $ lb_at = lb_index % lb_count
    $ lb_path = lb_list[lb_at]
    $ lb_name = titles[lb_at] if titles and lb_at < len(titles) else None
    $ lb_close = Hide("extra_gallery_lightbox")
    $ lb_before = SetScreenVariable("lb_index", (lb_at - 1) % lb_count)
    $ lb_after = SetScreenVariable("lb_index", (lb_at + 1) % lb_count)

    add EuiContrast(Solid("#0f0a18f5"), Solid("#07040cfb"))
    # Anywhere beside the picture closes it, as before. Not reached with the keys: they have Close.
    button:
        style "empty"
        xfill True
        yfill True
        keyboard_focus False
        action lb_close
        alt ""
    if lb_path and renpy.loadable(lb_path):
        add Transform(lb_path, xysize=(1340, 900), fit="contain"):
            xalign 0.5
            yalign 0.0
            yoffset 24
    else:
        vbox:
            align (0.5, 0.4)
            add eui_icon("camera", 96, alpha=0.6) xalign 0.5
            text L("gl_missing") style "eui_on_dark_text" xalign 0.5

    if lb_count > 1:
        vbox:
            pos (40, 474)
            yanchor 0.5
            spacing 12
            use eui_button(L("save_prev"), lb_before, size="menu", xsize=230, button_id="lb_before")
            hbox:
                xalign 0.5
                use eui_viewer_cap("K_LEFT", "page_left")
        vbox:
            pos (1880, 474)
            anchor (1.0, 0.5)
            spacing 12
            use eui_button(L("save_next"), lb_after, size="menu", xsize=230, button_id="lb_after")
            hbox:
                xalign 0.5
                use eui_viewer_cap("K_RIGHT", "page_right")
    hbox:
        pos (1880, 30)
        xanchor 1.0
        spacing 14
        fixed:
            fit_first True
            yalign 0.5
            use eui_viewer_cap("K_ESCAPE", "cancel")
        use eui_button(L("gl_close"), lb_close, size="menu", default_focus=True, button_id="lb_close")

    if lb_name or lb_count > 1:
        frame:
            style "eui_stitched_frame"
            xalign 0.5
            yalign 1.0
            yoffset -20
            xminimum 560
            yminimum 104
            padding (36, 14)
            hbox:
                spacing 40
                xalign 0.5
                yalign 0.5
                if lb_name:
                    vbox:
                        yalign 0.5
                        spacing 0
                        text eui_plain(lb_name) style "eui_lead_text" size eui_fit_size(eui_plain(lb_name), "eui_lead_text", eui_title_size(EUI_SIZE_LEAD), 900)
                        if category and not eui_settings_large():
                            text category style "eui_muted_text"
                if lb_count > 1:
                    fixed:
                        fit_first True
                        yalign 0.5
                        use eui_tag(L("gl_of").format(number=lb_at + 1, total=lb_count))

    key "game_menu" action lb_close
    key "rollback" action lb_close
    key pad_config.get_event("cancel") action lb_close
    if lb_count > 1:
        key "K_LEFT" action lb_before
        key "K_RIGHT" action lb_after
        key pad_config.get_event("page_left") action lb_before
        key pad_config.get_event("page_right") action lb_after
