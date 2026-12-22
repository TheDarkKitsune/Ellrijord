"""UI Pass 2 B3 checks and screenshots: the dialogue window, story choices and quick menu, in KOMIC, Classic and Ellrijord.

    python -B tools/test_ui_b3.py --sdk ../renpy-8.5.1-sdk --output output/ui-pass2/b3              every part
    python -B tools/test_ui_b3.py --sdk ... --output ... --part story --part choices                only these
    python -B tools/test_ui_b3.py --list

Each part is one short run of the real game in an isolated copy (scripts, saves and persistent data are temporary; the
project, real saves and preferences are never touched), one after another, never two games at once. The helpers and the
launcher are those of tools/test_ui_b2.py. report.json has every part's checks and measurements.

    story       plays real Day 1 scenes and menus in every style: what is on the screen, where, and only one quick menu
    stress:<style>      dialogue of every length, with and without names, at every text size, spacing and font, over
                bright, dark and busy scenes, in high contrast and at 1280x720
    paging:<style>      a line too long for the screen, read to its end with the keyboard, a controller's events, the mouse and
                auto-forward; a long choice list walked and chosen from with keys and controller events
    quick:<style>       every quick-menu button in a running story, hiding the interface, and changing the style and text
                size in Settings in the middle of a line, then going back to the story
    choices:<style>     short, long, seven and twelve choices, with and without a question, in the same states
"""
import argparse
import json
import os
from pathlib import Path
import shutil
import tempfile
import time

from test_day2_exploration import snapshot
from test_ui_b2 import HARNESS as B2_HARNESS, check_size
from test_ui_pass2 import ROOT, failure_details, patch_start, run_game, run_hidden

PARTS = ['story'] + [part + ':' + style for part in ('stress', 'choices', 'paging', 'quick') for style in ('komic', 'classic', 'ellrijord')]

HARNESS = B2_HARNESS + r'''
init 999 python:
    import types as eb3_types
    # A plain namespace: rollback, saving and loading never touch the test's own state.
    eb3 = eb3_types.SimpleNamespace(run=None, until=0, goto=None, name='')
    config.always_shown_screens.append('eb3_driver')
    config.has_autosave = False

    def eb3_step():
        import time
        if eb3.run is None or time.time() < eb3.until:
            return None
        try:
            wait = next(eb3.run)
        except StopIteration:
            eb3.run, wait = None, 0
        eb3.until = time.time() + (0.12 if wait is None else wait)
        if eb3.goto:
            # Raised here, not in the generator, which would end with it.
            label, eb3.goto = eb3.goto, None
            renpy.jump(label)
        return None

    def eb3_start(gen):
        """Drive the running game with a generator of steps; each yields how long to wait after it."""
        eb3.run, eb3.until = gen, 0

    # ------------------------------------------------------------ what is on the screen, and where

    def eb3_rects(widget, root=None, at=(0, 0)):
        """Where a displayable was drawn: [(x, y, w, h)] on the 1920 x 1080 canvas, from the last frame's own tree
        (or in `root`, another render, placed at `at`)."""
        found = []
        def visit(r, x, y, depth):
            if depth > 80:
                return
            if any(d is widget for d in (getattr(r, 'render_of', None) or ())):
                found.append((int(round(x)), int(round(y)), int(round(r.width)), int(round(r.height))))
                return
            for child, cx, cy, _f, _m in r.children:
                if hasattr(child, 'children'):
                    visit(child, x + cx, y + cy, depth + 1)
        root = root or renpy.display.interface.surftree
        if root is not None:
            visit(root, at[0], at[1], 0)
        return found

    def eb3_rect(widget):
        rects = eb3_rects(widget) if widget is not None else []
        return rects[0] if rects else None

    def eb3_buttons(*screens):
        """[(screen, name, action, (x, y, w, h))] of the buttons a player can use now (of these screens)."""
        rv = []
        for f in renpy.display.focus.focus_list:
            if f.x is None or f.x is False or not isinstance(f.widget, renpy.display.behavior.Button):
                continue
            name = getattr(getattr(f.screen, 'screen_name', None), '__getitem__', lambda i: '?')(0)
            if not screens or name in screens:
                rv.append((name, eb2_name(f.widget), eb2_describe(f.widget.action), (int(f.x), int(f.y), int(f.w), int(f.h))))
        return rv

    def eb3_overlap(a, b):
        return min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0]) > 0 and min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1]) > 0

    def eb3_quick():
        """Every quick-menu button on the screen, whichever screen draws it (the bag in the corner is not one)."""
        return [b for b in eb3_buttons('say', 'quick_menu') if b[3][1] > 540]

    def eb3_check_layout(where, name_too=True):
        """Words inside the window and the screen, clear of the quick menu; one quick menu, its buttons apart."""
        window, who, what = [eb3_rect(renpy.get_widget('say', i)) for i in ('window', 'who', 'what')]
        quick = eb3_quick()
        eb2_log('layout %s: window %s who %s what %s' % (where, window, who, what))
        problems = []
        if what is None or window is None:
            problems.append('no dialogue on the screen')
        else:
            view = eb3_rect(renpy.get_widget('say', 'what_view')) or what
            seen = (what[0], max(what[1], view[1]), what[2], min(what[1] + what[3], view[1] + view[3]) - max(what[1], view[1]))
            if seen[1] < 24 or seen[1] + seen[3] > 1056 or seen[0] < 40 or seen[0] + seen[2] > 1880:
                problems.append('words at %s leave the screen' % (seen,))
            if seen[1] < window[1] or seen[1] + seen[3] > window[1] + window[3]:
                problems.append('words at %s leave the window at %s' % (seen, window))
            if who and (who[1] < max(8, window[1]) or who[1] + who[3] > seen[1] + 6):
                problems.append('name at %s, words at %s' % (who, seen))
            hit = [b[1] for b in quick if eb3_overlap(b[3], seen)]
            if hit:
                problems.append('words at %s run under %s' % (seen, hit))
            vp = renpy.get_widget('say', 'what_view')
            hidden = what[3] - view[3]
            if hidden > 2 and not (vp is not None and vp.yadjustment.range >= hidden - 2):
                problems.append('%d px of words can\'t be reached' % hidden)
        eb2_check('%s: words inside the window, off the edges, clear of the quick menu' % where, not problems, problems)
        # The Auto-Forward sign, when it is up, covers neither the words nor the quick menu.
        sign = renpy.get_screen('auto_indicator')
        if sign is not None and what is not None:
            box = eb3_rect(renpy.get_widget('auto_indicator', 'auto_sign'))
            hit = [n for n, r in [('the words', seen)] + [(b[1], b[3]) for b in quick] if box and eb3_overlap(box, r)]
            eb2_check('%s: the Auto-Forward sign is clear of the words and buttons' % where, bool(box) and not hit, (box, seen, hit))
        clash = [(a[1], b[1]) for i, a in enumerate(quick) for b in quick[i + 1:] if eb3_overlap(a[3], b[3])]
        eb2_check('%s: one quick menu, no buttons on top of each other' % where, len(set(b[0] for b in quick)) == 1 and not clash,
                  dict(screens=sorted(set(b[0] for b in quick)), overlapping=clash, buttons=[(b[0], b[1], b[3]) for b in quick] if clash else len(quick)))

    def eb3_say_showing():
        return renpy.get_screen('say') is not None

    def eb3_wait_for(screen, limit=8.0):
        import time
        end = time.time() + limit
        while renpy.get_screen(screen) is None:
            if time.time() > end:
                eb2_check('%s: %s appears' % (eb3.name, screen), False)
                return
            yield 0.05
        yield 0.45

    # ------------------------------------------------------------ parts

    def eb3_story(style):
        eb3.name = eb2_current[0] = 'story ' + style
        for scene_name in ('dresser', 'breakfast'):
            yield from eb3_wait_for('say')
            eb2_take('story-%s-%s-dialogue' % (style, scene_name))
            eb3_check_layout('%s, %s, first line' % (style, scene_name))
            yield 0.1
            # The game's own skip to the next choice.
            _preferences.skip_unseen = True
            renpy.run(Skip(fast=True, confirm=False))
            yield 0.1
            yield from eb3_wait_for('choice')
            eb2_take('story-%s-%s-choices' % (style, scene_name))
            quick, choices = eb3_quick(), eb3_buttons('choice')
            eb2_check('%s, %s: the choices are clear of the quick menu' % (style, scene_name),
                      choices and not [c for c in choices for q in quick if eb3_overlap(c[3], q[3])], (choices, quick))
            yield 0.1
            eb3.goto = 'day1_living_room' if scene_name == 'dresser' else '_eb3_story_next'
            yield 0.3

screen eb3_driver():
    zorder 2000
    timer 0.03 repeat True action Function(eb3_step)

label _eb2_part_story:
    python:
        store.main_menu = False
        store.suppress_overlay = False
        store.eb3_styles = ['komic', 'classic', 'ellrijord']
label _eb3_story_next:
    if not eb3_styles:
        jump _eb2_done
    python:
        store.eb3_style = eb3_styles.pop(0)
        persistent.pref_dialogue_window_style = eb3_style
        store.bedroom_clothes_taken = False
        eb3_start(eb3_story(eb3_style))
    jump day1_dresser


# ---------------------------------------------------------------------------- long words, long names, every size

init 999 python:
    EB3_LINES = {
        'short': "Hm.",
        'line': "This is your dialogue window.",
        # The longest line in the story now.
        'story': "So we sat beneath the night sky with the empty candles, the half-eaten cake, and the kind of silence that felt like it already knew every word we could have said.",
        'long': "I had always imagined that the road back to Ellrijord would be marked by something grand, like a gate of light or a song everyone could hear. Instead there was only the smell of rain on warm stone, my sister's hand in mine, and a small door that opened as if it had been waiting for us to finish growing up first.",
    }
    EB3_LINES['verylong'] = EB3_LINES['long'] + ' ' + EB3_LINES['story'] + ' ' + EB3_LINES['long'].replace('I had', 'She had').replace('mine', 'hers')
    EB3_LINES['extreme'] = ' '.join([EB3_LINES['verylong']] * 3) + ' And that was the last word of it.'
    EB3_LONG_NAME = 'Headmistress Alexandrina Wilhelmina Kuzunoha-Hohenstaufen of the Northern Lantern Academy'
    EB3_BACKS = {'bright': Solid('#fbf7ee'), 'dark': Solid('#07060c'), 'busy': Image('eb3_busy.png')}
    store.eb3_talker = Character('eb3_name', dynamic=True)
    EB3_CHOICES = {
        'short': ['Follow the melody', 'Wait and listen a little longer', 'Go back to the house'],
        'long': ['Hold her hand and stay with her in the silence, even if the lanterns go out one by one.',
                 'Tell her everything Hana said about the night the gate closed, including the part about our names.',
                 'Say nothing.'],
        'seven': ['Ask about Aria', 'Ask about Poko', 'Ask about Mimi', 'Ask Hana what she remembers about the road to Midgard',
                  'Ask why the picture frames were hidden', 'Look out of the window', 'Leave the table'],
        'twelve': ['Lantern %d: %s' % (i + 1, w) for i, w in enumerate(['gold', 'rose', 'mint', 'sky', 'plum', 'pearl', 'amber', 'a colour I have no word for, though I am sure I have seen it before',
                                                                        'silver', 'coral', 'jade', 'the one that never went out'])],
    }

image eb3_scene = im.Scale("scenes/Hallway.png", 1920, 1080)
image eb3_food = im.Scale("scenes/food.png", 1920, 1080)
default eb3_name = 'Tsuki'

init 999 python:
    EB3_NAMES = {'none': None, 'name': 'Tsuki', 'longname': EB3_LONG_NAME}
    EB3_SIZES = {'100': (1.0, 1.0), '125': (1.25, 1.0), '150': (1.5, 1.0), 'sp150': (1.0, 1.5), 'max': (1.5, 1.5)}

    def eb3_say(line, name='name', back='scene', wait=0.35):
        """Show a line of dialogue the way the script does, over a background."""
        eb3.line, eb3.who, eb3.back, eb3.items = EB3_LINES.get(line, line), EB3_NAMES.get(name, name), back, None
        eb3.goto = '_eb3_talk'
        return wait

    def eb3_menu(items, caption=None, back='scene', wait=0.45, who=None):
        eb3.items, eb3.line, eb3.who, eb3.back = EB3_CHOICES.get(items, items), caption, who, back
        eb3.goto = '_eb3_talk'
        return wait

    def eb3_look(size='100', style=None, hc=None, font=None):
        eb2_text(*(EB3_SIZES[size] + (font,)))
        if style:
            persistent.pref_dialogue_window_style = style
        if hc is not None:
            pref_set_custom_high_contrast(hc)

    # One check for each group of states; the failures say which state.
    class Eb3Group(object):
        def __init__(self, name):
            self.name, self.bad, self.count = name, [], 0
        def add(self, where):
            self.count += 1
            before = len(eb2_checks)
            eb3_check_layout(where)
            mine = eb2_checks[before:]
            del eb2_checks[before:]
            self.bad += ['%s: %s' % (c['name'], c['detail']) for c in mine if not c['ok']]
        def report(self):
            eb2_check('%s (%d states)' % (self.name, self.count), not self.bad, eb2_json.dumps(self.bad)[:6000])

    def eb3_stress(style):
        _preferences.text_cps = 0
        for size in ('100', '125', '150', 'sp150', 'max'):
            group = Eb3Group('%s, text %s: every length with every kind of name stays readable' % (style, size))
            eb3_look(size, style, False)
            for line in ('short', 'story', 'long', 'verylong', 'extreme'):
                for name in ('none', 'name', 'longname'):
                    eb2_current[0] = '%s %s %s %s' % (style, size, line, name)
                    yield eb3_say(line, name)
                    group.add('%s-%s-%s' % (size, line, name))
                    if (size, name) in (('100', 'name'), ('max', 'name')) or (size == 'max' and line == 'story') or (size == '100' and line == 'story'):
                        eb2_take('say-%s-%s-%s-%s' % (style, size, line, name))
            group.report()
        for font in ('dejavusans', 'opendyslexic', 'cinzel', 'water_lemon'):
            group = Eb3Group('%s, font %s: long lines stay readable' % (style, font))
            for size in ('100', 'max'):
                eb3_look(size, style, False, font)
                for line in ('story', 'verylong'):
                    yield eb3_say(line, 'name')
                    group.add('%s-%s-%s' % (font, size, line))
                    if line == 'story':
                        eb2_take('say-%s-%s-%s-%s' % (style, font, size, line))
            group.report()
        for hc in (False, True):
            group = Eb3Group('%s%s: bright, dark and busy scenes' % (style, ', high contrast' if hc else ''))
            for back in ('bright', 'dark', 'busy', 'food'):
                eb3_look('100', style, hc)
                yield eb3_say('long', 'name', back)
                group.add(back)
                eb2_take('say-%s%s-on-%s' % (style, '-high-contrast' if hc else '', back))
            eb3_look('max', style, hc)
            yield eb3_say('long', 'name', 'food')
            group.add('max on food')
            eb2_take('say-%s%s-max-on-food' % (style, '-high-contrast' if hc else ''))
            group.report()
        renpy.set_physical_size((1280, 720))
        yield 0.5
        group = Eb3Group('%s at 1280x720' % style)
        for size in ('100', 'max'):
            eb3_look(size, style, False)
            for line in ('story', 'long'):
                yield eb3_say(line, 'name', 'food')
                group.add('%s-%s' % (size, line))
                eb2_take('say-%s-%s-%s-720p' % (style, size, line))
        group.report()
        renpy.set_physical_size((1920, 1080))
        yield 0.3
        eb3.goto = '_eb2_done'
        yield 1

    def eb3_check_choices(where, count, style):
        shown = renpy.get_screen('choice')
        found = []
        shown.visit_all(lambda d: found.append(d) if isinstance(d, renpy.display.behavior.Button) else None)
        problems = [] if len(found) == count else ['%d of %d choices made' % (len(found), count)]
        view = eb3_rect(renpy.get_widget('choice', 'choice_view'))
        vp = renpy.get_widget('choice', 'choice_view')
        top, bottom = (view[1], view[1] + view[3]) if view else (0, 1080)
        rects = []
        # A scrolling list draws only what shows, so its choices are measured in its whole content.
        content, start = None, (0, 0)
        if vp is not None:
            content = renpy.display.render.render(vp.child, vp.width, vp.height, 0, 0)
            start = (view[0], view[1] - int(vp.yadjustment.value))
            last = [eb3_rects(found[-1], content, start)[0]][0]
            if last[1] + last[3] - bottom > vp.yadjustment.range + 2:
                problems.append('the last choice can\'t be scrolled into view: %s' % (last,))
        for b in found:
            rects += eb3_rects(b, content, start)
        if vp is None and rects and (min(r[1] for r in rects) < 8 or max(r[1] + r[3] for r in rects) > 1072):
            problems.append('choices leave the screen: %s' % rects)
        if vp is not None and (view[1] < 24 or bottom > 1056):
            problems.append('the choice list leaves the screen: %s' % (view,))
        ordered = sorted(rects, key=lambda r: r[1])
        if [1 for a, b in zip(ordered, ordered[1:]) if a[1] + a[3] > b[1]]:
            problems.append('choices overlap: %s' % ordered)
        if len(set((r[0], r[2]) for r in rects)) > 1:
            problems.append('choices have different places or widths: %s' % rects)
        for b in found:
            box = (eb3_rects(b, content, start) or [None])[0]
            words = []
            b.visit_all(lambda d: words.append(d) if isinstance(d, renpy.text.text.Text) else None)
            for t in words:
                r = (eb3_rects(t, content, start) or [None])[0]
                if r:
                    # Line spacing adds empty room under the last line; the letters end above it.
                    r = (r[0], r[1], r[2], r[3] - 2 * eui_label_nudge(gui.choice_button_text_size if style == 'classic' else 29))
                if box and r and (r[1] < box[1] + 8 or r[1] + r[3] > box[1] + box[3] - 8 or r[0] < box[0] + 12 or r[0] + r[2] > box[0] + box[2] - 12):
                    problems.append('words at %s reach the edge of their choice at %s' % (r, box))
                # The coloured shape must be as tall as the choice, not only the clickable area.
        seen = [(r[0], max(r[1], top), r[2], min(r[1] + r[3], bottom) - max(r[1], top)) for r in rects]
        for q in eb3_quick():
            if [1 for r in seen if r[3] > 0 and eb3_overlap(r, q[3])]:
                problems.append('choices run under %s' % q[1])
        window = eb3_rect(renpy.get_widget('say', 'window')) if eb3_say_showing() else None
        words = eb3_rect(renpy.get_widget('say', 'what')) if eb3_say_showing() else None
        if words and [1 for r in seen if r[3] > 0 and eb3_overlap(r, words)]:
            problems.append('choices run over the question at %s (window %s): %s' % (words, window, seen))
        eb2_log('choices %s: %s question %s' % (where, rects, words))
        return ['%s: %s' % (where, p) for p in problems]

    def eb3_choices(style):
        for size in ('100', '125', '150', 'sp150', 'max'):
            bad = []
            for hc in (False, True):
                eb3_look(size, style, hc)
                for items in ('short', 'long', 'seven', 'twelve'):
                    name = 'choice-%s%s-%s-%s' % (style, '-high-contrast' if hc else '', size, items)
                    eb2_current[0] = name
                    yield eb3_menu(items)
                    bad += eb3_check_choices(name, len(EB3_CHOICES[items]), style)
                    if size in ('100', 'max'):
                        eb2_take(name)
                if size in ('125', '150', 'max') and not hc:
                    yield eb3_menu('long', back='bright')
                    eb2_focus_named('Tell')
                    yield 0.3
                    eb2_take('choice-%s-%s-long-on-bright' % (style, size))
            for items, caption in (('short', "How should I answer?"), ('long', EB3_LINES['story'])):
                eb3_look(size, style, False)
                yield eb3_menu(items, caption, who='Tsuki')
                name = 'choice-%s-%s-%s-question' % (style, size, items)
                bad += eb3_check_choices(name, 3, style)
                if size in ('100', 'max'):
                    eb2_take(name)
            eb2_check('%s, text %s: short, long and many choices fit, apart, inside their shapes' % (style, size), not bad, eb2_json.dumps(bad)[:6000])
        for font in ('dejavusans', 'opendyslexic', 'cinzel', 'water_lemon'):
            bad = []
            for size in ('100', 'max'):
                eb3_look(size, style, False, font)
                yield eb3_menu('long')
                name = 'choice-%s-%s-%s-long' % (style, font, size)
                bad += eb3_check_choices(name, len(EB3_CHOICES['long']), style)
                eb2_take(name)
                # Over a bright scene, for check_ui_contrast.py: long choices, one in focus.
                yield eb3_menu('long', back='bright')
                eb2_focus_named('Tell')
                yield 0.3
                eb2_take(name + '-on-bright')
            eb2_check('%s, font %s: long choices fit inside their shapes' % (style, font), not bad, bad)
        for hc in (False, True):
            eb3_look('100', style, hc)
            for back in ('bright', 'dark', 'busy', 'food'):
                yield eb3_menu('short', back=back)
                eb2_focus_named('Wait')
                yield 0.3
                eb2_take('choice-%s%s-on-%s' % (style, '-high-contrast' if hc else '', back))
                yield eb3_menu('long', back=back)
                eb2_focus_named('Tell')
                yield 0.3
                eb2_take('choice-%s%s-long-on-%s' % (style, '-high-contrast' if hc else '', back))
        renpy.set_physical_size((1280, 720))
        yield 0.5
        bad = []
        for size in ('100', 'max'):
            eb3_look(size, style, False)
            for items in ('short', 'long', 'seven'):
                yield eb3_menu(items, back='food')
                name = 'choice-%s-%s-%s-720p' % (style, size, items)
                bad += eb3_check_choices(name, len(EB3_CHOICES[items]), style)
                eb2_take(name)
        eb2_check('%s: choices at 1280x720' % style, not bad, bad)
        renpy.set_physical_size((1920, 1080))
        yield 0.3
        eb3.goto = '_eb2_done'
        yield 1

label _eb3_talk:
    python:
        renpy.scene()
        renpy.show('eb3_back', what=EB3_BACKS.get(eb3.back) or renpy.displayable('eb3_' + eb3.back))
        store.eb3_name = eb3.who
    if eb3.items:
        python:
            if eb3.line:
                (eb3_talker if eb3.who else narrator)(eb3.line, interact=False)
            eb3.picked = renpy.display_menu([(t, i) for i, t in enumerate(eb3.items)])
    else:
        $ (eb3_talker if eb3.who else narrator)(eb3.line)
        $ eb3.advanced = getattr(eb3, 'advanced', 0) + 1
    jump _eb3_talk

label _eb2_part_stress:
    python:
        store.main_menu = False
        eb3_start(eb3_stress(eb2_part.split(':')[1]))
        eb3.line, eb3.who, eb3.back, eb3.items = '...', None, 'scene', None
    jump _eb3_talk

label _eb2_part_choices:
    python:
        store.main_menu = False
        eb3_start(eb3_choices(eb2_part.split(':')[1]))
        eb3.line, eb3.who, eb3.back, eb3.items = '...', None, 'scene', None
    jump _eb3_talk

# ---------------------------------------------------------------------------- playing: pages, quick menu, Settings

init 999 python:
    def eb3_mouse(kind, x, y, button=1):
        import pygame_sdl2 as pygame
        w, h = renpy.get_physical_size()
        pos = (int(x * w / 1920.0), int(y * h / 1080.0))
        if kind == 'move':
            pygame.event.post(pygame.event.Event(pygame.MOUSEMOTION, pos=pos, rel=(1, 1), buttons=(0, 0, 0)))
        else:
            pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN if kind == 'down' else pygame.MOUSEBUTTONUP, pos=pos, button=button))

    def eb3_click(x, y):
        for kind in ('move', 'down', 'up'):
            eb3_mouse(kind, x, y)
            yield 0.12

    def eb3_adj():
        return renpy.get_screen('say').scope['say_adj']

    def eb3_press(way):
        import pygame_sdl2 as pygame
        if way == 'keyboard':
            eb2_post_key(pygame.K_RETURN)
        elif way == 'controller':
            eb2_pad('pad_a_press')
        else:
            yield from eb3_click(960, 200)
        yield 0.3

    def eb3_focused():
        d = renpy.display.focus.get_focused()
        return d if isinstance(d, renpy.display.behavior.Button) else None

    def eb3_paging(style):
        import time
        _preferences.text_cps = 0
        eb3_look('max', style, False)
        eb3.advanced = 0
        for way in ('keyboard', 'controller', 'mouse'):
            yield eb3_say('extreme', 'name', wait=0.7)
            adj, start = eb3_adj(), eb3.advanced
            view, line = adj.eui_layout.view, adj.eui_layout.line
            seen = [adj.value]
            eb2_check('%s, %s: a long line opens at its beginning' % (style, way), adj.value == 0, adj.value)
            for _i in range(60):
                yield from eb3_press(way)
                if eb3.advanced != start:
                    break
                seen.append(eb3_adj().value)
                if way == 'keyboard' and len(seen) == 3:
                    eb2_take('paging-%s-middle' % style)
            steps = [b - a for a, b in zip(seen, seen[1:])]
            eb2_check('%s, %s: pages turn by whole lines' % (style, way), not [n for n in steps[:-1] if n % line], (steps, line))
            eb2_check('%s, %s: every page is shown before the story moves on' % (style, way),
                      eb3.advanced == start + 1 and len(seen) > 2 and min(steps) > 0 and max(steps) <= view - line + 1
                      and seen[-1] >= adj.eui_layout.words - view - 3, dict(pages=seen, view=view, words=adj.eui_layout.words, advanced=eb3.advanced - start))

        yield eb3_say('extreme', 'name', wait=0.7)
        adj = eb3_adj()
        what = renpy.get_widget('say', 'what')
        eb2_check('%s: reading aloud gets every word of a line that scrolls' % style, 'And that was the last word of it' in str(what._tts_all(False)))
        note = []
        renpy.get_screen('say').visit_all(lambda d: note.append(''.join(str(t) for t in d.text)) if isinstance(d, renpy.text.text.Text) else None)
        eb2_check('%s: a note says there is more below' % style, L('say_more') in note, [n[:40] for n in note])
        line = adj.eui_layout.line
        for way, down, up in (('arrow keys', lambda: renpy.queue_event('focus_down'), lambda: renpy.queue_event('focus_up')),
                              ('d-pad', lambda: eb2_pad('pad_dpdown_press'), lambda: eb2_pad('pad_dpup_press')),
                              ('mouse wheel', lambda: eb3_mouse('down', 900, 600, 5), lambda: eb3_mouse('down', 900, 600, 4))):
            if way == 'mouse wheel':
                eb3_mouse('move', 900, 600)
                yield 0.1
            values = [eb3_adj().value]
            for step in (down, down, up):
                step()
                yield 0.2
                values.append(eb3_adj().value)
            eb2_check('%s: %s scroll down and up' % (style, way), values[0] < values[1] < values[2] and values[3] < values[2], values)
        adj = eb3_adj()
        adj.change(adj.range)
        yield 0.3
        eb2_take('paging-%s-end' % style)
        note[:] = []
        renpy.get_screen('say').visit_all(lambda d: note.append(''.join(str(t) for t in d.text)) if isinstance(d, renpy.text.text.Text) else None)
        eb2_check('%s: the note goes at the end' % style, L('say_more') not in note)
        renpy.queue_event('focus_down')
        yield 0.3
        eb2_check('%s: past the end, down moves on to the quick menu' % style, eb3_focused() is not None, (type(renpy.display.focus.get_focused()).__name__, eb3_adj().value, eb3_adj().range, eb3_adj().eui_layout.words, eb3_adj().eui_layout.view))

        _preferences.text_cps = 60
        yield eb3_say('verylong', 'name', wait=0.6)
        start = eb3.advanced
        what = renpy.get_widget('say', 'what')
        typing = what.slow
        yield from eb3_press('keyboard')
        shown = (renpy.get_widget('say', 'what').slow, eb3_adj().value, eb3.advanced - start)
        yield from eb3_press('keyboard')
        eb2_check('%s: while a line types, the first press shows it all and the next turns the page' % style,
                  typing and shown == (False, 0, 0) and eb3_adj().value > 0 and eb3.advanced == start, (typing, shown, eb3_adj().value, eb3.advanced - start))
        _preferences.text_cps = 0

        _preferences.afm_time, _preferences.afm_enable = 0.7, True
        yield eb3_say('verylong', 'name', wait=0.05)
        start, turns, began = eb3.advanced, [], time.time()
        while eb3.advanced == start and time.time() < began + 15:
            value = eb3_adj().value
            if not turns or turns[-1][1] != value:
                turns.append((round(time.time() - began, 2), value))
            yield 0.05
        took = time.time() - began
        _preferences.afm_enable, _preferences.afm_time = False, 15
        limit = [t for t in turns][-1][1]
        eb2_check('%s: auto-forward turns the pages, then moves on' % style, eb3.advanced == start + 1 and len(turns) > 1 and
                  took - turns[-1][0] > 0.6, (turns, round(took, 2)))

        # The Auto-Forward sign keeps clear of the words, whatever their length and size.
        _preferences.afm_time, _preferences.afm_enable = 40, True
        for size in ('100', 'max'):
            eb3_look(size, None, None)
            for line in ('line', 'story', 'verylong'):
                yield eb3_say(line, 'name', wait=0.6)
                eb3_check_layout('%s, auto-forward on, %s, text %s' % (style, line, size))
                eb2_take('auto-%s-%s-%s' % (style, size, line))
        _preferences.afm_enable, _preferences.afm_time = False, 15

        # A long list of choices, with a question under it.
        for way in ('keyboard', 'controller'):
            # A line in between, as in the story: the same menu straight after itself would keep the old focus.
            yield eb3_say('short', 'name')
            eb3.picked = None
            yield eb3_menu('twelve', 'Which lantern?', who='Tsuki', wait=0.7)
            top = renpy.get_widget('choice', 'choice_view').yadjustment.value
            eb2_check('%s, %s: a long list opens at its top' % (style, way), top == 0, top)
            names, hidden, trace = [], [], []
            for _i in range(16):
                (renpy.queue_event if way == 'keyboard' else eb2_pad)('focus_down' if way == 'keyboard' else 'pad_dpdown_press')
                yield 0.2
                now = eb3_focused()
                name = eb2_name(now) if now is not None else None
                trace.append(name or type(renpy.display.focus.get_focused()).__name__)
                if name and name.startswith('Lantern') and name not in names:
                    names.append(name)
                    view, box = eb3_rect(renpy.get_widget('choice', 'choice_view')), eb3_rect(now)
                    if box is None or box[1] < view[1] or box[1] + box[3] > view[1] + view[3]:
                        hidden.append((name, box, view))
                if name and name.startswith('Lantern 12'):
                    break
            eb2_check('%s: %s reaches all twelve choices, each in full view' % (style, way), len(names) == 12 and not hidden, (names, hidden, trace))
            if way == 'keyboard':
                eb2_take('paging-%s-choices-end' % style)
            yield from eb3_press(way)
            eb2_check('%s: %s chooses the last one' % (style, way), eb3.picked == 11, eb3.picked)
        # A question that scrolls itself, over choices: down goes on into it from the last choice.
        yield eb3_menu('short', EB3_LINES['verylong'], who='Tsuki', wait=0.7)
        values = [eb3_adj().value]
        for _i in range(40):
            renpy.queue_event('focus_down')
            yield 0.12
            values.append(eb3_adj().value)
            if eb3_adj().value >= eb3_adj().range - 2:
                break
        eb2_check('%s: a long question over choices can be read to its end with the keys' % style, len(values) > 3 and values[-1] >= eb3_adj().range - 2 > 0, values)
        eb2_take('paging-%s-question-end' % style)
        eb3.goto = '_eb2_done'
        yield 1

    def eb3_quick_button(key):
        for b in eb3_quick():
            if b[1].startswith(L(key)):
                return b
        return None

    def eb3_use(key):
        """Click a quick-menu button with the mouse."""
        b = eb3_quick_button(key)
        if b is None:
            eb2_check('%s: %s is there to use' % (eb3.name, L(key)), False, [q[1] for q in eb3_quick()])
            return
        x, y, w, h = b[3]
        yield from eb3_click(x + w // 2, y + h // 2)
        eb3_mouse('move', 960, 300)
        yield 0.35

    def eb3_words():
        w = renpy.get_widget('say', 'what')
        return ''.join(str(t) for t in w.text) if w is not None else None

    def eb3_play(style):
        import pygame_sdl2 as pygame
        eb3.name = style
        other = 'classic' if style == 'komic' else 'komic'
        _preferences.text_cps, _preferences.skip_unseen = 0, True
        eb3_look('100', style, False)
        eb3.goto = '_eb3_lines'
        yield 0.8
        eb3_check_layout(style + ', first line')
        names = [b[1] for b in eb3_quick()]
        eb2_check(style + ': every quick button has a spoken name', names and all(names) and len(set(names)) == len(names), names)
        eb2_take('quick-%s' % style)
        for _i in range(2):
            yield from eb3_press('keyboard')
        third = eb3_words()
        yield from eb3_use('qm_back')
        back = eb3_words()
        eb2_post_key(pygame.K_PAGEDOWN)
        yield 0.4
        eb2_check(style + ': Back goes one line back, Page Down forward again', (back, third, eb3_words()) == ('Line two.', 'Line three.', 'Line three.'), (back, third, eb3_words()))
        eb2_pad('pad_leftshoulder_press')
        yield 0.4
        back = eb3_words()
        eb2_pad('pad_rightshoulder_press')
        yield 0.4
        eb2_check(style + ': the controller shoulders go back and forward too', (back, eb3_words()) == ('Line two.', 'Line three.'), (back, eb3_words()))

        # Save, load, menu and Settings open and come back to the same line; one quick menu each time.
        for key, screen in (('qm_save', 'save'), ('qm_load', 'load'), ('qm_menu', 'showmenu'), ('qm_settings', 'preferences')):
            if style == 'classic' and key in ('qm_load', 'qm_menu'):
                continue        # not in Classic's row; both are in the pause menu
            yield from eb3_use(key)
            yield 0.4
            opened = renpy.get_screen(screen) is not None
            eb2_post_key(pygame.K_ESCAPE)
            yield 0.7
            eb2_check('%s: %s opens, and Esc comes back to the same line' % (style, L(key)), opened and renpy.get_screen(screen) is None and eb3_words() == 'Line three.', (opened, eb3_words()))
        eb3_check_layout(style + ', back from the menus')

        yield from eb3_use('qm_quick_save')
        yield 0.5
        saved = renpy.can_load('quick-1')
        yield from eb3_press('keyboard')
        moved = eb3_words()
        yield from eb3_use('qm_quick_load')
        asked = renpy.get_screen('confirm') is not None
        if asked:
            # Its confirming button, whatever it is called (Cancel is the one marked as the default).
            yes = [b for b in eb2_walk('confirm')[0] if not getattr(b[3], 'default', False)]
            eb2_focus_named(yes[0][1])
            yield 0.2
            eb2_post_key(pygame.K_RETURN)
        yield 1.2
        eb2_check(style + ': Quick save and Quick load', saved and moved == 'Line four.' and eb3_words() == 'Line three.', (saved, moved, asked, eb3_words()))
        eb3_check_layout(style + ', after loading')

        # Hiding the interface, and bringing it back.
        eb2_post_key(pygame.K_h)
        yield 0.5
        eb2_take('quick-%s-hidden' % style)
        hidden = eb3_quick()
        window = eb3_rect(renpy.get_widget('say', 'window')) if eb3_say_showing() else None
        yield from eb3_press('keyboard')
        eb2_check(style + ': H hides the words and the quick menu, a press brings both back', not hidden and window is None and eb3_quick() and eb3_words() == 'Line three.', (len(hidden), window, eb3_words()))

        # The other style, larger text and high contrast, set in Settings in the middle of a line.
        for step, (new, size, hc) in enumerate(((other, 'max', False), (style, 'max', True), (style, '100', False))):
            yield from eb3_use('qm_settings')
            eui_set_window_style(new)
            eb3_look(size, None, hc)
            yield 0.4
            eb2_post_key(pygame.K_ESCAPE)
            yield 0.8
            where = '%s: back from Settings with %s, text %s%s' % (style, new, size, ', high contrast' if hc else '')
            eb2_check(where + ', the same line shows in the new style', eb3_words() == 'Line three.' and pref_uses_komic_ui() == (new == 'komic'), (eb3_words(),))
            eb3_check_layout(where)
            eb2_take('quick-%s-settings-%d' % (style, step + 1))

        # The keyboard walks through the whole row.
        names, reached = [b[1] for b in eb3_quick()], []
        for press in ['focus_down'] + ['focus_left'] * 12 + ['focus_right'] * 12:
            renpy.queue_event(press)
            yield 0.12
            if eb3_focused() is not None and eb2_name(eb3_focused()) not in reached:
                reached.append(eb2_name(eb3_focused()))
        eb2_check(style + ': the keyboard reaches every quick button', set(names) <= set(reached), (names, reached))
        eb2_take('quick-%s-focus' % style)
        eb3_mouse('move', 960, 300)
        yield 0.2

        _preferences.afm_time = 1
        yield from eb3_use('qm_auto')
        on = _preferences.afm_enable
        eb2_take('quick-%s-auto' % style)
        yield 1.0
        moved = eb3_words()
        yield from eb3_use('qm_auto')
        eb2_check(style + ': Auto-forward turns on, moves the story, and turns off', on and moved != 'Line three.' and not _preferences.afm_enable, (on, moved, _preferences.afm_enable))
        _preferences.afm_time = 15
        yield from eb3_use('qm_skip')
        yield 1.5
        eb2_check(style + ': Skip runs on to the next choice', renpy.get_screen('choice') is not None, eb3_words())
        quick = eb3_quick()
        eb2_check(style + ': one quick menu with the choices', len(set(b[0] for b in quick)) == 1 and len(set(b[1] for b in quick)) == len(quick), [b[:2] for b in quick])
        eb3.goto = '_eb2_done'
        yield 1

label _eb3_lines:
    scene eb3_scene
    eb3_talker "Line one."
    eb3_talker "Line two."
    eb3_talker "Line three."
    eb3_talker "Line four."
    python:
        for _i in range(12):
            eb3_talker("And one more.")
    menu:
        "Go on":
            pass
        "Stay":
            pass
    jump _eb3_lines

label _eb2_part_paging:
    python:
        store.main_menu = False
        eb3_start(eb3_paging(eb2_part.split(':')[1]))
        eb3.line, eb3.who, eb3.back, eb3.items = '...', None, 'scene', None
    jump _eb3_talk

label _eb2_part_quick:
    $ store.main_menu = False
    $ eb3_start(eb3_play(eb2_part.split(':')[1]))
    jump _eb3_lines
'''


def busy_picture(path):
    """A scene made to be hard to read over: bright and dark stripes, dots and colours."""
    import random
    from PIL import Image, ImageDraw
    rnd = random.Random(7)
    im = Image.new('RGB', (1920, 1080), '#d8e6f2')
    d = ImageDraw.Draw(im)
    for i in range(2600):
        x, y, r = rnd.randrange(1920), rnd.randrange(1080), rnd.randrange(6, 46)
        c = rnd.choice(['#ffffff', '#101014', '#f2b8c6', '#ffd23f', '#2e8b57', '#3a6ea5', '#c4567a', '#f7f1e6', '#5a2d82'])
        (d.ellipse if i % 2 else d.rectangle)((x, y, x + r, y + r), fill=c)
    im.save(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--sdk', type=Path)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--part', action='append', help='run only this part (can be repeated)')
    parser.add_argument('--game', type=Path, default=ROOT / 'game', help='the game folder to copy (an older checkout, for "before" pictures)')
    parser.add_argument('--timeout', type=int, default=150, help='seconds before a part that is stuck is stopped')
    parser.add_argument('--list', action='store_true')
    args = parser.parse_args()
    if args.list:
        print('\n'.join(PARTS))
        return
    if not args.sdk or not args.output:
        parser.error('--sdk and --output are needed')
    parts = args.part or list(PARTS)
    out, sdk = args.output.resolve(), args.sdk.resolve()
    command = [str(sdk / 'lib/py3-windows-x86_64/python.exe'), str(sdk / 'renpy.py')]
    shots_out = out / 'screenshots'
    shots_out.mkdir(parents=True, exist_ok=True)
    (out / 'logs').mkdir(exist_ok=True)
    report_path = out / 'report.json'
    report = json.loads(report_path.read_text(encoding='utf-8')) if report_path.exists() and args.part else {}
    if not args.part:
        for old in shots_out.glob('*.png'):
            old.unlink()
    env = dict(os.environ, PYTHONFAULTHANDLER='1', SDL_VIDEODRIVER='windows', SDL_AUDIODRIVER='dummy',
               RENPY_RENDERER='gl2', RENPY_SKIP_SPLASHSCREEN='1', RENPY_SKIP_MAIN_MENU='1')
    env.pop('RENPY_DISABLE_SOUND', None)
    failed = []
    with tempfile.TemporaryDirectory(prefix='ell-ui-b3-') as temp:
        project = Path(temp) / 'game-copy'
        snapshot(args.game, project / 'game')
        patch_start(project, '_eb2_start')
        busy_picture(project / 'game/eb3_busy.png')
        (project / 'game/zz_eb2_test.rpy').write_text(HARNESS, encoding='utf-8')
        # A script error would leave the game waiting on its error window; compiling first reports it in seconds.
        compiled = run_hidden(command + [str(project), '--savedir', str(project / 'isolated-saves'), 'compile'], env, 120)
        if compiled.returncode or (project / 'errors.txt').exists():
            failure_details(project, 'b3')
            raise SystemExit('The game does not compile (exit {}).'.format(compiled.returncode))
        for part in parts:
            began = time.time()
            for saved in (project / 'isolated-saves', project / 'game/saves'):
                shutil.rmtree(saved, ignore_errors=True)
            for name in ('results.json', 'progress.txt', 'test-error.txt', 'hang-traceback.txt'):
                (project / name).unlink(missing_ok=True)
            shutil.rmtree(project / 'shots', ignore_errors=True)
            (project / 'part.txt').write_text(part)
            for old in report.get(part, {}).get('screenshots', []):
                (shots_out / (old + '.png')).unlink(missing_ok=True)
            completed = run_game(command, project, env, 'b3', timeout=args.timeout)
            if (project / 'progress.txt').exists():
                shutil.copy2(project / 'progress.txt', out / 'logs' / (part.replace(':', '-') + '.txt'))
            for shot in (project / 'shots').glob('*.png') if (project / 'shots').exists() else []:
                shutil.copy2(shot, shots_out / shot.name)
            if completed.returncode or not (project / 'results.json').exists():
                failure_details(project, 'b3')
                data = dict(screenshots=[], checks=[dict(name=part + ' runs to its end', ok=False,
                                                        detail='the run stopped (exit {})'.format(completed.returncode))])
            else:
                data = json.loads((project / 'results.json').read_text())
                if data['screenshots']:
                    data['checks'].append(check_size(shots_out, data['screenshots']))
            data['seconds'] = round(time.time() - began, 1)
            report[part] = data
            bad = [c for c in data['checks'] if not c['ok']]
            failed += [(part, c['name']) for c in bad]
            for c in bad:
                print('FAIL [{}] {}  {}'.format(part, c['name'], c['detail'][:1200]))
            print('{:<22} {:>3} of {:>3} checks passed, {:>3} screenshots, {:.0f} s'.format(
                part, len(data['checks']) - len(bad), len(data['checks']), len(data['screenshots']), data['seconds']), flush=True)
            report_path.write_text(json.dumps(report, indent=1), encoding='utf-8')
    total = sum(len(report[p]['checks']) for p in parts)
    print('{} of {} checks passed; {} screenshots in {}'.format(
        total - len(failed), total, sum(len(report[p]['screenshots']) for p in parts), shots_out))
    if failed:
        raise SystemExit('{} check(s) failed'.format(len(failed)))
    print('All B3 checks passed.')


if __name__ == '__main__':
    main()
