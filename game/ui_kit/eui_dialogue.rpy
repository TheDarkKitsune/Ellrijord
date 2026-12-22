## Ellrijord UI kit (UI Pass 2, B3): how the dialogue window and the story choices make room for their words.
##
## The words are never shrunk or cut to fit. The window grows upwards with them, and past a limit (EUI_SAY_TALLEST)
## they scroll inside it. Then the button that moves the story on first turns the page (Enter, Space, a click or the
## controller's A), Up and Down or the d-pad and the mouse wheel move a little at a time, and auto-forward turns the
## pages too, so nobody is taken past words they haven't seen. When a question over choices scrolls, Down on the last
## choice goes on into it.
##
## Used by screens.rpy (say, choice, quick_menu, input) and the Settings preview (screens/eui_settings.rpy).

# KOMIC's window, in canvas pixels. The preview draws the same one.
define EUI_KOMIC_WINDOW = (620, 110)        # the glow's side and top/bottom parts (tools/build_ui_kit_assets.py)
define EUI_KOMIC_HEIGHT = 302               # the least it is tall
define EUI_KOMIC_PAD_TOP = 60
define EUI_KOMIC_PAD_BOTTOM = 78            # the quick menu's row
define EUI_KOMIC_WIDTH = 1040               # the words
define EUI_KOMIC_GAP = 16                   # name to words
define EUI_KOMIC_FAINTEST = 0.7            # the glow at 40% window opacity: 4.5:1 over white (tools/check_ui_contrast.py)
define EUI_KOMIC_QUICK = ("back", "auto", "skip", "save", "load", "quick_save", "quick_load", "menu", "settings")
define EUI_KOMIC_FONT = "DejaVuSans.ttf"
define EUI_SAY_TALLEST = 900                # neither window grows taller than this ...
define EUI_SAY_TALLEST_ASKING = 740         # ... or than this while choices need room above it
define EUI_CHOICE_TOP = 40
define EUI_CHOICE_BOTTOM = 996              # above the quick menu when there is no dialogue window
define EUI_CHOICE_CENTRE = 405

init -15 python:
    import time as _eui_time

    # ------------------------------------------------------------------ KOMIC's look

    def eui_komic_alpha(opacity):
        """The glow's strength for the Window opacity setting (0.4 to 1). At 80% (the default) and above it is the
        setting itself; below, it fades more slowly, so words stay readable on a white scene at the lowest setting."""
        return opacity if opacity >= 0.8 else EUI_KOMIC_FAINTEST + (max(0.4, opacity) - 0.4) / 0.4 * (0.8 - EUI_KOMIC_FAINTEST)

    def eui_komic_window():
        """KOMIC's window background at any size."""
        if eui_high_contrast():
            return EUI_HC_WINDOW
        side, edge = EUI_KOMIC_WINDOW
        glow = Frame(EUI_ROOT + "komic/window.png", side, edge, side, edge)
        opacity = float(pref_visual_value("pref_textbox_opacity", 0.80) or 0.0)
        return Transform(glow, alpha=eui_komic_alpha(opacity))

    def eui_komic_text(kind):
        """The look of KOMIC's "name" or "words"; the same for the real window and its Settings preview."""
        hc = eui_high_contrast()
        if kind == "name":
            return dict(font=EUI_KOMIC_FONT, size=32, xalign=0.5, text_align=0.5, xmaximum=EUI_KOMIC_WIDTH, xsize=None,
                        color=("#fffaf2" if hc else "#f5fbff"), outlines=[(2, "#000000f6" if hc else "#102f42d8", 0, 0)])
        return dict(font=EUI_KOMIC_FONT, size=24, xmaximum=EUI_KOMIC_WIDTH, xsize=None, xpos=0.5, xanchor=0.5, ypos=0, adjust_spacing=False,
                    color=pref_dialogue_text_color(), outlines=[(2, "#000000f2" if hc else "#15394fb0", 0, 0)])

    def eui_komic_choice(focus=False):
        """KOMIC's story choice: its dark pill, which grows with the words; coral and cream in focus."""
        return Frame(eui_image("komic/choice_hover" if focus else "komic/choice"), 42, 42)

    # ------------------------------------------------------------------ measuring

    _eui_heights = {}

    def eui_text_height(text, width, **look):
        """How tall `text` is in `width` pixels, at the player's text size, line spacing and font."""
        prefs = _preferences
        key = (text, width, tuple(sorted((k, str(v)) for k, v in look.items())),
               prefs.font_size, prefs.font_line_spacing, prefs.font_transform)
        rv = _eui_heights.get(key)
        if rv is None:
            if len(_eui_heights) > 300:
                _eui_heights.clear()
            rv = _eui_heights[key] = int(Text(text, substitute=False, xsize=None, xmaximum=width, **look).size(width=width)[1])
        return rv

    class EuiSayLayout(object):
        """What a line of dialogue needs. scrolls: the words don't fit the tallest window; then view is how tall their
        scrolling area is, a whole number of lines."""

        def __init__(self, who, what, asking=False):
            komic, story = pref_uses_komic_ui(), eui_story_style()
            self.plate = 0          # the Ellrijord style's name plate, and below its paper
            if story:
                portrait = pref_dialogue_speaker_portrait(who) is not None
                _start, self.width, name_width = eui_story_widths(portrait)
                words = eui_story_measures("words")
                under = 1080 - EUI_STORY_BOTTOM
                around, least = under + 2 * EUI_STORY_PAD_Y, under + EUI_STORY_LEAST
                if who:
                    self.plate = max(EUI_STORY_PLATE_LEAST, 12 + eui_text_height(str(who), name_width, style="say_label", **eui_story_measures("name")))
                    around += self.plate - EUI_STORY_PLATE_IN
                    least += self.plate - EUI_STORY_PLATE_IN
            elif komic:
                name, words = eui_komic_text("name"), eui_komic_text("words")
                for look in (name, words):
                    for k in ("xmaximum", "xsize", "xalign", "xpos", "xanchor", "ypos", "color"):
                        look.pop(k, None)
                self.width, least = EUI_KOMIC_WIDTH, EUI_KOMIC_HEIGHT
                around = EUI_KOMIC_PAD_TOP + EUI_KOMIC_PAD_BOTTOM
                if who:
                    around += eui_text_height(str(who), EUI_KOMIC_WIDTH, style="say_label", **name) + EUI_KOMIC_GAP
            else:
                words = dict(font=gui.text_font, size=gui.text_size, adjust_spacing=False)
                name = dict(font=gui.name_text_font, size=gui.name_text_size, bold=True)
                portrait = pref_dialogue_speaker_portrait(who) is not None
                self.width, least = (1000 if portrait else gui.dialogue_width), 309
                # style window's padding, then what screen say puts around the words.
                around = 25 + 70 + ((30 if portrait else 18 + 20 - 8) if who else 18 + 10 + 20 - 8)
                if who:
                    around += eui_text_height(str(who), 900 if portrait else 1300, style="say_label", **name)
            what = str(what or "")
            self.words = eui_text_height(what, self.width, style="say_dialogue", **words)
            one, two = [eui_text_height(t, self.width, style="say_dialogue", **words) for t in ("Hg", "Hg\nHg")]
            self.line = max(1, two - one)
            room = (EUI_SAY_TALLEST_ASKING if asking else EUI_SAY_TALLEST) - around
            self.scrolls = self.words > room
            self.view = max(1, (room - one) // self.line + 1) * self.line + max(0, one - self.line) if self.scrolls else self.words
            self.height = max(least, around + self.view)
            self.paper = self.height - (1080 - EUI_STORY_BOTTOM) - max(0, self.plate - EUI_STORY_PLATE_IN)
            # A page is a whole number of lines, one fewer than show, so the last line read stays in sight.
            self.page = max(self.line, (self.view // self.line - 1) * self.line)
            # Would the words run under the Auto-Forward and Skipping signs? In the Ellrijord style they would cover the paper's
            # corner, so they always go above it. In KOMIC only once large text makes the signs wide.
            self.under_signs = True if story else _preferences.font_size > 1.1 if komic else 1080 - self.height + around - 70 + self.view > 968

    def eui_sign_lift():
        """How far up the Auto-Forward and Skipping signs go from their usual place: above KOMIC's larger buttons and
        their names (or the Ellrijord style's row), and above the window when its words would run under them."""
        say = renpy.get_screen("say")
        layout = getattr(say.scope.get("say_adj"), "eui_layout", None) if say is not None else None
        usual = 66 if pref_uses_komic_ui() else 26 if eui_story_style() else 0
        return -(layout.height + 6 - 60) if layout is not None and layout.under_signs else -usual

    def eui_say_layout(who, what, adjustment):
        """The layout of the line screen say shows; its adjustment keeps it for auto-forward."""
        rv = adjustment.eui_layout = EuiSayLayout(who, what, asking=renpy.get_screen("choice") is not None)
        return rv

    # ------------------------------------------------------------------ words that scroll

    def eui_say_more(adjustment, layout):
        """True while there are words below the ones that show."""
        return layout.scrolls and adjustment.value < layout.words - layout.view - 3

    def _eui_say_scrolled(value):
        renpy.restart_interaction()

    def eui_say_adjustment():
        return ui.adjustment(changed=_eui_say_scrolled)

    class EuiSayScroll(renpy.Displayable):
        """Turns the pages of a line that scrolls. Goes last in screen say, so it sees a press before the story does."""

        def __init__(self, adjustment, layout, **properties):
            super(EuiSayScroll, self).__init__(**properties)
            self.adjustment, self.layout = adjustment, layout

        def render(self, width, height, st, at):
            return renpy.Render(0, 0)

        def move(self, by):
            """Scroll; False when it is at that end already."""
            adj = self.adjustment
            limit = adj.range or max(0, self.layout.words - self.layout.view)
            value = max(0, min(limit, adj.value + by))
            if abs(value - adj.value) < 2:
                return False
            adj.change(value)
            store._eui_page_turned.time = _eui_time.time()
            return True

        def at_end(self, focused, index):
            """True when the focus is on the first (0) or last (-1) story choice."""
            shown, buttons = renpy.get_screen("choice"), []
            if shown is not None:
                shown.visit_all(lambda d: buttons.append(d) if isinstance(d, renpy.display.behavior.Button) else None)
            return bool(buttons) and buttons[index] is focused

        def event(self, ev, x, y, st):
            hit = renpy.map_event
            down, up = hit(ev, "focus_down"), hit(ev, "focus_up")
            if not (down or up or hit(ev, "dismiss")):
                return None
            # A button, or a held scroll bar, keeps its own presses.
            focused = renpy.display.focus.get_focused()
            if focused is not None and not isinstance(focused, renpy.display.behavior.SayBehavior):
                # With choices up, their own keys come first; past the last (or first) one they scroll the question.
                if (down or up) and self.at_end(focused, 0 if up else -1) and self.move(-self.layout.line if up else self.layout.line):
                    raise renpy.IgnoreEvent()
                return None
            words = renpy.get_widget("say", "what")
            if not (down or up) and words is not None and getattr(words, "slow", False):
                return None         # still typing: the first press shows the whole line, as always
            if self.move(-self.layout.line if up else self.layout.line if down else self.layout.page):
                raise renpy.IgnoreEvent()
            return None

    import types as _eui_types
    _eui_page_turned = _eui_types.SimpleNamespace(time=0.0)

    def eui_say_afm_ready():
        """Auto-forward turns the pages of a scrolling line, with time to read each, before it moves on."""
        say = renpy.get_screen("say")
        scope = say.scope if say is not None else {}
        adj = scope.get("say_adj")
        layout = getattr(adj, "eui_layout", None)
        if layout is None or not layout.scrolls:
            return True
        letters = len(str(scope.get("what") or "")) * min(1.0, layout.view / float(max(1, layout.words)))
        reading = (config.afm_bonus + letters) / float(config.afm_characters) * _preferences.afm_time
        if _eui_time.time() - _eui_page_turned.time < reading:
            return False
        if eui_say_more(adj, layout):
            EuiSayScroll(adj, layout).move(layout.page)
            return False
        return True

    # ------------------------------------------------------------------ story choices

    def eui_choice_layout(items, text_size, least_width, most_width, pad, least_height, gap, **font):
        """Where the story choices go: (width, text width, top, tallest list, scrolls). All choices are as wide as the
        longest needs, up to most_width; the list keeps its usual centre while it fits, and never covers the question."""
        look = dict(style="choice_button_text", size=text_size, **font)
        widest = max([least_width] + [int(Text(str(i.caption), substitute=False, **look).size(width=8000)[0]) + 2 * pad + 4 for i in items])
        width = min(most_width, widest)
        total = gap * (len(items) - 1)
        for i in items:
            total += max(least_height, eui_text_height(str(i.caption), width - 2 * pad, **look) + 24)
        bottom = EUI_CHOICE_BOTTOM
        say = renpy.get_screen("say")
        if say is not None and say.scope.get("what"):
            bottom = min(bottom, 1080 - EuiSayLayout(say.scope.get("who"), say.scope.get("what"), asking=True).height - 20)
        room = bottom - EUI_CHOICE_TOP
        top = max(EUI_CHOICE_TOP, min(EUI_CHOICE_CENTRE - total // 2, bottom - total))
        return width, width - 2 * pad, top, room, total > room

init 1 python:
    # Voice lines hold auto-forward back until they end (the engine's own callback); scrolling lines until they are read.
    _eui_voice_afm = config.afm_callback

    def eui_afm_callback():
        return bool(not _eui_voice_afm or _eui_voice_afm()) and eui_say_afm_ready()
    config.afm_callback = eui_afm_callback

define eui_choice_keys = EuiScrollKeys("choice", ["choice_view"])

## The words of a line that is longer than the tallest window: `transclude` them into an area with a scroll bar.
screen eui_say_scroll(layout, adjustment):
    fixed:
        xysize (layout.width + 40, layout.view)
        # Its own area for each line, or Ren'Py would open the next long line where the last one was left.
        for line index id(adjustment) in [adjustment]:
            viewport:
                id "what_view"
                xysize (layout.width + 8, layout.view)
                yadjustment line
                mousewheel "change"
                transclude
        vbar:
            adjustment adjustment
            style "eui_vscrollbar"
            xpos layout.width + 28
            ysize layout.view

## Under them, instead of the usual arrow: there is more to read.
screen eui_say_more_note():
    hbox:
        anchor (0.5, 0.5)
        # Classic's dark band along the bottom would dim it further down.
        pos (0.5, (1044 if pref_uses_komic_ui() else 1020))
        spacing 10
        text "▼" font EUI_KOMIC_FONT size 18 color "#ffffff" yalign 0.5 yoffset eui_label_nudge(18)
        text L("say_more") style "eui_text" size 20 color "#ffffff" outlines [(2, "#000000d0", 0, 0)] yalign 0.5 yoffset eui_label_nudge(20)

################################################################################
## KOMIC's quick menu
################################################################################

## One button of KOMIC's quick menu: its own round icons, a real name, and that name shown while it has the focus.
screen eui_komic_quick_button(icon, label, action, alternate=None, selected=False):
    button:
        style "empty"
        xysize (48, 48)
        action action
        if alternate is not None:
            alternate alternate
        selected selected
        hovered SetScreenVariable("clean_quick_tab", label)
        unhovered SetScreenVariable("clean_quick_tab", None)
        alt label
        background Transform(eui_image("komic/quick_%s_%s" % (icon, "selected" if selected else "idle")), xysize=(48, 48))
        hover_background Transform(eui_image("komic/quick_%s_hover" % icon), xysize=(48, 48))
        insensitive_background Transform(eui_image("komic/quick_%s_idle" % icon), xysize=(48, 48), alpha=0.45)

screen eui_komic_quick_menu(clean_quick_tab):
    # The name goes over its own button; over the last ones it ends at the button's edge, to stay on the screen.
    $ _names = [L("qm_" + n) for n in EUI_KOMIC_QUICK]
    if clean_quick_tab in _names:
        $ _at = _names.index(clean_quick_tab)
        $ _middle = 1424 + _at * 52 + (14 if _at > 2 else 0) + (14 if _at > 6 else 0)
        frame:
            style "empty"
            anchor ((1.0 if _at > 5 else 0.5), 1.0)
            pos ((_middle + 28 if _at > 5 else _middle), 1010)
            background eui_frame("round12", tint="#0a090edd")
            padding (12, 4)
            text clean_quick_tab style "eui_text" size 20 color "#ffffff" layout "nobreak"
    hbox:
        anchor (1.0, 1.0)
        pos (1892, 1064)
        spacing 4
        use eui_komic_quick_button("back", L("qm_back"), Rollback())
        use eui_komic_quick_button("auto", L("qm_auto"), Preference("auto-forward", "toggle"), selected=preferences.afm_enable)
        use eui_komic_quick_button("skip", L("qm_skip"), Skip(), alternate=Skip(fast=True, confirm=True), selected=bool(renpy.is_skipping()))
        null width 10
        use eui_komic_quick_button("save", L("qm_save"), ShowMenu("save"))
        use eui_komic_quick_button("load", L("qm_load"), ShowMenu("load"))
        use eui_komic_quick_button("quick_save", L("qm_quick_save"), QuickSave())
        use eui_komic_quick_button("quick_load", L("qm_quick_load"), QuickLoad())
        null width 10
        use eui_komic_quick_button("menu", L("qm_menu"), ShowMenu("showmenu"))
        use eui_komic_quick_button("settings", L("qm_settings"), ShowMenu("preferences"))
