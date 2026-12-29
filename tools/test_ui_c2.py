"""UI Pass 2 Phase C, Stage 2: the Player Hub.

    python -B tools/test_ui_c2.py --sdk ../renpy-8.5.1-sdk --output output/ui-pass2/c2/now                     every part
    python -B tools/test_ui_c2.py --sdk ... --output ... --part work:ways --part fit:de_de                     only these

work:ways        The hub opens from the pause menu and from the story, and leads back to the same line: its button, Esc, the controller. LB and RB turn the pages.
work:states      What each page shows is what the player has, with nothing, something and everything found; the same as in Extras. Looking changes nothing.
work:totals      15 pieces make a set, for the quests, the counters and Frame Hunter. What was found before counts (bug #85); what isn't in the game yet is said to be.
work:use         Quests, bag, collections, characters, achievements and map are used as a player uses them.
reach:<n>        Every control of the pages is reached with the arrow keys and with a controller, and is in view when it is.
fit:<language>   Nothing leaves its card, its button or the screen in this language, at normal and at the largest text; high contrast too.
"""
from capture_ui_stage2 import STATES
from engine import tool
import test_ui_c1 as c1

PARTS = ['work:ways', 'work:states', 'work:totals', 'work:use', 'reach:1', 'reach:2', 'reach:3'] + ['fit:' + code for code in c1.LANGUAGES]

# The players of the pictures: their quests and their bags.
PLAYERS = STATES[STATES.index('    def eus_quests('):STATES.index('label _eus_start:')]

HARNESS = c1.HARNESS
for _name in ('work', 'reach', 'fit'):
    HARNESS = HARNESS.replace('label _eb2_part_{}:'.format(_name), 'label _ec1_part_{}:'.format(_name), 1)

HARNESS += '\ninit 1000 python:\n' + PLAYERS + r'''
    EC2 = 'inventory_menu'
    EC2_TABS = ['overview', 'quests', 'inventory', 'collectibles', 'characters', 'achievements', 'map']

    def ec2_at(day=2, minutes=480, place='kitchen'):
        store.ell_day, store.ell_world_minutes, store.ell_world_location = day, minutes, place
        ell_world_sync_time()

    def ec2_player(kind):
        """none: a new game on Day 1. some: Day 2, a few things. all: later, everything."""
        ec1_player(kind)
        eus_quests(dict(none='none', some='some', all='done')[kind])
        eus_bag(dict(none='empty', some='some', all='full')[kind])
        ec2_at(*dict(none=(1, 420, 'bedroom'), some=(2, 480, 'kitchen'), all=(4, 1100, 'town_centre'))[kind])

    def ec2_story():
        """Everything of the story that the hub reads."""
        names = ['ell_active_quests', 'ell_completed_quests', 'ell_quest_progress', 'ell_day', 'ell_time_of_day', 'ell_world_minutes', 'ell_world_location', 'ell_world_unlocked',
                 'ell_world_visited', 'ell_world_tutorial_active', 'ell_world_tutorial_step', 'ell_fishing_journal', 'mc_first_name', 'mc_last_name', 'mc_gender']
        rv = {n: sorted(map(repr, getattr(store, n))) if isinstance(getattr(store, n), (set, frozenset)) else repr(getattr(store, n)) for n in names}
        rv['(bag)'] = repr((inventory.slot_count, inventory.unlocked_slots, [dict(s) for s in inventory.slots]))
        rv['(people)'] = repr(ell_inventory_character_items())
        return rv

    def ec2_open(tab='overview', wait=0.7, **scope):
        yield ec1_open(EC2, wait, tab=tab)
        if scope:
            yield ec1_scope(EC2, **scope)

    def ec2_tab():
        return renpy.get_screen(EC2).scope['hb_tab']

    # ------------------------------------------------------------ ways
    def ec2_ways():
        yield 0.4
        config.developer = False
        ec2_player('some')
        said = eb4_said()
        before, story = ec1_data(), ec2_story()
        for way in ('its button', 'Esc', 'the controller'):
            for start in ('the story', 'the pause menu'):
                if start == 'the story':
                    yield ec1_open(EC2, 1.0)
                else:
                    yield ec1_open('showmenu', 1.0)
                    want = L('pause_inventory')
                    screen = 'showmenu' if want in ec1_text('showmenu') else None
                    eb2_check('the pause menu offers it', screen is not None, sorted(renpy.get_showing_tags('screens')))
                    if screen is None:
                        continue
                    eb2_focus(want)
                    yield 0.2
                    yield eb4_key(13, 1.0)
                eb2_check('it opens from %s, on the Overview' % start, renpy.get_screen(EC2) and ec2_tab() == 'overview', sorted(renpy.get_showing_tags('screens')))
                if not renpy.get_screen(EC2):
                    continue
                if way == 'its button':
                    yield from eb4_press_id(EC2, 'hb_back', 1.0)
                elif way == 'Esc':
                    yield eb4_key(EB4_ESC, 1.0)
                else:
                    eb2_pad('pad_b_press')
                    yield 1.0
                eb2_check('%s leads from there back to the same line of the story (%s)' % (way, start), not renpy.get_screen(EC2) and eb4_said() == said, (eb4_said(), sorted(renpy.get_showing_tags('screens'))))
        yield from ec2_open()
        for name, pad, order in (('RB', 'pad_rightshoulder_press', EC2_TABS[1:] + EC2_TABS[:1]), ('LB', 'pad_leftshoulder_press', EC2_TABS[::-1])):
            got = []
            for _i in order:
                eb2_pad(pad)
                yield 0.35
                got.append(ec2_tab())
            eb2_check('%s goes through all seven pages and round again' % name, got == order, got)
        for tab in EC2_TABS:
            yield from eb4_press_id(EC2, 'hb_tab_' + tab, 0.35)
            eb2_check('the tab opens ' + tab, ec2_tab() == tab, ec2_tab())
        yield eb4_key(EB4_ESC, 1.0)
        eb2_check('looking at every page changed no unlocks, achievements or settings', not ec1_differs(before, ec1_data()), ec1_differs(before, ec1_data()))
        eb2_check('and nothing of the story: quests, bag, time, place, relationships', not ec1_differs(story, ec2_story()), ec1_differs(story, ec2_story()))
        # The old name with "call screen", as the rooms of Day 2 open it, returns to the room: see test_day2_exploration.py.
        eb3.goto = '_eb2_done'
        yield 0.3

    # ------------------------------------------------------------ totals
    def ec2_totals():
        yield 0.4
        config.developer = False
        frame = 'picture_frames_25'
        hunter = Achievement.achievement_dict['picture_frame_hunter_25']

        def quests():
            return sorted(ell_active_quests), sorted(ell_completed_quests), dict(ell_quest_progress)

        def found(frames, plushies=()):
            """Only what is remembered for all playthroughs, as it is when a new game begins."""
            persistent.picture_frames_found, persistent.plushies_found = set(frames), set(plushies)

        def look(tab='overview', **scope):
            yield from ec2_open(tab, **scope)

        asks = {q: ELL_QUESTS[q] for q in ('tsuki_lost_plushies', frame)}
        eb2_check('both quests ask for 15, and say so', all(q['target'] == 15 and ' 15 ' in q['description'] and '25' not in q['description'] for q in asks.values()), asks)
        eb2_check('Frame Hunter asks for 15, and says so', hunter.stat_max == 15 and ' 15 ' in hunter.description and '25' not in hunter.description, (hunter.stat_max, hunter.description))
        eb2_check('every set counts to 15', [c['total_count'] for c in eui_collections()] == [15] * 5, [c['total_count'] for c in eui_collections()])
        eb2_check('one plushie and one frame are in the game, nothing of the others', [c['available'] for c in eui_collections()] == [1, 1, 0, 0, 0], [c['available'] for c in eui_collections()])
        eb2_check('what the game hands out is what is listed as available', all(ell_collectible_full_path(c, i) and renpy.loadable(ell_collectible_full_path(c, i)) for c, ids in ELL_COLLECTIBLES_AVAILABLE.items() for i in ids), ELL_COLLECTIBLES_AVAILABLE)

        # A new game of somebody who found the frame before.
        ec2_player('some')
        eus_quests('none')
        before = ec1_data()
        yield from look()
        eb2_check('new game, frame found before: opening the hub starts the quest at 1 of 15', quests() == ([frame], [], {frame: 1}) and L('hub_progress').format(count=1, total=15) in ec1_text(EC2), (quests(), ec1_text(EC2)))
        eb2_check('that unlocks nothing and earns nothing', not ec1_differs(before, ec1_data()), ec1_differs(before, ec1_data()))
        yield from eb4_press_id(EC2, 'hb_back', 1.0)
        eb2_check('back in the story the quest is still there', quests() == ([frame], [], {frame: 1}), quests())
        yield from look()
        eb2_check('opening it again changes nothing more', quests() == ([frame], [], {frame: 1}), quests())
        eus_quests('none')
        ell_sync_collectible_quests()       # what the room does when the frame is looked at again
        eb2_check('looking at the same frame again starts it too, and counts it once', quests() == ([frame], [], {frame: 1}) and unlock_set('picture_frames_found') == {'picture1'}, quests())

        # Nobody gets a quest for nothing.
        ec2_player('none')
        yield from look()
        eb2_check('nothing found: no quest starts', quests() == ([], [], {}), quests())

        # Saves with progress.
        for name, active, done, progress, frames, want in (
                ('active with 0', [frame], [], {frame: 0}, ['picture1'], ([frame], [], {frame: 1})),
                ('active with 1', [frame], [], {frame: 1}, ['picture1'], ([frame], [], {frame: 1})),
                ('other quests', ['tsuki_lost_plushies'], ['day2_school_day'], {'tsuki_lost_plushies': 0, 'day2_school_day': 1}, ['picture1'], ([frame, 'tsuki_lost_plushies'], ['day2_school_day'], {'tsuki_lost_plushies': 0, 'day2_school_day': 1, frame: 1})),
                ('14 frames', [frame], [], {frame: 1}, ['f%d' % i for i in range(14)], ([frame], [], {frame: 14})),
                ('15 frames', [frame], [], {frame: 14}, ['f%d' % i for i in range(15)], ([], [frame], {frame: 15})),
                ('15 frames, a new game', [], [], {}, ['f%d' % i for i in range(15)], ([], [frame], {frame: 15}))):
            store.ell_active_quests, store.ell_completed_quests, store.ell_quest_progress = set(active), set(done), dict(progress)
            found(frames)
            yield from look()
            eb2_check('a save with %s goes on from there' % name, quests() == want, (quests(), want))
        store.ell_active_quests, store.ell_completed_quests, store.ell_quest_progress = set(), {frame}, {frame: 15}
        found(['picture1'])
        yield from look('quests', hb_quests='completed')
        eb2_check('a finished quest stays finished', frame in ell_completed_quests and L('hub_done') in ec1_text(EC2), (quests(), ec1_text(EC2)))

        # Frame Hunter.
        ec2_player('some')
        eb2_check('Frame Hunter keeps its progress: 1 of 15', eui_achievement_bar(hunter, 'locked') == (1, 15) and not hunter.has(), (hunter.stat_progress, hunter.has()))
        for i in range(2, 15):
            hunter.add_set_progress('f%d' % i)
        eb2_check('14 frames do not earn it', hunter.stat_progress == 14 and not hunter.has(), hunter.stat_progress)
        hunter.add_set_progress('f15')
        eb2_check('15 do', hunter.stat_progress == 15 and hunter.has(), hunter.stat_progress)
        yield 0.5

        # Planned, and in the game.
        ec2_player('some')
        note = L('coll_available').format(count=1, total=15)
        for coll in ('plushies', 'picture_frames'):
            yield from look('collectibles', hb_coll=coll)
            text = ec1_text(EC2)
            have = len(unlock_set(EUI_COLLECTION_DATA[coll]))
            eb2_check('hub, %s: says that 1 of 15 is in the game, and marks the other 14' % coll, note in text and text.count(L('coll_later')) == 14 + 3 and text.count(L('coll_missing')) == 1 - have, text)
            yield ec1_open('extra_collections')
            yield ec1_scope('extra_collections', cl_id=coll)
            eb2_check('Extras, %s: the same' % coll, note in ec1_text('extra_collections') and ec1_text('extra_collections').count(L('coll_later')) == 14 + 3, ec1_text('extra_collections'))
        for coll in EUI_COLLECTIONS_LATER:
            yield from look('collectibles', hb_coll=coll)
            text = ec1_text(EC2)
            eb2_check('%s: Coming later, without a number' % coll, L('coll_later_body') in text and note not in text and L('coll_available').split('{')[0] not in text, text)
        yield from look('quests', hb_quest=frame)
        eb2_check('the quest says it too', note in ec1_text(EC2) and ELL_QUESTS[frame]['description'] in ec1_text(EC2), ec1_text(EC2))
        yield from look('quests', hb_quest='day2_get_your_bearings')
        eb2_check('a quest of the story does not', note not in ec1_text(EC2), ec1_text(EC2))
        yield from look('achievements', hb_ach_id=hunter.id)
        eb2_check('and Frame Hunter', note in ec1_text(EC2), ec1_text(EC2))
        found(['f%d' % i for i in range(15)])
        eb2_check('once all 15 are in the game nothing is said', eui_collection_note('picture_frames') is None and eui_collection_note('plushies') == note and eui_collection_note(None) is None, eui_collection_note('picture_frames'))
        eb3.goto = '_eb2_done'
        yield 0.3

    # ------------------------------------------------------------ states
    def ec2_states():
        yield 0.4
        config.developer = False
        for kind, found, earned, active, done in (('none', 0, 0, 0, 0), ('some', 1, 1, 3, 1), ('all', 2, 4, 2, 4)):
            ec2_player(kind)
            before, story = ec1_data(), ec2_story()
            yield from ec2_open()
            text = ec1_text(EC2)
            eb2_check('%s: the Overview counts what there is' % kind, '%d / 4' % earned in text and ' %d ' % found in text and ' %d ' % inventory.total_item_count() in text, text)
            eb2_check('%s: day and time are the game\'s' % kind, L('save_day').format(day=ell_day) + ' · ' + L('save_time_' + ell_time_of_day) in text, text)
            eb2_check('%s: the place is shown from Day 2' % kind, (L('place_' + ell_world_location) in text) == (ell_day >= 2) and ('hb_open_map' in ec1_ids(EC2)) == (ell_day >= 2), text)
            eb2_check('%s: every active quest is an objective' % kind, len([i for i in ec1_ids(EC2) if i.startswith('hb_today_')]) == active and (L('hub_no_quests') in text) == (not active), text)
            for view, count in (('active', active), ('completed', done)):
                yield from ec2_open('quests', hb_quests=view)
                text = ec1_text(EC2)
                rows = [i for i in ec1_ids(EC2) if i.startswith('hb_quest_') and i != 'hb_quest_go']
                eb2_check('%s: %d quests %s' % (kind, count, view), len(rows) == count and L('hub_' + view).format(count=count) in text, (rows, text))
                eb2_check('%s, %s: quests have no giver called System' % (kind, view), 'System' not in text, text)
            yield from ec2_open('inventory')
            rows = [i for i in ec1_ids(EC2) if i.startswith('hb_slot')]
            eb2_check('%s: everything in the bag is there, and the free places' % kind, len(rows) == sum(len(s) for s in inventory.slots) and ec1_text(EC2).count(L('hub_empty')) == max(0, 7 - len(rows)), (rows, ec1_text(EC2)))
            yield from ec2_open('collectibles')
            hub = ec1_text(EC2)
            rows = [(c['id'], c['found_count'], c['total_count'], c['later']) for c in eui_collections()]
            yield ec1_open('extra_collections')
            extras = ec1_text('extra_collections')
            eb2_check('%s: Collectibles says the same as Collections in Extras' % kind, all(('%d / %d' % (n, of) in hub) == ('%d / %d' % (n, of) in extras) for _i, n, of, _l in rows) and L('coll_found').format(count=found) in hub and L('coll_found').format(count=found) in extras and hub.count(L('coll_later')) == extras.count(L('coll_later')), (hub, extras))
            yield from ec2_open('achievements')
            hub, ids = ec1_text(EC2), [i[7:] for i in ec1_ids(EC2) if i.startswith('hb_ach_')]
            yield ec1_open('achievement_gallery')
            eb2_check('%s: Achievements lists the same as in Extras' % kind, ids == [i[3:] for i in ec1_ids('achievement_gallery') if i.startswith('ac_') and i[3:] in EC1_REAL + ['platinum_achievement']] and L('ach_count').format(count=earned, total=4) in hub, (ids, hub))
            eb2_check('%s: no medals, and Platinum comes later' % kind, not any(w in hub for w in ('Bronze', 'Silver', 'Gold')) and L('ach_later_body') in hub, hub)
            changed = dict(ec1_differs(before, ec1_data()), **ec1_differs(story, ec2_story()))
            eb2_check('%s: looking changed nothing' % kind, not changed, changed)

        # Characters: the same people as in Extras; hearts are kept as data, not shown.
        ec2_player('some')
        people = ell_inventory_character_items()
        hearts = [r['hearts'] for c in people for r in c['relationships'] if 'hearts' in r]
        eb2_check('the hearts are still in the data', len(hearts) >= 4, hearts)
        for c in people:
            for part in ('overview', 'lore', 'relationships', 'routine'):
                yield from ec2_open('characters', 0.4, hb_who=c['id'], hb_part=part)
                text = ec1_text(EC2)
                want = dict(overview=[c['storyline']], lore=[c['lore']], relationships=[r['name'] for r in c['relationships']] + [r['summary'] for r in c['relationships']], routine=[r['place'] for r in c['routine_locations']])[part]
                eb2_check('%s, %s: everything of the notes is there' % (c['id'], part), all(eui_plain(w) in text for w in want), (want, text))
                eb2_check('%s, %s: no hearts, and no false "Route Active" or "Met"' % (c['id'], part), not any(w in text for w in (u'\u2665', u'\u2764', u'\u2661', 'Route Active', 'Koikatsu')), text)
        yield ec1_open('extra_characters')
        eb2_check('Characters in Extras has the same people', [i for i in ec1_ids('extra_characters') if i.startswith('ch_') and i[3:] in [c['id'] for c in people]] == ['ch_' + c['id'] for c in people], ec1_ids('extra_characters'))

        # Bug #84: with a picture frame found, the old hub stopped the game on these three.
        for name, frames in (('a frame', {'picture1'}), ('a frame the game has no picture of', {'picture1', 'picture_from_an_old_version'})):
            persistent.picture_frames_found = set(frames)
            for c in ('foxfire_paw_prints', 'dream_fragments', 'mystic_relics', 'picture_frames'):
                yield from ec2_open('collectibles', 0.4)
                yield from eb4_press_id(EC2, 'hb_coll_' + c, 0.4)
                eb2_check('with %s found, %s opens' % (name, c), renpy.get_screen(EC2).scope['hb_coll'] == c and ec1_text(EC2), ec1_text(EC2))

        # The map says where the player is, and which places are open.
        ec2_player('some')
        for place, home in (('bedroom', True), ('hallway', True), ('kitchen', True), ('courtyard', False), ('forest_lake', False)):
            ec2_at(2, 480, place)
            yield from ec2_open('map', 0.4)
            text, ids = ec1_text(EC2), sorted(i[9:] for i in ec1_ids(EC2) if i.startswith('hb_place_'))
            want = ['bedroom', 'hallway', 'kitchen'] if home else sorted(d[0] for d in ELL_WORLD_MAP_DESTINATIONS)
            eb2_check('map in %s: %s' % (place, 'the three real rooms' if home else 'the places of the town'), ids == want and L('place_' + place) in text and text.count(L('hub_here')) == 2, (ids, text))
        for minutes, state in ((480, 'hub_minutes'), (1300, 'hub_closed')):
            ec2_at(2, minutes, 'forest_lake')
            place = next(p for p in eui_hub_places(eui_hub_now())[1] if p['id'] == 'school_gate')
            eb2_check('map at %d minutes: school is %s, as on the travel map' % (minutes, place['state']), eui_hub_place_words(place) == L(state).format(count=15) and (place['state'] == 'open') == (not ell_world_travel_reason('school_gate')), place)
        ec2_at(1, 420, 'bedroom')
        yield from ec2_open('map', 0.4)
        eb2_check('map on Day 1: no place is marked, because the game doesn\'t know it', L('hub_here') not in ec1_text(EC2) and L('hub_day1') in ec1_text(EC2), ec1_text(EC2))
        # In a DLC the name of the DLC stands where the day would.
        ec2_at(2, 480, 'kitchen')
        real, store.eui_story_dlc = eui_story_dlc, lambda: 'summer_festival'
        yield from ec2_open('overview', 0.4)
        text = ec1_text(EC2)
        eb2_check('in a DLC: its name, and no place', 'Summer Festival' in text and L('place_kitchen') not in text and 'hb_open_map' not in ec1_ids(EC2), text)
        store.eui_story_dlc = real
        # Mini Tsuki's tip belongs to the tutorial.
        for on in (True, False):
            store.ell_world_tutorial_active = on
            yield from ec2_open('overview', 0.4)
            eb2_check('Mini Tsuki\'s tip is %s' % ('there during the tutorial' if on else 'gone after it'), (L('hub_tip_body') in ec1_text(EC2)) == on, ec1_text(EC2))
        # A long name with signs the text engine would read.
        keep = store.mc_first_name
        store.mc_first_name = 'Zoë {b}[mc_gender] Maximiliane'
        yield from ec2_open('overview', 0.4)
        eb2_check('a name with brackets is shown, not read', renpy.get_screen(EC2) is not None and 'Zoë' in ec1_text(EC2), ec1_text(EC2))
        store.mc_first_name = keep
        eb3.goto = '_eb2_done'
        yield 0.3

    # ------------------------------------------------------------ use
    def ec2_use():
        yield 0.4
        config.developer = False
        ec2_player('some')
        scope = lambda name: renpy.get_screen(EC2).scope[name]
        press = lambda wid: eb4_press_id(EC2, wid, 0.4)
        for wid, tab in (('hb_stat_collectibles', 'collectibles'), ('hb_stat_achievements', 'achievements'), ('hb_stat_inventory', 'inventory'), ('hb_open_map', 'map'), ('hb_log', 'quests')):
            yield from ec2_open()
            yield from press(wid)
            eb2_check('Overview: %s opens %s' % (wid, tab), ec2_tab() == tab, ec2_tab())
        yield from ec2_open()
        yield from press('hb_today_picture_frames_25')
        eb2_check('Overview: an objective opens its quest', ec2_tab() == 'quests' and ELL_QUESTS['picture_frames_25']['description'] in ec1_text(EC2), ec1_text(EC2))
        yield from press('hb_quest_go')
        eb2_check('Quests: a collection quest leads to its collection', ec2_tab() == 'collectibles' and scope('hb_coll') == 'picture_frames', (ec2_tab(), scope('hb_coll')))
        yield from ec2_open('quests')
        for n, view in enumerate(('active', 'completed', 'main', 'side')):
            yield from press('hb_view%d' % n)
            ids = [i[9:] for i in ec1_ids(EC2) if i.startswith('hb_quest_') and i != 'hb_quest_go']
            eb2_check('Quests: the filter %s shows its quests' % view, scope('hb_quests') == view and sorted(ids) == sorted(q['id'] for q in eui_hub_quests(view)) and ids, ids)
        yield from press('hb_quest_go')
        eb2_check('Quests: the button of a quest leads on', ec2_tab() == 'collectibles', ec2_tab())
        yield from ec2_open('inventory')
        yield from press('hb_slot3')
        text = ec1_text(EC2)
        eb2_check('Inventory: a fish shows its number and the game\'s own words', ELL_FISHING_SPECIES['goldenfin']['description'] in text and L('hub_quantity').format(count=3) in text, text)
        for n, (kind, count) in enumerate((('all', 4), ('clothes', 3), ('fish', 1))):
            yield from press('hb_kind%d' % n)
            eb2_check('Inventory: %s shows %d' % (kind, count), len([i for i in ec1_ids(EC2) if i.startswith('hb_slot')]) == count, ec1_ids(EC2))
        inventory.slots[20]['silverstream_trout'] = 2
        yield from ec2_open('inventory')
        eb2_check('Inventory: something in a locked place is still shown', 'hb_slot20' in ec1_ids(EC2), ec1_ids(EC2))
        inventory.slots[5]['something_new'] = 1
        yield from ec2_open('inventory')
        eb2_check('Inventory: a thing without a picture is shown too', 'hb_slot5' in ec1_ids(EC2) and L('hub_other') in ec1_text(EC2), ec1_text(EC2))
        yield from ec2_open('collectibles', hb_coll='picture_frames')
        cell = next((i for i in ec1_ids(EC2) if i.startswith('cl_piece')), None)
        eb2_check('Collectibles: the found frame can be looked at', 'Picture Frame 1' in ec1_text(EC2), (cell, ec1_text(EC2)))
        yield from ec2_open('characters')
        for c in ('akari', 'rika'):
            yield from press('hb_who_' + c)
            eb2_check('Characters: %s opens' % c, scope('hb_who') == c, scope('hb_who'))
        for n, part in enumerate(('overview', 'lore', 'relationships', 'routine')):
            yield from press('hb_part%d' % n)
            eb2_check('Characters: %s opens' % part, scope('hb_part') == part, scope('hb_part'))
        yield from ec2_open('achievements')
        yield from press('hb_ach_ell_fishing_full')
        eb2_check('Achievements: a chosen one is described', scope('hb_ach_id') == 'ell_fishing_full', scope('hb_ach_id'))
        for n, (show, count) in enumerate((('all', 5), ('unlocked', 1), ('locked', 3))):
            yield from press('hb_show%d' % n)
            eb2_check('Achievements: %s shows %d' % (show, count), len([i for i in ec1_ids(EC2) if i.startswith('hb_ach_')]) == count, ec1_ids(EC2))
        ec2_at(2, 480, 'courtyard')
        yield from ec2_open('map')
        for d in ELL_WORLD_MAP_DESTINATIONS:
            yield from press('hb_place_' + d[0])
        eb2_check('Map: choosing places travels nowhere and takes no time', (ell_world_location, ell_world_minutes, ec2_tab()) == ('courtyard', 480, 'map'), (ell_world_location, ell_world_minutes))
        eb3.goto = '_eb2_done'
        yield 0.3

    # ------------------------------------------------------------ reach
    EC2_REACH = [[('overview', {}), ('quests', {}), ('inventory', {})], [('collectibles', dict(hb_coll='picture_frames')), ('characters', {}), ('characters', dict(hb_part='relationships'))], [('achievements', {}), ('map', {}), ('map', dict(_place='courtyard'))]]

    def ec2_reach(group):
        yield 0.4
        config.developer = False
        for size in ('100', 'max'):
            eb3_look(size)
            for tab, scope in EC2_REACH[group]:
                ec2_player('some')
                scope = dict(scope)
                ec2_at(2, 480, scope.pop('_place', 'kitchen'))
                yield from ec2_open(tab, 0.9, **scope)
                for name, send in (('keys', eb2_send_key), ('controller', eb2_send_pad)):
                    if name == 'controller' and size == 'max':
                        continue
                    yield from ec1_walk('%s%s, text %s, %s' % (tab, ' ' + str(scope) if scope else '', size, name), EC2, eui_hub_keys, send)
        eb3.goto = '_eb2_done'
        yield 0.3

    # ------------------------------------------------------------ fit
    def ec2_views():
        store.quick_menu = False
        for kind in ('none', 'some', 'all'):
            ec2_player(kind)
            store.ell_world_tutorial_active = kind == 'some'
            store.mc_first_name = 'Maximiliane' if kind == 'some' else 'Mirae'
            for tab in EC2_TABS:
                if tab == 'characters' and kind != 'some':
                    continue
                yield 'hub-%s-%s' % (tab, kind), EC2, dict(tab=tab), {}
        ec2_player('some')
        store.ell_world_tutorial_active = False
        for name, tab, scope in [('quests-' + v, 'quests', dict(hb_quests=v)) for v in ('main', 'side', 'completed')] + [('coll-' + c, 'collectibles', dict(hb_coll=c)) for c in ('picture_frames', 'foxfire_paw_prints', 'dream_fragments', 'mystic_relics')] + [
                ('part-' + p, 'characters', dict(hb_part=p, hb_who='akari')) for p in ('lore', 'relationships', 'routine')] + [('item', 'inventory', dict(hb_item=3)), ('platinum', 'achievements', dict(hb_ach_id='platinum_achievement'))]:
            yield 'hub-' + name, EC2, dict(tab=tab), scope
        ec2_at(3, 1300, 'courtyard')
        yield 'hub-map-town', EC2, dict(tab='map'), {}
        yield 'hub-map-locked', EC2, dict(tab='map'), dict(hb_place='park')

    def ec2_nothing_more(look, bad):
        yield 0.01

label _eb2_part_work:
    python:
        store.main_menu = False
        store.mc_first_name = 'Mirae'
        eb3_start({'ways': ec2_ways, 'states': ec2_states, 'totals': ec2_totals, 'use': ec2_use}[eb2_part.split(':')[1]]())
    jump _eb4_talk

label _eb2_part_reach:
    python:
        store.main_menu = False
        eb3_start(ec2_reach(int(eb2_part.split(':')[1]) - 1))
    jump _eb4_talk

label _eb2_part_fit:
    python:
        store.main_menu = False
        eb3_start(ec1_fit(eb2_part.split(':')[1], ec2_views, ec2_nothing_more, ('hub_', 'coll_line_', 'ch_'), 60))
    jump _eb4_talk
'''


if __name__ == '__main__':
    tool(lambda: c1.main(HARNESS, PARTS, 'c2', 'Stage 2', __doc__))
