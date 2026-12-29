## Ellrijord UI kit (UI Pass 2, Phase C, Stage 1): what the News and Extras pages share.
##
##   eui_page         backdrop, title row, way back (button, Esc, right click, controller B)
##   eui_details      words that scroll when large text needs it, also with the keyboard and the controller
##   eui_list         a scrolling list of buttons; add an EuiScrollKeys with its id at the end of the screen
##   eui_filters      a row of round filter buttons that wraps when large text needs it
##   eui_pill_look    a round button that is only drawn, for a card that is one large button
##   eui_picture_box  a picture on a dark field: whole, or filling the field

define EUI_SCENE_TINT = "#2b2036c4"

init -15 python:

    def eui_picture(path, size, fit="contain"):
        """The picture at `path` inside (w, h), or None when the game doesn't have it. fit "cover" fills the whole of it.
        path can also be a displayable."""
        if not path or (isinstance(path, str) and not renpy.loadable(path)):
            return None
        return Transform(path, xysize=size, fit=fit, align=(0.5, 0.5))

    def eui_picture_card(path, size, fit="contain", field=EUI_PLUM, band=0):
        """The picture on a dark field with round corners; a small sign when the game doesn't have the picture.
        band: the share of its height that a dark band covers from below, for words on the picture."""
        picture = eui_picture(path, size, fit) or Transform(eui_icon("camera", min(96, size[1] // 2), alpha=0.6), align=(0.5, 0.5))
        height = int(size[1] * band)
        low = [EuiContrast(Solid("#1a1226d9"), Solid("#120c1cf5"), xysize=(size[0], height), pos=(0, size[1] - height))] if band else []
        return AlphaMask(Fixed(Solid(field), picture, *low, xysize=size), Transform(eui_frame("round12", tint="#ffffff"), xysize=size))

    def eui_extras_back():
        """(label, action) for the way back to Extras."""
        return L("cr_back_extras"), ShowMenu("extra_menu")

    def eui_menu_back():
        """(label, action) for the way out of a page opened from the main menu, or from the pause menu."""
        return (L("st_back_main_menu"), ShowMenu("main_menu")) if main_menu else (L("st_back_game"), Return())

init -1 python:

    class EuiDetailsWatch(EuiDetailsKeys):
        """Also draws the screen again when the words began or stopped needing a scroll bar. This is noticed here, after the screen
        was drawn: while it is drawn, an area can be measured at several heights."""

        def __init__(self, screen, viewport, adjustment, **properties):
            super(EuiDetailsWatch, self).__init__(screen, viewport, **properties)
            self.adjustment = adjustment

        def event(self, ev, x, y, st):
            if (self.adjustment.range > 0) != self.adjustment.eui_scrolls:
                renpy.restart_interaction()
            return super(EuiDetailsWatch, self).event(ev, x, y, st)

## scene: a picture to stand behind the page, out of focus, instead of the observatory.
screen eui_page(title, icon, back_label, back_action, back_id="page_back", scene=None, back_kind="normal"):
    # The main menu's "Now playing" note would sit over the title. From there this screen replaces the menu.
    on "show" action Hide("eui_now_playing")
    on "replace" action Hide("eui_now_playing")
    if scene:
        add Transform(scene, xysize=(1920, 1080), fit="cover", blur=26)
        add EuiContrast(Solid(EUI_SCENE_TINT), Solid(EUI_HC_BACKDROP))
    else:
        use eui_backdrop()
    use eui_chrome(title, icon, back_label, back_action, back_id=back_id, back_kind=back_kind)
    key "game_menu" action back_action
    key pad_config.get_event("cancel") action back_action

## owner: the name of the screen this is in. The room is what its parent gives, or xsize and ysize.
screen eui_details(owner, vp_id, adj, xsize=None, ysize=None, keyboard=True):
    $ dt_on = adj.eui_scrolls = adj.range > 0
    fixed:
        xsize xsize
        ysize ysize
        side "c r":
            spacing 10
            viewport:
                id vp_id
                yfill True
                yadjustment adj
                mousewheel "change"
                draggable dt_on
                properties {"keyboard_focus": dt_on and keyboard}
                transclude
            if dt_on:
                vbar:
                    adjustment adj
                    style "eui_vscrollbar"
                    yfill True
            else:
                null width 10
        add EuiDetailsWatch(owner, vp_id, adj) xpos -8 xysize (1.0, 1.0)

## The buttons get EUI_FOCUS_PAD on every side, so that the ring around the chosen one is whole.
screen eui_list(vp_id, adj, xsize=None, ysize=None):
    side "c r":
        xsize xsize
        ysize ysize
        spacing 4
        viewport:
            id vp_id
            yfill True
            yadjustment adj
            mousewheel "change"
            draggable adj.range > 0
            frame:
                style "empty"
                padding (EUI_FOCUS_PAD, EUI_FOCUS_PAD)
                transclude
        vbar:
            adjustment adj
            style "eui_vscrollbar"
            yfill True

## options: (label, action, selected)
screen eui_filters(options, xsize, prefix="filter"):
    hbox:
        # Not xsize: a box of a fixed width spreads its buttons over it.
        xmaximum xsize
        box_wrap True
        spacing 8
        box_wrap_spacing 8
        for _eui_n, _eui_o in enumerate(options):
            use eui_button(_eui_o[0], _eui_o[1], size="sm", selected=_eui_o[2], button_id=(prefix + str(_eui_n)))

screen eui_pill_look(label, kind="primary", size="md", xsize=None):
    $ _eui_pl = eui_button_style(kind, size)
    frame:
        style _eui_pl
        xsize xsize
        text label style (_eui_pl + "_text") align (0.5, 0.5) yoffset eui_label_nudge(EUI_BUTTON_SIZES[size][1])

screen eui_picture_box(path, size, fit="contain", field=EUI_PLUM):
    add eui_picture_card(path, size, fit, field) xysize size
