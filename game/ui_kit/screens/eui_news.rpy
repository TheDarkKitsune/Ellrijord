## Ellrijord UI kit (UI Pass 2, Phase C, C1): News and the roadmap.
##
## HOW TO ADD NEWS (for the owner)
##   Write one block per post into NEWS_POSTS, the newest first:
##
##       define NEWS_POSTS = [
##           {
##               "id": "summer_2026",                       # needed: any short name, never used twice
##               "title": "The Summer Festival is here",    # needed
##               "body": "First paragraph.\n\nSecond one.", # needed; an empty line starts a new paragraph
##               "date": "20 December 2026",                # optional: shown as you write it
##               "category": "dlc",                         # optional: "update", "dev" or "dlc"
##               "image": "gui/news/festival.png",          # optional
##               "points": ["Something new", "And more"],   # optional: a short list under the words
##           },
##       ]
##
##   What a post doesn't have isn't shown. While the list is empty, players see "No news yet" and the roadmap.
##   For other languages, add "news_<id>_title", "news_<id>_body" and "news_<id>_point_1", ... to the files in game/lang.
##
## The posts a player has opened are remembered in persistent.news_read, and nowhere else.

define NEWS_POSTS = []

define EUI_NEWS_CATEGORIES = [("update", "nw_cat_update", "sparkle"), ("dev", "nw_cat_dev", "gear"), ("dlc", "nw_cat_dlc", "moon")]
define EUI_NEWS_ROADMAP_ART = "gui/news/news_background.png"

default persistent.news_read = None

define eui_news_keys = EuiScrollKeys("news_updates", ["nw_list"], below="nw_mark")

init -2 python:

    def eui_news_posts():
        return store.NEWS_POSTS

    def eui_news_text(post, field):
        """A post's title or body in the player's language, or as the owner wrote it."""
        key = "news_{}_{}".format(post["id"], field)
        text = L(key)
        return text if text != key else str(post.get(field) or "")

    def eui_news_points(post):
        rv = []
        for i, point in enumerate(post.get("points") or [], 1):
            key = "news_{}_point_{}".format(post["id"], i)
            rv.append(L(key) if L(key) != key else str(point))
        return rv

    def eui_news_category(post):
        """(name, icon) of a post's category, or (None, icon)."""
        for cat, key, icon in EUI_NEWS_CATEGORIES:
            if post.get("category") == cat:
                return L(key), icon
        return None, "note"

    def eui_news_read():
        value = persistent.news_read
        return set(value) if isinstance(value, (set, list, tuple, frozenset)) else set()

    def eui_news_unread():
        read = eui_news_read()
        return [p["id"] for p in eui_news_posts() if p["id"] not in read]

    def eui_news_mark(*ids):
        read = eui_news_read()
        if not read.issuperset(ids):
            persistent.news_read = read | set(ids)
            renpy.restart_interaction()

    def eui_news_mark_all():
        eui_news_mark(*[p["id"] for p in eui_news_posts()])

    def eui_news_first():
        """What is open when the page opens: the newest post, or the roadmap while there is none."""
        return eui_news_posts()[0]["id"] if eui_news_posts() else "roadmap"

    def eui_news_post(news_id):
        return next((p for p in eui_news_posts() if p["id"] == news_id), None)

    def eui_roadmap_words(key, words):
        """The words without the old page's line ends."""
        return " ".join(_roadmap_l(key, words).split())

    def eui_roadmap_chapters():
        """[(chapter, title, intro, [points], closing words)] from ROADMAP_PHASES, with the words the owner wrote."""
        rv = []
        for phase in ROADMAP_PHASES:
            title = _roadmap_l(phase["title_key"], phase["title"])
            chapter, dash, name = title.partition(" \u2014 ")
            lines = [_roadmap_l(i["key"], i["text"]) for i in phase["items"]]
            points = [t.lstrip("\u2728 ") for t in lines if t.startswith("\u2728")]
            words = [t for t in lines if not t.startswith("\u2728")]
            rv.append((chapter if dash else None, name if dash else title, words[0] if words else "", points, " ".join(words[1:])))
        return rv

## A row of the list: the round sign, what it is, and whether it is new.
screen eui_news_row(row_id, icon, title, line, chosen, unread, action, wide):
    button:
        style "eui_row_button"
        id ("nw_row_" + row_id)
        yminimum 92
        xsize wide
        padding (18, 10)
        action action
        selected chosen
        default_focus chosen
        alt eui_spoken(title, line, L("nw_unread_word") if unread else None)
        side "l c r":
            spacing 16
            xfill True
            yalign 0.5
            fixed:
                xysize (56, 56)
                yalign 0.5
                use eui_badge(icon)
            vbox:
                yalign 0.5
                yoffset eui_label_nudge(EUI_SIZE_CAPTION if line else EUI_SIZE_BODY)
                spacing 2 - eui_line_extra(EUI_SIZE_BODY)
                text title style "eui_row_button_text" substitute False
                if line:
                    text line style "eui_muted_text" size EUI_SIZE_CAPTION substitute False
            if unread:
                # A word as well as a dot, so that it doesn't depend on the colour.
                hbox:
                    yalign 0.5
                    spacing 8
                    text L("nw_new") style "eui_accent_text" size EUI_SIZE_CAPTION yalign 0.5 yoffset eui_label_nudge(EUI_SIZE_CAPTION)
                    add eui_circle(14, eui_color(EUI_ROSE), ring=False) yalign 0.5
            else:
                null width 1

screen eui_news_point(line, wide, size=EUI_SIZE_BODY):
    hbox:
        spacing 14
        add eui_icon("sparkle", 26) yoffset 4
        text line style "eui_body_text" size size xmaximum wide substitute False

## The picture with a dark band, a category and the title on it.
screen eui_news_picture(image, tag, title, size):
    fixed:
        xysize size
        add eui_picture_card(image, size, "cover", band=(0.62 if eui_settings_large() else 0.42)) xysize size
        vbox:
            pos (30, 1.0)
            yanchor 1.0
            yoffset -18
            spacing 8
            if tag:
                use eui_tag(tag)
            text title style "eui_title_text" size eui_title_size(46) color eui_color(EUI_ON_DARK) xmaximum size[0] - 60 substitute False

screen news_updates():
    tag menu
    modal True

    default nw_id = eui_news_first()
    default nw_filter = "all"
    default nw_words = ui.adjustment()
    default nw_adj = ui.adjustment()
    $ nw_large = eui_settings_large()
    $ nw_back = eui_menu_back()
    $ nw_post = eui_news_post(nw_id)
    $ nw_unread = eui_news_unread()
    $ nw_used = [c for c in EUI_NEWS_CATEGORIES if any(p.get("category") == c[0] for p in eui_news_posts())]
    $ nw_hero = (1082, 260 if nw_large else 373)
    # The post in front of the player counts as read.
    on "show" action Function(eui_news_mark, *([nw_id] if nw_post else []))
    on "replace" action Function(eui_news_mark, *([nw_id] if nw_post else []))

    use eui_page(L("mm_news"), "note", nw_back[0], nw_back[1], back_id="nw_back")

    frame:
        style "eui_frame"
        pos (65, 155)
        xysize (1134, 860)
        padding (26, 26)
        side "t c b":
            spacing 20
            if nw_post is None:
                use eui_news_picture(EUI_NEWS_ROADMAP_ART, L("nw_roadmap"), _roadmap_l("roadmap_title", "The Chronicle of Ellrijord"), nw_hero)
            elif nw_post.get("image") and renpy.loadable(nw_post["image"]):
                use eui_news_picture(nw_post["image"], eui_news_category(nw_post)[0], eui_news_text(nw_post, "title"), nw_hero)
            else:
                vbox:
                    spacing 12
                    if eui_news_category(nw_post)[0]:
                        use eui_tag(eui_news_category(nw_post)[0])
                    text eui_news_text(nw_post, "title") style "eui_title_text" size eui_title_size(46) xmaximum 1080 substitute False
                    add eui_line() xysize (1082, 1)
            use eui_details("news_updates", "nw_words", nw_words):
                vbox:
                    xsize 1050
                    spacing 14
                    if nw_post is None:
                        text eui_roadmap_words("roadmap_intro", EUI_ROADMAP_INTRO) style "eui_body_text" substitute False
                        add eui_line() xysize (1050, 1)
                        for _chapter, _name, _intro, _points, _end in eui_roadmap_chapters():
                            use eui_news_point((_chapter + ": " if _chapter else "") + _name, 1000)
                    else:
                        if nw_post.get("date"):
                            text str(nw_post["date"]) style "eui_muted_text" substitute False
                        for _words in eui_news_text(nw_post, "body").split("\n\n"):
                            text _words style "eui_body_text" substitute False
                        if nw_post.get("points"):
                            add eui_line() xysize (1050, 1)
                            for _point in eui_news_points(nw_post):
                                use eui_news_point(_point, 1000)
            if nw_post is None:
                use eui_button(L("nw_roadmap_open"), ShowMenu("roadmap_updates_detail"), kind="primary", icon="map", button_id="nw_roadmap")
            else:
                null

    frame:
        style "eui_frame"
        pos (1222, 155)
        xysize (631, 860)
        padding (18, 24, 10, 20)
        side "t c b":
            spacing 14
            vbox:
                xsize 603
                spacing 14
                side "c r":
                    xsize 580
                    xfill True
                    xpos 8
                    text L("nw_latest") style "eui_subheading_text" size eui_title_size(EUI_SIZE_SUBHEADING)
                    if nw_unread:
                        text L("nw_unread").format(count=len(nw_unread)) style "eui_accent_text" yalign 0.5 yoffset eui_label_nudge(EUI_SIZE_LABEL)
                    else:
                        null
                if nw_used:
                    fixed:
                        xpos 8
                        fit_first True
                        use eui_filters([(L("nw_all"), SetScreenVariable("nw_filter", "all"), nw_filter == "all")] + [(L(c[1]), SetScreenVariable("nw_filter", c[0]), nw_filter == c[0]) for c in nw_used], 580, "nw_filter")
            use eui_list("nw_list", nw_adj):
                vbox:
                    spacing 6
                    for _post in eui_news_posts():
                        if nw_filter in ("all", _post.get("category")):
                            use eui_news_row(_post["id"], eui_news_category(_post)[1], eui_news_text(_post, "title"), " \u00b7 ".join(w for w in (str(_post.get("date") or ""), eui_news_category(_post)[0]) if w),
                                             nw_id == _post["id"], _post["id"] in nw_unread, [SetScreenVariable("nw_id", _post["id"]), Function(eui_news_mark, _post["id"]), Function(nw_words.change, 0)], 570)
                    if not eui_news_posts():
                        frame:
                            style "empty"
                            background eui_frame("hint")
                            xsize 570
                            padding (24, 34)
                            use eui_empty_state("note", L("nw_none"), L("nw_none_body"), xsize=500)
                        null height 8
                    if nw_filter == "all":
                        use eui_news_row("roadmap", "map", L("nw_roadmap"), L("nw_roadmap_line"), nw_post is None, False, [SetScreenVariable("nw_id", "roadmap"), Function(nw_words.change, 0)], 570)
            if eui_news_posts():
                fixed:
                    xpos 8
                    fit_first True
                    use eui_button(L("nw_mark_all"), Function(eui_news_mark_all), icon="check", xsize=580, sensitive=bool(nw_unread), button_id="nw_mark")
            else:
                null
    add eui_news_keys

## The old name of a post's page: it opens News with that post.
screen news_updates_detail(news_id):
    tag menu
    modal True
    timer 0.01 action ShowMenu("news_updates")

# The owner's words, as they were on the old page.
define EUI_ROADMAP_INTRO = "The story of Ellrijord unfolds in three great chapters \u2014 each expanding the world, deepening its bonds,\nand drawing the light and the Void ever closer together.\nWhat begins as a quiet tale of school life and hidden emotions will grow into something far greater."
define EUI_ROADMAP_END = "Ellrijord's journey is one of growth \u2014 of characters, of relationships, and of the world itself.\nAs the story unfolds, new chapters will bring deeper emotion, greater stakes, and expanding horizons."
define EUI_ROADMAP_TAGS = [(EUI_PINK_2, EUI_ROSE_DEEP), (EUI_LAVENDER_2, EUI_PLUM_2), ("#dcefe5", "#2c6a4c")]

screen roadmap_updates_detail():
    tag menu
    modal True

    default rm_adj = [ui.adjustment() for _i in range(3)]

    use eui_page(_roadmap_l("roadmap_title", "The Chronicle of Ellrijord"), "map", L("nw_back"), ShowMenu("news_updates"), back_id="rm_back")
    # Large text: the opening and closing words go into the first and the last chapter's page, which scroll.
    $ rm_large = eui_settings_large()
    $ rm_path = _roadmap_l("roadmap_path_title", "The Path Continues")
    $ rm_end = [_roadmap_l("roadmap_summary", EUI_ROADMAP_END), _roadmap_l("roadmap_note_2", "The Chronicle is not yet complete.")]
    if not rm_large:
        text eui_roadmap_words("roadmap_intro", EUI_ROADMAP_INTRO) style "eui_on_dark_text" size EUI_SIZE_LABEL pos (959, 146) xanchor 0.5 text_align 0.5 xmaximum 1500 substitute False
        vbox:
            pos (959, 946)
            xanchor 0.5
            spacing 0
            text rm_path style "eui_on_dark_text" font EUI_FONT_SERIF instance None size 28 xalign 0.5
            text " ".join(" ".join(rm_end).split()) style "eui_on_dark_text" size EUI_SIZE_LABEL xalign 0.5 text_align 0.5 xmaximum 1500 substitute False
    for _n, (_chapter, _name, _intro, _points, _end) in enumerate(eui_roadmap_chapters()):
        frame:
            style "eui_stitched_frame"
            pos (65 + _n * 604, 155 if rm_large else 218)
            xysize (580, 865 if rm_large else 722)
            padding (32, 26, 20, 22)
            use eui_details("roadmap_updates_detail", "rm_words_%d" % _n, rm_adj[_n]):
                vbox:
                    xsize 505
                    spacing (14 if rm_large else 9)
                    if rm_large and _n == 0:
                        text eui_roadmap_words("roadmap_intro", EUI_ROADMAP_INTRO) style "eui_body_text" substitute False
                        add eui_line() xysize (505, 1)
                    if _chapter:
                        use eui_tag(_chapter, *EUI_ROADMAP_TAGS[_n % 3])
                    text _name style "eui_heading_text" size eui_word_size(_name, "eui_heading_text", eui_title_size(35), 505) substitute False
                    text _intro style "eui_body_text" size EUI_SIZE_LABEL substitute False
                    add eui_line() xysize (505, 1)
                    for _point in _points:
                        use eui_news_point(_point, 460, EUI_SIZE_LABEL)
                    add eui_line() xysize (505, 1)
                    text _end style "eui_muted_text" substitute False
                    if rm_large and _n == 2:
                        add eui_line() xysize (505, 1)
                        text rm_path style "eui_lead_text" substitute False
                        text " ".join(" ".join(rm_end).split()) style "eui_body_text" substitute False
