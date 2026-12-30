"""UI Pass 2 Phase C, Stage 4: the list of minigames, Tsuki's Memory Challenge and fishing.

    python -B tools/test_ui_c4.py --sdk ../renpy-8.5.1-sdk --output output/ui-pass2/c4/now                     every part
    python -B tools/test_ui_c4.py --sdk ... --output ... --part work:fishing --part fit:de_de                  only these

work:games       The list shows the games there are, opens each with the keyboard, a controller and the mouse, and leads back.
work:memory      A whole board with the direction keys and Enter alone, another with a controller alone: the focus never gets lost. Restart, rules, saving, leaving. A personal best counts, also when somebody plays on.
work:fishing     Fishing without a mouse, in the real game: from the setup to the results. Keys, directional buttons and sticks move the hook, by the same rules; pause and every question.
work:rules       The same lake, once with the mouse and once with the keys, ends the same: catches, score, bait. A session can be won with the keys. What is kept, and what is said about it (bugs #27 and #28).
reach:<n>        Every control of the screens is reached with the arrow keys and with a controller, and is in view when it is.
fit:<language>   Nothing leaves its card, its button or the screen in this language, at normal and at the largest text; high contrast too.
"""
from textwrap import dedent, indent

from capture_ui_stage4 import STATES
from engine import tool
import test_ui_c1 as c1
import test_ui_c3 as c3

PARTS = ['work:games', 'work:memory', 'work:fishing', 'work:rules', 'reach:1', 'reach:2', 'reach:3', 'reach:4'] + ['fit:' + code for code in c1.LANGUAGES]

# The boards, the lakes and the results of the pictures.
PLAYERS = indent(dedent(STATES[STATES.index('        def eus_board('):STATES.index("        eus_at(2, 735, 'courtyard')")]), '    ')

HARNESS = c3.HARNESS
for _name in ('work', 'reach', 'fit'):
    HARNESS = HARNESS.replace('label _eb2_part_{}:'.format(_name), 'label _ec3_part_{}:'.format(_name), 1)

HARNESS += '\ninit 1000 python:\n' + PLAYERS + r'''
    EC4_GAMES, EC4_BOARD, EC4_LAKE = 'ell_minigames_menu', 'ellrijord_memory_screen', 'ell_fishing_play'
    EC4_SCREENS = (EC4_GAMES, 'ell_memory_setup', EC4_BOARD, 'ell_memory_instructions', 'ell_memory_restart_confirm', 'ell_fishing_setup', 'ell_fishing_tutorial', EC4_LAKE, 'ell_fishing_results', 'ell_fishing_journal_screen')
    EC3_SCREENS = EC3_SCREENS + EC4_SCREENS
    ec4 = eb3_types.SimpleNamespace(hold=False, label=None, args={}, result='nothing yet')

    # Opened as a menu for reach and fit, the board would close with its first second. There its clock can be stopped.
    ec4_return = Return
    def Return(value=None):
        if value in (('tick', None), ('hide', None)):
            return Function(lambda: None if ec4.hold else value)
        return ec4_return(value)

    def ec4_run(label, wait=1.0, **args):
        ec4.label, ec4.args, ec4.result = label, args, 'nothing yet'
        eb3.goto = '_ec4_run'
        return wait

    def ec4_got(key):
        return ec4.result.get(key) if hasattr(ec4.result, 'get') else ec4.result

    def ec4_new(minutes=960, place='bedroom', **more):
        ec3_new(**more)
        ec3_at(minutes, place)
        persistent.ell_memory_bests, persistent.ell_fishing_best = {}, 0
        store.ell_fishing_journal, store.ell_fishing_pending, store.ell_fishing_claimed, store.ell_fishing_tutorial_seen = {}, {}, set(), False
        store.ell_fishing_rods, store.ell_fishing_rod = {'wooden'}, 'wooden'
        store.quick_menu = True

    def ec4_top():
        return next((s for s in ('save', 'load', 'showmenu', 'ell_fishing_journal_screen', 'ell_memory_instructions', 'ell_memory_restart_confirm', 'ell_fishing_tutorial', EC4_LAKE, 'ell_fishing_results', 'ell_fishing_setup', EC4_BOARD, 'ell_memory_setup', EC4_GAMES, EC3_ROOM) if renpy.get_screen(s)), None)

    def ec4_ok(way):
        if way == 'controller':
            eb2_pad('pad_a_press')
        else:
            eb4_key(13, 0)

    def ec4_back(way):
        if way == 'controller':
            eb2_pad('pad_b_press')
        else:
            eb4_key(EB4_ESC, 0)

    def ec4_send(way):
        return eb2_send_pad if way == 'controller' else eb2_send_key

    def ec4_walk_to(screen, wid, way, most=14):
        """Only with presses of a direction, towards it: True when it got there."""
        send = ec4_send(way)
        want = eb3_rect(renpy.get_widget(screen, wid))
        for _i in range(most):
            now = ec3_focused(screen)
            if now == wid:
                break
            here = eb3_rect(renpy.get_widget(screen, now)) if now else None
            if here is None:
                send('down')
            else:
                dx, dy = want[0] + want[2] / 2 - here[0] - here[2] / 2, want[1] + want[3] / 2 - here[1] - here[3] / 2
                sideways = abs(dy) < 30 or (want[1] > here[1] - 30 and False)
                send(('right' if dx > 0 else 'left') if sideways else ('down' if dy > 0 else 'up'))
            yield 0.16
        eb2_check('%s: %s is reached with the %s' % (screen, wid, way), ec3_focused(screen) == wid, ec3_focused(screen))

    # ------------------------------------------------------------ games
    def ec4_games():
        yield 0.4
        config.developer = False
        ec4_new()
        before, story = ec1_data(), ec2_story()
        yield ec4_run('ell_minigames')
        text = ec1_text(EC4_GAMES)
        eb2_check('games: every minigame there is, and no other', sorted('minigame_' + i for i in ELL_MINIGAMES) == sorted(i for i in ec1_ids(EC4_GAMES) if i in ['minigame_' + k for k in ELL_MINIGAMES] or i.startswith('minigame_') and i not in ('minigame_save', 'minigame_pause', 'minigame_back')), ec1_ids(EC4_GAMES))
        eb2_check('games: names and progress', L('mg_memory') in text and L('mg_fishing') in text and L('mg_fishing_state').format(count=0, total=len(ELL_FISHING_SPECIES)) in text, text)
        eb2_check('games: the first game has the focus', ec3_focused(EC4_GAMES) == 'minigame_tsuki_memory', ec3_focused(EC4_GAMES))
        for way in ('keyboard', 'controller', 'mouse'):
            for game, setup in (('forest_fishing', 'ell_fishing_setup'), ('tsuki_memory', 'ell_memory_setup')):
                if way == 'mouse':
                    yield from ec3_click(EC4_GAMES, 'minigame_' + game, 0.8)
                else:
                    yield from ec4_walk_to(EC4_GAMES, 'minigame_' + game, way)
                    ec4_ok(way)
                    yield 0.8
                eb2_check('games: %s opens %s' % (way, game), ec4_top() == setup, ec4_top())
                if way == 'mouse':
                    yield from ec3_click(setup, 'fishing_return' if game == 'forest_fishing' else 'minigame_back', 0.8)
                else:
                    ec4_back(way)
                    yield 0.8
                eb2_check('games: %s leads back from %s' % (way, game), ec4_top() == EC4_GAMES, ec4_top())
        for wid, screen in (('minigame_save', 'save'), ('minigame_pause', 'showmenu')):
            yield from eb4_press_id(EC4_GAMES, wid, 0.9)
            eb2_check('games: %s opens' % screen, ec4_top() == screen, ec4_top())
            yield eb4_key(EB4_ESC, 0.9)
            eb2_check('games: and leads back', ec4_top() == EC4_GAMES, ec4_top())
        changed = dict(ec1_differs(before, ec1_data()), **ec1_differs(story, ec2_story()))
        eb2_check('games: looking around changes nothing', not changed, changed)
        for way in ('its button', 'Esc', 'controller'):
            if ec4_top() != EC4_GAMES:
                yield ec4_run('ell_minigames')
            if way == 'its button':
                yield from eb4_press_id(EC4_GAMES, 'minigame_back', 0.8)
            else:
                ec4_back(way)
                yield 0.8
            eb2_check('games: %s leaves the list' % way, ec4_top() is None and ec4.result != 'nothing yet' and store.quick_menu, (ec4_top(), ec4.result))
        # What was reached shows on the list.
        persistent.ell_memory_bests = {('tsuki_plushies', d, 'classic'): dict(moves=9, elapsed_seconds=48) for d in ('easy', 'normal')}
        eus_caught(goldenfin=2, moonfin=1)
        yield ec4_run('ell_minigames')
        text = ec1_text(EC4_GAMES)
        eb2_check('games: progress counts', L('mg_fishing_state').format(count=3 - 1, total=8) in text and any('2' in w and '3' in w for w in eb4_words(EC4_GAMES)), text)
        eb3.goto = '_eb2_done'
        yield 0.3

    # ------------------------------------------------------------ memory
    def ec4_card(i, way):
        yield from ec4_walk_to(EC4_BOARD, 'memory_card_%d' % i, way)
        ec4_ok(way)
        yield 0.45

    def ec4_solve(way, miss=False):
        g = ell_memory_game
        if miss:
            a = 0
            b = next(i for i, c in enumerate(g.cards) if c != g.cards[0])
            yield from ec4_card(a, way)
            yield from ec4_card(b, way)
            eb2_check('memory, %s: two different cards are one move, and lie open for a moment' % way, g.moves == 1 and g.locked and g.opened == (a, b), (g.moves, g.locked, g.opened))
            yield 1.0
            eb2_check('memory, %s: then they turn back, and the focus stays' % way, not g.locked and not g.opened and ec3_focused(EC4_BOARD) == 'memory_card_%d' % b, (g.opened, ec3_focused(EC4_BOARD)))
        for i, card in enumerate(g.cards):
            if i not in g.matched:
                yield from ec4_card(i, way)
                if len(g.opened) == 1 and i == g.opened[0] and not g.matched:
                    yield 2.3
                    eb2_check('memory, %s: the clock runs, and the focus stays on its card' % way, ec3_focused(EC4_BOARD) == 'memory_card_%d' % i and ell_memory_time(g.elapsed) in ec1_text(EC4_BOARD), (ec3_focused(EC4_BOARD), g.elapsed))
                twin = next((j for j in range(i + 1, len(g.cards)) if g.cards[j] == card), None)
                if twin is None:
                    eb2_check('memory, %s: no pair is left over' % way, False, (i, g.cards, g.opened, g.matched, g.moves, ec3_focused(EC4_BOARD)))
                    break
                yield from ec4_card(twin, way)
        yield 0.6
        eb2_check('memory, %s: every pair is found' % way, g.complete and g.moves == g.pairs + (1 if miss else 0), (g.moves, g.matched))

    def ec4_memory():
        yield 0.4
        config.developer = False
        key = ('tsuki_plushies', 'easy', 'classic')
        ec4_new()
        yield ec4_run('ellrijord_memory')
        s = 'ell_memory_setup'
        eb2_check('memory: the setup starts at Easy, and only offers what can be played', ec3_focused(s) == 'memory_difficulty_easy' and all(ec3_can(s, 'memory_difficulty_' + d[0]) == ell_memory_can_play(d[0], 'tsuki_plushies') for d in ELL_MEMORY_DIFFICULTIES), ec3_focused(s))
        ec4_ok('keyboard')
        yield 0.9
        eb2_check('memory: the keyboard starts at the first card', ec3_focused(EC4_BOARD) == 'memory_card_0', ec3_focused(EC4_BOARD))
        g = ell_memory_game
        eb2_check('memory: a card that lies face down doesn\'t say what it is', eui_memory_card_name('tsuki_plushies', g.cards[0]) not in eb2_name(renpy.get_widget(EC4_BOARD, 'memory_card_0')), eb2_name(renpy.get_widget(EC4_BOARD, 'memory_card_0')))
        yield from ec4_solve('keyboard', miss=True)
        text = ec1_text(EC4_BOARD)
        eb2_check('memory: the end says so, with a new best', L('mm_done') in text and L('mm_new_best') in text and ec3_focused(EC4_BOARD) == 'memory_restart', (ec3_focused(EC4_BOARD), text))
        first = (g.moves, g.elapsed)
        ec4_ok('keyboard')
        yield 0.9
        best = ell_memory_best('tsuki_plushies', 'easy')
        eb2_check('memory: Play again keeps the personal best of the board before', best and (best['moves'], best['elapsed_seconds']) == first and ell_minigame_last_result['moves'] == first[0], (best, first))
        eb2_check('memory: and deals a new board', ell_memory_game is not g and not ell_memory_game.matched and ell_memory_game.moves == 0 and ec4_top() == EC4_BOARD and ec3_focused(EC4_BOARD) == 'memory_card_0', (ell_memory_game.moves, ec3_focused(EC4_BOARD)))
        # The controller plays it better, which counts.
        yield from ec4_solve('controller')
        ec4_ok('controller')
        yield 0.9
        best = ell_memory_best('tsuki_plushies', 'easy')
        eb2_check('memory: fewer moves are a new best', bool(best) and best['moves'] == 6, best)
        # Everything around the board.
        g = ell_memory_game
        yield from ec4_card(3, 'keyboard')
        yield from eb4_press_id(EC4_BOARD, 'memory_instructions', 0.8)
        at = g.elapsed
        eb2_check('memory: the rules open', ec4_top() == 'ell_memory_instructions' and ec3_focused('ell_memory_instructions') == 'memory_instructions_back', ec4_top())
        yield 1.6
        eb2_check('memory: the clock waits meanwhile', g.elapsed - at <= 1, (at, g.elapsed))
        for way in ('Enter', 'Esc', 'controller'):
            if ec4_top() == EC4_BOARD:
                yield from eb4_press_id(EC4_BOARD, 'memory_instructions', 0.8)
            ec4_ok('keyboard') if way == 'Enter' else ec4_back(way)
            yield 0.8
            eb2_check('memory: %s leads back to the cards, as they were' % way, ec4_top() == EC4_BOARD and g is ell_memory_game and g.opened == (3,), (ec4_top(), g.opened))
        for wid, screen in (('minigame_save', 'save'), ('minigame_pause', 'showmenu')):
            yield from eb4_press_id(EC4_BOARD, wid, 0.9)
            eb2_check('memory: %s opens' % screen, ec4_top() == screen, ec4_top())
            yield eb4_key(EB4_ESC, 0.9)
        yield eb4_key(EB4_ESC, 0.9)
        eb2_check('memory: Esc opens the pause menu', ec4_top() == 'showmenu', ec4_top())
        yield eb4_key(EB4_ESC, 0.9)
        for way in ('Enter', 'Esc', 'controller'):
            yield from eb4_press_id(EC4_BOARD, 'memory_restart', 0.8)
            eb2_check('memory: Restart asks first, and the safe answer has the focus', ec4_top() == 'ell_memory_restart_confirm' and ec3_focused('ell_memory_restart_confirm') == 'memory_restart_no', ec4_top())
            ec4_ok('keyboard') if way == 'Enter' else ec4_back(way)
            yield 0.8
            eb2_check('memory: %s keeps the board' % way, ec4_top() == EC4_BOARD and ell_memory_game is g, ec4_top())
        yield from eb4_press_id(EC4_BOARD, 'memory_restart', 0.8)
        yield from ec4_walk_to('ell_memory_restart_confirm', 'memory_restart_yes', 'controller')
        ec4_ok('controller')
        yield 0.8
        eb2_check('memory: only the other answer deals again', ell_memory_game is not g and ell_memory_game.moves == 0 and not ell_memory_game.opened, ell_memory_game.opened)
        kept = ec1_data()
        yield from eb4_press_id(EC4_BOARD, 'minigame_back', 0.8)
        eb2_check('memory: leaving early changes no best', not ec1_differs(kept, ec1_data()) and ec4_got('status') != 'completed' and (ell_memory_best('tsuki_plushies', 'easy') or {}).get('moves') == 6, (ec4.result, ec1_differs(kept, ec1_data())))
        yield ec4_run('ellrijord_memory', difficulty='easy')
        yield from ec4_solve('controller', miss=True)
        text = ec1_text(EC4_BOARD)
        eb2_check('memory: a slower board is no new best', L('mm_new_best') not in text and eui_memory_best_words(ell_memory_best('tsuki_plushies', 'easy')) in text, text)
        yield from ec4_walk_to(EC4_BOARD, 'minigame_back', 'controller')
        ec4_ok('controller')
        yield 0.8
        eb2_check('memory: Finish returns the result, and the best stays', ec4_got('moves') == 7 and (ell_memory_best('tsuki_plushies', 'easy') or {}).get('moves') == 6 and store.quick_menu, ec4.result)
        eb3.goto = '_eb2_done'
        yield 0.3

    # ------------------------------------------------------------ fishing
    def ec4_lake():
        return renpy.get_widget(EC4_LAKE, 'fishing_lake')

    def ec4_quiet(m, y=500.0):
        """Nothing swims by until something is put there."""
        m.entities = []
        m.fish_clock = m.hazard_clock = m.bait_clock = 1e9
        m.hook_y = m.mouse_y = y
        m.reverse = m.slow = m.snare = 0.0
        ec4_lake().steered = False

    def ec4_hold(key, down):
        import pygame_sdl2 as pygame
        pygame.event.post(pygame.event.Event(pygame.KEYDOWN if down else pygame.KEYUP, key=key, mod=0, unicode='', scancode=0, repeat=False))

    def ec4_dpad(way, down):
        import pygame_sdl2 as pygame
        name = 'pad_dp%s_%s' % (way, 'press' if down else 'release')
        pygame.event.post(pygame.event.Event(renpy.display.core.EVENTNAME, {'eventnames': [name] + list(config.pad_bindings.get(name, [])), 'controller': 'dp' + way, 'up': not down}))

    class Ec4Pad(Eb2Pad):
        axes = {}
        def get_axis(self, axis):
            return self.axes.get(axis, 0)

    def ec4_moved(m, start, change, after):
        """How fast the hook went, as a part of its full speed (down is more than 0)."""
        y, t = m.hook_y, m.elapsed
        change()
        return y, t

    def ec4_fishing():
        import pygame_sdl2 as pygame
        yield 0.4
        config.developer = False
        ec4_new(1290, 'forest_lake')
        yield ec4_run('ellrijord_fishing')
        s = 'ell_fishing_setup'
        eb2_check('fishing: the setup starts at Cast a line', ec3_focused(s) == 'fishing_play' and L('fs_at_night') in ec1_text(s), (ec3_focused(s), ec1_text(s)))
        yield from ec4_walk_to(s, 'fishing_journal', 'keyboard')
        ec4_ok('keyboard')
        yield 0.8
        eb2_check('fishing: the journal opens', ec4_top() == 'ell_fishing_journal_screen', ec4_top())
        yield from ec4_walk_to('ell_fishing_journal_screen', 'fishing_entry_moonfin', 'keyboard')
        ec4_ok('keyboard')
        yield 0.4
        eb2_check('fishing, journal: a fish nobody caught keeps its secret', L('fs_j_none') in ec1_text('ell_fishing_journal_screen') and 'Moonfin' not in ec1_text('ell_fishing_journal_screen'), ec1_text('ell_fishing_journal_screen'))
        ec4_back('keyboard')
        yield 0.8
        eb2_check('fishing: and closes again', ec4_top() == s, ec4_top())
        yield from eb4_press_id(s, 'fishing_play', 0.8)
        eb2_check('fishing: the lesson comes first', ec4_top() == 'ell_fishing_tutorial' and ec3_focused('ell_fishing_tutorial') == 'fishing_tutorial_start', ec4_top())
        ec4_ok('keyboard')
        yield 0.9
        lake = ec4_lake()
        m = lake.model
        eb2_check('fishing: then the lake, and no button has the focus', ec4_top() == EC4_LAKE and ec3_focused(EC4_LAKE) is None, (ec4_top(), ec3_focused(EC4_LAKE)))
        eb2_check('fishing: the hint says how', L('fs_hint') in ec1_text(EC4_LAKE), ec1_text(EC4_LAKE))
        low, high, speed = m.config['min_y'], m.config['max_y'], m.config['hook_speed']
        up, down = (lambda on: ec4_hold(pygame.K_UP, on)), (lambda on: ec4_hold(pygame.K_DOWN, on))
        pad = renpy_controllers['eb2'] = Ec4Pad()
        axis = pygame.CONTROLLER_AXIS_LEFTY
        def stick(value):
            def move(on):
                Ec4Pad.axes = {axis: value} if on else {}
            return move
        for name, hold, way in (('the Down key', down, 1), ('the Up key', up, -1), ('the directional button down', lambda on: ec4_dpad('down', on), 1), ('the directional button up', lambda on: ec4_dpad('up', on), -1),
                                ('the stick down', stick(32000), 1), ('the stick up', stick(-32000), -1), ('the stick half down', stick(14000), 0.5), ('the stick half up', stick(-14000), -0.5)):
            start = 620.0 if way < 0 else 420.0
            ec4_quiet(m, start)
            hold(True)
            yield 0.12
            y, t = m.hook_y, m.elapsed
            yield 0.2
            y2, t2, asked = m.hook_y, m.elapsed, lake.stick()
            hold(False)
            yield 0.15
            y3 = m.hook_y
            yield 0.3
            went = (y2 - y) / (speed * max(0.001, t2 - t))
            good = abs(went - way) < 0.02 if abs(way) == 1 else 0.15 < abs(asked) < 0.7 and asked * way > 0 and abs(went - asked) < 0.02
            eb2_check('fishing: %s moves the hook at %s speed' % (name, 'its full' if abs(way) == 1 else 'less'), good, (round(went, 3), asked, y, y2, t2 - t))
            eb2_check('fishing: and without it the hook stays there', abs(m.hook_y - y3) < 0.01 and low < m.hook_y < high, (y3, m.hook_y))
            eb2_check('fishing: %s never moves the focus' % name, ec3_focused(EC4_LAKE) is None, ec3_focused(EC4_LAKE))
        # What the lake does to a line counts for keys too.
        for name, field, want in (('weeds slow it', 'slow', 0.36), ('a branch holds it', 'snare', 0.0), ('void magic turns it round', 'reverse', -1.0), ('weeds slow half a stick as much', 'slow', None), ('void magic turns half a stick round', 'reverse', None)):
            ec4_quiet(m, 600.0)
            setattr(m, field, 3.0)
            hold = stick(14000) if want is None else down
            hold(True)
            if want is None:
                want = lake.stick() * (0.36 if field == 'slow' else -1.0)
            yield 0.12
            y, t = m.hook_y, m.elapsed
            yield 0.2
            went = (m.hook_y - y) / (speed * max(0.001, m.elapsed - t))
            hold(False)
            yield 0.1
            y = m.hook_y
            yield 0.2
            eb2_check('fishing: ' + name, abs(went - want) < 0.02 and abs(m.hook_y - y) < 0.01, (went, y, m.hook_y))
        # The mouse takes over, and gives back.
        ec4_quiet(m, 500.0)
        for at in (560, 600, 640):
            ec4_feed(lake, lake.last_st, y=float(at))      # straight to the lake: in the hidden window of the tests it gets no mouse moves
            yield 0.3
        eb2_check('fishing: the mouse still moves it', abs(m.hook_y - 640) < 3, (m.hook_y, m.mouse_y, lake.keys))
        up(True)
        yield 0.2
        up(False)
        yield 0.2
        y = m.hook_y
        yield 0.3
        eb2_check('fishing: after the mouse the keys take over, and it doesn\'t go back', y < 600 and abs(m.hook_y - y) < 0.01, (y, m.hook_y))

        # A fish, with keys alone.
        ec4_quiet(m, 420.0)
        m.spawn('fish', 'goldenfin').update(x=760, y=600, base_y=600, speed=0)
        down(True)
        yield 0.6
        down(False)
        yield 0.15
        eb2_check('fishing: a key leads the bait to a fish', m.hooked == 'goldenfin' and L('fs_n_hooked').format(name='Goldenfin') in ec1_text(EC4_LAKE), (m.hooked, m.hook_y, ec1_text(EC4_LAKE)))
        up(True)
        yield 1.1
        up(False)
        yield 0.3
        text = ec1_text(EC4_LAKE)
        eb2_check('fishing: and lands it; the bar counts it', m.catches == {'goldenfin': 1} and m.bait == 3 and m.score == 100 and '1 / 30' in text and '100' in text, (m.catches, text))

        # Pausing, and every question. Keys that move the hook only do so on the lake.
        opens = (('Space', lambda: eb4_key(pygame.K_SPACE, 0), 'pause'), ('Esc', lambda: eb4_key(EB4_ESC, 0), 'pause'), ('Start', lambda: eb2_pad('pad_start_press'), 'pause'), ('B', lambda: eb2_pad('pad_b_press'), 'pause'),
                 ('Pause', 'fishing_pause', 'pause'), ('Help', 'fishing_help', 'help'), ('Exit', 'fishing_exit', 'exit'))
        over = lambda: renpy.get_screen(EC4_LAKE).scope['overlay']
        ec4_quiet(m, 500.0)
        for name, press, want in opens:
            if callable(press):
                press()
                yield 0.5
            else:
                yield from ec4_walk_to_tool(press)
                ec4_ok('keyboard')
                yield 0.5
            eb2_check('fishing: %s stops the lake; the way on has the focus' % name, over() == want and m.paused and ec3_focused(EC4_LAKE) == 'fishing_resume', (over(), m.paused, ec3_focused(EC4_LAKE)))
            t, y = m.elapsed, m.hook_y
            yield 0.4
            eb2_check('fishing: nothing moves meanwhile', (m.elapsed, m.hook_y) == (t, y), (t, m.elapsed))
            if callable(press) and name != 'Start':
                press()
            else:
                ec4_ok('keyboard')
            yield 0.5
            eb2_check('fishing: and it goes on, without a focus', over() is None and not m.paused and m.elapsed > t and ec3_focused(EC4_LAKE) is None, (over(), m.paused, ec3_focused(EC4_LAKE)))
        # A key that was down when the lake stopped doesn't go on moving it.
        down(True)
        yield 0.1
        eb4_key(pygame.K_SPACE, 0)
        yield 0.4
        down(False)
        yield 0.1
        eb4_key(pygame.K_SPACE, 0)
        yield 0.2
        y = m.hook_y
        yield 0.3
        eb2_check('fishing: no key sticks after a pause', abs(m.hook_y - y) < 0.01, (y, m.hook_y))
        ec4_quiet(m, 500.0)
        for wid, want in (('fishing_pause_help', 'help'), ('fishing_restart', 'restart'), ('fishing_pause_exit', 'exit')):
            eb2_pad('pad_b_press')
            yield 0.5
            yield from ec4_walk_to(EC4_LAKE, wid, 'controller')
            ec4_ok('controller')
            yield 0.5
            eb2_check('fishing, pause: a controller opens %s, on the safe answer' % want, over() == want and ec3_focused(EC4_LAKE) == 'fishing_resume' and m.paused, (over(), ec3_focused(EC4_LAKE)))
            ec4_back('controller')
            yield 0.5
        # Again from the start
        eb4_key(pygame.K_SPACE, 0)
        yield 0.5
        yield from eb4_press_id(EC4_LAKE, 'fishing_restart', 0.5)
        yield from ec4_walk_to(EC4_LAKE, 'fishing_restart_confirm', 'keyboard')
        ec4_ok('keyboard')
        yield 0.9
        m = ec4_lake().model
        eb2_check('fishing: starting again starts at nothing', (m.caught, m.score, m.bait) == (0, 0, 3) and not m.paused and not ell_fishing_journal and ec3_focused(EC4_LAKE) is None, (m.caught, m.score, ec3_focused(EC4_LAKE)))
        ec4_quiet(m, 500.0)
        m.hooked = 'moonfin'
        ec4_dpad('up', True)
        yield 0.7
        ec4_dpad('up', False)
        yield 0.2
        eb2_check('fishing: a controller lands a fish', m.catches == {'moonfin': 1} and m.score == 450, m.catches)
        eb2_pad('pad_start_press')
        yield 0.5
        yield from ec4_walk_to(EC4_LAKE, 'fishing_pause_exit', 'controller')
        ec4_ok('controller')
        yield 0.5
        yield from ec4_walk_to(EC4_LAKE, 'fishing_exit_confirm', 'controller')
        ec4_ok('controller')
        yield 1.0
        s = 'ell_fishing_results'
        text = ec1_text(s)
        eb2_check('fishing: the results say what was landed, and that it is a new best', ec4_top() == s and '450' in text and 'Moonfin' in text and L('mm_new_best') in text and L('fs_new') in text and ec3_focused(s) == 'fishing_again', (ec4_top(), text))
        eb2_check('fishing: score, journal and bag have it', persistent.ell_fishing_best == 450 and ell_fishing_journal['moonfin']['count'] == 1 and inventory.has_item('moonfin', 1) and ell_fishing_first_achievement.has(), (persistent.ell_fishing_best, ell_fishing_journal))
        yield from ec4_walk_to(s, 'fishing_results_journal', 'controller')
        ec4_ok('controller')
        yield 0.8
        yield from ec4_walk_to('ell_fishing_journal_screen', 'fishing_entry_moonfin', 'controller')
        ec4_ok('controller')
        yield 0.4
        text = ec1_text('ell_fishing_journal_screen')
        eb2_check('fishing, journal: the fish has its page', all(w in text for w in ('Moonfin', L('fs_rare_one'), L('fs_j_caught'), ELL_FISHING_SPECIES['moonfin']['description'])), text)
        ec4_back('controller')
        yield 0.8
        eb2_check('fishing: back at the results', ec4_top() == s, ec4_top())
        ec4_back('controller')
        yield 0.8
        eb2_check('fishing: and back where the player was, at the same time of day', ec4_top() is None and isinstance(ec4.result, dict) and ec3_where() == ('forest_lake', 1290) and store.quick_menu, (ec4.result, ec3_where()))
        # A lower score keeps the best. The lesson doesn't come twice.
        yield ec4_run('ellrijord_fishing')
        ec4_ok('controller')
        yield 0.9
        eb2_check('fishing: the lesson comes once', ec4_top() == EC4_LAKE, ec4_top())
        m = ec4_lake().model
        ec4_quiet(m, 500.0)
        m.hooked = 'goldenfin'
        up(True)
        yield 0.7
        up(False)
        yield 0.2
        eb4_key(EB4_ESC, 0)
        yield 0.5
        yield from eb4_press_id(EC4_LAKE, 'fishing_pause_exit', 0.5)
        yield from eb4_press_id(EC4_LAKE, 'fishing_exit_confirm', 1.0)
        text = ec1_text(s)
        eb2_check('fishing: a lower score is no new best, and the best is still there', L('mm_new_best') not in text and '450' in text and persistent.ell_fishing_best == 450, text)
        yield from eb4_press_id(s, 'fishing_again', 0.8)
        eb2_check('fishing: Play again leads to the setup', ec4_top() == 'ell_fishing_setup', ec4_top())
        ec4_back('keyboard')
        yield 0.6
        renpy_controllers.pop('eb2', None)
        eb3.goto = '_eb2_done'
        yield 0.3

    def ec4_walk_to_tool(wid):
        """On the lake Up and Down belong to the hook. Left and Right go to the buttons."""
        for _i in range(5):
            if ec3_focused(EC4_LAKE) == wid:
                break
            eb2_send_key('right')
            yield 0.2
        eb2_check('fishing: %s is reached with Left and Right' % wid, ec3_focused(EC4_LAKE) == wid, ec3_focused(EC4_LAKE))

    # ------------------------------------------------------------ rules
    def ec4_feed(lake, st, key=None, down=True, y=None):
        import pygame_sdl2 as pygame
        if key:
            ev = eb3_types.SimpleNamespace(type=pygame.KEYDOWN if down else pygame.KEYUP, key=key)
        else:
            ev = eb3_types.SimpleNamespace(type=pygame.MOUSEMOTION if y is not None else pygame.USEREVENT)
        try:
            lake.event(ev, 760, y or 0, st)
        except renpy.IgnoreEvent:
            pass

    def ec4_facts(m):
        return (m.caught, m.score, m.bait, m.streak, m.hooked, m.finished, round(m.hook_y, 3), len(m.entities), dict(m.catches))

    def ec4_rules():
        import pygame_sdl2 as pygame, re, random
        yield 0.4
        config.developer = False
        ec4_new(1290, 'forest_lake')
        # The same lake twice.
        for seed, period, rod in ((3, 'day', 'wooden'), (8, 'night', 'wooden'), (21, 'twilight', 'silverstream')):
            keys, mouse, dice = EllFishingDisplayable(period, rod), EllFishingDisplayable(period, rod), random.Random(seed)
            for lake in (keys, mouse):
                lake.model.rng.seed(seed)
                lake.model.bait = 5
            st, held, most, differs = 0.0, None, 0, None
            for n in range(60 * 150):
                if n % 45 == 0:
                    if held:
                        ec4_feed(keys, st, held, False)
                    held = dice.choice((pygame.K_DOWN, pygame.K_UP))
                    ec4_feed(keys, st, held, True)
                    ec4_feed(mouse, st, y=965.0 if held == pygame.K_DOWN else 248.0)
                st += 1 / 60.0
                ec4_feed(keys, st)
                ec4_feed(mouse, st)
                if ec4_facts(keys.model) != ec4_facts(mouse.model):
                    differs = (n, ec4_facts(keys.model), ec4_facts(mouse.model))
                    break
                if keys.model.finished:
                    break
            eb2_check('rules: a %s lake with a %s rod is the same with the keys and with the mouse' % (period, rod), not differs and n > 600 and keys.model.caught > 2, (differs, n, ec4_facts(keys.model)))
            yield 0.1
        # Somebody who only presses Up and Down.
        won = []
        for seed in (1, 2, 3, 4):
            lake = EllFishingDisplayable('day', 'wooden')
            m, st, now = lake.model, 0.0, None
            m.rng.seed(seed)
            while not m.finished and st < 420:
                st += 1 / 60.0
                fish = [e for e in m.entities if e['kind'] != 'hazard' and abs(e['x'] - 760) < 700 and (760 - e['x']) * e['direction'] > -40]
                danger = [e for e in m.entities if e['kind'] == 'hazard' and abs(e['x'] - 760) < 260]
                goal = 250 if m.hooked or danger else min(fish, key=lambda e: abs(e['x'] - 760))['y'] if fish else 330
                want = None if abs(goal - m.hook_y) < 12 else pygame.K_DOWN if goal > m.hook_y else pygame.K_UP
                if want != now:
                    if now:
                        ec4_feed(lake, st, now, False)
                    if want:
                        ec4_feed(lake, st, want, True)
                    now = want
                else:
                    ec4_feed(lake, st)
            won.append((m.reason, m.caught, m.bait, int(st)))
            yield 0.1
        eb2_check('rules: thirty fish can be landed with Up and Down alone', any(w[0] == 'target' and w[1] >= 30 for w in won), won)

        # Everything the lake says has its words.
        with renpy.open_file('minigames/fishing_model.rpy', encoding='utf-8') as f:
            source = f.read()
        said = set(re.findall(r'(?:tell\(|notice = )"([^"{}]+)"', source))
        named = set(re.findall(r'tell\(spec\["name"\] \+ "([^"]+)"', source)) | set(re.findall(r'tell\("\{\}( [^"+]+)"\.format', source))
        eb2_check('words: everything the lake says is known', said == set(EUI_FISH_NOTICES) and named == {n for n, _k in EUI_FISH_NAMED} and len(said) > 8, (said ^ set(EUI_FISH_NOTICES), named))
        lang = persistent.ui_lang
        for code in sorted(UI_TEXT):
            persistent.ui_lang = code
            bad = [t for t in said if eui_fish_notice(t) != UI_TEXT[code][EUI_FISH_NOTICES[t]]]
            bad += [h for h, spec in ELL_FISHING_HAZARDS.items() if spec['effect'] in ('bait', 'drop') and UI_TEXT[code]['fs_h_' + h] not in eui_fish_notice(spec['name'] + ('! One bait lost.' if spec['effect'] == 'bait' else '! Your fish slipped away.'))]
            eb2_check('words: in %s too' % code, not bad and eui_fish_notice('Moonfin hooked! Raise it above the water.') == UI_TEXT[code]['fs_n_hooked'].format(name='Moonfin') and eui_fish_notice('Moonfin  +450') == 'Moonfin  +450', bad)
        persistent.ui_lang = lang

        # Bug #28: what was landed now is counted apart from what the lake still kept.
        def result(**catches):
            return dict(eus_result(score=100, catches=catches, caught=sum(catches.values()), rare_caught=0), session_id=repr((catches, eb3_types.SimpleNamespace())) + str(len(ell_fishing_claimed)))
        eus_bag('empty')
        store.ell_fishing_pending = {'goldenfin': 3, 'moonfin': 1}
        r = result(goldenfin=2)
        ell_fishing_commit(r)
        got = r['rewards']
        eb2_check('bug #28: two landed and four kept before are told apart', (got['inventory'], got['earlier'], got['stored']) == (2, 4, 0) and inventory.has_item('goldenfin', 5) and inventory.has_item('moonfin', 1), got)
        facts = dict(eui_fish_facts(r))
        eb2_check('bug #28: and the results say so', facts[L('fs_added')] == '2' and facts[L('fs_earlier')] == '4', facts)
        r = result(goldenfin=1)
        ell_fishing_commit(r)
        eb2_check('bug #28: with nothing kept before, there is no line for it', r['rewards']['earlier'] == 0 and L('fs_earlier') not in dict(eui_fish_facts(r)), r['rewards'])
        eb2_check('a result counts once', not ell_fishing_commit(r) and inventory.has_item('goldenfin', 6) and not inventory.has_item('goldenfin', 7), None)
        # A result of an older save doesn't have the new line.
        old = eus_result()
        eb2_check('a result from before Stage 4 still shows', L('fs_earlier') not in dict(eui_fish_facts(old)) and 'earlier' not in old['rewards'], old['rewards'])
        # Bug #27: collecting says what happened.
        s = 'ell_fishing_setup'
        eus_bag('empty')
        store.ell_fishing_pending = {'goldenfin': 4}
        yield ec4_run('ellrijord_fishing')
        yield from eb4_press_id(s, 'fishing_collect', 0.6)
        eb2_check('bug #27: collecting says how many, and the button goes', L('fs_collected').format(count=4) in ec1_text(s) and inventory.has_item('goldenfin', 4) and 'fishing_collect' not in ec1_ids(s) and ec3_focused(s) == 'fishing_play', (ec1_text(s), ec3_focused(s)))
        yield eb4_key(EB4_ESC, 0.6)
        # Every slot is taken by something else.
        bag = Inventory()
        for slot in bag.slots:
            pass
        others = [i for i in ELL_FISHING_SPECIES if i != 'goldenfin'] * 20
        for i in others:
            bag.add_item(i, 99, notify=False)
        store.inventory = bag
        left = 4 - fishing_copy.deepcopy(bag).add_item('goldenfin', 4, notify=False)
        store.ell_fishing_pending = {'goldenfin': 4}
        yield ec4_run('ellrijord_fishing')
        yield from eb4_press_id(s, 'fishing_collect', 0.6)
        eb2_check('bug #27: a full bag says so, and the fish stay safe', left == 4 and L('fs_full').format(count=4) in ec1_text(s) and ell_fishing_pending == {'goldenfin': 4} and ec3_can(s, 'fishing_collect'), (left, ec1_text(s), ell_fishing_pending))
        yield eb4_key(EB4_ESC, 0.6)
        eb3.goto = '_eb2_done'
        yield 0.3

    # ------------------------------------------------------------ reach
    def ec4_on_lake(overlay=None, night=False):
        return dict(lake=eus_lake('night' if night else 'day', EUS_NIGHT if night else EUS_DAY, 640, catches={'goldenfin': 21}, score=18450, streak=12), overlay=overlay)

    # (screen, its arguments, what its screen variables are)
    EC4_REACH = [
        lambda: [(EC4_GAMES, {}, {}), ('ell_memory_setup', {}, {}), ('ell_memory_instructions', {}, {}), ('ell_memory_restart_confirm', {}, {}), (EC4_BOARD, dict(game=eus_board('normal', matched=8, moves=11, seconds=74)), {})],
        lambda: [(EC4_BOARD, dict(game=eus_board('normal', matched=2, opened=(5,), moves=4, seconds=32)), {})],
        lambda: [('ell_fishing_journal_screen', {}, {}), ('ell_fishing_results', dict(result=eus_result()), {})],
        lambda: [('ell_fishing_setup', {}, {}), ('ell_fishing_tutorial', {}, {})] + [(EC4_LAKE, dict(period='day', rod='wooden'), ec4_on_lake(o)) for o in ('pause', 'help', 'restart', 'exit')]]

    def ec4_reach(group):
        yield 0.4
        config.developer = False
        ec4.hold = True
        for size in ('100', 'max'):
            eb3_look(size)
            for screen, args, scope in EC4_REACH[group]():
                ec4_new(1290, 'forest_lake')
                store.ell_memory_game = args.get('game')
                store.ell_fishing_pending = {'goldenfin': 4}
                eus_caught(goldenfin=4, moonfin=1)
                yield ec1_open(screen, 0.9, **args)
                if scope:
                    yield ec1_scope(screen, **scope)
                name = screen + (' ' + scope['overlay'] if scope else '')
                for way, send in (('keys', eb2_send_key), ('controller', eb2_send_pad)):
                    if way == 'controller' and size == 'max':
                        continue
                    yield from ec1_walk('%s, text %s, %s' % (name, size, way), screen, eui_fish_journal_keys if 'journal' in screen else None, send)
        eb3.goto = '_eb2_done'
        yield 0.3

    # ------------------------------------------------------------ fit
    def ec4_views():
        store.quick_menu = False
        store.mc_first_name = 'Maximiliane'
        ec4.hold = True
        ec4_new()
        lake = dict(period='day', rod='wooden')
        yield 'games', EC4_GAMES, {}, {}
        yield 'memory-setup', 'ell_memory_setup', {}, {}
        for name, args in (('start', {}), ('thinking', dict(matched=2, opened=(5,), moves=4, seconds=32, reaction='thinking')), ('miss', dict(matched=2, opened=(5, 6), moves=5, seconds=35, locked=True, reaction='miss')),
                           ('miss-long', dict(matched=2, opened=(5, 6), moves=4, seconds=35, locked=True, reaction='miss')), ('hard', dict(difficulty='hard', matched=3, moves=7, seconds=61, reaction='match')), ('new-best', dict(matched=8, moves=11, seconds=74, reaction='complete'))):
            yield 'memory-' + name, EC4_BOARD, dict(game=eus_board(**args)), {}
        persistent.ell_memory_bests = {('tsuki_plushies', d, 'classic'): dict(moves=128, elapsed_seconds=3600 + 1448) for d in ('easy', 'normal', 'hard')}
        yield 'memory-best', EC4_BOARD, dict(game=eus_board('hard', matched=12, moves=211, seconds=6000, reaction='complete')), {}
        yield 'games-done', EC4_GAMES, {}, {}
        yield 'memory-rules', 'ell_memory_instructions', {}, {}
        yield 'memory-restart', 'ell_memory_restart_confirm', {}, {}
        for minutes in (735, 1110, 1290):
            ec3_at(minutes, 'forest_lake')
            yield 'fishing-setup-%d' % minutes, 'ell_fishing_setup', {}, {}
        yield 'fishing-lesson', 'ell_fishing_tutorial', {}, {}
        for text in list(EUI_FISH_NOTICES) + ['Predatory Pike! Your fish slipped away.', 'Electric Eel! One bait lost.', 'Silverstream Trout hooked! Raise it above the water.']:
            on = ec4_on_lake(None, True)
            on['lake'].model.notice, on['lake'].model.notice_time = text, 3.0
            on['lake'].model.score, on['lake'].model.bait = 88888, 5
            on['lake'].model.encounter, on['lake'].model.encounter_time = 'visible', 9.0
            yield 'fishing-says-%d' % (len(text)), EC4_LAKE, lake, on
        for overlay in ('pause', 'help', 'restart', 'exit'):
            yield 'fishing-' + overlay, EC4_LAKE, lake, ec4_on_lake(overlay)
        yield 'fishing-result', 'ell_fishing_results', dict(result=eus_result()), {}
        full = eus_result('target', score=161250, caught=30, longest_streak=21, rare_caught=9, personal_best=164000, new_best=False, legendary=True, catches={k: 12 for k in ELL_FISHING_SPECIES}, rewards=dict(inventory=26, earlier=12, stored=14, discoveries=[f['name'] for f in ELL_FISHING_SPECIES.values()]))
        yield 'fishing-result-full', 'ell_fishing_results', dict(result=full), {}
        yield 'fishing-result-none', 'ell_fishing_results', dict(result=eus_result('no_bait', score=0, caught=0, catches={}, new_best=False, rewards=dict(inventory=0, stored=0, discoveries=[]))), {}
        store.ell_fishing_pending = {'goldenfin': 4}
        yield 'fishing-kept', 'ell_fishing_setup', {}, {}
        for key in ('fs_full', 'fs_collected'):
            yield 'fishing-' + key, 'ell_fishing_setup', {}, dict(fs_told=L(key).format(count=4))
        yield 'journal-none', 'ell_fishing_journal_screen', {}, {}
        eus_caught(**{k: 1234 for k in ELL_FISHING_SPECIES})
        for fish in ('goldenfin', 'silverstream_trout', 'void_leviathan'):
            yield 'journal-' + fish, 'ell_fishing_journal_screen', {}, dict(selected=fish)
        # The heading of the town map, on both of its pages.
        ec3_at(735, 'courtyard')
        yield 'map', EC3_MAP, {}, {}
        yield 'hub-map', 'inventory_menu', dict(tab='map'), {}

    def ec4_close_up(look, bad):
        """The name of a card stays on its card."""
        yield ec1_open(EC4_BOARD, 0.6, game=eus_board('hard', matched=12, moves=30, seconds=90, reaction='complete'))
        for i in range(24):
            card = renpy.get_widget(EC4_BOARD, 'memory_card_%d' % i)
            box, words = eb3_rect(card), []
            card.visit_all(lambda d: words.append(d) if isinstance(d, renpy.text.text.Text) else None)
            for d in words:
                r = eb3_rect(d)
                if not r or r[0] < box[0] or r[0] + r[2] > box[0] + box[2]:
                    bad.append('the name of card %d leaves it: %s %s' % (i, r, box))
            if not words:
                bad.append('card %d has no name' % i)
        eb2_check('the town map is called the same everywhere%s' % look, L('tm_title').startswith('Midgard — '), L('tm_title'))

label _ec4_run:
    $ renpy.set_return_stack([])
    scene eb3_scene
    $ ec4.now = ec4.label
    if ec4.now == 'ellrijord_memory':
        call ellrijord_memory(ec4.args.get('difficulty')) from _ec4_call_memory
    elif ec4.now == 'ellrijord_fishing':
        call ellrijord_fishing from _ec4_call_fishing
    else:
        call ell_minigames from _ec4_call_games
    $ ec4.result = _return
    jump _eb4_talk

label _eb2_part_work:
    python:
        store.main_menu = False
        store.mc_first_name = 'Mirae'
        eb3_start({'games': ec4_games, 'memory': ec4_memory, 'fishing': ec4_fishing, 'rules': ec4_rules}[eb2_part.split(':')[1]]())
    jump _eb4_talk

label _eb2_part_reach:
    python:
        store.main_menu = False
        eb3_start(ec4_reach(int(eb2_part.split(':')[1]) - 1))
    jump _eb4_talk

label _eb2_part_fit:
    python:
        store.main_menu = False
        eb3_start(ec1_fit(eb2_part.split(':')[1], ec4_views, ec4_close_up, ('mg_', 'mm_', 'fs_', 'tm_'), 170))
    jump _eb4_talk
'''


if __name__ == '__main__':
    tool(lambda: c1.main(HARNESS, PARTS, 'c4', 'Stage 4', __doc__))
