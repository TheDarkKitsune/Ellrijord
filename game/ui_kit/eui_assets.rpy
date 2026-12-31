## Ellrijord UI kit (UI Pass 2): component art.
##
## The original components live in game/gui/ellrijord/ as the kit's PNG_2x files (built and recorded by
## tools/build_ui_kit_assets.py, see PROVENANCE.md there). They are loaded with oversample=2, so they keep
## their original 1080p (1x) size while staying sharp on larger screens and in fullscreen.
##
## Frames are nine-sliced at margins measured from the PNGs: corners, borders and shadows never stretch.
## Other heights scale the whole component uniformly (EuiScaled), so its proportions stay the kit's.
## These files have no .meta sidecar, so core/image_borders.rpy never slices them a second time.

init -28 python:
    import pygame_sdl2 as _eui_pygame

    EUI_ROOT = "gui/ellrijord/"

    def eui_image(path):
        """A kit PNG (path relative to gui/ellrijord, no extension) at its logical 1x size."""
        return Image(EUI_ROOT + path + ".png", oversample=2)

    # ------------------------------------------------------------------ high contrast

    def eui_high_contrast():
        """True while the player has High-contrast interface on (Settings > Accessibility)."""
        check = globals().get("pref_custom_high_contrast_enabled")
        try:
            return bool(check()) if check else False
        except Exception:
            return False

    def eui_color(color):
        """A token colour, or its high-contrast colour while that setting is on (for colours set in a screen)."""
        return EUI_HC_COLORS.get(color, color) if eui_high_contrast() else color

    class EuiContrast(renpy.Displayable):
        """Draws `normal`, or `high` while high contrast is on. It follows the setting at once, wherever it is
        used (style backgrounds, sliders, frames), so no screen has to be reopened."""

        def __init__(self, normal, high, **properties):
            super(EuiContrast, self).__init__(**properties)
            self.normal = renpy.displayable(normal)
            self.high = renpy.displayable(high)
            self.drawn = None

        def render(self, width, height, st, at):
            self.drawn = eui_high_contrast()
            child = renpy.render(self.high if self.drawn else self.normal, width, height, st, at)
            rv = renpy.Render(*child.get_size())
            rv.blit(child, (0, 0))
            return rv

        def per_interact(self):
            if self.drawn is not None and self.drawn != eui_high_contrast():
                renpy.redraw(self, 0)

        def visit(self):
            return [self.normal, self.high]

    def eui_art(path, high):
        """A kit PNG with its high-contrast version (gui/ellrijord/high_contrast/<high>.png)."""
        return EuiContrast(eui_image(path), eui_image("high_contrast/" + high))

    _eui_lines = {}

    def eui_line(color=EUI_LINE):
        """A hairline surface: size it where it is used."""
        if color not in _eui_lines:
            _eui_lines[color] = EuiContrast(Solid(color), Solid(EUI_HC_COLORS.get(color, color)))
        return _eui_lines[color]

    class EuiSelectArt(renpy.Displayable):
        """The kit's select field (220 x 42) at any size. Its chevron is part of the picture, so a plain
        nine-slice would stretch it when large text makes the field taller: here the field is a nine-slice of
        the picture's clean left end (mirrored for the right), and the chevron is placed on it at its own size."""

        def __init__(self, image, **properties):
            super(EuiSelectArt, self).__init__(**properties)
            end = Crop((0, 0, 30, 42), image)
            field = Composite((60, 42), (0, 0), end, (30, 0), Transform(end, xzoom=-1.0))
            self.field = Frame(field, 10, 12, 10, 12)
            self.chevron = Crop((203, 16, 13, 10), image)

        def render(self, width, height, st, at):
            rv = renpy.Render(width, height)
            rv.blit(renpy.render(self.field, width, height, st, at), (0, 0))
            rv.blit(renpy.render(self.chevron, 13, 10, st, at), (width - 17, (height - 42) / 2.0 + 16))
            return rv

        def visit(self):
            return [self.field, self.chevron]

    class EuiScaled(renpy.Displayable):
        """Draws `child` at (size / scale) and zooms it by `scale`: a nine-slice keeps its proportions."""

        def __init__(self, child, scale=1.0, **properties):
            super(EuiScaled, self).__init__(**properties)
            self.child = renpy.displayable(child)
            self.scale = float(scale)

        def render(self, width, height, st, at):
            s = self.scale
            child = renpy.render(self.child, width / s, height / s, st, at)
            cw, ch = child.get_size()
            rv = renpy.Render(cw * s, ch * s)
            rv.zoom(s, s)
            rv.blit(child, (0, 0))
            return rv

        def visit(self):
            return [self.child]

    class EuiOutset(renpy.Displayable):
        """Draws `child` beyond its layout box by (left, top, right, bottom) px.

        Used for art with a baked shadow or focus ring: the layout box stays the component's own box, as in
        the kit CSS, and the shadow or ring spills outside it without moving neighbours.
        """

        def __init__(self, child, left, top=None, right=None, bottom=None, **properties):
            super(EuiOutset, self).__init__(**properties)
            self.child = renpy.displayable(child)
            top = left if top is None else top
            self.outset = (left, top, left if right is None else right, top if bottom is None else bottom)

        def render(self, width, height, st, at):
            l, t, r, b = self.outset
            child = renpy.render(self.child, width + l + r, height + t + b, st, at)
            rv = renpy.Render(width, height)
            rv.blit(child, (-l, -t))
            return rv

        def visit(self):
            return [self.child]

    # name: (asset, borders (l, t, r, b) at 1x, outset (l, t, r, b) or None, tile)
    # Borders are at least the measured minimum uniform margins (see docs/guides/ui-kit.md).
    EUI_FRAMES = {
        # panels
        "plain": ("Nine_Slice/plain", (24, 24, 24, 24), None, False),
        "card": ("Nine_Slice/card", (22, 22, 22, 22), None, False),
        "card_hover": ("derived/card_hover", (22, 22, 22, 22), None, False),
        "card_selected": ("derived/card_selected", (25, 25, 25, 25), (3, 3, 3, 3), False),
        "choice": ("Nine_Slice/choice", (20, 20, 20, 20), None, False),
        "row_card": ("Nine_Slice/choice", (20, 20, 20, 20), None, False),
        "row_now": ("derived/row_now", (20, 20, 20, 20), None, False),
        "stitched": ("derived/stitched", (24, 24, 24, 21), None, "integer"),
        "hint": ("derived/hint", (14, 16, 15, 14), None, "integer"),
        "shadow": ("Panels/plain", (74, 82, 74, 66), (48, 48, 48, 48), False),
        "stitched_shadow": ("derived/stitched_shadow", (77, 82, 75, 69), (48, 48, 48, 48), "integer"),
        "history": ("Dialogue/history", (74, 82, 74, 66), (48, 48, 48, 48), False),
        "stat": ("Menus/stat_card", (18, 18, 18, 18), None, False),
        "quest_pinned": ("Journal/quest_pinned", (16, 16, 16, 16), None, False),
        "journal_left": ("derived/journal_left", (74, 82, 16, 66), (48, 48, 0, 48), False),
        "journal_right": ("derived/journal_right", (16, 82, 74, 66), (0, 48, 48, 48), False),
        # dialogue
        "dialogue_box": ("derived/dialogue_box", (77, 82, 73, 66), (48, 48, 48, 48), "integer"),
        "nameplate": ("Dialogue/nameplate", (38, 38, 38, 38), (18, 18, 18, 18), False),
        "choice_normal": ("Dialogue/choice_normal", (20, 20, 20, 20), None, False),
        "choice_hover": ("Dialogue/choice_hover", (20, 20, 20, 20), None, False),
        "choice_selected": ("Dialogue/choice_selected", (20, 20, 20, 20), None, False),
        # capsules (50 px tall; EuiScaled for other heights)
        "cap_normal": ("Nine_Slice/button_normal", (25, 24, 25, 24), None, False),
        "cap_hover": ("Nine_Slice/button_hover", (25, 24, 25, 24), None, False),
        "cap_pressed": ("Buttons/pressed", (25, 24, 25, 24), None, False),
        "cap_disabled": ("Buttons/disabled", (25, 24, 25, 24), None, False),
        "cap_focus": ("Buttons/focus", (33, 33, 33, 33), (8, 8, 8, 8), False),
        "cap_primary": ("Nine_Slice/button_primary", (25, 24, 25, 24), None, False),
        "cap_primary_hover": ("Buttons/primary_hover", (25, 24, 25, 24), None, False),
        "cap_primary_disabled": ("Buttons/primary_disabled", (25, 24, 25, 24), None, False),
        "cap_ring": ("derived/focus_capsule", (33, 33, 33, 33), (8, 8, 8, 8), False),
        "cap_soft": ("derived/cap_soft", (25, 24, 25, 24), None, False),
        "cap_soft_hover": ("derived/cap_soft_hover", (25, 24, 25, 24), None, False),
        "cap_danger": ("derived/cap_danger", (25, 24, 25, 24), None, False),
        "cap_listening": ("Menus/binding_listening", (25, 24, 25, 24), None, False),
        # the same with the control edge (B2.1), and the secondary capsule for the plum backdrop
        "ctl_normal": ("derived/ctl_normal", (25, 24, 25, 24), None, False),
        "ctl_select": ("derived/ctl_select", (10, 21, 16, 21), None, False),
        "cap_outline": ("derived/cap_outline", (25, 24, 25, 24), None, False),
        "cap_outline_hover": ("derived/cap_outline_hover", (25, 24, 25, 24), None, False),
        # other controls
        "tab": ("Tabs/normal", (12, 12, 12, 0), None, False),
        "tab_selected": ("Tabs/selected", (12, 12, 12, 0), None, False),
        "select": ("Menus/select", (10, 21, 16, 21), None, False),
        "select_hover": ("derived/select_hover", (10, 21, 16, 21), None, False),
        "focus_round": ("derived/focus_round", (24, 24, 24, 24), (6, 6, 6, 6), False),
        "hotspot": ("derived/hotspot", (30, 30, 30, 30), None, False),
        "target": ("derived/target", (71, 71, 71, 71), (44, 44, 44, 44), False),
        "keycap": ("Interaction/keyboard_key", (6, 6, 6, 8), None, False),
        "quest_track": ("Journal/quest_progress", (4, 3, 4, 3), None, False),
        "quest_fill": ("Journal/quest_progress_fill", (4, 3, 4, 3), None, False),
        "loading_track": ("Loading/bar", (6, 6, 6, 5), None, False),
        "loading_fill": ("Loading/bar_fill", (6, 6, 6, 5), None, False),
        "slider_track": ("derived/slider_track", (8, 18, 8, 18), None, False),
        "slider_fill": ("derived/slider_fill", (8, 18, 8, 18), None, False),
        "slider_track_disabled": ("derived/slider_track_disabled", (8, 18, 8, 18), None, False),
        "slider_fill_disabled": ("derived/slider_fill_disabled", (8, 18, 8, 18), None, False),
        "vslider_track": ("derived/vslider_track", (18, 8, 18, 8), None, False),
        "vslider_fill": ("derived/vslider_fill", (18, 8, 18, 8), None, False),
        "vslider_track_disabled": ("derived/vslider_track_disabled", (18, 8, 18, 8), None, False),
        "vslider_fill_disabled": ("derived/vslider_fill_disabled", (18, 8, 18, 8), None, False),
        "vscroll_track": ("derived/vscroll_track", (5, 6, 5, 6), None, False),
        "vscroll_thumb": ("derived/vscroll_thumb", (5, 6, 5, 6), None, False),
        "vscroll_thumb_hover": ("derived/vscroll_thumb_hover", (5, 6, 5, 6), None, False),
        "pill": ("derived/mask_pill", (18, 18, 18, 18), None, False),
        # main menu (board menu()): the plum strip with its gold hairline
        "menu_strip": ("derived/menu_strip", (36, 43, 36, 43), (1, 1, 1, 1), False),
        "round12": ("derived/mask_round12", (12, 12, 12, 12), None, False),
        "round4": ("derived/mask_round4", (4, 4, 4, 4), None, False),
    }

    EUI_TOASTS = ("default", "collect", "memory", "task", "warn")
    for _eui_toast in EUI_TOASTS:
        EUI_FRAMES["toast_" + _eui_toast] = ("Notifications/" + _eui_toast, (77, 74, 77, 74), (48, 48, 48, 48), False)
    del _eui_toast

    # The high-contrast version of a frame: (asset in high_contrast/, borders, outset), as in EUI_FRAMES. The dashed
    # inner line of the stitched frames is left out, so the outer edge reads clearly.
    _cap, _shadow = (25, 24, 25, 24), (74, 82, 74, 66)
    EUI_FRAMES_HC = {
        "plain": ("plain", (24, 24, 24, 24), None),
        "card": ("card", (22, 22, 22, 22), None),
        "card_hover": ("card_hover", (22, 22, 22, 22), None),
        "card_selected": ("card_selected", (25, 25, 25, 25), (3, 3, 3, 3)),
        "choice": ("row_hover", (20, 20, 20, 20), None),
        "row_card": ("row_idle", (20, 20, 20, 20), None),
        "row_now": ("row_selected", (20, 20, 20, 20), None),
        "stitched": ("plain", (24, 24, 24, 24), None),
        "hint": ("card", (22, 22, 22, 22), None),
        "shadow": ("shadow", _shadow, (48, 48, 48, 48)),
        "stitched_shadow": ("shadow", _shadow, (48, 48, 48, 48)),
        "history": ("history", _shadow, (48, 48, 48, 48)),
        "stat": ("stat", (18, 18, 18, 18), None),
        "nameplate": ("nameplate", (38, 38, 38, 38), (18, 18, 18, 18)),
        "choice_normal": ("row_idle", (20, 20, 20, 20), None),
        "choice_hover": ("row_hover", (20, 20, 20, 20), None),
        "choice_selected": ("row_selected", (20, 20, 20, 20), None),
        "cap_normal": ("cap_normal", _cap, None),
        "ctl_normal": ("cap_normal", _cap, None),
        "cap_hover": ("cap_hover", _cap, None),
        "cap_pressed": ("cap_hover", _cap, None),
        "cap_disabled": ("cap_disabled", _cap, None),
        "cap_primary": ("cap_primary", _cap, None),
        "cap_soft": ("cap_primary", _cap, None),
        "cap_soft_hover": ("cap_primary_hover", _cap, None),
        "cap_danger": ("cap_danger", _cap, None),
        "cap_primary_hover": ("cap_primary_hover", _cap, None),
        "cap_primary_disabled": ("cap_disabled", _cap, None),
        "cap_outline": ("cap_outline", _cap, None),
        "cap_outline_hover": ("cap_outline_hover", _cap, None),
        "cap_ring": ("cap_ring", (33, 33, 33, 33), (8, 8, 8, 8)),
        "focus_round": ("focus_round", (26, 26, 26, 26), (8, 8, 8, 8)),
        "tab": ("tab", (12, 12, 12, 0), None),
        "tab_selected": ("tab_selected", (12, 12, 12, 0), None),
        "select": ("select", (10, 21, 16, 21), None),
        "ctl_select": ("select", (10, 21, 16, 21), None),
        "select_hover": ("select_hover", (10, 21, 16, 21), None),
        "keycap": ("keycap", (6, 6, 6, 8), None),
        "hotspot": ("hotspot", (30, 30, 30, 30), None),
        "menu_strip": ("menu_strip", (36, 43, 36, 43), (1, 1, 1, 1)),
        "vscroll_track": ("vscroll_track", (5, 6, 5, 6), None),
        "vscroll_thumb": ("vscroll_thumb", (5, 6, 5, 6), None),
        "vscroll_thumb_hover": ("vscroll_thumb_hover", (5, 6, 5, 6), None),
    }
    for _name in ("slider_track", "slider_fill", "slider_track_disabled", "slider_fill_disabled"):
        EUI_FRAMES_HC[_name] = (_name, (8, 18, 8, 18), None)
        EUI_FRAMES_HC["v" + _name] = ("v" + _name, (18, 8, 18, 8), None)
    for _name in EUI_TOASTS:
        EUI_FRAMES_HC["toast_" + _name] = ("toast_warn" if _name == "warn" else "toast", (77, 74, 77, 74), (48, 48, 48, 48))
    del _cap, _shadow, _name

    _eui_frame_cache = {}

    def eui_frame(name, scale=1.0, alpha=None, tint=None):
        """A kit component as a resizable frame.

        `scale` draws the component larger or smaller as a whole (for example capsules other than 50 px).
        `tint` recolours a white mask frame ("pill", "round12", "round4"). `alpha` fades the whole frame.
        Frames are cached, so screens can call this on every update.
        """
        key = (name, scale, alpha, tint)
        rv = _eui_frame_cache.get(key)
        if rv is None:
            rv = _eui_frame_cache[key] = _eui_make_frame(name, scale, alpha, tint)
        return rv

    def _eui_make_frame(name, scale, alpha, tint):
        rv = _eui_build_frame(name, EUI_FRAMES[name], scale, alpha, tint)
        if tint is None and name in EUI_FRAMES_HC:
            asset, borders, outset = EUI_FRAMES_HC[name]
            rv = EuiContrast(rv, _eui_build_frame(name, ("high_contrast/" + asset, borders, outset, False), scale, alpha, None))
        return rv

    def eui_hc_frame(asset, borders=(20, 20, 20, 20)):
        """A frame that only high contrast draws (an outline on something that has none normally)."""
        return Frame(eui_image("high_contrast/" + asset), *borders)

    def _eui_build_frame(name, spec, scale, alpha, tint):
        asset, borders, outset, tile = spec
        image = eui_image(asset)
        if tint is not None:
            image = Transform(image, matrixcolor=TintMatrix(tint))
        if name in ("select", "select_hover", "ctl_select"):
            rv = EuiSelectArt(image)
        else:
            rv = Frame(image, *borders, tile=tile)
        if outset is not None:
            rv = EuiOutset(rv, *outset)
        if scale != 1.0:
            rv = EuiScaled(rv, scale)
        if alpha is not None:
            rv = Transform(rv, alpha=alpha)
        return rv

    _eui_icon_cache = {}

    def eui_icon(name, size=32, variant=None, alpha=None):
        """A kit icon (Icons/<name>.png, 64 px artwork) drawn at `size` px. variant: None, "rose" or "white"."""
        if variant:
            name = name + "_" + variant
        key = (name, size, alpha)
        rv = _eui_icon_cache.get(key)
        if rv is None:
            rv = _eui_icon_cache[key] = Transform(eui_image("Icons/" + name), xysize=(size, size), fit="contain",
                                                  alpha=1.0 if alpha is None else alpha)
        return rv

    _eui_sign_cache = {}

    def eui_sign(name, size=32, color=EUI_COCOA):
        """A sign that is not in the kit (derived/sign_<name>.png, a white mask) in a colour. `story/<name>` takes one of
        the quick menu's signs instead. Phase C."""
        color = eui_color(color)
        key = (name, size, color)
        rv = _eui_sign_cache.get(key)
        if rv is None:
            image = eui_image(name if name.startswith("story/") else "derived/sign_" + name)
            rv = Transform(image, xysize=(size, size), fit="contain", matrixcolor=TintMatrix(color))
            _eui_sign_cache[key] = rv
        return rv

    def eui_any_icon(name, size=32, color=EUI_COCOA):
        """A kit icon by its name, a quick menu sign ("story/...") or a drawn sign ("sign:...", in the kit's rose)."""
        if name.startswith("sign:"):
            return eui_sign(name[5:], size, "#dc88a3")
        return eui_sign(name, size, color) if name.startswith("story/") else eui_icon(name, size)

    EUI_ICONS = (
        "bed", "blossom", "book", "bow", "broom", "bubbles", "bunny", "cake", "camera", "cards", "cat", "check",
        "close", "cushion", "flower", "fox", "frame", "frog", "gear", "heart", "journal", "leaf", "lock", "map",
        "moon", "mug", "music", "note", "pan", "paw", "pin", "plate", "ribbon", "sparkle", "star", "sun",
    )
    EUI_ICON_VARIANTS = ("check", "close", "gear", "lock", "pin")  # also exist as _rose and _white

    # ------------------------------------------------------------------ interaction states

    def eui_focus_mode():
        """"keyboard" for keyboard or controller focus, "pressed" while the mouse button is held, else "mouse"."""
        if renpy.display.focus.focus_type == "keyboard":
            return "keyboard"
        try:
            if _eui_pygame.mouse.get_pressed()[0]:
                return "pressed"
        except Exception:
            pass
        return "mouse"

    EUI_PRESS_MATRIX = BrightnessMatrix(-0.07)

    def eui_press_shade(d):
        """The art of a control while it is held down: its pressed surface, shaded slightly darker."""
        return Transform(d, matrixcolor=EUI_PRESS_MATRIX)

    class EuiHoverSkin(renpy.Displayable):
        """The hover-state art of a kit control.

        Ren'Py has a single hover state for mouse hover, mouse press and keyboard or controller focus. The kit
        CSS draws three different things, so this picks between them while the control is focused:
        mouse hover shows `hover`, a held mouse button shows `pressed` (the kit reuses the hover surface, one
        pixel lower), and keyboard/controller focus shows `focus` (the idle surface with the 3 px rose ring,
        like CSS :focus-visible; since Phase C a rose edge with a gold ring).

        `own_size` keeps the art's own size instead of filling the room it is given. A slider's knob needs it: the
        bar is laid out around the knob's width, so a knob as wide as the bar would push the track away.
        """

        def __init__(self, hover, pressed=None, focus=None, press_offset=0, own_size=False, **properties):
            super(EuiHoverSkin, self).__init__(**properties)
            self.hover = renpy.displayable(hover)
            # The pressed surface is also shaded a little darker, so a click is clearly felt (B1 polish).
            self.pressed = eui_press_shade(pressed if pressed is not None else hover)
            self.focus = renpy.displayable(focus if focus is not None else hover)
            self.press_offset = press_offset
            self.own_size = own_size

        def render(self, width, height, st, at):
            mode = eui_focus_mode()
            child = self.focus if mode == "keyboard" else self.pressed if mode == "pressed" else self.hover
            art = renpy.render(child, width, height, st, at)
            rv = renpy.Render(*(art.get_size() if self.own_size else (width, height)))
            rv.blit(art, (0, self.press_offset if mode == "pressed" else 0))
            # Only the focused control polls, so the cost is one small redraw at a time.
            renpy.redraw(self, 0.05)
            return rv

        def visit(self):
            return [self.hover, self.pressed, self.focus]

    def eui_focus_layers(*layers):
        """Stack frames for a focus skin (for example a surface plus the focus ring)."""
        return Fixed(*layers, xfill=True, yfill=True)

    def _eui_lift_fx(trans, st, at):
        """Capsules and cards: hover lifts 1 px, pressing sinks 2 px (3 px of travel), keyboard focus stays."""
        child = trans.child
        focused = child is not None and child.is_focused()
        if not focused:
            trans.yoffset = 0
            return None
        mode = eui_focus_mode()
        trans.yoffset = 0 if mode == "keyboard" else 2 if mode == "pressed" else -1
        return 0.05

    # ------------------------------------------------------------------ skins for controls

    def eui_capsule_skin(kind="normal", height=50):
        """Backgrounds for a capsule button of `height` px: a dict of idle, hover, selected and disabled art.

        kind "normal": paper capsule; hover white with a rose border; pressed Buttons/pressed.
        kind "primary": the pink gradient capsule (main action, and the selected pill in a group).
        kind "ghost": no surface until hovered (kit CSS .btn.ghost).
        kind "outline": a cream outline for secondary actions on the plum backdrop.
        kind "soft": pale pink with a rose edge, the safe answer of a prompt (Phase C).
        kind "danger": paper with a rose edge, an action that loses something.
        Keyboard and controller focus keep the idle surface and add the rose edge and gold ring.
        """
        s = height / 50.0

        def f(name):
            return eui_frame(name, scale=s)

        normal = dict(idle=f("ctl_normal"), hover=f("cap_hover"), pressed=f("cap_pressed"), disabled=f("cap_disabled"))
        primary = dict(idle=f("cap_primary"), hover=f("cap_primary_hover"), pressed=f("cap_primary_hover"),
                       disabled=f("cap_primary_disabled"))
        if kind == "primary":
            base = primary
        elif kind == "ghost":
            base = dict(normal, idle=Null(), disabled=Null())
        elif kind == "outline":
            base = dict(idle=f("cap_outline"), hover=f("cap_outline_hover"), pressed=f("cap_outline_hover"),
                        disabled=Transform(f("cap_outline"), alpha=0.5))
        elif kind == "soft":
            base = dict(normal, idle=f("cap_soft"), hover=f("cap_soft_hover"), pressed=f("cap_soft_hover"))
        elif kind == "danger":
            base = dict(normal, idle=f("cap_danger"))
        else:
            base = normal
        ring = f("cap_ring")

        def skin(art):
            return EuiHoverSkin(art["hover"], art["pressed"], eui_focus_layers(art["idle"] or Null(), ring))

        if kind != "primary":
            # In high contrast the chosen pill of a group also carries a tick, in its left padding.
            tick = EuiContrast(Null(), Transform(eui_icon("check", 14, "white"), xpos=8, yalign=0.5))
            primary = dict((k, eui_focus_layers(v, tick)) for k, v in primary.items())

        return dict(
            idle=base["idle"],
            hover=skin(base),
            insensitive=base["disabled"],
            selected_idle=primary["idle"],
            selected_hover=skin(primary),
            selected_insensitive=primary["disabled"],
        )

    def eui_image_skin(idle, hover, focus_ring, ring_outset, disabled=None):
        """Backgrounds for a fixed-size control drawn from images (icon button, checkbox)."""
        def art(d):
            if not isinstance(d, str):
                return d
            high = EUI_HC_IMAGES.get(d)
            return eui_art(d, high) if high else eui_image(d)

        idle, hover = art(idle), art(hover)
        ring = EuiOutset(art(focus_ring), ring_outset)
        return dict(
            idle=idle,
            hover=EuiHoverSkin(hover, hover, eui_focus_layers(idle, ring)),
            insensitive=art(disabled) if disabled else Transform(idle, alpha=0.5),
        )

    # The dialogue window in high contrast (Classic): it fills the window, so it grows with large text. The same
    # colours KOMIC's high-contrast window has (pref_dialogue_window_background).
    EUI_HC_WINDOW = Fixed(Solid("#04070ee4"), Transform(Solid("#f4f0dc"), ysize=2),
                          Transform(Solid("#f4f0dc"), ysize=2, yalign=1.0))

    # Kit images with a high-contrast version, for eui_image_skin.
    EUI_HC_IMAGES = {"derived/ctl_icon": "icon_normal", "derived/icon_hover": "icon_hover",
                     "derived/icon_focus_ring": "icon_focus_ring", "derived/icon_disabled": "icon_disabled"}

    def eui_toggle_art(state):
        """A toggle switch image (60 x 35 box, drawn with its 6 px focus/padding outset)."""
        return EuiOutset(eui_art("derived/toggle_" + state, "toggle_" + state), 6)

    def eui_circle(size, fill=EUI_PAPER, ring=True):
        """A filled circle of `size` px with the line-strong edge (badges, number dots)."""
        layers = [Transform(eui_image("derived/mask_circle"), xysize=(size, size), matrixcolor=TintMatrix(fill))]
        if ring:
            layers.append(Transform(eui_art("derived/circle_ring", "circle_ring"), xysize=(size, size)))
        return Fixed(*layers, xysize=(size, size))

    # ------------------------------------------------------------------ meters (non-interactive bars)

    class EuiMeter(renpy.Displayable):
        """A progress track with its fill, as the kit CSS draws it.

        kind "quest": Journal/quest_progress with the fill clipped at the value (CSS overflow: hidden).
        kind "loading": Loading/bar with a rounded fill resized to the value (CSS border-radius on the fill).
        """

        def __init__(self, value, maximum=1.0, kind="quest", **properties):
            super(EuiMeter, self).__init__(**properties)
            self.fraction = 0.0 if not maximum else max(0.0, min(1.0, float(value) / float(maximum)))
            self.kind = kind
            self.track = eui_frame(kind + "_track")
            self.fill = eui_frame(kind + "_fill")

        def render(self, width, height, st, at):
            rv = renpy.Render(width, height)
            rv.blit(renpy.render(self.track, width, height, st, at), (0, 0))
            filled = width * self.fraction
            if filled > 0:
                if self.kind == "loading":
                    rv.blit(renpy.render(self.fill, max(filled, height), height, st, at), (0, 0))
                else:
                    fill = renpy.render(self.fill, width, height, st, at)
                    rv.blit(fill.subsurface((0, 0, filled, height)), (0, 0))
            return rv

        def visit(self):
            return [self.track, self.fill]

    class EuiTimeLine(renpy.Displayable):
        """The foreground of a notification: a thin line along its lower edge that runs out in `seconds`, the time it stays.
        Reduce motion: it stays full."""

        def __init__(self, seconds, color, track, thickness=3, side=14, low=9, **properties):
            super(EuiTimeLine, self).__init__(**properties)
            self.seconds, self.color, self.track, self.thickness = float(seconds), color, track, thickness
            self.side, self.low = side, low

        def __eq__(self, other):
            return type(self) is type(other) and (self.seconds, self.color, self.track) == (other.seconds, other.color, other.track)

        def render(self, width, height, st, at):
            rv = renpy.Render(width, height)
            t, place = self.thickness, (self.side, int(height) - self.low)
            width = int(width) - 2 * self.side
            rv.blit(renpy.render(Solid(self.track), width, t, st, at), place)
            left = 1.0 if eui_reduced_motion() else max(0.0, 1.0 - st / self.seconds)
            if left > 0:
                rv.blit(renpy.render(Solid(self.color), max(1, int(round(width * left))), t, st, at), place)
                if not eui_reduced_motion():
                    renpy.redraw(self, 0.03)
            return rv

    # ------------------------------------------------------------------ backdrops

    def eui_backdrop_image(mode=None):
        """The pre-blurred main-menu art for the current (or given) light/dark/twilight mode, or the observatory."""
        if mode == "observatory":
            return EUI_ROOT + "derived/backdrop_observatory.jpg"
        if mode is None:
            mode = getattr(persistent, "mm_mode", "light") or "light"
        if mode not in ("light", "dark", "twilight"):
            mode = "light"
        return EUI_ROOT + "derived/backdrop_" + mode + ".jpg"

    # ------------------------------------------------------------------ text helpers

    def eui_group_text(text):
        """Rose group labels are the only uppercase text in the design. Text with tags is left as written."""
        return text if "{" in text or "[" in text else text.upper()

    def eui_reduced_motion():
        """True when the player turned on Reduce motion (Settings > Accessibility), which is the game's
        menu-animations setting. Scene transitions (Settings > Display, the engine preference) is separate,
        so each toggle shows what it controls (UI Pass 2 B2)."""
        if "pref_visual_bool" in globals():
            return not pref_visual_bool("pref_menu_animations", True)
        return False
