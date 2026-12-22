## UI Pass 2, B3: the credits, in the kit style. It replaces custom_credits_menu.rpy's extra_credits_board (kept there as
## extra_credits_board_legacy). Every name and role comes from the same list, CREDITS_ENTRIES, exactly as written there.
##
##   * Contributors are grouped by role, in the order the list first names it. Roles that are plain go under Game development,
##     Artwork or Music (EUI_CR_SECTIONS). All others stand under More contributors until the owner says what they mean.
##   * A contributor's details show once somebody has written them; "Add contributor details here." is a note to the
##     owner, so players don't see it. An entry with a picture shows it.
##   * Then the music, the tools and the fonts, from what the project's own files say about themselves.
## Behind it: the crystal landscape of the old credits, blurred and dimmed.
## Reached from the main menu and from Extras; its button, Esc and the controller's B go back to where it was opened.

define EUI_CR_VIEW = (1236, 590)
define EUI_CR_PLACEHOLDER = "Add contributor details here."
define EUI_CR_TINT = "#21192f8c"
# (heading, roles as CREDITS_ENTRIES writes them). A role that isn't here is shown under cr_more.
define EUI_CR_SECTIONS = [("cr_dev", ("LORE",)), ("cr_art", ("LOGO", "BG")), ("cr_music", ("BGM",)), ("cr_more", None)]
# (name, what its own files say). Not translated: names, copyright lines and licence names.
define EUI_CR_TOOLS = [
    ("Extended Music Room for Ren'Py", "Feniks @ feniksdev.com"),
    ("Achievements for Ren'Py", "Feniks @ feniksdev.com"),
    ("Controller Support Expansion for Ren'Py", "Feniks @ feniksdev.com"),
]
define EUI_CR_FONTS = [
    ("Lora", "Copyright 2011 The Lora Project Authors (https://github.com/cyrealtype/Lora-Cyrillic), with Reserved Font Name \"Lora\". SIL Open Font License, Version 1.1."),
    ("Nunito", "Copyright 2014 The Nunito Project Authors (https://github.com/googlefonts/nunito). SIL Open Font License, Version 1.1."),
    ("Cinzel", "Copyright © 2012 Natanael Gama (www.ndiscovered.com), with Reserved Font Name “Cinzel”. SIL Open Font License, Version 1.1."),
    ("Cinzel Decorative", "Copyright © 2012 Natanael Gama (www.ndiscovered.com), with Reserved Font Name “Cinzel Decorative”. SIL Open Font License, Version 1.1."),
    ("OpenDyslexic", "With Ren'Py. SIL Open Font License, Version 1.1. https://www.opendyslexic.org"),
    ("DejaVu Sans", "With Ren'Py. Copyright (c) 2003 by Bitstream, Inc. Copyright (c) 2006 by Tavmjong Bah. DejaVu changes are in public domain."),
    ("Water Lemon", "Copyright (c) 2025 by Khurasan. All rights reserved. www.khurasanstudio.com"),
]
define EUI_CR_MUSIC = ["Ellrijord OST", "Alex Coldfire Music"]      # as the Music Room names its artists

init python:
    def eui_credits_groups():
        """[(role, [entry])], roles in the order they first appear."""
        order, groups = [], {}
        for entry in CREDITS_ENTRIES:
            role = str(entry.get("role") or "").replace("\n", " ").strip()
            if role not in groups:
                order.append(role)
                groups[role] = []
            groups[role].append(entry)
        return [(role, groups[role]) for role in order]

    def eui_credits_sections():
        """[(heading key, [(role, [entry])])]. Every group is in exactly one of them."""
        named = set(role for _key, roles in EUI_CR_SECTIONS for role in roles or ())
        groups = eui_credits_groups()
        return [(key, [g for g in groups if (g[0] in roles if roles else g[0] not in named)]) for key, roles in EUI_CR_SECTIONS]

    def eui_credits_details(entry):
        text = str(entry.get("details") or "").strip()
        return "" if text == EUI_CR_PLACEHOLDER else text

screen eui_credits_heading(label):
    vbox:
        xfill True
        spacing 10
        null height 12
        text label style "eui_subheading_text" xalign 0.5 text_align 0.5
        add eui_line(EUI_LINE_STRONG) xysize (420, 1) xalign 0.5

screen eui_credits_board_group(role, entries, columns):
    vbox:
        xsize (EUI_CR_VIEW[0] - 16 - 28 * (columns - 1)) // columns
        spacing 6
        # Role names stay as the project wrote them.
        text role style "eui_accent_text" xalign 0.5 text_align 0.5 substitute False
        for _e in entries:
            $ _details = eui_credits_details(_e)
            $ _picture = _e.get("avatar")
            if _picture and renpy.loadable(_picture):
                add Transform(_picture, xysize=(96, 96), fit="cover") xalign 0.5
            text str(_e.get("name") or "") style "eui_body_text" xalign 0.5 text_align 0.5 substitute False
            if _details:
                text _details style "eui_muted_text" xalign 0.5 text_align 0.5 substitute False

screen eui_credits_facts(rows):
    for _name, _text in rows:
        vbox:
            xfill True
            spacing 2
            text _name style "eui_body_text" instance "extrabold" xalign 0.5 text_align 0.5 substitute False
            text _text style "eui_muted_text" xalign 0.5 text_align 0.5 xmaximum 1000 substitute False

screen extra_credits_board(back="main_menu"):
    tag menu
    modal True

    default cr_adj = ui.adjustment()
    $ cr_large = eui_settings_large()
    $ cr_columns = 2 if cr_large else 3
    # Back to Extras also when Extras was opened from the pause menu.
    $ cr_out = ShowMenu(back) if main_menu or back != "main_menu" else Return()
    $ cr_label = L("cr_back_extras") if back == "extra_menu" else L("st_back_main_menu") if main_menu else L("st_back_game")
    $ cr_back_w = eui_pill_width(cr_label, "md", 300)

    # The main menu's "Now playing" note would sit over the title. From there this screen replaces the menu.
    on "show" action Hide("eui_now_playing")
    on "replace" action Hide("eui_now_playing")
    add (EUI_ROOT + "derived/backdrop_crystal.jpg")
    add EuiContrast(Solid(EUI_CR_TINT), Solid(EUI_HC_BACKDROP))

    frame:
        style "empty"
        background eui_frame("stitched_shadow")
        align (0.5, 0.5)
        xysize (1360, 1000)
        fixed:
            add Transform("gui/menu/logo.png", xsize=430, ysize=170, fit="contain") xalign 0.5 ypos 18
            text L("cr_created_by").format(name="Enderfall") style "eui_lead_text" size eui_title_size(EUI_SIZE_LEAD) xalign 0.5 ypos 194 yoffset eui_title_lift(EUI_SIZE_LEAD)
            text L("pause_subtitle") style "eui_muted_text" size eui_title_size(EUI_SIZE_SMALL) xalign 0.5 ypos 240
            add eui_line(EUI_LINE_STRONG) pos (62, 284) xysize (EUI_CR_VIEW[0], 1)
            viewport:
                id "credits_vp"
                pos (62, 296)
                xysize EUI_CR_VIEW
                yadjustment cr_adj
                mousewheel True
                draggable True
                arrowkeys True
                pagekeys True
                vbox:
                    xsize EUI_CR_VIEW[0]
                    spacing 22
                    for _key, _groups in eui_credits_sections():
                        if _groups or _key == "cr_music":
                            use eui_credits_heading(L(_key))
                        for _row in range(0, len(_groups), cr_columns):
                            hbox:
                                xalign 0.5
                                spacing 28
                                for _role, _entries in _groups[_row:_row + cr_columns]:
                                    use eui_credits_board_group(_role, _entries, cr_columns)
                        if _key == "cr_music":
                            # The names the Music Room gives its artists.
                            vbox:
                                xfill True
                                spacing 6
                                for _artist in EUI_CR_MUSIC:
                                    text _artist style "eui_body_text" xalign 0.5 text_align 0.5
                    use eui_credits_heading(L("cr_made_with"))
                    vbox:
                        xfill True
                        spacing 6
                        text ("Ren'Py " + renpy.version_only) style "eui_body_text" instance "extrabold" xalign 0.5 text_align 0.5
                        text renpy.license style "eui_muted_text" xalign 0.5 text_align 0.5 xmaximum 1000
                    use eui_credits_facts(EUI_CR_TOOLS)
                    use eui_credits_heading(L("cr_fonts"))
                    use eui_credits_facts([f for f in EUI_CR_FONTS if f[0] != "Water Lemon" or eui_font_there("water_lemon")])
                    null height 16
            vbar:
                adjustment cr_adj
                style "eui_vscrollbar"
                pos (1310, 296)
                ysize EUI_CR_VIEW[1]
            add eui_line(EUI_LINE_STRONG) pos (62, 896) xysize (EUI_CR_VIEW[0], 1)
            fixed:
                xalign 0.5
                ypos 912
                xysize (cr_back_w, 64)
                vbox:
                    yalign 0.5
                    use eui_button(cr_label, cr_out, kind="primary", xsize=cr_back_w, default_focus=True, button_id="cr_back")

    key "K_HOME" action Function(eui_page_scroll, cr_adj, end=0)
    key "K_END" action Function(eui_page_scroll, cr_adj, end=1)
    key pad_config.get_event("page_left") action Function(eui_page_scroll, cr_adj, -1)
    key pad_config.get_event("page_right") action Function(eui_page_scroll, cr_adj, 1)
    key "game_menu" action cr_out
    key pad_config.get_event("cancel") action cr_out
