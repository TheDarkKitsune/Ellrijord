## Ellrijord UI kit (UI Pass 2, Phase C, C6): the DLC library.
##
## After the owner's design (docs/ui_pass2/phase-C/supplied/dlc-library.jpg, option 2). The entries and what can be played are in
## custom_menus/custom_dlc_menu.rpy. An entry says "Available" and has a Play button only when its story is finished; every other
## one says "Coming soon". Names and descriptions are the owner's and are not translated here.
##
## HOW TO GIVE AN ENTRY A PICTURE (for the owner): put the file in game/ and add it to EUI_DLC_ART. Without one it has a plain frame.

define EUI_DLC_ART = {"starlit_paws_dlc": "gui/menu/starlit_paws.png"}
define EUI_DLC_ICONS = {
    "summer_festival_dlc": "sun", "starlit_paws_dlc": "paw", "spring_festival_story": "blossom", "halloween_event": "moon",
    "void_chronicles_expansion": "book", "city_nights_pack": "star", "lady_ender_route": "heart", "founders_collection": "ribbon",
    "supporter_route_bundle": "journal",
}
define EUI_DLC_TABS = [("free", "dl_free", "star"), ("paid", "dl_paid", "moon"), ("supporter", "dl_supporter", "sun")]

define eui_dlc_keys = EuiScrollKeys("extra_dlc_menu", ["dl_list"], below="dl_play")

init -2 python:

    def eui_dlc_ready(item):
        """The story is there and finished."""
        return bool(DLC_PLAY_CONFIG.get(item["id"], {}).get("finished"))

    def eui_dlc_can_play(item):
        """Players: a finished story they have. A developer also one that was granted in the panel."""
        return not isinstance(dlc_item_action(item["id"], dlc_is_owned(item["id"])), (NullAction, Notify))

## band: how much of the lower edge the name covers; the icon stays above it.
screen eui_dlc_picture(item, size, icon_size, band=0):
    $ dp_art = EUI_DLC_ART.get(item["id"])
    if dp_art and renpy.loadable(dp_art):
        add eui_picture_card(dp_art, size, "cover") xysize size
    else:
        fixed:
            xysize size
            add eui_frame("round12", tint=EUI_PLUM_2) xysize size
            add eui_icon(EUI_DLC_ICONS.get(item["id"], "star"), icon_size) align (0.5, 0.5) yoffset -(band // 2)

screen eui_dlc_status(item):
    if eui_dlc_ready(item):
        use eui_tag(L("dl_available"), "#dcefe5", "#2c6a4c", "check")
    else:
        use eui_tag(L("dlc_coming_soon"), EUI_PAPER_2, EUI_COCOA)

screen extra_dlc_menu():
    tag menu
    modal True

    default dl_tab = "free"
    default dl_id = None
    default show_dlc_dev = False
    default dl_adj = ui.adjustment()
    default dl_words = ui.adjustment()
    $ dl_back = eui_extras_back()
    $ dl_large = eui_settings_large()
    $ dl_items = _dlc_items_for(dl_tab)
    $ dl_now = next((i for i in dl_items if i["id"] == dl_id), dl_items[0] if dl_items else None)
    $ dl_size = (1048, 300 if dl_large else 470)

    use eui_page(L("ex_dlc"), "sparkle", dl_back[0], dl_back[1], back_id="dl_back")

    # The three kinds.
    frame:
        style "empty"
        background eui_frame("pill", scale=2.1, tint=EUI_PAPER)
        pos (960, 150)
        xanchor 0.5
        xysize (1330, 76)
        padding (7, 7)
        hbox:
            spacing 5
            for _t, _key, _icon in EUI_DLC_TABS:
                $ _style = eui_button_style("primary" if _t == dl_tab else "ghost", "menu")
                button:
                    style _style
                    id ("dl_tab_" + _t)
                    xysize (435, 62)
                    padding (12, 0)
                    action [SetScreenVariable("dl_tab", _t), SetScreenVariable("dl_id", None), Function(dl_adj.change, 0), Function(dl_words.change, 0)]
                    selected (_t == dl_tab)
                    alt L(_key)
                    hbox:
                        align (0.5, 0.5)
                        spacing 16
                        add eui_icon(_icon, 34) yalign 0.5
                        text L(_key) style (_style + "_text") font EUI_FONT_SERIF size eui_fit_size(L(_key), "eui_lead_text", eui_title_size(28), 350) yalign 0.5 yoffset eui_label_nudge(28)

    frame:
        style "eui_frame"
        pos (65, 243)
        xysize (1096, 772)
        padding (24, 24, 24, 20)
        if dl_now:
            $ dl_play = eui_dlc_can_play(dl_now)
            side "t c b":
                spacing 12
                fixed:
                    xysize dl_size
                    use eui_dlc_picture(dl_now, dl_size, 110 if dl_large else 170, band=104)
                    add Transform(eui_frame("round12", tint="#1a1022"), alpha=0.72) xysize (dl_size[0], 104) yalign 1.0
                    text eui_plain(dl_now["name"]) style "eui_title_text" color eui_color(EUI_ON_DARK) size eui_fit_size(eui_plain(dl_now["name"]), "eui_title_text", eui_title_size(50), 980) pos (34, dl_size[1] - 52) yanchor 0.5 yoffset eui_label_nudge(50)
                use eui_details("extra_dlc_menu", "dl_words", dl_words):
                    text eui_plain(dl_now["desc"]) style "eui_body_text" xmaximum 1000
                fixed:
                    ysize 66
                    hbox:
                        yalign 0.5
                        spacing 12
                        fixed:
                            fit_first True
                            use eui_dlc_status(dl_now)
                        if not eui_dlc_ready(dl_now) and dlc_is_owned(dl_now["id"]):
                            fixed:
                                fit_first True
                                use eui_tag(L("dl_owned"), "#dcefe5", "#2c6a4c", "check")
                    if dl_play:
                        fixed:
                            xalign 1.0
                            yalign 0.5
                            fit_first True
                            use eui_button(L("dl_play"), dlc_item_action(dl_now["id"], dlc_is_owned(dl_now["id"])), kind="primary", size="menu", xsize=300, alt=eui_spoken(L("dl_play"), eui_plain(dl_now["name"])), button_id="dl_play")
        else:
            fixed:
                use eui_empty_state("star", L("dl_none"), None, xsize=800)

    frame:
        style "eui_frame"
        pos (1184, 243)
        xysize (669, 772)
        padding (10, 14, 6, 12)
        use eui_list("dl_list", dl_adj):
            vbox:
                spacing 10
                for _item in dl_items:
                    button:
                        style "eui_card_button"
                        id ("dl_" + _item["id"])
                        xysize (622, 172)
                        padding (12, 11)
                        action [SetScreenVariable("dl_id", _item["id"]), Function(dl_words.change, 0)]
                        selected (_item is dl_now)
                        default_focus (_item is dl_now)
                        alt eui_spoken(eui_plain(_item["name"]), L("dl_available") if eui_dlc_ready(_item) else L("dlc_coming_soon"))
                        at eui_lift
                        hbox:
                            spacing 20
                            use eui_dlc_picture(_item, (190 if dl_large else 272, 150), 64)
                            vbox:
                                yalign 0.5
                                spacing 12 - eui_line_extra(28)
                                text eui_plain(_item["name"]) style "eui_lead_text" size (eui_fit_size(eui_plain(_item["name"]), "eui_lead_text", eui_title_size(28), 376) if dl_large else eui_word_size(eui_plain(_item["name"]), "eui_lead_text", 28, 298)) xmaximum (380 if dl_large else 298)
                                fixed:
                                    fit_first True
                                    use eui_dlc_status(_item)

    if config.developer:
        # Never in a game players get.
        fixed:
            pos (1560, 70)
            anchor (1.0, 0.5)
            fit_first True
            use eui_button("Developer: ownership", ToggleScreenVariable("show_dlc_dev"), size="sm", button_id="dl_dev")
    add eui_dlc_keys
    if config.developer and show_dlc_dev:
        use eui_dlc_developer()

## For testing: what is stored in persistent.dlc_owned_ids.
screen eui_dlc_developer():
    button:
        style "empty"
        xfill True
        yfill True
        action NullAction()
        keyboard_focus False
        alt ""
    use eui_modal("DLC Ownership Debug", SetScreenVariable("show_dlc_dev", False), "Close", xsize=1200, icon="gear"):
        vbox:
            spacing 8
            for _item in DLC_ITEMS:
                $ _granted = _item["id"] in unlock_set("dlc_owned_ids")
                side "c r":
                    xfill True
                    text "%s (%s): %s" % (_item["name"], _item["id"], "granted" if _granted else "for everybody" if dlc_is_owned(_item["id"]) else "not granted") style "eui_body_text" size EUI_SIZE_LABEL yalign 0.5
                    use eui_button("Revoke" if _granted else "Grant", Function(dlc_set_owned, _item["id"], not _granted), size="sm", xsize=140)
