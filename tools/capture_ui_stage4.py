"""UI Pass 2, Phase C, Stage 4: pictures of the minigames (the list of games, Memory, fishing) and of the town map's heading, in every state.

python -B tools/capture_ui_stage4.py --sdk ../renpy-8.5.1-sdk --output output/ui-pass2/phase-C/stage4/before [--look max] [--only memory]
    [--root <folder with the game folder of another version>]

Works on the old screens and on the new ones, with the same boards, fish and players, so both sets can be compared. The lake stands still in
the pictures. Looks, options and the way it keeps the project and real saves untouched: see capture_ui_stage1.py, which does the work.
"""
from pathlib import Path
import sys

import capture_ui_stage1 as stage1
import capture_ui_stage2 as stage2
import capture_ui_stage3 as stage3
from engine import tool

STATES = stage3.STATES[:stage3.STATES.index('        # Free roam')] + r"""
        store.eus_new = renpy.has_screen('ell_minigames_menu_legacy')

        def eus_board(difficulty='normal', matched=0, opened=(), moves=0, seconds=0, locked=False, reaction='ready'):
            # The same cards every time: each pair lies in the two halves of the board.
            g = EllrijordMemory(difficulty)
            half = ['plush_{:02d}'.format(i + 1) for i in range(g.pairs)]
            g.cards = tuple(half + half[3:] + half[:3])
            g.matched = tuple(i for n in range(matched) for i in range(len(g.cards)) if g.cards[i] == half[n])
            g.opened, g.moves, g.locked, g.reaction = tuple(opened), moves, locked, reaction
            g.finished_seconds = seconds        # the clock stands still for the picture
            store.ell_memory_game = g
            return g

        def eus_lake(period='day', fish=(), hook=390, **more):
            lake = EllFishingDisplayable(period, 'wooden')
            m = lake.model
            m.rng.seed(5)
            m.elapsed, m.hook_y, m.mouse_y, m.paused = 12.0, hook, hook, True
            m.notice_time = 0.0
            for k, v in more.items():
                setattr(m, k, v)        # first the catches: hazards only come after some
            for kind, name, x, y, side in fish:
                m.spawn(kind, name).update(x=x, y=y, base_y=y, direction=side)
            return lake

        def eus_fishing(name, lake, overlay=None, focus=None):
            eub_capture(name, 'ell_fishing_play', period=lake.model.period, rod='wooden', scope=dict(dict(lake=lake, overlay=overlay), **(dict(_focus=focus) if focus else {})), delay=1.2)

        def eus_caught(**catches):
            store.ell_fishing_journal = {k: dict(count=n, first_day=2, first_discovery='2026-12-20', locations=['forest_lake']) for k, n in catches.items()}

        def eus_result(reason='abandoned', **more):
            return dict(dict(reason=reason, score=550, caught=2, longest_streak=2, rare_caught=1, personal_best=550, new_best=True, legendary=False, catches={'goldenfin': 1, 'moonfin': 1},
                             rewards=dict(inventory=2, stored=0, discoveries=['Goldenfin', 'Moonfin']), period='day', rod='wooden', location='forest_lake', status='abandoned', elapsed_seconds=64), **more)

        EUS_DAY = [('fish', 'goldenfin', 430, 600, 1), ('fish', 'silverstream_trout', 1240, 720, -1), ('fish', 'crystal_perch', 1530, 500, -1), ('fish', 'mossback_carp', 230, 850, 1)]
        EUS_NIGHT = [('fish', 'moonfin', 1240, 720, -1), ('fish', 'foxfire_koi', 430, 800, 1), ('hazard', 'eel', 1560, 520, -1), ('hazard', 'wisp', 330, 500, 1), ('bait', None, 1010, 560, -1)]
        eus_at(2, 735, 'courtyard')
        persistent.ell_memory_bests = {}
        persistent.ell_fishing_best = 0
        eus_world('map-midday', 'ell_world_map', minutes=735, place='courtyard')
        eus_new, eus_was = True, eus_new
        eus_hub('hub-map-town', 'map', minutes=765, place='courtyard')
        eus_new = eus_was
        eus_at(2, 960, 'bedroom')
        eub_capture('games', 'ell_minigames_menu')
        # Memory
        eub_capture('memory-setup', 'ell_memory_setup', deck_id='tsuki_plushies')
        eub_capture('memory-start', 'ellrijord_memory_screen', game=eus_board())
        persistent.ell_memory_bests = {('tsuki_plushies', 'normal', 'classic'): dict(moves=9, elapsed_seconds=48)}
        eub_capture('memory-setup-best', 'ell_memory_setup', deck_id='tsuki_plushies')
        eub_capture('memory-play', 'ellrijord_memory_screen', game=eus_board(matched=2, opened=(5,), moves=4, seconds=32, reaction='thinking'), scope=dict(_focus='memory_card_6'))
        eub_capture('memory-miss', 'ellrijord_memory_screen', game=eus_board(matched=2, opened=(5, 6), moves=5, seconds=35, locked=True, reaction='miss'))
        eub_capture('memory-hard', 'ellrijord_memory_screen', game=eus_board('hard', matched=3, moves=7, seconds=61, reaction='match'), scope=dict(_focus='memory_card_8'))
        eub_capture('memory-done', 'ellrijord_memory_screen', game=eus_board(matched=8, moves=11, seconds=74, reaction='complete'))
        if eus_new:
            persistent.ell_memory_bests = {}
            eub_capture('memory-done-best', 'ellrijord_memory_screen', game=eus_board(matched=8, moves=11, seconds=74, reaction='complete'))
        eus_board(matched=2, moves=4, seconds=32)
        eub_capture('memory-help', 'ell_memory_instructions')
        eub_capture('memory-restart', 'ell_memory_restart_confirm')
        # Fishing
        eus_at(2, 735, 'forest_lake')
        eus_caught()
        eub_capture('fishing-setup', 'ell_fishing_setup')
        eub_capture('fishing-lesson', 'ell_fishing_tutorial')
        eub_capture('fishing-journal-none', 'ell_fishing_journal_screen')
        eus_fishing('fishing-day', eus_lake('day', EUS_DAY, 640, catches={'goldenfin': 4}, score=550, streak=2))
        eus_fishing('fishing-hooked', eus_lake('day', EUS_DAY[1:], 520, catches={'goldenfin': 4}, score=550, streak=2, hooked='goldenfin', notice='Goldenfin hooked! Raise it above the water.', notice_time=3.0))
        eus_fishing('fishing-pause', eus_lake('day', EUS_DAY, 640, catches={'goldenfin': 4}, score=550, streak=2), 'pause')
        eus_fishing('fishing-help', eus_lake('day', EUS_DAY, 640, catches={'goldenfin': 4}, score=550, streak=2), 'help')
        eus_fishing('fishing-again', eus_lake('day', EUS_DAY, 640, catches={'goldenfin': 4}, score=550, streak=2), 'restart')
        eus_fishing('fishing-leave', eus_lake('day', EUS_DAY, 640, catches={'goldenfin': 4}, score=550, streak=2), 'exit')
        eus_at(2, 1290, 'forest_lake')
        eus_fishing('fishing-night', eus_lake('night', EUS_NIGHT, 640, catches={'moonfin': 11, 'goldenfin': 10}, score=18450, streak=12, bait=5))
        eus_fishing('fishing-slowed', eus_lake('night', EUS_NIGHT, 700, catches={'moonfin': 11}, score=9450, slow=2.0, bait=1, notice='Tangled in weeds. Keep reeling!', notice_time=3.0))
        eus_fishing('fishing-legend', eus_lake('night', [('fish', 'void_leviathan', 1250, 740, -1), ('fish', 'moonfin', 420, 560, 1)], 560, catches={'moonfin': 26}, score=48450, streak=26, encounter='visible', encounter_time=20.0,
                                             notice='Offer a hooked Moonfin to the guardian of the deep.', notice_time=3.0))
        eub_capture('fishing-result', 'ell_fishing_results', result=eus_result())
        eus_all = {k: 4 for k in ELL_FISHING_SPECIES if k not in ('sunset_koi', 'silverstream_trout')}
        eub_capture('fishing-result-full', 'ell_fishing_results', result=eus_result('target', score=61250, caught=30, longest_streak=21, rare_caught=9, personal_best=64000, new_best=False, legendary=True, catches=eus_all,
                                                                                 rewards=dict(inventory=26, stored=4, discoveries=['Void Leviathan']), status='completed'))
        eub_capture('fishing-result-none', 'ell_fishing_results', result=eus_result('no_bait', score=0, caught=0, longest_streak=0, rare_caught=0, personal_best=550, new_best=False, catches={},
                                                                                 rewards=dict(inventory=0, stored=0, discoveries=[]), status='completed'))
        eus_caught(goldenfin=4, moonfin=1)
        persistent.ell_fishing_best = 550
        ell_fishing_pending = {'goldenfin': 4}
        eub_capture('fishing-setup-night', 'ell_fishing_setup')
        if eus_new:
            eub_capture('fishing-setup-full', 'ell_fishing_setup', scope=dict(fs_told=L('fs_full').format(count=4)))
        eub_capture('fishing-journal', 'ell_fishing_journal_screen', scope=dict(selected='moonfin', _focus='fishing_entry_moonfin'))
        eub_capture('fishing-journal-later', 'ell_fishing_journal_screen', scope=dict(selected='void_leviathan', _focus='fishing_entry_void_leviathan'))
        eus_caught(**{k: 3 for k in ELL_FISHING_SPECIES})
        eub_capture('fishing-journal-all', 'ell_fishing_journal_screen')
        with open(eub_os.path.join(config.basedir, 'results.json'), 'w') as _f:
            _f.write(eub_json.dumps(dict(screenshots=eub_shots), indent=2))
        renpy.quit(status=0, save=False)
"""

HUB = stage2.STATES[stage2.STATES.index('    def eus_hub('):stage2.STATES.index('    def eus_quests(')]
stage1.HARNESS = stage1.HARNESS[:stage1.HARNESS.index('\ninit 1000 python:\n    def eus_quests(')] + STATES.replace('init 1000 python:\n', 'init 1000 python:\n' + HUB, 1)
stage1.__doc__ = __doc__

if __name__ == '__main__':
    if '--root' in sys.argv:
        at = sys.argv.index('--root')
        stage1.ROOT = Path(sys.argv[at + 1]).resolve()
        del sys.argv[at:at + 2]
    tool(stage1.main)
