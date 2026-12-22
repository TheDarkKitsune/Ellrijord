"""UI Pass 2 B3, second part: history, player name, credits, save and load. (The Ellrijord dialogue style is tested by
tools/test_ui_b3.py, like Classic and KOMIC.)

    python -B tools/test_ui_b3b.py --sdk ../renpy-8.5.1-sdk --output output/ui-pass2/b3b                every part
    python -B tools/test_ui_b3b.py --sdk ... --output ... --part saves --part history                   only these
    python -B tools/test_ui_b3b.py --sdk ... --output ... --part before --game OLDER/game               "before" pictures
    python -B tools/test_ui_b3b.py --list

Each part is one short run of the real game in an isolated copy with its own saves and persistent data; the project and
real saves are never touched. One game at a time.
"""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import sys
import tempfile
import time

from test_day2_exploration import snapshot
from test_ui_b2 import check_size
from test_ui_b3 import HARNESS as B3_HARNESS, busy_picture
from test_ui_pass2 import ROOT, failure_details, patch_start, run_game, run_hidden

LANGUAGES = ['en_gb', 'de_de', 'fr_fr', 'es_es', 'pt_br']
PARTS = (['play:history', 'name', 'play:credits', 'play:saves:work', 'play:saves:load', 'play:old:load', 'looks:standard', 'looks:high-contrast'] +
         ['language:' + lang for lang in LANGUAGES])

HARNESS = B3_HARNESS + r'''
init -1000 python:
    # A run that hangs before its test begins says where: every thread's stack, after 40 seconds.
    import faulthandler as eb4_fault
    import os as eb4_fault_os
    eb4_fault_file = open(eb4_fault_os.path.join(config.basedir, 'hang-traceback.txt'), 'w')
    eb4_fault.dump_traceback_later(40, file=eb4_fault_file)

init 999 python:
    eb4 = eb3_types.SimpleNamespace(do=None, data={})

    def eb3_step():
        """The driver of test_ui_b3, which can also open menus (eb4.do): those run a new context inside the call."""
        import time
        if eb3.run is None or time.time() < eb3.until:
            return None
        try:
            wait = next(eb3.run)
        except StopIteration:
            eb3.run, wait = None, 0
        eb3.until = time.time() + (0.12 if wait is None else wait)
        if eb3.goto:
            label, eb3.goto = eb3.goto, None
            renpy.jump(label)
        if eb4.do:
            action, eb4.do = eb4.do, None
            return renpy.run(action)
        return None

    def eb3_start(gen):
        eb4_fault.cancel_dump_traceback_later()
        eb3.until, eb3.run = 0, gen

    def eb4_open(screen, wait=0.9, *args):
        eb4.do = ShowMenu(screen, *args)
        return wait

    def eb4_key(key, wait=0.25, char='', mod=0):
        import pygame_sdl2 as pygame
        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=key, mod=mod, unicode=char, scancode=0, repeat=False))
        pygame.event.post(pygame.event.Event(pygame.KEYUP, key=key, mod=mod, unicode='', scancode=0, repeat=False))
        return wait

    EB4_ESC = 27
    EB4_LOOKS = (('', '100', False), ('-max', 'max', False), ('-high-contrast', '100', True), ('-high-contrast-max', 'max', True))
    EB4_SCENES = ('scenes/Kitchen_open.png', 'scenes/school_courtyard.png', 'scenes/Hallway.png', 'scenes/food.png', 'scenes/park.png', 'scenes/classroom.png')
    EB4_TALK = [('Tsuki', "It's nice to be home, isn't it?"), (None, "The kettle clicks off. Nobody gets up to pour it."),
                ('Hana', EB3_LINES['story']), ('Mirae', "I remember the lanterns. I just don't remember who lit them."),
                ('Tsuki', EB3_LINES['long']), (None, "Rain starts, quietly at first."), ('Hana', "Eat before it gets cold, both of you.")]

    def eb4_scene(path):
        renpy.scene()
        renpy.show('eb3_back', what=im.Scale(path, 1920, 1080))
        renpy.restart_interaction()

    def eb4_save(slot, scene, minutes=0):
        """A real save of the running game, with the picture the game itself takes."""
        eb4_scene(scene)
        yield 0.25
        renpy.take_screenshot()
        renpy.save(slot, extra_info='')
        yield 0.05

    def eb4_before():
        yield 0.5
        for _i in range(len(EB4_TALK)):
            yield eb4_key(13, 0.12)
        for slot, scene in (('1-1', EB4_SCENES[0]), ('1-2', EB4_SCENES[1]), ('1-4', EB4_SCENES[4]), ('quick-1', EB4_SCENES[2]), ('auto-1', EB4_SCENES[5])):
            yield from eb4_save(slot, scene)
        for look, size, hc in EB4_LOOKS:
            eb3_look(size, None, hc)
            for name, screen in (('history', 'history'), ('save', 'save'), ('load', 'load'), ('credits', 'extra_credits_board')):
                eb2_current[0] = name + look
                yield eb4_open(screen)
                eb2_take('before-%s%s' % (name, look))
                yield eb4_key(EB4_ESC, 0.6)
                if renpy.get_screen(screen):
                    eb4.do = Return()
                    yield 0.6
        eb3.goto = '_eb4_before_name'
        yield 0.5

    def eb4_before_name():
        yield 0.8
        for look, size, hc in EB4_LOOKS:
            eb3_look(size, None, hc)
            yield 0.5
            eb2_take('before-name' + look)
        eb3.goto = '_eb2_done'
        yield 1

label _eb2_part_before:
    $ store.main_menu = False
    $ eb3_start(eb4_before())
    jump _eb4_talk

label _eb4_before_name:
    python:
        renpy.scene()
        store.mc_gender = 'male'
        store.mc_first_name = 'Feniks'       # as a new game starts
        eb3_start(eb4_before_name())
    call screen mc_profile_setup
    jump _eb2_done

# ---------------------------------------------------------------------------- the new screens in every look

init 999 python:
    def eb4_broken(slot):
        """A save file that stopped half way, as after a power cut."""
        import os
        for place in renpy.loadsave.location.active_locations():
            data = open(place.filename('1-1'), 'rb').read()
            with open(place.filename(slot), 'wb') as f:
                f.write(data[:len(data) // 3])
        renpy.loadsave.location.scan()
        renpy.loadsave.clear_cache()

    def eb4_saves():
        """Saves of each kind and age: with and without the new notes, and one damaged file."""
        for day, time, place, slot, scene in ((1, 'morning', 'bedroom', '1-1', 0), (2, 'afternoon', 'courtyard', '1-2', 1), (2, 'evening', 'park', '1-4', 4),
                                              (3, 'night', 'forest_lake', '1-8', 3), (2, 'midday', 'classroom', 'quick-1', 5), (2, 'morning', 'hallway', 'quick-2', 2), (3, 'morning', 'kitchen', 'auto-1', 0)):
            store.ell_day, store.ell_time_of_day, store.ell_world_location = day, time, place
            yield from eb4_save(slot, EB4_SCENES[scene])
        # As every save was before this version: Ren'Py's own notes only.
        config.save_json_callbacks.remove(eui_save_note)
        yield from eb4_save('1-5', EB4_SCENES[2])
        config.save_json_callbacks.append(eui_save_note)
        eb4_broken('1-3')
        store.ell_day, store.ell_time_of_day = 1, 'morning'

    def eb4_leave(screen):
        yield eb4_key(EB4_ESC, 0.5)
        if renpy.get_screen(screen):
            eb2_check('Esc leaves ' + screen, False)
            eb4.do = Return()
            yield 0.5

    def eb4_words(screen):
        """Every text on a screen as the player sees it."""
        found = []
        renpy.get_screen(screen).visit_all(lambda d: found.append(''.join(str(t) for t in d.text)) if isinstance(d, renpy.text.text.Text) else None)
        return found

    def eb4_fits(screen, where):
        """No text or button leaves the screen or its card, and no two buttons lie on each other. Areas that scroll are
        measured by what shows."""
        bad = []
        shown = [b for b in eb3_buttons(screen)]
        for b in shown:
            x, y, w, h = b[3]
            if x < 0 or y < 0 or x + w > 1920 or y + h > 1080:
                bad.append('%s leaves the screen: %s' % (b[1][:40], b[3]))
        for i, a in enumerate(shown):
            for b in shown[i + 1:]:
                if eb3_overlap(a[3], b[3]):
                    bad.append('%s and %s overlap: %s %s' % (a[1][:40], b[1][:40], a[3], b[3]))
        def visit(d):
            if isinstance(d, renpy.display.behavior.Button):
                box, inner = eb3_rect(d), []
                d.visit_all(lambda t: inner.append(t) if isinstance(t, renpy.text.text.Text) else None)
                for t in inner:
                    r = eb3_rect(t)
                    if box and r:
                        # Line spacing leaves empty room under the last line.
                        spare = int(r[3] * (1 - 1 / max(1.0, _preferences.font_line_spacing))) if _preferences.font_line_spacing > 1 else 0
                        if r[0] < box[0] - 2 or r[0] + r[2] > box[0] + box[2] + 2 or r[1] < box[1] - 4 or r[1] + r[3] - spare > box[1] + box[3] + 4:
                            bad.append('"%s" at %s leaves its button at %s' % (''.join(str(x) for x in t.text)[:40], r, box))
        renpy.get_screen(screen).visit_all(visit)
        # Words that aren't a button's own never lie under or over one. (Scrolling areas are clipped, and checked by eye.)
        inside, scrolled = [], []
        renpy.get_screen(screen).visit_all(lambda d: d.visit_all(inside.append) if isinstance(d, renpy.display.behavior.Button) else
                                           d.visit_all(scrolled.append) if isinstance(d, renpy.display.viewport.Viewport) else None)
        own = set(id(d) for d in inside + scrolled)
        def loose(d):
            if isinstance(d, renpy.text.text.Text) and id(d) not in own:
                r = eb3_rect(d)
                if r:
                    letters = (r[0], r[1], r[2], int(r[3] / max(1.0, _preferences.font_line_spacing)))
                    for b in shown:
                        if eb3_overlap(letters, b[3]):
                            bad.append('"%s" at %s lies on %s at %s' % (''.join(str(x) for x in d.text)[:40], r, b[1][:30], b[3]))
                    if r[1] < 0 or letters[1] + letters[3] > 1080:
                        bad.append('"%s" at %s leaves the screen' % (''.join(str(x) for x in d.text)[:40], r))
        renpy.get_screen(screen).visit_all(loose)
        return ['%s: %s' % (where, p) for p in bad]

    def eb4_looks():
        yield 0.5
        for _i in range(len(EB4_TALK)):
            yield eb4_key(13, 0.1)
        yield from eb4_saves()
        for look, size, hc in EB4_LOOKS[eb4.first:eb4.first + 2]:
            eb3_look(size, None, hc)
            bad = []
            for name, screen, args in (('history', 'history', ()), ('save', 'save', ()), ('load', 'load', ()), ('credits', 'extra_credits_board', ()), ('pause', 'showmenu', ())):
                eb2_current[0] = name + look
                if name == 'save':
                    _eui_sv.slot['save', 'manual'] = '1-2'
                elif name == 'load':
                    _eui_sv.slot['load', 'manual'] = '1-4'
                yield eb4_open(screen, 1.1)
                if name == 'load':
                    eb2_focus_named(L('save_manual'))
                    yield eb4_key(13, 0.3)
                eb2_take(name + look)
                bad += eb4_fits(screen, name)
                if name == 'load':
                    for kind in ('quick', 'auto'):
                        eb2_focus_named(L('save_' + kind))
                        yield eb4_key(13, 0.3)
                        if kind == 'quick':
                            eb2_take('load-quick' + look)
                        bad += eb4_fits(screen, 'load ' + kind)
                    eb2_focus_named(L('save_manual'))
                    yield eb4_key(13, 0.3)
                    eb2_focus_named(L('save_n').format(n=3))
                    yield eb4_key(13, 0.3)
                    eb2_take('load-damaged' + look)
                    bad += eb4_fits(screen, 'load damaged')
                if name == 'credits':
                    yield eb4_key(1073741901, 0.3)      # End
                    eb2_take('credits-end' + look)
                if name == 'save':
                    yield eb4_key(13, 0.7)
                    if renpy.get_screen('confirm'):
                        eb2_take('save-overwrite' + look)
                        bad += eb4_fits('confirm', 'overwrite prompt')
                        yield eb4_key(EB4_ESC, 0.5)
                    else:
                        bad.append('no overwrite prompt')
                yield from eb4_leave(screen)
            eb2_check('text %s%s: everything on history, save, load, credits and the pause menu fits' % (size, ', high contrast' if hc else ''), not bad, eb2_json.dumps(bad)[:5000])
        eb3.goto = '_eb4_looks_name'
        yield 0.5

    def eb4_looks_name():
        yield 0.6
        for look, size, hc in EB4_LOOKS[eb4.first:eb4.first + 2]:
            eb3_look(size, None, hc)
            bad = []
            for name, typed in (('name', 'Mirae'), ('name-empty', ''), ('name-long', 'Wilhelmina-Alexandra'), ('name-refused', 'Мирай')):
                store.mc_first_name = typed
                renpy.restart_interaction()
                yield 0.35
                eb2_take(name + look)
                bad += eb4_fits('mc_profile_setup', name)
            eb2_check('text %s%s: everything on the name screen fits' % (size, ', high contrast' if hc else ''), not bad, eb2_json.dumps(bad)[:4000])
        eb3.goto = '_eb2_done'
        yield 1

label _eb2_part_looks:
    $ store.main_menu = False
    $ store.mc_first_name = 'Mirae'
    $ eb4.first = 2 if 'high' in eb2_part else 0
    $ eb3_start(eb4_looks())
    jump _eb4_talk

label _eb4_looks_name:
    $ eb3_start(eb4_looks_name())
    call screen mc_profile_setup
    jump _eb2_done

# ---------------------------------------------------------------------------- what they do

default eb4_line = 0

init 999 python:
    def eb4_said():
        shown = renpy.get_screen('say')
        return shown.scope.get('what') if shown else None

    def eb4_button(screen, wid):
        """A button by its id, and whether it can be used."""
        d = renpy.get_widget(screen, wid)
        return d, bool(d is not None and d.is_sensitive())

    def eb4_press_id(screen, wid, wait=0.4):
        """Move the keyboard focus to a control and press Enter, as a player does."""
        eb4_focus(screen, wid)
        yield 0.2
        yield eb4_key(13, wait)

    def eb4_focus(screen, wid):
        renpy.display.focus.focus_type = renpy.display.focus.pending_focus_type = 'keyboard'
        renpy.set_focus(screen, wid)

    def eb4_type(text, wait=0.05):
        for c in text:
            yield eb4_key(ord(c.lower()) if ord(c) < 128 else 0, wait, c)

    # ------------------------------------------------------------ history

    def eb4_history():
        import time
        yield 0.5
        for _i in range(6):
            yield eb4_key(13, 0.12)
        said, line, kept = eb4_said(), eb4_line, len(_history_list)
        for way, opens in (('the controller\'s history button', lambda: eb2_pad('pad_lefttrigger_pos')), ('the menu', None)):
            if opens:
                opens()
                yield 0.9
            else:
                yield eb4_open('history')
            eb2_check('history opens from ' + way, renpy.get_screen('history'))
            for close, press in (('Esc', lambda: eb4_key(EB4_ESC)), ('B', lambda: eb2_pad('pad_b_press')), ('the history button', lambda: eb2_pad('pad_lefttrigger_pos')), ('Return to game', None)):
                if not renpy.get_screen('history'):
                    yield eb4_open('history')
                if press:
                    press()
                else:
                    yield from eb4_press_id('history', 'hist_back')
                yield 0.7
                eb2_check('%s goes back to the same line of the story' % close, not renpy.get_screen('history') and eb4_said() == said and eb4_line == line, (eb4_said(), eb4_line, line))
        eb2_check('looking back changes no history', len(_history_list) == kept, (kept, len(_history_list)))
        eb2_check('every line that was read is there, speakers beside theirs', eui_history_lines() == EB4_TALK[:eb4_line + 1], eui_history_lines())

        # The pause menu's own entry.
        yield eb4_key(EB4_ESC, 0.8)
        eb2_check('Esc opens the pause menu', renpy.get_screen('showmenu'))
        eb2_focus_named(L('qm_history'))
        yield 0.2
        yield eb4_key(13, 0.8)
        eb2_check('the pause menu opens history', renpy.get_screen('history'))
        yield eb4_key(EB4_ESC, 0.8)
        eb2_check('and leaving it returns to the story', eb4_said() == said and not renpy.get_screen('history') and not renpy.get_screen('showmenu'), eb4_said())

        # A long conversation: as many lines as the game keeps, all long.
        real = list(_history_list)
        many = []
        for i in range(config.history_length):
            h = renpy.character.HistoryEntry()
            h.__dict__.update(real[i % len(real)].__dict__)
            h.what = 'Line %d. %s' % (i + 1, EB3_LINES['long'] if i % 2 else 'Hm. {b}Really?{/b} [[1]')
            many.append(h)
        _history_list[:] = many
        for size in ('100', 'max'):
            eb3_look(size)
            began = time.time()
            eb4.do = ShowMenu('history')
            yield 0
            while not renpy.get_screen('history') or not renpy.get_screen('history').scope.get('hi_adj').range:
                yield 0.01
                if time.time() - began > 20:
                    break
            took = time.time() - began
            yield 0.6
            adj = renpy.get_screen('history').scope['hi_adj']
            eb2_check('text %s: %d long lines open in under 2 seconds' % (size, len(many)), took < 2.0, '%.2f s' % took)
            eb2_check('text %s: it opens at the newest line' % size, adj.range > 5000 and adj.value == adj.range, (adj.value, adj.range))
            eb2_take('history-long' + ('' if size == '100' else '-max'))
            slowest, at = 0.0, adj.value
            moves = (('Page Up', lambda: eb4_key(1073741899), -1), ('Page Down', lambda: eb4_key(1073741902), 1), ('Up', lambda: eb4_key(1073741906), -1), ('Down', lambda: eb4_key(1073741905), 1),
                     ('Home', lambda: eb4_key(1073741898), -1), ('End', lambda: eb4_key(1073741901), 1), ('left shoulder', lambda: eb2_pad('pad_leftshoulder_press'), -1),
                     ('right shoulder', lambda: eb2_pad('pad_rightshoulder_press'), 1), ('d-pad up', lambda: eb2_pad('pad_dpup_press'), -1), ('d-pad down', lambda: eb2_pad('pad_dpdown_press'), 1),
                     ('wheel up', lambda: eb4_wheel(4), -1), ('wheel down', lambda: eb4_wheel(5), 1))
            for name, press, way in moves:
                before, began = adj.value, time.time()
                press()
                while adj.value == before and time.time() - began < 1.5:
                    yield 0.01
                slowest = max(slowest, time.time() - began)
                yield 0.45
                eb2_check('text %s: %s scrolls %s' % (size, name, 'back' if way < 0 else 'forward'), (adj.value - before) * way > 0, (before, adj.value, adj.range))
                if name == 'Home':
                    eb2_check('text %s: Home shows the first line' % size, adj.value == 0, adj.value)
                if name == 'End':
                    eb2_check('text %s: End shows the last line' % size, adj.value == adj.range, (adj.value, adj.range))
            eb2_check('text %s: scrolling answers within a third of a second' % size, slowest < 0.34, '%.2f s' % slowest)
            yield eb4_key(EB4_ESC, 0.7)
        _history_list[:] = real

        # Read aloud: every line can be reached on its own.
        eb3_look('100')
        _preferences.self_voicing = 'debug'
        yield eb4_open('history')
        heard = [eb2_focused_name()]
        for _i in range(3):
            yield eb4_key(1073741906, 0.25)
            heard.append(eb2_focused_name())
        eb2_check('read aloud: it starts at the newest line and goes back one at a time, with the speaker', len(set(heard)) == 4 and L('hist_now') in str(heard[0]) and 'Hana' in ' '.join(map(str, heard)), heard)
        yield eb4_key(EB4_ESC, 0.7)
        _preferences.self_voicing = False
        renpy.restart_interaction()
        yield 0.3

        # Nothing said yet.
        _history_list[:] = []
        yield eb4_open('history')
        eb2_check('with nothing read yet it says so', L('hist_empty') in eb4_words('history'), eb4_words('history'))
        eb2_take('history-empty')
        yield eb4_key(EB4_ESC, 0.7)
        _history_list[:] = real

        # Rollback is as before.
        yield eb4_key(1073741899, 0.6)
        eb2_check('rollback still goes back a line', eb4_said() == EB4_TALK[(EB4_TALK.index([t for t in EB4_TALK if t[1] == said][0]) - 1) % len(EB4_TALK)][1], eb4_said())
        yield eb4_key(1073741902, 0.6)
        eb2_check('and forward again', eb4_said() == said, eb4_said())
        eb3.goto = '_eb2_done'
        yield 1

    def eb4_wheel(button):
        eb3_mouse('move', 900, 600)
        eb3_mouse('down', 900, 600, button)
        eb3_mouse('up', 900, 600, button)

    # ------------------------------------------------------------ the player's name

    EB4_NAMES = [   # typed, the name in the story (None: refused), for the woman's part
        ('Sora', 'Sora'), ('', 'Akari'), ('   ', 'Akari'), ('  Sora   Lee ', 'Sora Lee'), ('Zoë', 'Zoë'), ('Zoe\u0308', 'Zoë'), ("O'Neil-Ruiz", "O'Neil-Ruiz"),
        ('7', '7'), ('50% Fox', '50% Fox'), ('{b}[[x]', 'bx'), ('Abcdefghijklmnopqrstuvwxyz', 'Abcdefghijklmnopqrst'), ('W' * 25, 'W' * 20),
        ('!!!', None), ('...', None), ('Мирай', None), ('美月', None), ('Mi\U0001f98a', None)]

    def eb4_name():
        shown = lambda: renpy.get_screen('mc_profile_setup')
        for typed, want in EB4_NAMES:
            store.mc_first_name, store.mc_gender = '', 'female'
            store.mc_profile_done = False
            renpy.restart_interaction()
            yield 0.25
            yield from eb4_type(typed, 0.03)
            yield 0.2
            _w, ready = eb4_button('mc_profile_setup', 'name_confirm')
            yield eb4_key(13, 0.2)
            still = shown() is not None and not mc_profile_done
            eb2_check('%r: the first Enter confirms nothing' % typed, still, mc_first_name)
            if want is None:
                eb2_check('%r is refused, with the reason' % typed, not ready and eui_name_problem(mc_first_name) in eb4_words('mc_profile_setup'), (ready, mc_first_name, eb4_words('mc_profile_setup')))
                yield eb4_key(13, 0.2)
                yield eb4_key(13, 0.2)
                eb2_check('%r: more Enters still confirm nothing' % typed, shown() is not None and not mc_profile_done)
                # Not trapped: delete it, type another.
                for _i in range(len(mc_first_name)):
                    yield eb4_key(8, 0.03)
                yield from eb4_type('Mira', 0.03)
                yield 0.2
                want = 'Mira'
                yield eb4_key(13, 0.25)
            yield eb4_key(13, 0.5)
            eb2_check('%r becomes %r in the story' % (typed, want), mc_profile_done and mc_first_name == want and mc_last_name == 'Kuzunoha' and eb4_said() == 'I am ' + want + '.', (mc_profile_done, mc_first_name, eb4_said()))
            eb3.goto = '_eb4_name_again'
            yield 0.4

        # The other character keeps a typed name, and never keeps a default one.
        for before, want in (('Sora', 'Sora'), ('Akari', 'Kaito'), ('Feniks', 'Kaito'), ('', 'Kaito')):
            store.mc_first_name, store.mc_gender = before, 'female'
            renpy.restart_interaction()
            yield 0.2
            yield from eb4_press_id('mc_profile_setup', 'name_kaito', 0.3)
            eb2_check('choosing the other character with %r typed gives %r' % (before, want), mc_gender == 'male' and mc_first_name == want, (mc_gender, mc_first_name))

        # Arrow keys and the controller reach everything; Esc and Start open the pause menu and come back.
        eb2_plug(True)
        store.mc_first_name, store.mc_profile_done = 'Sora', False
        renpy.restart_interaction()
        yield 0.3
        for how, down in (('Down', lambda: eb4_key(1073741905)), ('d-pad down', lambda: eb2_pad('pad_dpdown_press'))):
            seen = []
            for _i in range(5):
                down()
                yield 0.2
                seen.append(eb2_focused_name())
            eb2_check('%s reaches both characters, the keyboard button and Confirm' % how, len(set(seen)) >= 4, seen)
        eb2_take('name-controller')
        yield from eb4_press_id('mc_profile_setup', 'name_keyboard', 0.6)
        eb2_check('the on-screen keyboard opens for a controller', renpy.get_screen('onscreen_keyboard'), sorted(renpy.get_showing_tags('screens')))
        eb2_take('name-keyboard')
        before = mc_first_name
        eb2_focus_named('q')
        yield 0.2
        eb2_pad('pad_a_press')
        yield 0.4
        eb2_check('a letter chosen there goes into the name', len(mc_first_name) == len(before) + 1, (before, mc_first_name))
        store.mc_first_name = before
        eb2_focus_named('Done')
        yield 0.2
        eb2_pad('pad_a_press')
        yield 0.5
        eb2_check('its Done goes back to the name, and confirms nothing', not renpy.get_screen('onscreen_keyboard') and renpy.get_screen('mc_profile_setup') and not mc_profile_done, sorted(renpy.get_showing_tags('screens')))
        eb2_plug(False)
        before = mc_first_name
        yield eb4_key(EB4_ESC, 0.8)
        eb2_check('Esc still opens the pause menu', renpy.get_screen('showmenu'), sorted(renpy.get_showing_tags('screens')))
        yield eb4_key(EB4_ESC, 0.8)
        eb2_check('and comes back with the name as it was', shown() and mc_first_name == before, mc_first_name)

        # A save made while the name is being chosen comes back to it.
        yield from eb4_save('1-9', EB4_SCENES[0])
        eb2_check('the game can be saved here', eui_save_info('1-9').state == 'used', eui_save_info('1-9').state)
        eb4.do = Function(renpy.load, '1-9')
        yield 1.2
        eb2_check('and loaded, back on the name', shown(), sorted(renpy.get_showing_tags('screens')))
        # Loading goes back to the start of the line, and to the test's earlier flag with it.
        store.mc_first_name, store.mc_profile_done = 'Sora', False
        renpy.restart_interaction()
        yield 0.3

        # The mouse.
        w, _ok = eb4_button('mc_profile_setup', 'name_akari')
        x, y, bw, bh = eb3_rect(w)
        yield from eb3_click(x + bw // 2, y + bh // 2)
        yield 0.3
        eb2_check('a click chooses a character', mc_gender == 'female', mc_gender)
        w, _ok = eb4_button('mc_profile_setup', 'name_confirm')
        x, y, bw, bh = eb3_rect(w)
        yield from eb3_click(x + bw // 2, y + bh // 2)
        yield 0.5
        eb2_check('a click on Confirm goes on with the story', mc_profile_done and mc_pronoun_check() and eb4_said() == 'I am Sora.', (mc_profile_done, eb4_said()))
        eb3.goto = '_eb2_done'
        yield 1

    def mc_pronoun_check():
        """The chosen character's own pronouns, as set_mc_gender() has always set them."""
        now = {k: v for k, v in vars(store).items() if k.startswith('mc_') and isinstance(v, str)}
        set_mc_gender('female')
        want = {k: v for k, v in vars(store).items() if k.startswith('mc_') and isinstance(v, str)}
        for k in now:
            setattr(store, k, now[k])
        return all(now[k] == want[k] for k in want if k != 'mc_first_name')

    # ------------------------------------------------------------ credits

    def eb4_credits():
        yield 0.4
        for _i in range(3):
            yield eb4_key(13, 0.12)
        said = eb4_said()
        yield eb4_open('extra_credits_board')
        words = eb4_words('extra_credits_board')
        flat = '\n'.join(words)
        missing = [e for e in credits_entries if str(e['name']) not in words or str(e['role']).replace('\n', ' ').strip() not in words]
        eb2_check('all %d contributors and their roles are there' % len(credits_entries), len(credits_entries) == 20 and not missing, missing)
        eb2_check('no note to the owner is shown to players', 'Add contributor details' not in flat)
        eb2_check('Ren\'Py and its licence, the tools, the music and the fonts are there',
                  all(t in flat for t in ("Ren'Py " + renpy.version_only, renpy.license, 'Extended Music Room', 'Achievements for', 'Controller Support Expansion', 'feniksdev.com', 'Ellrijord OST', 'Alex Coldfire Music',
                                          'The Lora Project Authors', 'The Nunito Project Authors', 'Natanael Gama', 'Khurasan', 'SIL Open Font License')), words[-24:])
        adj = renpy.get_screen('extra_credits_board').scope['cr_adj']
        for name, press, way in (('End', lambda: eb4_key(1073741901), 1), ('Home', lambda: eb4_key(1073741898), -1), ('Page Down', lambda: eb4_key(1073741902), 1), ('Page Up', lambda: eb4_key(1073741899), -1),
                                 ('Down', lambda: eb4_key(1073741905), 1), ('Up', lambda: eb4_key(1073741906), -1), ('right shoulder', lambda: eb2_pad('pad_rightshoulder_press'), 1),
                                 ('left shoulder', lambda: eb2_pad('pad_leftshoulder_press'), -1), ('d-pad down', lambda: eb2_pad('pad_dpdown_press'), 1), ('wheel', lambda: eb4_wheel(5), 1)):
            before = adj.value
            press()
            yield 0.5
            eb2_check('credits: %s scrolls' % name, (adj.value - before) * way > 0, (before, adj.value, adj.range))
        for close, press in (('Esc', lambda: eb4_key(EB4_ESC)), ('B', lambda: eb2_pad('pad_b_press')), ('the button', None)):
            if not renpy.get_screen('extra_credits_board'):
                yield eb4_open('extra_credits_board')
            if press:
                press()
            else:
                yield eb4_key(13)
            yield 0.7
            eb2_check('credits: %s leaves them, back in the story' % close, not renpy.get_screen('extra_credits_board') and eb4_said() == said, eb4_said())
        # From Extras and from the main menu, back to where they were opened.
        for home, wanted in (('extra_menu', 'extra_menu'), ('main_menu', 'main_menu')):
            yield eb4_open(home, 1.2)
            store.main_menu = True
            renpy.restart_interaction()
            yield 0.3
            found = []
            def visit(d):
                for a in d.action if isinstance(getattr(d, 'action', None), (list, tuple)) else [getattr(d, 'action', None)]:
                    if isinstance(a, ShowMenu) and a.screen == 'extra_credits_board':
                        found.append(a)
            renpy.get_screen(home).visit_all(visit)
            eb2_check('%s has a way to the credits' % home, found, found)
            if found:
                eb4.do = found[0]
                yield 1.0
                eb2_check('credits open from ' + home, renpy.get_screen('extra_credits_board'))
                eb2_take('credits-from-' + home)
                yield eb4_key(EB4_ESC, 1.0)
                eb2_check('and go back to ' + wanted, renpy.get_screen(wanted) and not renpy.get_screen('extra_credits_board'), sorted(renpy.get_showing_tags('screens')))
            store.main_menu = False
            eb4.do = Return()
            yield 0.8
        eb3.goto = '_eb2_done'
        yield 1

    # ------------------------------------------------------------ save and load

    def eb4_files():
        """Every save file and what is in it, in each folder the engine saves to."""
        import glob, hashlib, os
        rv = {}
        for place in renpy.loadsave.location.active_locations():
            for f in glob.glob(os.path.join(place.directory, '*.save')):
                rv.setdefault(os.path.basename(f), []).append(hashlib.md5(open(f, 'rb').read()).hexdigest())
        return rv

    def eb4_slot_of(files):
        return {f.replace('-LT1.save', '') for f in files}

    def eb4_changed(before):
        after = eb4_files()
        return sorted(eb4_slot_of(k for k in set(before) | set(after) if before.get(k) != after.get(k)))

    def eb4_page_slots(screen):
        """The slots whose cards are on the screen."""
        return [s for s in ['%s-%d' % (p, n) for p in ('1', 'quick', 'auto') for n in range(1, 30)] if eb3_rect(renpy.get_widget(screen, 'sv_' + s))]

    def eb4_next(until=None):
        """Read on to another line (or to one that isn't `until`)."""
        before = eb4_said() if until is None else until
        for _i in range(12):
            if eb4_said() not in (before, None):
                return
            yield eb4_key(13, 0.15)

    def eb4_mark_saves(slots=('1-1', '1-2', 'quick-1', 'quick-2', 'auto-1', '1-5', '1-20')):
        """A save at each of seven lines, so the line shows after loading which one it was. 1-5 and 1-20 as older versions
        made them; 1-3 is damaged."""
        eb4.data = {}
        for slot in slots:
            yield from eb4_next()
            eb4.data[slot] = eb4_said()
            if slot == '1-5':
                config.save_json_callbacks.remove(eui_save_note)
            yield from eb4_save(slot, EB4_SCENES[0])
        config.save_json_callbacks.append(eui_save_note)
        eb4_broken('1-3')

    def eb4_saves_work():
        yield 0.4
        yield from eb4_mark_saves()
        said = eb4_said()
        start = eb4_files()
        yield eb4_open('save')
        eb2_check('save: opens on manual saves, six to a page, at the first free slot', eb4_page_slots('save') == ['1-%d' % n for n in range(1, 7)] and _eui_sv.slot.get(('save', 'manual'), '1-4') == '1-4', (eb4_page_slots('save'), eb2_focused_name()))
        pages = [eb4_page_slots('save')]
        for _i in range(5):
            if not eb4_button('save', 'sv_next')[1]:
                break
            yield from eb4_press_id('save', 'sv_next')
            pages.append(eb4_page_slots('save'))
        eb2_check('save: the pages go on as far as there are saves (1-20)', sum(pages, []) == ['1-%d' % n for n in range(1, 21)], pages)
        for how, back, on in (('Page Up and Down', lambda: eb4_key(1073741899), lambda: eb4_key(1073741902)), ('the shoulder buttons', lambda: eb2_pad('pad_leftshoulder_press'), lambda: eb2_pad('pad_rightshoulder_press')),
                              ('the wheel', lambda: eb4_wheel(4), lambda: eb4_wheel(5))):
            a = eb4_page_slots('save')
            back()
            yield 0.4
            b = eb4_page_slots('save')
            on()
            yield 0.4
            eb2_check('save: %s turn the pages' % how, b == pages[-2] and eb4_page_slots('save') == a, (a, b))
        yield from eb4_leave('save')
        eb2_check('looking at saves changes no file', not eb4_changed(start), eb4_changed(start))

        # An empty slot: the first press chooses it, the second saves, with no question.
        yield eb4_open('save')
        yield from eb4_press_id('save', 'sv_1-6')
        eb2_check('save: the first press on a slot only chooses it', not eb4_changed(start) and L('save_n').format(n=6) in eb4_words('save'), eb4_changed(start))
        yield eb4_key(13, 0.7)
        eb2_check('save: pressing it again saves there, and only there', eb4_changed(start) == ['1-6'] and not renpy.get_screen('confirm'), eb4_changed(start))
        eb2_check('save: the player is told', renpy.get_screen('notify') or renpy.get_screen('custom_notification'), sorted(renpy.get_showing_tags('screens')))
        eb2_take('save-done')
        info = eui_save_info('1-6')
        eb2_check('a new save knows its day, time, name and play time', info.state == 'used' and info.title == 'Day 1 · Morning' and info.name == 'Mirae' and info.played, vars(info))
        note = renpy.slot_json('1-6')
        eb2_check('the note holds plain facts only', set(note.get('ell', {})) <= {'day', 'time', 'route', 'name', 'place', 'dlc'} and '_game_runtime' in note, note)

        # Overwriting.
        start, table = eb4_files(), dict(persistent.save_slot_playtime)
        yield from eb4_press_id('save', 'sv_1-2')
        yield eb4_key(13, 0.7)
        asked = ' '.join(eb4_words('confirm')) if renpy.get_screen('confirm') else ''
        eb2_check('overwriting asks first and names the save', L('save_n').format(n=2) in asked and L('confirm_overwrite_title') in asked, asked)
        focused = eb2_focused_name()
        eb2_check('the safe answer has the focus', focused and focused.endswith(L('confirm_cancel')), focused)
        yield eb4_key(13, 0.7)
        eb2_check('Cancel changes no file and stays on the screen', not eb4_changed(start) and renpy.get_screen('save') and not renpy.get_screen('confirm'), eb4_changed(start))
        yield from eb4_press_id('save', 'sv_main', 0.7)
        yield eb4_key(1073741904, 0.2)
        yield eb4_key(13, 0.8)
        eb2_check('Overwrite replaces that save only', eb4_changed(start) == ['1-2'], (eb4_changed(start), eb2_focused_name()))

        # Deleting.
        start = eb4_files()
        yield from eb4_press_id('save', 'sv_1-1')
        yield eb4_key(127, 0.7)
        asked = ' '.join(eb4_words('confirm')) if renpy.get_screen('confirm') else ''
        eb2_check('the Delete key asks first and names the save', L('save_n').format(n=1) in asked, asked)
        eb2_take('save-delete')
        yield eb4_key(EB4_ESC, 0.6)
        eb2_check('Esc keeps the save, and the screen', not eb4_changed(start) and renpy.get_screen('save'), eb4_changed(start))
        yield from eb4_press_id('save', 'sv_delete', 0.7)
        yield eb4_key(1073741904, 0.2)
        yield eb4_key(13, 0.8)
        eb2_check('Delete removes that save only', eb4_changed(start) == ['1-1'] and not renpy.can_load('1-1'), eb4_changed(start))
        eb2_check('its slot is empty again', eui_save_info('1-1').state == 'empty' and not eb4_button('save', 'sv_delete')[1], eui_save_info('1-1').state)
        # The damaged one can be cleared away.
        start = eb4_files()
        yield from eb4_press_id('save', 'sv_1-3')
        yield from eb4_press_id('save', 'sv_delete', 0.7)
        yield eb4_key(1073741904, 0.2)
        yield eb4_key(13, 0.8)
        eb2_check('a damaged save can be deleted', eb4_changed(start) == ['1-3'], eb4_changed(start))
        yield eb4_key(EB4_ESC, 0.8)
        eb2_check('Esc goes back to the same line of the story', eb4_said() == said and not renpy.get_screen('save'), eb4_said())

        # A note that can't be made never stops a save.
        day = store.ell_day
        store.ell_day = 'not a number'
        renpy.save('1-7', extra_info='')
        store.ell_day = day
        eb2_check('a save still works when its note can\'t be made', eui_save_info('1-7').state == 'used' and 'ell' not in renpy.slot_json('1-7'), renpy.slot_json('1-7'))
        eb3.goto = '_eb2_done'
        yield 1

    def eb4_load_one(kind, slot, controller=False):
        """Load a slot through the screen; the game must come back as that save left it."""
        yield from eb4_next(eb4.data[slot])
        press = (lambda: eb2_pad('pad_a_press')) if controller else (lambda: eb4_key(13))
        yield eb4_open('load')
        for wid in ('sv_kind_' + kind, 'sv_' + slot):
            if wid == 'sv_' + slot:
                for _i in range(5):
                    if renpy.get_widget('load', wid) is not None:
                        break
                    way = 'sv_next' if eb4_button('load', 'sv_next')[1] else 'sv_prev'
                    yield from eb4_press_id('load', way)
            eb4_focus('load', wid)
            yield 0.2
            press()
            yield 0.4
        if not renpy.get_screen('confirm'):
            press()
            yield 0.7
        asked = ' '.join(eb4_words('confirm')) if renpy.get_screen('confirm') else ''
        eb2_check('%s: loading over the story asks first and names the save' % slot, eui_save_label(slot) in asked, asked)
        if slot == '1-1':
            eb2_take('load-confirm')
        for _i in range(3):
            if eb2_focused_name() == L('confirm_load_yes'):
                break
            eb2_pad('pad_dpleft_press') if controller else eb4_key(1073741904)
            yield 0.25
        press()
        yield 1.0
        eb2_check('%s loads%s' % (slot, ' with a controller' if controller else ''), eb4_said() == eb4.data[slot] and not renpy.get_screen('load'), (eb4_said(), eb4.data[slot]))

    def eb4_saves_load():
        yield 0.4
        yield from eb4_mark_saves()
        start = eb4_files()
        yield eb4_open('load')
        seen = {}
        for kind in ('manual', 'quick', 'auto'):
            yield from eb4_press_id('load', 'sv_kind_' + kind)
            seen[kind] = eb4_page_slots('load')
        eb2_check('load: quick saves and autosaves can be seen, each kind on its own', seen == {'manual': ['1-19', '1-20'], 'quick': ['quick-1', 'quick-2'], 'auto': ['auto-1']} or
                  (seen['quick'], seen['auto']) == (['quick-1', 'quick-2'], ['auto-1']), seen)
        yield from eb4_press_id('load', 'sv_kind_manual')
        for _i in range(5):
            if not eb4_button('load', 'sv_prev')[1]:
                break
            yield from eb4_press_id('load', 'sv_prev')
        for slot, why in (('1-3', 'damaged'), ('1-4', 'empty')):
            yield from eb4_press_id('load', 'sv_' + slot)
            yield eb4_key(13, 0.4)
            eb2_check('load: a %s slot can\'t be loaded, and says why' % why, not eb4_button('load', 'sv_main')[1] and not renpy.get_screen('confirm') and
                      (L('save_broken_body') if why == 'damaged' else L('save_empty_load')) in eb4_words('load'), eb4_words('load')[:20])
            eb2_check('load: Delete is there only for a file (%s)' % why, eb4_button('load', 'sv_delete')[1] == (why == 'damaged'))
        # The controller's own movement: from card to card, and out with B.
        eb2_pad('pad_dpright_press')
        yield 0.3
        first = eb2_focused_name()
        eb2_pad('pad_dpdown_press')
        yield 0.3
        eb2_check('load: the d-pad moves between the cards', first and eb2_focused_name() and first != eb2_focused_name(), (first, eb2_focused_name()))
        eb2_pad('pad_b_press')
        yield 0.8
        eb2_check('load: B goes back to the story', not renpy.get_screen('load') and renpy.get_screen('say'))
        eb2_check('nothing so far changed a file', not eb4_changed(start), eb4_changed(start))
        for kind, slot, pad in (('manual', '1-1', False), ('manual', '1-5', False), ('manual', '1-20', False), ('quick', 'quick-2', False), ('auto', 'auto-1', False), ('quick', 'quick-1', True)):
            yield from eb4_load_one(kind, slot, pad)
        eb2_check('loading changes no save file', not eb4_changed(start), eb4_changed(start))
        # From the main menu: out goes back there, and loading needs no question because no story is running.
        yield eb4_open('main_menu', 1.0)
        store.main_menu = True
        # The menu's note about its music goes when another screen takes the menu's place.
        for menu in ('extra_credits_board', 'preferences'):
            renpy.show_screen('eui_now_playing', text='Now playing: a test')
            eb4.do = ShowMenu(menu)
            yield 0.9
            eb2_check('the "Now playing" note is not over ' + menu, renpy.get_screen(menu) and not renpy.get_screen('eui_now_playing'), sorted(renpy.get_showing_tags('screens')))
            yield eb4_open('main_menu', 1.0)
        renpy.show_screen('eui_now_playing', text='Now playing: a test')
        eb4.do = ShowMenu('load')
        yield 0.9
        eb2_check('the "Now playing" note is not over it', not renpy.get_screen('eui_now_playing'))
        eb2_check('load opens from the main menu', renpy.get_screen('load') and L('st_back_main_menu') in eb4_words('load'), sorted(renpy.get_showing_tags('screens')))
        eb2_take('load-from-main-menu')
        yield eb4_key(EB4_ESC, 1.0)
        eb2_check('and goes back to it', renpy.get_screen('main_menu') and not renpy.get_screen('load'), sorted(renpy.get_showing_tags('screens')))
        eb4.do = ShowMenu('load')
        yield 0.9
        for wid in ('sv_kind_quick', 'sv_quick-2'):
            yield from eb4_press_id('load', wid)
        yield eb4_key(13, 1.2)
        eb2_check('a save loads from there without a question', eb4_said() == eb4.data['quick-2'] and not renpy.get_screen('confirm'), (eb4_said(), sorted(renpy.get_showing_tags('screens'))))
        store.main_menu = False
        # Continue takes the newest readable save, whatever kind it is.
        eb2_check('the newest save is the same for Continue and for the Newest mark', eui_save_newest() == eui_continue_slot() and eui_continue_slot() == '1-20', eui_continue_slot())
        eb3.goto = '_eb2_done'
        yield 1

    # Saves made by the version before this one (tools copies them in): they list, show their facts, and load.
    def eb4_old_make():
        import json, os
        yield 0.4
        eb4.data = {}
        for slot in ('1-1', '1-11', 'quick-1', 'auto-1'):
            yield from eb4_next()
            eb4.data[slot] = eb4_said()
            yield from eb4_save(slot, EB4_SCENES[1])
        persistent.save_slot_playtime = {1: 3725}
        renpy.save_persistent()
        with open(os.path.join(config.savedir, 'lines.json'), 'w') as f:
            json.dump(eb4.data, f)
        eb2_check('the older version made its saves', len(eb4_files()) == 4, eb4_files())
        eb3.goto = '_eb2_done'
        yield 1

    def eb4_old_load():
        import json, os
        yield 0.4
        eb4.data = json.load(open(os.path.join(config.savedir, 'lines.json')))
        start = eb4_files()
        eb2_check('the older version\'s saves are all there', sorted(eb4_slot_of(start)) == ['1-1', '1-11', 'auto-1', 'quick-1'], start)
        infos = [eui_save_info(s) for s in ('1-1', '1-11', 'quick-1', 'auto-1')]
        eb2_check('each shows its picture, date and play time', all(i.state == 'used' and i.picture is not None and i.when and i.played for i in infos), [vars(i) for i in infos])
        eb2_check('and has none of the new notes', not any('ell' in renpy.slot_json(i.slot) for i in infos))
        yield eb4_open('load')
        eb2_take('load-older-saves')
        yield from eb4_leave('load')
        for kind, slot in (('manual', '1-1'), ('manual', '1-11'), ('quick', 'quick-1'), ('auto', 'auto-1')):
            yield from eb4_load_one(kind, slot)
        eb2_check('loading changed none of them', not eb4_changed(start), eb4_changed(start))
        eb3.goto = '_eb2_done'
        yield 1

    # ------------------------------------------------------------ every language, at the usual and the largest text

    def eb4_language(lang):
        yield 0.4
        for _i in range(5):
            yield eb4_key(13, 0.1)
        yield from eb4_saves()
        persistent.ui_lang = lang
        yield 0.3
        for size in ('100', 'max'):
            eb3_look(size)
            bad, end = [], '-%s%s' % (lang, '' if size == '100' else '-max')
            for screen in ('history', 'save', 'load', 'extra_credits_board', 'showmenu'):
                if screen == 'save':
                    _eui_sv.slot['save', 'manual'] = '1-2'
                elif screen == 'load':
                    _eui_sv.slot['load', 'manual'] = '1-4'
                yield eb4_open(screen, 0.8)
                if screen == 'load':
                    yield from eb4_press_id('load', 'sv_kind_manual', 0.3)
                if screen != 'showmenu':
                    eb2_take({'extra_credits_board': 'credits'}.get(screen, screen) + end)
                bad += eb4_fits(screen, screen)
                if screen == 'load':
                    for kind in ('quick', 'auto'):
                        yield from eb4_press_id('load', 'sv_kind_' + kind, 0.3)
                        bad += eb4_fits(screen, 'load ' + kind)
                    yield from eb4_press_id('load', 'sv_kind_manual', 0.3)
                    yield from eb4_press_id('load', 'sv_1-3', 0.3)
                    bad += eb4_fits(screen, 'load damaged')
                if screen == 'save':
                    yield from eb4_press_id('save', 'sv_main', 0.6)
                    bad += eb4_fits('confirm', 'overwrite prompt') if renpy.get_screen('confirm') else ['no overwrite prompt']
                    yield eb4_key(EB4_ESC, 0.4)
                yield from eb4_leave(screen)
            eb2_check('%s, text %s: everything on the screens fits' % (lang, size), not bad, eb2_json.dumps(bad, ensure_ascii=False)[:5000])
        english = [k for k in eb4_new_keys() if not UI_TEXT.get(lang, {}).get(k)]
        eb2_check('%s has every new text' % lang, not english, english)
        eb3.goto = '_eb4_language_name'
        yield 0.5

    def eb4_new_keys():
        return ['hist_now', 'hist_empty', 'hist_empty_body', 'name_title', 'name_subtitle', 'name_first', 'name_family', 'name_she', 'name_he', 'name_chosen', 'name_empty', 'name_hint', 'name_need_letter',
                'name_cant_show', 'name_confirm', 'name_keyboard', 'cr_created_by', 'cr_contributors', 'cr_music', 'cr_made_with', 'cr_fonts', 'cr_back_extras', 'save_manual', 'save_quick', 'save_auto', 'save_n',
                'save_quick_n', 'save_auto_n', 'save_day', 'save_newest', 'save_chosen', 'save_broken', 'save_broken_body', 'save_empty_body', 'save_empty_load', 'save_others_note', 'save_now', 'save_done',
                'save_action_delete_short', 'save_where', 'save_who', 'save_page', 'save_prev', 'save_next', 'save_none', 'save_none_quick', 'save_none_auto'] + \
               ['save_time_' + t for t in ('morning', 'midday', 'afternoon', 'evening', 'night')] + ['place_' + p for p in ELL_WORLD_LOCATIONS]

    def eb4_language_name(lang):
        yield 0.5
        eb2_plug(True)
        for size in ('100', 'max'):
            eb3_look(size)
            bad = []
            for name, typed in (('typed', 'Mirae'), ('empty', ''), ('refused', 'Мирай'), ('signs', '!!')):
                store.mc_first_name = typed
                renpy.restart_interaction()
                yield 0.35
                if name == 'refused':
                    eb2_take('name-refused-%s%s' % (lang, '' if size == '100' else '-max'))
                bad += eb4_fits('mc_profile_setup', 'name ' + name)
            eb2_check('%s, text %s: the name screen fits, with its keyboard button' % (lang, size), not bad, eb2_json.dumps(bad, ensure_ascii=False)[:4000])
        eb3.goto = '_eb2_done'
        yield 1

label _eb2_part_play:
    python:
        store.main_menu = False
        store.mc_first_name = 'Mirae'
        eb3_start({'history': eb4_history, 'credits': eb4_credits, 'saves:work': eb4_saves_work, 'saves:load': eb4_saves_load,
                   'old:make': eb4_old_make, 'old:load': eb4_old_load}[eb2_part.split('play:')[1]]())
    jump _eb4_talk

label _eb2_part_language:
    python:
        store.main_menu = False
        store.mc_first_name = 'Mirae'
        eb4.lang = eb2_part.split(':')[1]
        eb3_start(eb4_language(eb4.lang))
    jump _eb4_talk

label _eb4_language_name:
    $ eb3_start(eb4_language_name(eb4.lang))
    call screen mc_profile_setup
    jump _eb2_done

label _eb2_part_name:
    $ store.main_menu = False
    $ eb3_start(eb4_name())
label _eb4_name_again:
    scene eb3_scene
    call screen mc_profile_setup
    $ narrator("I am [mc_first_name].")
    jump _eb4_name_again

label _eb4_talk:
    scene eb3_scene
    $ eb4_line = 0
label _eb4_talk_next:
    $ eb3_name = EB4_TALK[eb4_line % len(EB4_TALK)][0]
    $ (eb3_talker if eb3_name else narrator)(EB4_TALK[eb4_line % len(EB4_TALK)][1])
    $ eb4_line += 1
    jump _eb4_talk_next
'''


def missing_letters(game):
    """Letters that EUI_NAME_SHOWN lets into a name but a story font doesn't have: {font: letters}."""
    from fontTools.ttLib import TTFont
    screen = game / 'ui_kit/screens/eui_profile.rpy'
    if not screen.exists():
        return {}
    ranges = ''.join(re.findall(r'"([^"]*)"', re.search(r'define EUI_NAME_SHOWN = \((.*?)\)', screen.read_text(encoding='utf-8'), re.S).group(1))).split()
    wanted = {n for part in ranges for n in range(int(part.split('-')[0], 16), int(part.split('-')[-1], 16) + 1)}
    rv = {}
    for folder in ('cinzel', 'cinzel_decorative', 'lora', 'nunito'):
        files = [f for f in (game / 'fonts').rglob('*') if f.suffix.lower() in ('.ttf', '.otf') and folder.replace('_', '') in str(f.relative_to(game / 'fonts')).lower().replace('_', '').replace('/', '')]
        if not files:
            rv[folder] = 'no font file found'
        for f in files:
            lacking = wanted - set(TTFont(f).getBestCmap())
            if lacking:
                rv[f.name] = ' '.join('%04X' % n for n in sorted(lacking))
    return rv


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--sdk', type=Path)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--part', action='append', help='run only this part (can be repeated)')
    parser.add_argument('--game', type=Path, default=ROOT / 'game', help='the game folder to copy (an older checkout, for "before" pictures)')
    parser.add_argument('--older', type=Path, default=ROOT / 'output/ui-pass2/old-game/game', help='the version whose saves play:old:load loads')
    parser.add_argument('--timeout', type=int, default=150, help='seconds before a part that is stuck is stopped')
    parser.add_argument('--list', action='store_true')
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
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
    with tempfile.TemporaryDirectory(prefix='ell-ui-b3b-') as temp:
        project = Path(temp) / 'game-copy'
        snapshot(args.game, project / 'game')
        patch_start(project, '_eb2_start')
        busy_picture(project / 'game/eb3_busy.png')
        (project / 'game/zz_eb2_test.rpy').write_text(HARNESS, encoding='utf-8')
        compiled = run_hidden(command + [str(project), '--savedir', str(project / 'isolated-saves'), 'compile'], env, 120)
        if compiled.returncode or (project / 'errors.txt').exists():
            failure_details(project, 'b3b')
            raise SystemExit('The game does not compile (exit {}).'.format(compiled.returncode))
        fonts = missing_letters(args.game)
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
            if part == 'play:old:load':
                # The version before this one makes the saves, in its own copy; this one then finds them.
                older = Path(temp) / 'older'
                if not (older / 'part.txt').exists():
                    snapshot(args.older, older / 'game')
                    patch_start(older, '_eb2_start')
                    busy_picture(older / 'game/eb3_busy.png')
                    (older / 'game/zz_eb2_test.rpy').write_text(HARNESS, encoding='utf-8')
                shutil.rmtree(older / 'isolated-saves', ignore_errors=True)
                (older / 'part.txt').write_text('play:old:make')
                made = run_game(command, older, env, 'b3b', timeout=args.timeout)
                if made.returncode:
                    failure_details(older, 'b3b')
                    raise SystemExit('The older version could not make its saves (exit {}).'.format(made.returncode))
                shutil.copytree(older / 'isolated-saves', project / 'isolated-saves')
            completed = run_game(command, project, env, 'b3b', timeout=args.timeout)
            if (project / 'progress.txt').exists():
                shutil.copy2(project / 'progress.txt', out / 'logs' / (part.replace(':', '-') + '.txt'))
            for shot in (project / 'shots').glob('*.png') if (project / 'shots').exists() else []:
                shutil.copy2(shot, shots_out / shot.name)
            if completed.returncode or not (project / 'results.json').exists():
                failure_details(project, 'b3b')
                data = dict(screenshots=[], checks=[dict(name=part + ' runs to its end', ok=False,
                                                        detail='the run stopped (exit {})'.format(completed.returncode))])
            else:
                data = json.loads((project / 'results.json').read_text())
                if data['screenshots']:
                    data['checks'].append(check_size(shots_out, data['screenshots']))
            if part == 'name':
                data['checks'].append(dict(name='every letter a name may have is in every story font', ok=not fonts, detail=str(fonts)))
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
    print('All B3 part 2 checks passed.')


if __name__ == '__main__':
    main()
