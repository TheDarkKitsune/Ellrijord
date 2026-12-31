## Ellrijord UI kit (UI Pass 2, B3): how the dialogue window and the story choices make room for their words.
##
## The words are never shrunk or cut to fit. The window grows upwards with them, and past a limit (EUI_SAY_TALLEST)
## they scroll inside it. Then the button that moves the story on first turns the page (Enter, Space, a click or the
## controller's A), Up and Down or the d-pad and the mouse wheel move a little at a time, and auto-forward turns the
## pages too, so nobody is taken past words they haven't seen. When a question over choices scrolls, Down on the last
## choice goes on into it.
##
## Used by screens.rpy (say, choice, quick_menu, input) and the Settings preview (screens/eui_settings.rpy).

define EUI_KOMIC_FONT = "DejaVuSans.ttf"    # has the arrows the text fonts lack
define EUI_SAY_TALLEST = 900                # neither window grows taller than this ...
define EUI_SAY_TALLEST_ASKING = 740         # ... or than this while choices need room above it
define EUI_CHOICE_TOP = 40
define EUI_CHOICE_BOTTOM = 905              # where the last choice ends when there is no dialogue window ...
define EUI_CHOICE_LOWEST = 985              # ... or here, above the quick menu, when they need the room

init -15 python:
    import time as _eui_time

    # ------------------------------------------------------------------ the words

    def eui_is_thought(who, what):
        """The player's own thoughts are written in brackets."""
        plain = renpy.filter_text_tags(str(what or ""), allow=[]).strip()
        return eui_is_player(who) and plain.startswith("(") and plain.endswith(")")

    def eui_words_look(who, what):
        """How the chosen style draws the words of a line; the same for the real window and its Settings preview."""
        if eui_story_style():
            return dict(eui_story_text("words"), italic=eui_is_thought(who, what))
        if pref_uses_komic_ui():
            rv = eui_komic_text("words")
        else:
            rv = eui_classic_text("words")
        rv.pop("xmaximum", None)
        if not pref_uses_komic_ui() and not who and pref_dialogue_should_center(what):
            rv.update(xpos=0.5, xanchor=0.5, text_align=0.5)
        return rv

    def eui_measures(look):
        """The parts of a look that decide how much room the words take."""
        return dict((k, v) for k, v in look.items() if k in ("font", "instance", "size", "line_spacing", "adjust_spacing", "italic", "outlines"))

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
            name_height = lambda look, width, caps=False: eui_text_height(eui_caps(who) if caps else str(who), width, style="say_label", **eui_measures(look))
            words = eui_measures(eui_words_look(who, what))
            self.bar = 28           # from the words to their scroll bar
            self.plate = 0          # the Ellrijord style's name plate, and below its paper
            if story:
                portrait = eui_story_portrait(who) is not None
                _start, self.width, name_width = eui_story_widths(portrait)
                if portrait and pref_dialogue_portrait_position() == "right":
                    self.bar = 12
                under = 1080 - EUI_STORY_BOTTOM
                around, least = under + EUI_STORY_PAD_BOTTOM + (EUI_STORY_PAD_TOP if who else EUI_STORY_PAD_NARRATION), under + EUI_STORY_LEAST
                if who:
                    self.plate = max(EUI_STORY_PLATE_LEAST, 12 + name_height(eui_story_text("name"), name_width))
                    around += self.plate - EUI_STORY_PLATE_IN
                    least += self.plate - EUI_STORY_PLATE_IN
            elif komic:
                self.width, least = EUI_KOMIC_WIDTH, EUI_KOMIC_HEIGHT
                around = EUI_KOMIC_PAD_TOP + EUI_KOMIC_PAD_BOTTOM
                if who:
                    around += name_height(eui_komic_text("name"), EUI_KOMIC_WIDTH, True) + EUI_KOMIC_GAP
            else:
                self.width, least = EUI_CLASSIC_WIDTH, EUI_CLASSIC_HEIGHT
                around = EUI_CLASSIC_BOTTOM + EUI_CLASSIC_WORDS_TOP
                if who:
                    around = EUI_CLASSIC_BOTTOM + EUI_CLASSIC_NAME_TOP + EUI_CLASSIC_GAP + name_height(eui_classic_text("name", who), EUI_CLASSIC_WIDTH - 104, True)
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

    def eui_sign_lift():
        """How far up the Auto-Forward and Skipping signs go from their usual place: above the dialogue window, or above the
        quick menu when there is none."""
        say = renpy.get_screen("say")
        layout = getattr(say.scope.get("say_adj"), "eui_layout", None) if say is not None else None
        return -(layout.height + 6 - 60) if layout is not None else -66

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

    def eui_choice_look():
        """How the chosen dialogue style draws the story choices."""
        hc = eui_high_contrast()

        def art(name, sign=None, color=None, at=48):
            layers = [name] + ([Transform(eui_sign(sign, 40 if sign == "diamond" else 34, color), xpos=at, xanchor=0.5, yalign=0.5)] if sign else [])
            return eui_focus_layers(*layers)
        plain = lambda image: EuiOutset(Frame(eui_image(image), 48, 48), 8)
        if eui_story_style():
            return dict(idle=art(eui_story_choice(), "diamond", EUI_HC_SOFT if hc else "#c9a9bb"), hover=art(eui_story_choice(True), "diamond", EUI_WHITE if hc else "#a33f62"),
                        color=eui_color(EUI_TEXT), hover_color=(EUI_WHITE if hc else EUI_ROSE_DEEP), caps=False,
                        font=dict(font=EUI_FONT_SANS, instance="bold"), size=32, least=836, most=1200, pad=84, height=96, gap=21)
        komic = pref_uses_komic_ui()
        sign, pink = "ring" if komic else "diamond", "#ffffff" if hc else EUI_NAME_PINK
        # High contrast: dark choices with a cream edge; the focused one is rose with a thick gold edge.
        idle = eui_hc_frame("game_choice") if hc else plain("komic/choice") if komic else EuiOutset(Frame(eui_image("classic/choice"), 24, 24), 8)
        hover = eui_hc_frame("game_choice_hover") if hc else plain("komic/choice_hover") if komic else EuiOutset(Frame(eui_image("classic/choice_hover"), 24, 24), 8)
        rv = dict(idle=art(idle), hover=art(hover, sign, pink), color="#fffaf4", hover_color="#ffffff", caps=not komic)
        if komic:
            rv.update(font=dict(font=EUI_FONT_SANS, instance="bold"), size=31, least=876, most=1200, pad=84, height=86, gap=21)
        else:
            rv.update(font=dict(font=EUI_FONT_SERIF, instance="bold"), size=34, least=1190, most=1190, pad=84, height=92, gap=23)
        return rv

    def eui_choice_words(caption, look):
        caption = renpy.substitute(str(caption))
        return eui_caps(caption) if look["caps"] else caption

    def eui_choice_layout(captions, look):
        """Where the story choices go: (width, text width, top, tallest list, scrolls). All choices are as wide as the
        longest needs, up to the style's limit; the list ends at the same height while it fits, and never covers the
        question."""
        pad = look["pad"]
        font = dict(style="choice_button_text", size=look["size"], **look["font"])
        widest = max([look["least"]] + [int(Text(c, substitute=False, **font).size(width=8000)[0]) + 2 * pad + 4 for c in captions])
        width = min(look["most"], widest)
        total = look["gap"] * (len(captions) - 1)
        for c in captions:
            total += max(look["height"], eui_text_height(c, width - 2 * pad, **font) + 24)
        bottom = EUI_CHOICE_BOTTOM if total <= EUI_CHOICE_BOTTOM - EUI_CHOICE_TOP else EUI_CHOICE_LOWEST
        say = renpy.get_screen("say")
        if say is not None and say.scope.get("what"):
            layout = EuiSayLayout(say.scope.get("who"), say.scope.get("what"), asking=True)
            top = layout.height
            if eui_story_style() and width > 900 and eui_story_portrait(say.scope.get("who")) is not None:
                # Wide choices stay above the hair and ears that stand out of the paper.
                top = max(top, 1080 - EUI_STORY_BOTTOM + EUI_STORY_PORTRAIT_IN[1] + EUI_STORY_PORTRAIT[1] - 20)
            bottom = min(bottom, 1080 - top - 20)
        room = bottom - EUI_CHOICE_TOP
        return width, width - 2 * pad, max(EUI_CHOICE_TOP, bottom - total), room, total > room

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
            id "what_bar"
            adjustment adjustment
            style "eui_vscrollbar"
            xpos layout.width + layout.bar
            ysize layout.view

## The words of a line, in the window of any style (transcluded there).
screen eui_say_words(who, what, layout, adjustment):
    if layout.scrolls:
        use eui_say_scroll(layout, adjustment):
            text what id "what" xmaximum layout.width properties eui_words_look(who, what)
    else:
        text what id "what" xmaximum layout.width properties eui_words_look(who, what)
