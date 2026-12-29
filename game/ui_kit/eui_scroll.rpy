## Ellrijord UI kit (UI Pass 2, B2.1): keyboard and controller movement in scrolling pages.
##
## Ren'Py only lets focus move to controls that are inside a scrolling area's visible part, and a scrolling area
## never follows the focus. So without this, rows below the fold can only be reached with the mouse wheel.
##
## Give each scrolling area an id and add one EuiScrollKeys last in the screen:
##
##     define my_scroll_keys = EuiScrollKeys("my_screen", ["my_view"])
##     ...
##     viewport:
##         id "my_view"
##     add my_scroll_keys
##
## It then
##   * moves focus up and down through every control of the area the focus is in, including hidden ones, and
##     scrolls the area so the focused control is fully visible (also after the text size changes);
##   * scrolls on to the end when there is only text left below the last control, and scrolls an area that has no
##     controls at all when the player moves down from the buttons above it (`above`);
##   * moves on from the last control to the one with the id `below` (the way out in the footer);
##   * puts focus back where it was when a prompt or a list on top of the screen closes;
##   * moves focus to a control by its id on request (eui_focus_on), scrolling to it.
## Left, right, the mouse, held sliders and screens without the displayable work as Ren'Py does it.

init -16 python:

    _eui_focus_request = [None]

    def eui_focus_on(widget_id):
        """Move keyboard focus to the control with this id as soon as it is on the screen, and scroll to it."""
        _eui_focus_request[0] = widget_id

    class EuiScrollKeys(renpy.Displayable):

        MARGIN = 14         # room kept beside the focused control
        HEAD = 64           # room above it when scrolling up, so its group label shows too
        OVERLAYS = ("confirm", "eui_dropdown_menu", "eui_remap_listen")

        def __init__(self, screen, viewports, above=None, below=None, **properties):
            super(EuiScrollKeys, self).__init__(**properties)
            self.screen = screen
            self.viewports = list(viewports)
            # (x, y0, y1): controls right of x and between y0 and y1 sit above the area (sub-page buttons).
            self.above = above
            # The id of the control that comes after the areas (a way out in the footer).
            self.below = below
            self.last = None        # the focus that was last scrolled into view, and where it was
            self.spot = None       # (viewport id or None, x, y) of the keyboard focus, to put it back
            self.covered = False
            self.restore = False
            self.waited = 0

        def render(self, width, height, st, at):
            return renpy.Render(0, 0)

        # -------------------------------------------------------- reading the page

        def views(self):
            """[(id, viewport)] of the areas on the screen now."""
            rv = []
            for name in self.viewports:
                vp = renpy.get_widget(self.screen, name)
                if vp is not None and hasattr(vp, "yadjustment") and hasattr(vp, "height"):
                    rv.append((name, vp))
            return rv

        def content(self, vp):
            """Every control in the area that takes keyboard focus, seen or not, placed in the area's own
            coordinates (0 is the top of its content)."""
            found = []
            surf = renpy.display.render.render(vp.child, vp.child_width or vp.width, vp.child_height or vp.height, 0, 0)
            w, h = surf.get_size()
            surf.take_focuses(0, 0, w, h, renpy.display.render.IDENTITY, renpy.get_screen(self.screen), found)
            return [f for f in found if f.x is not None and f.x is not False and f.arg is None
                    and f.widget.style.keyboard_focus]

        def on_screen(self):
            return [f for f in renpy.display.focus.focus_list if f.x is not None and f.x is not False]

        # -------------------------------------------------------- moving

        def go(self, focus):
            renpy.display.focus.pending_focus_type = "keyboard"
            target = renpy.display.focus.Focus(focus.widget, focus.arg, focus.x, focus.y, focus.w, focus.h,
                                               renpy.get_screen(self.screen))
            renpy.display.focus.change_focus(target)
            renpy.restart_interaction()

        def scroll(self, vp, value):
            adj = vp.yadjustment
            value = max(0, min(adj.range, value))
            if abs(value - adj.value) >= 1:
                adj.change(value)
                return True
            return False

        def show(self, vp, focus):
            """Scroll so the control is fully visible (its top, when it is taller than the area)."""
            page, now = vp.height, vp.yadjustment.value
            top, bottom = focus.y, focus.y + focus.h
            if top - self.MARGIN < now:
                self.scroll(vp, top - self.HEAD)
            elif bottom + self.MARGIN > now + page:
                self.scroll(vp, min(bottom + self.MARGIN - page, top - self.MARGIN))

        def pick(self, items, here, step):
            """The next control up (-1) or down (1) from `here`: the nearest in that direction, preferring the
            ones above or below it to ones off to the side."""
            best = None
            for f in items:
                if f.widget is here.widget:
                    continue
                gap = (f.y - (here.y + here.h)) if step > 0 else (here.y - (f.y + f.h))
                if gap < -4:
                    continue
                side = max(0, f.x - (here.x + here.w), here.x - (f.x + f.w))
                if side > 0 and self.split(items, here, f):
                    continue
                score = (gap + 3 * side, abs(f.x - here.x))
                if best is None or score < best[0]:
                    best = (score, f)
            return best[1] if best else None

        def split(self, items, a, b):
            """True when two controls are in different columns of the page."""
            edge = getattr(store, "EUI_ST_LEFT", 640) + 30
            if any(f.w > edge + 60 for f in items):
                return False        # one wide column (large text)
            return (a.x < edge) != (b.x < edge)

        def move(self, step, ordered):
            """Handle one press; True when it is done here, False to leave it to Ren'Py."""
            current = renpy.display.focus.get_focused()
            if current is None:
                return False
            for name, vp in self.views():
                items = self.content(vp)
                here = next((f for f in items if f.widget is current), None)
                if here is not None:
                    if ordered:
                        index = items.index(here) + step
                        target = items[index] if 0 <= index < len(items) else None
                    else:
                        target = self.pick(items, here, step)
                    if target is not None:
                        self.go(target)
                        self.show(vp, target)
                        self.last = None
                        return True
                    return self.onward(vp, step)
                if not items and self.above and not ordered:
                    # Only text here: the buttons above it scroll it.
                    for f in self.on_screen():
                        if f.widget is current and f.x >= self.above[0] and self.above[1] <= f.y <= self.above[2]:
                            return self.onward(vp, step)
            return False

        def onward(self, vp, step):
            """Past the last (or first) control: scroll over any text that is left first, then leave the area."""
            if self.scroll(vp, vp.yadjustment.value + step * int(vp.height * 0.6)):
                return True
            if step > 0 and self.below:
                widget = renpy.get_widget(self.screen, self.below)
                target = next((f for f in self.on_screen() if f.widget is widget), None)
                if target is not None:
                    self.go(target)
                    return True
            return False

        # -------------------------------------------------------- following

        def follow(self):
            """Keep the keyboard-focused control in view, and remember where it is."""
            current = renpy.display.focus.get_focused()
            if current is None or renpy.display.focus.focus_type != "keyboard":
                self.last = None
                self.spot = None
                return
            for name, vp in self.views():
                for f in self.content(vp):
                    if f.widget is current:
                        self.spot = (name, f.x, f.y)
                        seen = (id(current), int(f.y), int(f.h))
                        if seen != self.last:
                            self.last = seen
                            self.show(vp, f)
                        return
            self.last = None
            for f in self.on_screen():
                if f.widget is current:
                    self.spot = (None, f.x, f.y)

        def put_back(self):
            """Focus the control nearest to where the focus was before the prompt or list opened."""
            name, x, y = self.spot
            views = dict(self.views())
            items = self.content(views[name]) if name in views else self.on_screen()
            if items:
                target = min(items, key=lambda f: abs(f.x - x) + abs(f.y - y))
                self.go(target)
                if name in views:
                    self.show(views[name], target)

        def request(self):
            widget = renpy.get_widget(self.screen, _eui_focus_request[0])
            self.waited += 1
            if widget is not None:
                for name, vp in self.views():
                    for f in self.content(vp):
                        if f.widget is widget:
                            _eui_focus_request[0] = None
                            self.waited = 0
                            self.go(f)
                            self.show(vp, f)
                            return
                # A control outside the scrolling areas.
                for f in self.on_screen():
                    if f.widget is widget:
                        _eui_focus_request[0] = None
                        self.waited = 0
                        self.go(f)
                        return
            if self.waited > 60:
                _eui_focus_request[0] = None
                self.waited = 0

        def per_interact(self):
            covered = any(renpy.get_screen(s) for s in self.OVERLAYS)
            if self.covered and not covered and self.spot:
                self.restore = True
            self.covered = covered

        def event(self, ev, x, y, st):
            if self.covered:
                return None
            if self.restore:
                self.restore = False
                self.put_back()
            if _eui_focus_request[0]:
                self.request()
                return None
            if renpy.display.focus.get_grab() is None:
                ordered = bool(_preferences.self_voicing)
                step = 0
                if renpy.map_event(ev, "focus_down") or (ordered and renpy.map_event(ev, "focus_right")):
                    step = 1
                elif renpy.map_event(ev, "focus_up") or (ordered and renpy.map_event(ev, "focus_left")):
                    step = -1
                if step and self.move(step, ordered):
                    raise renpy.IgnoreEvent()
            self.follow()
            return None
