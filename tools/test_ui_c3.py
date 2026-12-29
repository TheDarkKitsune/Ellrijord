"""UI Pass 2 Phase C, Stage 3: free roam, the tutorial, the town map, waiting, the reminders, Day 1, the popups and the PC.

    python -B tools/test_ui_c3.py --sdk ../renpy-8.5.1-sdk --output output/ui-pass2/c3/now                     every part
    python -B tools/test_ui_c3.py --sdk ... --output ... --part work:pc --part fit:de_de                       only these

work:world       The real free roam of Day 2, played with the keyboard, the mouse and a controller: room, map, waiting, reminders. What a place costs, when it opens and what looking around changes is as before.
work:tutorial    Every step of the tutorial only takes what it asks for, and leads to the next one; it can be skipped and played again.
work:day1        The bedroom of Day 1 leads to the same scenes with the picture and with the bar; the popups go on with every key and say what the story says.
work:pc          The PC: its apps, windows, wallpapers and texts, with the keyboard, the mouse and a controller.
reach:<n>        Every control of the screens is reached with the arrow keys and with a controller, and is in view when it is.
fit:<language>   Nothing leaves its card, its button or the screen in this language, at normal and at the largest text; high contrast too.
"""
from engine import tool
import test_ui_c1 as c1
import test_ui_c2 as c2

PARTS = ['work:world', 'work:tutorial', 'work:day1', 'work:pc', 'reach:1', 'reach:2', 'reach:3'] + ['fit:' + code for code in c1.LANGUAGES]

HARNESS = c2.HARNESS
for _name in ('work', 'reach', 'fit'):
    HARNESS = HARNESS.replace('label _eb2_part_{}:'.format(_name), 'label _ec2_part_{}:'.format(_name), 1)

HARNESS += r'''
init 1000 python:
    EC3_ROOM, EC3_MAP, EC3_PC = 'ell_world_room', 'ell_world_map', 'ell_world_pc'
    EC3_SCREENS = (EC3_ROOM, EC3_MAP, EC3_PC, 'ell_world_wait', 'ell_world_help', 'bedroom_day1_screen', 'day1_game_ui_popup', 'day1_secret_discovered_popup')
    ec3 = eb3_types.SimpleNamespace(labels=[], screen=None, kwargs={}, result=None, returned=0)
    config.label_callbacks.append(lambda name, abnormal: ec3.labels.append(name))

    # The game calls these screens one at a time. Here they are opened as menus, and the one before would stay under the new one.
    ec3_open_menu = ec1_open
    def ec1_open(screen, wait=0.7, **kwargs):
        for s in EC3_SCREENS:
            if s != screen:
                renpy.hide_screen(s)
        return ec3_open_menu(screen, wait, **kwargs)

    def ec3_at(minutes, place, day=2):
        store.ell_day, store.ell_world_minutes, store.ell_world_location = day, minutes, place
        ell_world_sync_time()

    def ec3_new(**more):
        """Somebody on Day 2, after the tutorial, who has read nothing yet."""
        ec1_player('some')
        eus_quests('some')
        eus_bag('some')
        store.ell_world_unlocked = set(ELL_WORLD_STARTING_LOCATIONS)
        store.ell_world_bulletin_read = False
        store.ell_world_tutorial_active, store.ell_world_tutorial_complete, store.ell_world_tutorial_step = False, True, 0
        store.ell_world_notice = ''
        for k, v in more.items():
            setattr(store, k, v)

    def ec3_roam(minutes, place, wait=0.9):
        """The game's own loop, from here."""
        ec3_at(minutes, place)
        eb3.goto = '_ec3_roam'
        return wait

    def ec3_call(screen, wait=0.8, **kwargs):
        ec3.screen, ec3.kwargs, ec3.result = screen, kwargs, None
        eb3.goto = '_ec3_call'
        return wait

    def ec3_where():
        return ell_world_location, ell_world_minutes

    def ec3_shown():
        return [s for s in (EC3_MAP, 'ell_world_wait', 'ell_world_help', EC3_PC, 'inventory_menu', 'showmenu', 'day1_game_ui_popup', 'say', EC3_ROOM) if renpy.get_screen(s)]

    def ec3_can(screen, wid):
        return eb4_button(screen, wid)[1]

    def ec3_focused(screen):
        now = renpy.display.focus.get_focused()
        return next((i for i in ec1_ids(screen) if renpy.get_widget(screen, i) is now), None)

    def ec3_click(screen, wid, wait=0.5):
        # The mouse moves first: after a controller, that brings back the keys on the buttons, and moves them.
        eb3_mouse('move', 5, 5)
        last = None
        for _i in range(20):
            yield 0.25
            widget = renpy.get_widget(screen, wid)
            f = next((f for f in renpy.display.focus.focus_list if f.widget is widget and f.x is not None), None)
            now = f and (f.x, f.y, f.w, f.h)
            if now and now == last:
                break
            last = now
        for kind in ('move', 'down', 'up'):
            eb3_mouse(kind, f.x + f.w / 2.0, f.y + f.h / 2.0)
        yield wait

    def ec3_talk_on():
        """Goes on until the room is there again."""
        for _i in range(12):
            if not renpy.get_screen('say') and not renpy.get_screen('day1_game_ui_popup'):
                break
            yield eb4_key(13, 0.35)

    # ------------------------------------------------------------ world
    def ec3_world():
        import pygame_sdl2 as pygame
        yield 0.4
        config.developer = False
        store.quick_menu = True
        ec3_new()
        yield ec3_roam(735, 'courtyard')
        before, story = ec1_data(), ec2_story()
        text = ec1_text(EC3_ROOM)
        eb2_check('room: the day, the time and the place are the game\'s', eui_world_when() in text and '12:15' in text and L('place_courtyard') in text, text)
        eb2_check('room: everybody who is here is listed, nobody else', sorted(i[10:] for i in ec1_ids(EC3_ROOM) if i.startswith('world_npc_')) == sorted(ell_world_occupants()) and len(ell_world_occupants()) > 2, ell_world_occupants())
        rows = [i for i in ec1_ids(EC3_ROOM) if i.startswith('world_action_')]
        eb2_check('room: the bar has every action of the game', rows == ['world_action_%s_%s' % (c, t) for _l, c, t in ell_world_room_actions()], (rows, ell_world_room_actions()))
        # The keys, and the way back.
        for key, screen, back in ((pygame.K_m, EC3_MAP, 'world_map_back'), (pygame.K_i, 'inventory_menu', 'hb_back'), (pygame.K_w, 'ell_world_wait', 'world_wait_back'), (pygame.K_h, 'ell_world_help', 'world_help_back')):
            for way in ('its button', 'Esc', 'the controller'):
                yield eb4_key(key, 0.9)
                eb2_check('room: %s opens' % screen, ec3_shown()[0] == screen, ec3_shown())
                if way == 'its button':
                    yield from eb4_press_id(screen, back, 0.9)
                elif way == 'Esc':
                    yield eb4_key(EB4_ESC, 0.9)
                else:
                    eb2_pad('pad_b_press')
                    yield 0.9
                eb2_check('%s: %s leads back to the room' % (screen, way), ec3_shown() == [EC3_ROOM], ec3_shown())
        # A click right after the controller, with the mouse already on the button: the key caps come back, and nothing may move.
        for size in ('100', 'max'):
            eb3_look(size)
            eb2_pad('pad_right_press')
            yield 0.6
            def top():
                on = [renpy.get_widget(EC3_ROOM, i) for i in ('world_map', 'world_inventory', 'world_wait', 'world_help', 'world_pause')]
                return [(int(f.x), int(f.y), int(f.w), int(f.h)) for f in renpy.display.focus.focus_list if f.widget in on]
            pad, caps = top(), 'Esc' in eb4_words(EC3_ROOM)
            x, y = pad[0][0] + pad[0][2] - 12, pad[0][1] + pad[0][3] / 2.0
            eb3_mouse('down', x, y)
            yield 0.6
            eb2_check('room, text %s: the key caps come back with the mouse, and no button moves' % size, not caps and 'Esc' in eb4_words(EC3_ROOM) and len(pad) == 5 and top() == pad, (pad, top()))
            eb3_mouse('up', x, y)
            yield 0.9
            eb2_check('room, text %s: such a click opens the map' % size, ec3_shown()[0] == EC3_MAP, ec3_shown())
            yield eb4_key(EB4_ESC, 0.9)
        eb3_look('100')
        for button, screen in (('world_map', EC3_MAP), ('world_inventory', 'inventory_menu'), ('world_wait', 'ell_world_wait'), ('world_help', 'ell_world_help')):
            yield from ec3_click(EC3_ROOM, button, 0.9)
            eb2_check('room: the button %s opens it with the mouse' % button, ec3_shown()[0] == screen, ec3_shown())
            yield eb4_key(EB4_ESC, 0.9)
        for way in ('Esc', 'its button'):
            yield eb4_key(EB4_ESC, 0.9) if way == 'Esc' else 0.1
            if way != 'Esc':
                yield from eb4_press_id(EC3_ROOM, 'world_pause', 0.9)
            eb2_check('room: %s opens the pause menu' % way, renpy.get_screen('showmenu') is not None, ec3_shown())
            yield eb4_key(EB4_ESC, 0.9)
            eb2_check('and it leads back to the room', ec3_shown() == [EC3_ROOM], ec3_shown())
        changed = dict(ec1_differs(before, ec1_data()), **ec1_differs(story, ec2_story()))
        eb2_check('looking around takes no time and changes nothing', ec3_where() == ('courtyard', 735) and not changed, (ec3_where(), changed))

        # A place that is closed says why.
        ec3_new()
        yield ec3_roam(495, 'school_corridor')
        wid = 'world_action_travel_library'
        yield from eb4_press_id(EC3_ROOM, wid, 0.5)
        eb2_check('room: the closed library says why, and nobody goes there', L('wr_why_bulletin') in ec1_text(EC3_ROOM) and ec3_where() == ('school_corridor', 495), (ec1_text(EC3_ROOM), ec3_where()))
        store.ell_world_unlocked = set(ell_world_unlocked) | {'library'}
        yield ec3_roam(495, 'school_corridor')
        yield from eb4_press_id(EC3_ROOM, wid, 0.9)
        eb2_check('room: once it is open the same button goes there', ell_world_location == 'library', ec3_where())

        # The map: choose, then travel.
        ec3_new()
        yield ec3_roam(735, 'courtyard')
        yield eb4_key(pygame.K_m, 0.9)
        scope = lambda: renpy.get_screen(EC3_MAP).scope['tm_place']
        eb2_check('map: opens on the place where the player is', scope() == 'school_gate' and L('tm_here') in ec1_text(EC3_MAP), scope())
        for d in ELL_WORLD_MAP_DESTINATIONS:
            i, reason = d[0], ell_world_travel_reason(d[0])
            yield from eb4_press_id(EC3_MAP, 'tm_row_' + i, 0.4) if scope() != i else iter(())
            eb2_check('map: %s can be looked at; %s' % (i, 'closed, and it says why' if reason else 'open'),
                      scope() == i and ec3_can(EC3_MAP, 'world_destination_' + i) == (not reason) and ec3_can(EC3_MAP, 'world_map_travel') == (not reason) and (not reason or eui_world_reason(i) in ec1_text(EC3_MAP)), (scope(), reason, ec1_text(EC3_MAP)))
        eb2_check('map: looking at places travels nowhere and takes no time', ec3_where() == ('courtyard', 735) and ec3_shown()[0] == EC3_MAP, ec3_where())
        for way in ('the button', 'pressing it again', 'the mouse on the map', 'the controller'):
            cost = ell_world_travel_cost('town_centre')
            if way == 'the mouse on the map':
                yield from ec3_click(EC3_MAP, 'world_destination_town_centre')
                eb2_check('map: one click only chooses', scope() == 'town_centre' and ec3_where() == ('courtyard', 735), (scope(), ec3_where()))
                yield from ec3_click(EC3_MAP, 'world_destination_town_centre', 0.9)
            elif way == 'the controller':
                eb4_focus(EC3_MAP, 'tm_row_town_centre')
                yield 0.2
                for _i in range(2):
                    eb2_pad('pad_a_press')
                    yield 0.7
            else:
                yield from eb4_press_id(EC3_MAP, 'tm_row_town_centre', 0.4)
                yield from eb4_press_id(EC3_MAP, 'world_map_travel' if way == 'the button' else 'tm_row_town_centre', 0.9)
            eb2_check('map: %s travels, for the %d minutes it says' % (way, cost), ec3_where() == ('town_centre', 735 + cost), ec3_where())
            ec3_new()
            yield ec3_roam(735, 'courtyard')
            yield eb4_key(pygame.K_m, 0.9)
        for minutes, place in ((420, 'bedroom'), (735, 'courtyard'), (1290, 'forest_lake')):
            ec3_at(minutes, place)
            for p in eui_map_places():
                eb2_check('map at %d: %s is %s' % (minutes, p['id'], 'open' if p['ok'] else 'closed'), p['ok'] == (not ell_world_travel_reason(p['id'])) and (p['ok'] or p['words']) and (not p['ok'] or str(ell_world_travel_cost(p['id'])) in p['cost'] or p['cost'] == L('tm_free')), p)
        for i in ELL_WORLD_LOCATIONS:
            hours = eui_world_hours(i)
            eb2_check('the hours of %s are those of the game' % i, all(ell_world_open_at(i, m) == (hours is None or hours[0] <= m <= hours[1] and ell_world_open_at(i, m)) for m in range(0, 1440, 5)) and (hours is None or ell_world_open_at(i, hours[0]) and not ell_world_open_at(i, hours[0] - 1)), hours)

        # Waiting.
        for value, row in ((15, 0), (60, 1), ('next', 2)):
            ec3_new()
            yield ec3_roam(735, 'courtyard')
            until = eui_wait_rows()[row][3]
            yield eb4_key(pygame.K_w, 0.8)
            eb2_check('waiting starts at 15 minutes for the keyboard', ec3_focused('ell_world_wait') == 'world_wait_15', ec3_focused('ell_world_wait'))
            yield from eb4_press_id('ell_world_wait', 'world_wait_' + str(value), 0.9)
            eb2_check('waiting %s: until %s, as it says' % (value, eui_world_time(until)), ec3_where() == ('courtyard', until), (ec3_where(), until))
        ec3_new()
        yield ec3_roam(1380, 'bedroom')
        yield eb4_key(pygame.K_w, 0.8)
        eb2_check('late at night there is nothing to wait for, and it says so', not any(ec3_can('ell_world_wait', 'world_wait_%s' % v) for v in (15, 60, 'next')) and L('wa_late').format(time='23:00') in ec1_text('ell_world_wait') and ec3_can('ell_world_wait', 'world_wait_back'), ec1_text('ell_world_wait'))
        yield eb4_key(EB4_ESC, 0.8)
        eb2_check('and the way back works', ec3_shown() == [EC3_ROOM] and ell_world_minutes == 1380, ec3_shown())

        # People and small finds
        ec3_new()
        yield ec3_roam(735, 'courtyard')
        ec3.labels[:] = []
        yield from ec3_click(EC3_ROOM, 'world_npc_aria', 0.9)
        eb2_check('a press on somebody talks to them', 'ell_world_chat' in ec3.labels, ec3.labels)
        ec3_new()
        persistent.picture_frames_found, persistent.plushies_found = set(), {'cat_plush_1'}
        yield ec3_roam(420, 'bedroom')
        eb2_check('bedroom: only what wasn\'t found can be found', [i for i in ec1_ids(EC3_ROOM) if i.startswith('world_collect_')] == ['world_collect_picture1'], ec1_ids(EC3_ROOM))
        eb4_focus(EC3_ROOM, 'world_collect_picture1')
        yield 0.5
        eb2_check('bedroom: it shows its name when it is chosen', L('wr_look_frame') in ec1_text(EC3_ROOM), ec1_text(EC3_ROOM))
        yield from ec3_click(EC3_ROOM, 'world_collect_picture1', 1.0)
        eb2_check('and a click finds it', unlock_set('picture_frames_found') == {'picture1'}, unlock_set('picture_frames_found'))
        # The keys on the buttons go when a controller is used, which has none for them.
        ec3_new()
        yield ec3_roam(735, 'courtyard')
        caps = lambda: [w for w in eb4_words(EC3_ROOM) if w in ('M', 'I', 'W', 'H', 'Esc')]
        eb2_check('room: the buttons say their keys', caps() == ['M', 'I', 'W', 'H', 'Esc'], caps())
        eb2_plug(True)
        eb2_pad('pad_dpdown_press')
        yield 0.5
        eb2_check('room: not for somebody with a controller', bool(eui_world_key('M')) == bool(caps()), (eui_world_key('M'), caps()))
        eb2_plug(False)
        eb3.goto = '_eb2_done'
        yield 0.3

    # ------------------------------------------------------------ tutorial
    def ec3_tutorial():
        import pygame_sdl2 as pygame
        yield 0.4
        config.developer = False
        steps = [k for k, _w in ELL_WORLD_TUTORIAL]
        now = lambda: steps[ell_world_tutorial_step] if ell_world_tutorial_active else None
        go = dict(map=('world_map', EC3_MAP), inventory=('world_inventory', 'inventory_menu'), pc=('world_action_pc_None', EC3_PC))
        ec3_new(ell_world_tutorial_complete=False, ell_world_tutorial_active=True)
        yield ec3_roam(420, 'bedroom')
        for n, step in enumerate(steps):
            if not renpy.get_screen(EC3_ROOM):
                eb2_check('tutorial %s: the room is there' % step, False, (ec3_shown(), ec3.labels[-4:], eb4_said()))
                break
            text = ec1_text(EC3_ROOM)
            eb2_check('tutorial %s: its words and its number are shown' % step, now() == step and eui_world_tutorial()[1] in text and L('wt_step').format(count=n + 1, total=len(steps)) in text, text)
            can = sorted(i for i in ec1_ids(EC3_ROOM) if i.startswith('world_') and ec3_can(EC3_ROOM, i))
            want = dict(map=['world_map'], inventory=['world_inventory'], pc=['world_action_pc_None', 'world_hotspot_pc'], door=['world_action_travel_hallway', 'world_hotspot_travel']).get(step, ['world_tutorial_next'])
            eb2_check('tutorial %s: only what it asks for can be used, and Skip and Menu' % step, can == sorted(want + ['world_tutorial_skip', 'world_pause']), can)
            for key, screen in ((pygame.K_m, EC3_MAP), (pygame.K_i, 'inventory_menu'), (pygame.K_w, 'ell_world_wait'), (pygame.K_h, 'ell_world_help')):
                if go.get(step, (None, None))[1] != screen:
                    yield eb4_key(key, 0.3)
                    eb2_check('tutorial %s: the key for %s does nothing' % (step, screen), ec3_shown() == [EC3_ROOM] and now() == step, ec3_shown())
            if step in go:
                yield from eb4_press_id(EC3_ROOM, go[step][0], 0.9)
                eb2_check('tutorial %s: it opens' % step, ec3_shown()[0] == go[step][1], ec3_shown())
                if step == 'map':
                    eb2_check('tutorial: on the map nobody travels yet, and it says so', L('tm_tutorial') in ec1_text(EC3_MAP) and not any(ec3_can(EC3_MAP, i) for i in ec1_ids(EC3_MAP) if i.startswith('world_destination_')), ec1_text(EC3_MAP))
                    yield from eb4_press_id(EC3_MAP, 'tm_row_forest', 0.4)
                    yield from eb4_press_id(EC3_MAP, 'tm_row_forest', 0.4)
                    eb2_check('tutorial: also not with a second press', ec3_shown()[0] == EC3_MAP and ell_world_location == 'bedroom', ec3_shown())
                if step == 'pc':
                    eb2_check('tutorial: the minigames of the PC wait, and it says so', not ec3_can(EC3_PC, 'world_pc_minigames') and not ec3_can(EC3_PC, 'pc_taskbar_minigames') and L('pc_mg_later') in eb2_name(renpy.get_widget(EC3_PC, 'world_pc_minigames')), eb2_name(renpy.get_widget(EC3_PC, 'world_pc_minigames')))
                yield eb4_key(EB4_ESC, 0.9)
            else:
                yield from eb4_press_id(EC3_ROOM, want[0], 0.9)
            eb2_check('tutorial %s: leads on' % step, now() == (steps + [None])[n + 1], now())
        eb2_check('tutorial: it is over, and only the way to the hallway was made', ell_world_tutorial_complete and ec3_where() == ('hallway', 420), ec3_where())
        ec3_new()
        yield ec3_roam(420, 'bedroom')
        yield eb4_key(pygame.K_h, 0.8)
        yield from eb4_press_id('ell_world_help', 'world_replay', 0.9)
        eb2_check('tutorial: the reminders play it again', now() == 'welcome', now())
        yield from eb4_press_id(EC3_ROOM, 'world_tutorial_skip', 0.9)
        eb2_check('tutorial: and it can be skipped', now() is None and ec3_can(EC3_ROOM, 'world_wait'), now())
        ec3_new()
        yield ec3_roam(735, 'courtyard')
        yield eb4_key(pygame.K_h, 0.8)
        eb2_check('away from home the reminders don\'t offer it', 'world_replay' not in ec1_ids('ell_world_help'), ec1_ids('ell_world_help'))
        eb3.goto = '_eb2_done'
        yield 0.3

    # ------------------------------------------------------------ day 1
    def ec3_day1():
        yield 0.4
        config.developer = False
        room = 'bedroom_day1_screen'
        ec3_new()
        ec3_at(420, 'bedroom', 1)
        for dressed in (False, True):
            store.bedroom_clothes_taken = dressed
            for spot in EUI_DAY1_SPOTS:
                for way in ('day1_action_', 'day1_spot_', 'the mouse'):
                    yield ec3_call(room)
                    ec3.labels[:] = []
                    if way == 'the mouse':
                        yield from ec3_click(room, 'day1_action_' + spot[0], 0.5)
                    else:
                        yield from eb4_press_id(room, way + spot[0], 0.5)
                    eb2_check('Day 1%s: %s leads to %s' % (', dressed' if dressed else '', way, spot[0]), spot[0] in ec3.labels, ec3.labels)
        for plush, introduced, want in ((set(), True, 2), ({'cat_plush_1'}, True, 1), (set(), False, 1)):
            persistent.plushies_found, store.day1_plushie_system_introduced = set(plush), introduced
            yield ec3_call(room)
            finds = [i for i in ec1_ids(room) if i.startswith('day1_spot_day1_secret')]
            eb2_check('Day 1: what can be found, with %s found and the plushies %s' % (plush or 'nothing', 'known' if introduced else 'not known yet'), len(finds) == want, finds)
        yield ec3_call(room)
        yield eb4_key(EB4_ESC, 0.8)
        eb2_check('Day 1: Esc opens the pause menu', renpy.get_screen('showmenu') is not None, ec3_shown())
        yield eb4_key(EB4_ESC, 0.8)
        yield from eb4_press_id(room, 'day1_menu', 0.8)
        eb2_check('Day 1: and so does Menu', renpy.get_screen('showmenu') is not None, ec3_shown())
        yield eb4_key(EB4_ESC, 0.8)

        popups = [('day1_game_ui_popup', dict(title='NEW QUEST OBTAINED', subtitle="Tsuki's Lost Plushies", body='Words of the story.'), (L('pp_new_quest'), "Tsuki's Lost Plushies", 'Words of the story.')),
                  ('day1_game_ui_popup', dict(title='NEW ROUTES AVAILABLE', subtitle='Library and Riverside Park', body='You can reach the library through the school corridor and the park from your map.'), (L('pp_new_routes'), L('pp_routes_title'), L('pp_routes_body'))),
                  ('day1_game_ui_popup', dict(title='PLUSHIE FOUND', subtitle="Tsuki's Cat Plush", body="You found one."), (L('pp_plushie'), "Tsuki's Cat Plush", 'You found one.')),
                  ('day1_game_ui_popup', dict(title='SOMETHING ELSE [x]'), ('SOMETHING ELSE [x]',)),
                  ('day1_secret_discovered_popup', dict(image_path='secrets/Picture Frames/picture1.png'), (L('pp_secret'), L('pp_secret_body')))]
        for screen, kwargs, words in popups:
            # Enter comes right after the mouse, when nothing has the focus. After Enter, the button has it again.
            for way, press in (('the mouse', None), ('Enter', lambda: eb4_key(13, 0)), ('Esc', lambda: eb4_key(EB4_ESC, 0)), ('A of the controller', lambda: eb2_pad('pad_a_press')), ('B of the controller', lambda: eb2_pad('pad_b_press'))):
                yield ec3_call(screen, 1.0, **kwargs)
                name = kwargs.get('title', 'secret')
                if way == 'Esc':
                    text = ec1_text(screen)
                    eb2_check('popup %s: says everything' % name, all(w in text for w in words), (words, text))
                    eb2_check('popup %s: Continue has the focus, and a screen reader hears all of it' % name, ec3_focused(screen) == 'popup_continue' and all(w in eb2_name(renpy.get_widget(screen, 'popup_continue')) for w in words), eb2_name(renpy.get_widget(screen, 'popup_continue')))
                if press:
                    press()
                    yield 0.6
                else:
                    yield from ec3_click(screen, 'popup_continue', 0.6)
                eb2_check('popup %s: %s goes on' % (name, way), not renpy.get_screen(screen) and ec3.returned == ec3.asked, ec3_shown())
        eb3.goto = '_eb2_done'
        yield 0.3

    # ------------------------------------------------------------ pc
    def ec3_pc():
        import pygame_sdl2 as pygame
        yield 0.4
        config.developer = False
        store.quick_menu = True
        persistent.ell_pc_wallpaper = 'moonlight'
        ec3_new()
        yield ec3_roam(615, 'bedroom')
        yield from eb4_press_id(EC3_ROOM, 'world_hotspot_pc', 0.9)
        s = EC3_PC
        pc = lambda: renpy.get_screen(s).scope['pc']
        eb2_check('PC: the desk opens it, empty, with the time of the game', renpy.get_screen(s) and not pc().opened and '10:15' in ec1_text(s) and L('save_day').format(day=2) in ec1_text(s), ec1_text(s))
        eb2_check('PC: the keyboard starts at the first app', ec3_focused(s) == 'world_pc_tab_bulletin', ec3_focused(s))
        before, story = ec1_data(), ec2_story()
        shortcuts = dict(bulletin='world_pc_tab_bulletin', routine='world_pc_tab_routine', journal='world_pc_tab_journal', minigames='world_pc_minigames', personalise='pc_taskbar_personalise')
        first = dict(bulletin='world_pc_read', routine='pc_person_hana', journal='pc_close_journal', minigames='pc_open_game_library', personalise='pc_wallpaper_moonlight')
        for app, wid in shortcuts.items():
            yield from eb4_press_id(s, wid, 0.6)
            eb2_check('PC: %s opens in front, and the keyboard goes on inside it' % app, pc().active == app and ec3_focused(s) == first[app] and eui_pc_name(app) in ec1_text(s), (pc().active, ec3_focused(s)))
        def others():
            """Controls of windows that are not in front, which the direction keys could reach."""
            found = []
            for app in pc().visible[:-1]:
                renpy.get_widget(s, 'pc_window_' + app).visit_all(lambda d: found.append((app, eb2_name(d))) if isinstance(d, renpy.display.behavior.Button) and d.style.keyboard_focus else None)
            return found
        eb2_check('PC: with five windows open, the direction keys only reach the one in front', len(pc().visible) == 5 and not others(), others())
        x, y, w, h = eb3_rect(renpy.get_widget(s, 'pc_window_bulletin'))
        yield from eb3_click(x + 24, y + 300)
        yield 0.5
        eb2_check('PC: a click on a window behind brings it to the front', pc().active == 'bulletin' and not others(), (pc().active, others()))
        for want in ('routine', 'journal'):
            yield eb4_key(pygame.K_TAB, 0.6, mod=pygame.KMOD_CTRL)
            eb2_check('PC: Ctrl + Tab brings the next one: ' + want, pc().active == want, pc().active)
        yield from eb4_press_id(s, 'pc_minimise_journal', 0.6)
        eb2_check('PC: Minimise puts it away and keeps it open', 'journal' in pc().opened and 'journal' not in pc().visible and L('pc_is_small') in eb2_name(renpy.get_widget(s, 'pc_taskbar_journal')), eb2_name(renpy.get_widget(s, 'pc_taskbar_journal')))
        yield from ec3_click(s, 'pc_taskbar_journal', 0.6)
        eb2_check('PC: the bar brings it back', pc().active == 'journal' and L('pc_is_active') in eb2_name(renpy.get_widget(s, 'pc_taskbar_journal')), eb2_name(renpy.get_widget(s, 'pc_taskbar_journal')))
        yield from ec3_click(s, 'pc_close_journal', 0.6)
        eb2_check('PC: Close closes it', 'journal' not in pc().opened and eui_pc_state(pc(), 'journal') is None, pc().opened)
        # Dragged with the mouse, by its bar.
        app = pc().active
        x, y = pc().position(app)
        eb3_mouse('move', x + 300, y + 30)
        yield 0.15
        eb3_mouse('down', x + 300, y + 30)
        yield 0.15
        for step in range(1, 9):
            eb3_mouse('move', x + 300 - 20 * step, y + 30 + 8 * step)
            yield 0.05
        eb3_mouse('up', x + 140, y + 94)
        yield 0.6
        moved = pc().position(app)
        eb2_check('PC: a window is moved with the mouse, and stays there', abs(moved[0] - (x - 160)) <= 25 and abs(moved[1] - (y + 64)) <= 25 and tuple(eb3_rect(renpy.get_widget(s, 'pc_window_' + app))[:2]) == tuple(moved), ((x, y), moved))
        # Everybody's day, from the game's own list.
        yield from eb4_press_id(s, 'pc_taskbar_routine', 0.6)
        for npc, rows in ELL_WORLD_SCHEDULES.items():
            yield from eb4_press_id(s, 'pc_person_' + npc, 0.35)
            text = ec1_text(s)
            eb2_check('PC, routines: %s\'s day is the game\'s' % npc, L('pc_rt_title').format(name=eui_plain(ELL_WORLD_NPCS[npc]['name'])) in text and all(eui_world_time(a) + '–' + eui_world_time(b) in text and eui_world_place(p) in text for a, b, p in rows), text)
        yield from eb4_press_id(s, 'pc_minimise_routine', 0.6)
        yield from eb4_press_id(s, 'pc_taskbar_routine', 0.6)
        eb2_check('PC, routines: the chosen person stays chosen', pc().person == npc and ec3_focused(s) == 'pc_person_' + npc, (pc().person, ec3_focused(s)))
        changed = dict(ec1_differs(before, ec1_data()), **ec1_differs(story, ec2_story()))
        eb2_check('PC: opening, moving and reading took no time and changed nothing', ell_world_minutes == 615 and not changed, changed)
        # Wallpapers
        yield from eb4_press_id(s, 'pc_taskbar_personalise', 0.6)
        for paper in ('daylight', 'twilight'):
            yield from eb4_press_id(s, 'pc_wallpaper_' + paper, 0.5)
            eb2_check('PC, wallpaper: %s is a preview first' % paper, pc().preview == paper and persistent.ell_pc_wallpaper != paper and L('pc_wp_preview') in ec1_text(s) and L('pc_wp_%s_body' % paper) in ec1_text(s) and ec3_focused(s) == 'pc_wallpaper_' + paper, ec1_text(s))
            yield from eb4_press_id(s, 'pc_apply_wallpaper', 0.6)
            eb2_check('PC, wallpaper: Apply changes it, and the focus stays', persistent.ell_pc_wallpaper == paper and L('pc_wp_current') in ec1_text(s) and ec3_focused(s) == 'pc_apply_wallpaper', (persistent.ell_pc_wallpaper, ec3_focused(s)))
        real = ELL_PC_WALLPAPERS
        store.ELL_PC_WALLPAPERS = real + (dict(id='later', name='A later one', image=real[0]['image'], description='Its own words.', unlock=lambda: False, unlock_hint='A hint.'),)
        renpy.restart_interaction()
        yield 0.5
        eb2_check('PC, wallpaper: one that is locked says so, and can\'t be chosen', not ec3_can(s, 'pc_wallpaper_later') and 'A later one' in ec1_text(s) and L('wr_locked') in ec1_text(s), ec1_text(s))
        store.ELL_PC_WALLPAPERS = real
        # The bulletin costs its five minutes and opens the two places.
        yield from eb4_press_id(s, 'pc_taskbar_bulletin', 0.6)
        yield from eb4_press_id(s, 'world_pc_read', 0.9)
        yield from ec3_talk_on()
        yield 0.4
        eb2_check('PC, bulletin: reading takes five minutes, opens the two places and leads back', ell_world_minutes == 620 and {'library', 'park'} <= set(ell_world_unlocked) and renpy.get_screen(s) and '10:20' in ec1_text(s) and L('pc_bl_done') in ec1_text(s) and 'world_pc_read' not in ec1_ids(s), (ell_world_minutes, ec1_text(s) if renpy.get_screen(s) else ec3_shown()))
        yield from eb4_press_id(s, 'pc_taskbar_minigames', 0.6)
        yield from eb4_press_id(s, 'pc_open_game_library', 0.9)
        eb2_check('PC, minigames: the library of games opens', renpy.get_screen('ell_minigames_menu') is not None, ec3_shown())
        yield from eb4_press_id('ell_minigames_menu', 'minigame_back', 0.9)
        eb2_check('and leads back to the same windows', renpy.get_screen(s) and pc().active == 'minigames' and 'routine' in pc().opened, ec3_shown())
        # Pause menu, and leaving.
        for way in ('F1', 'pc_menu'):
            if way == 'F1':
                yield eb4_key(pygame.K_F1, 0.9)
            else:
                yield from eb4_press_id(s, way, 0.9)
            eb2_check('PC: %s opens the pause menu' % way, renpy.get_screen('showmenu') is not None, ec3_shown())
            yield eb4_key(EB4_ESC, 0.9)
        for way in ('Esc', 'the controller', 'world_pc_close'):
            if not renpy.get_screen(s):
                yield from eb4_press_id(EC3_ROOM, 'world_action_pc_None', 0.9)
            if way == 'Esc':
                yield eb4_key(EB4_ESC, 0.9)
            elif way == 'the controller':
                eb2_pad('pad_b_press')
                yield 0.9
            else:
                yield from eb4_press_id(s, way, 0.9)
            eb2_check('PC: %s leads back to the room' % way, ec3_shown() == [EC3_ROOM] and quick_menu and ell_world_minutes == 620, ec3_shown())
        # The journal belongs to the story.
        store.mc_gender, store.day1_akari_dream_seen = 'female', True
        for told, words in ((False, 'Maybe I should ask Mum'), (True, 'Mum suggested writing')):
            store.day2_hana_dream_discussed = told
            yield ec3_call(s, desktop=EllPCDesktop('journal'))
            eb2_check('PC, journal: %s' % words, words in ec1_text(s) and 'Sunlight through branches' in ec1_text(s), ec1_text(s))
        eb3.goto = '_eb2_done'
        yield 0.3

    # ------------------------------------------------------------ reach
    def ec3_desk(*apps):
        pc = EllPCDesktop()
        for app in apps:
            pc.open(app)
        return pc

    # (screen, its arguments, the keys of its lists, (minutes, place))
    EC3_REACH = [
        lambda: [('ell_world_room', {}, eui_room_keys, (735, 'courtyard')), ('ell_world_room', {}, eui_room_keys, (420, 'bedroom')), ('bedroom_day1_screen', {}, None, (420, 'bedroom'))],
        lambda: [('ell_world_map', {}, eui_map_keys, (735, 'courtyard')), ('ell_world_wait', {}, None, (735, 'courtyard')), ('ell_world_help', {}, None, (420, 'bedroom'))],
        lambda: [('ell_world_pc', dict(desktop=ec3_desk()), eui_pc_keys, (420, 'bedroom'))] + [('ell_world_pc', dict(desktop=ec3_desk(a)), eui_pc_keys, (420, 'bedroom')) for a in ('bulletin', 'routine', 'minigames', 'personalise')]]

    def ec3_reach(group):
        yield 0.4
        config.developer = False
        for size in ('100', 'max'):
            eb3_look(size)
            for screen, args, keys, at in EC3_REACH[group]():
                ec3_new()
                ec3_at(*at)
                yield ec1_open(screen, 0.9, **args)
                name = screen + (' ' + args['desktop'].active if args and args['desktop'].active else '')
                for way, send in (('keys', eb2_send_key), ('controller', eb2_send_pad)):
                    if way == 'controller' and size == 'max':
                        continue
                    yield from ec1_walk('%s in %s, text %s, %s' % (name, at[1], size, way), screen, keys, send)
        eb3.goto = '_eb2_done'
        yield 0.3

    # ------------------------------------------------------------ fit
    # What can be used in the picture of a room lies under the bar and under the smaller things in it, and a window lies on the
    # one behind it: these may overlap. Everything else may not.
    ec3_all_fits = eb4_fits
    def eb4_fits(screen, where):
        import re
        bad = ec3_all_fits(screen, where)
        areas = [r[2] for r in EUI_WORLD_SPOTS] + [r[3] for r in EUI_WORLD_FINDS] + [r[1] for r in EUI_DAY1_SPOTS] + [r[1] for r in eui_day1_finds()] if screen in (EC3_ROOM, 'bedroom_day1_screen') else []
        if screen == EC3_PC:
            pc = renpy.get_screen(screen).scope['pc']
            if len(pc.visible) > 1:
                return [b for b in bad if ' overlap: ' not in b and ' lies on ' not in b]
            areas = [eb3_rect(renpy.get_widget(screen, 'pc_under_' + app)) for app in pc.visible]
        return [b for b in bad if not ((' overlap: ' in b or ' lies on ' in b) and any(str(tuple(a)) in b for a in areas if a))]

    def ec3_views():
        store.quick_menu = False
        store.mc_first_name = 'Maximiliane'
        ec3_new()
        def room(minutes, place, name, screen=EC3_ROOM, **args):
            ec3_at(minutes, place, args.pop('day', 2))
            return name, screen, args, {}
        for minutes, place in ((420, 'bedroom'), (430, 'kitchen'), (495, 'school_corridor'), (510, 'classroom'), (735, 'courtyard'), (1110, 'forest_lake'), (1290, 'bedroom')):
            yield room(minutes, place, 'room-%s-%d' % (place, minutes))
        for n, (step, _w) in enumerate(ELL_WORLD_TUTORIAL):
            store.ell_world_tutorial_active, store.ell_world_tutorial_step = True, n
            yield room(425, 'bedroom', 'tutorial-' + step)
        yield room(425, 'bedroom', 'map-tutorial', EC3_MAP, tutorial=True)
        store.ell_world_tutorial_active = False
        for minutes, place in ((420, 'bedroom'), (735, 'courtyard'), (1290, 'forest_lake')):
            for chosen in ('school_gate', 'park', 'forest_lake'):
                ec3_at(minutes, place)
                yield 'map-%d-%s' % (minutes, chosen), EC3_MAP, {}, dict(tm_place=chosen)
        yield room(735, 'courtyard', 'wait', 'ell_world_wait')
        yield room(1380, 'bedroom', 'wait-late', 'ell_world_wait')
        yield room(420, 'bedroom', 'help-home', 'ell_world_help')
        yield room(735, 'courtyard', 'help-away', 'ell_world_help')
        store.bedroom_clothes_taken, store.day1_plushie_system_introduced = True, True
        persistent.plushies_found = set()
        yield room(420, 'bedroom', 'day1-room', 'bedroom_day1_screen', day=1)
        for name, args in (('quest', dict(title='NEW QUEST OBTAINED', subtitle="Tsuki's Lost Plushies", body='Hidden plushies are scattered across different locations. Keep an eye out while exploring and collect them when you find them.')),
                           ('routes', dict(title='NEW ROUTES AVAILABLE', subtitle='Library and Riverside Park', body='You can reach the library through the school corridor and the park from your map.')), ('plushie', dict(title='PLUSHIE FOUND', subtitle="Tsuki's Cat Plush", body="You found one of Tsuki's lost plushies."))):
            yield 'popup-' + name, 'day1_game_ui_popup', args, {}
        yield 'popup-secret', 'day1_secret_discovered_popup', dict(image_path='secrets/Picture Frames/picture1.png'), {}
        persistent.ell_pc_wallpaper = 'moonlight'
        yield room(960, 'bedroom', 'pc', EC3_PC, desktop=ec3_desk())
        for app in ('bulletin', 'routine', 'journal', 'minigames', 'personalise'):
            yield room(960, 'bedroom', 'pc-' + app, EC3_PC, desktop=ec3_desk(app))
        yield room(960, 'bedroom', 'pc-windows', EC3_PC, desktop=ec3_desk('bulletin', 'personalise', 'routine'))
        store.ell_world_bulletin_read = True
        preview = ec3_desk('personalise')
        preview.preview = 'daylight'
        yield room(960, 'bedroom', 'pc-bulletin-read', EC3_PC, desktop=ec3_desk('bulletin'))
        yield room(960, 'bedroom', 'pc-preview', EC3_PC, desktop=preview)

    def ec3_loose(screen):
        """[(text, displayable)]: the words that are not on a button. A hint often says the same as one."""
        found, inside = [], set()
        def look_at(d):
            if isinstance(d, renpy.text.text.Text):
                found.append(d)
            elif isinstance(d, renpy.display.behavior.Button):
                d.visit_all(lambda c: inside.add(id(c)))
        renpy.get_screen(screen).visit_all(look_at)
        return [(''.join(str(t) for t in d.text), d) for d in found if id(d) not in inside]

    def ec3_hints(look, bad):
        """The names and reasons that show for what has the focus: whole on the screen, and not on a button."""
        for screen, at, prefixes in ((EC3_ROOM, (420, 'bedroom'), ('world_hotspot_', 'world_collect_')), ('bedroom_day1_screen', (420, 'bedroom'), ('day1_spot_',)), (EC3_ROOM, (495, 'school_corridor'), ('world_action_travel_library',)), (EC3_ROOM, (735, 'courtyard'), ('world_npc_aria',)), (EC3_PC, (960, 'bedroom'), ('pc_taskbar_',))):
            ec3_new()
            persistent.picture_frames_found, persistent.plushies_found = set(), set()
            ec3_at(*at)
            yield ec1_open(screen, 0.5, **(dict(desktop=ec3_desk()) if screen == EC3_PC else {}))
            eb4_focus(screen, {EC3_ROOM: 'world_pause', EC3_PC: 'pc_menu'}.get(screen, 'day1_menu'))
            yield 0.4
            before = [w for w, _d in ec3_loose(screen)]
            for wid in [i for i in ec1_ids(screen) if i.startswith(prefixes)]:
                eb4_focus(screen, wid)
                yield 0.4
                here = renpy.get_widget(screen, wid)
                new, old = [], list(before)
                for w, d in ec3_loose(screen):
                    if w in old:
                        old.remove(w)
                    else:
                        new.append(d)
                if not new:
                    bad.append('%s shows nothing' % wid)
                    continue
                for d in new:
                    r = eb3_rect(d)
                    if not r or r[0] < 8 or r[1] < 8 or r[0] + r[2] > 1912 or r[1] + r[3] > 1072:
                        bad.append('%s: its words leave the screen: %s' % (wid, r))
                    else:
                        r = (r[0], r[1] + r[3] // 6, r[2], int(r[3] * 4 / 6 / max(1.0, _preferences.font_line_spacing)))
                        for b in eb3_buttons(screen):
                            if eb3_overlap(r, b[3]) and 'spot' not in str(getattr(here, 'tooltip', '')) and b[3][3] < 140 or eb3_overlap(r, b[3]) and b[3][3] < 75:
                                bad.append('%s: its words lie on %s: %s %s' % (wid, b[1][:40], r, b[3]))
            eb2_take('hint-%s-%s%s' % (screen, at[1], look))
            yield 0.1

label _ec3_roam:
    $ renpy.set_return_stack([])
    jump day2_free_roam

label _ec3_call:
    $ renpy.set_return_stack([])
    scene eb3_scene
    $ ec3.asked = ec3.returned + 1
    $ ec3.result = renpy.call_screen(ec3.screen, **ec3.kwargs)
    $ ec3.returned += 1
    jump _eb4_talk

label _eb2_part_work:
    python:
        store.main_menu = False
        store.mc_first_name = 'Mirae'
        eb3_start({'world': ec3_world, 'tutorial': ec3_tutorial, 'day1': ec3_day1, 'pc': ec3_pc}[eb2_part.split(':')[1]]())
    jump _eb4_talk

label _eb2_part_reach:
    python:
        store.main_menu = False
        eb3_start(ec3_reach(int(eb2_part.split(':')[1]) - 1))
    jump _eb4_talk

label _eb2_part_fit:
    python:
        store.main_menu = False
        eb3_start(ec1_fit(eb2_part.split(':')[1], ec3_views, ec3_hints, ('wr_', 'wt_', 'tm_', 'wa_', 'hl_', 'pp_', 'pc_'), 100))
    jump _eb4_talk
'''


if __name__ == '__main__':
    tool(lambda: c1.main(HARNESS, PARTS, 'c3', 'Stage 3', __doc__))
