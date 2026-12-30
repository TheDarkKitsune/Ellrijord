"""Players, quests, bags, boards and lakes that the interface tests start from (test_ui_c2.py, test_ui_c4.py). Ren'Py code, put into a test's own copy."""

HUB = r'''    def eus_quests(kind):
        store.ell_active_quests, store.ell_completed_quests, store.ell_quest_progress = set(), set(), {}
        if kind == 'none':
            return
        for q in ('day2_get_your_bearings', 'day2_school_day', 'tsuki_lost_plushies'):
            ell_accept_quest(q)
        if kind != 'start':
            ell_set_quest_progress('day2_get_your_bearings', 1)
            ell_set_quest_progress('day2_school_day', 1)
            ell_accept_quest('picture_frames_25')
        if kind == 'done':
            for q in ('day2_school_day', 'first_day_settle_in', 'meet_the_upperclassmen'):
                ell_set_quest_progress(q, 2)
        ell_sync_collectible_quests()

    def eus_bag(kind):
        store.inventory = Inventory(slot_count=28, unlocked_slots=7)
        if kind != 'empty':
            for item, count in (('uniform_top', 1), ('uniform_skirt', 1), ('uniform_shoes', 1), ('goldenfin', 3)):
                inventory.add_item(item, count, notify=False)
        if kind == 'full':
            for item, count in (('silverstream_trout', 120), ('void_leviathan', 1)):
                inventory.add_item(item, count, notify=False)

'''

MINIGAMES = r'''    def eus_board(difficulty='normal', matched=0, opened=(), moves=0, seconds=0, locked=False, reaction='ready'):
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
'''
