"""UI Pass 2, Phase C, Stage 2: pictures of the Player Hub, every page in every state a player can meet.

python -B tools/capture_ui_stage2.py --sdk ../renpy-8.5.1-sdk --output output/ui-pass2/phase-C/stage2/before [--look max] [--only quests]

Works on the old hub and on the new one, with the same players, so both sets can be compared. Looks, options and the way it keeps
the project and real saves untouched: see capture_ui_stage1.py, which does the work.
"""
import capture_ui_stage1 as stage1
from engine import tool

STATES = r"""
init 1000 python:
    def eus_hub(name, tab, day=2, minutes=480, place='kitchen', focus=None, detail=None, **scope):
        # One picture. scope: what is chosen on the page, by the names of the new hub (hb_...).
        store.ell_day, store.ell_world_minutes, store.ell_world_location = day, minutes, place
        ell_world_sync_time()
        if eus_new:
            if focus:
                scope['_focus'] = focus
            eub_capture(name, 'inventory_menu', tab=tab, scope=scope or None)
        elif detail:
            who = next(c for c in ell_inventory_character_items() if c['id'] == scope['hb_who'])
            eub_capture(name, 'inventory_character_detail', character=who, scope=dict(detail_tab=detail), delay=1.2)
        elif tab in ('quests', 'inventory', 'collectibles', 'characters', 'achievements'):
            old = dict(inv_tab=tab)
            if 'hb_quests' in scope:
                old['inv_quest_view'] = scope['hb_quests']
            if 'hb_coll' in scope:
                old['inv_collectible_id'] = scope['hb_coll']
            eub_capture(name, 'inventory_menu', scope=old, delay=1.2)

    def eus_quests(kind):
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

label _eus_start:
    python hide:
        import faulthandler
        faulthandler.dump_traceback_later(int(eub_os.environ['EUS_LIMIT']), exit=True, file=open(eub_os.path.join(config.basedir, 'hang-traceback.txt'), 'w'))
        eub_os.makedirs(eub_os.path.join(config.basedir, 'shots'), exist_ok=True)
    $ _preferences.fullscreen = False
    $ renpy.set_physical_size((1920, 1080))
    $ set_mc_gender('female')
    $ day1_ensure_characters()
    python:
        config.developer = False
        eus_look = eub_os.environ['EUS_LOOK']
        if eus_look in ('max', 'both'):
            renpy.run(Preference('font size', 1.5))
            renpy.run(Preference('font line spacing', 1.5))
        if eus_look in ('contrast', 'both'):
            pref_set_custom_high_contrast(True)
        if eub_os.environ.get('EUS_LANG'):
            set_ui_lang(eub_os.environ['EUS_LANG'])
        # The new hub, or the old one.
        eus_new = renpy.has_screen('inventory_menu_legacy')
        quick_menu = False
        mc_first_name = 'Akari'
        ell_world_tutorial_complete = True
    scene expression im.Scale("scenes/Kitchen_open.png", 1920, 1080)
    pause 0.1
    python:
        eus_player('some'); eus_quests('some'); eus_bag('some')
        eus_hub('overview', 'overview')
        eus_hub('quests-active', 'quests', hb_quests='active')
        eus_hub('quests-main', 'quests', hb_quests='main', focus='hb_view2')
        eus_hub('quests-side', 'quests', hb_quests='side', focus='hb_view3')
        eus_hub('inventory-some', 'inventory')
        eus_hub('inventory-item', 'inventory', hb_item=3, focus='hb_slot3')
        eus_hub('collectibles-some', 'collectibles', hb_coll='picture_frames', focus='hb_coll_picture_frames')
        eus_hub('achievements-some', 'achievements')
        eus_hub('characters', 'characters', hb_who='tsuki')
        eus_hub('characters-player', 'characters', hb_who='akari', focus='hb_who_akari')
        for eus_part in ('overview', 'lore', 'relationships', 'routine'):
            eus_hub('person-' + eus_part, 'characters', hb_who='tsuki', hb_part=eus_part, detail=eus_part, focus='hb_part' + str(('overview', 'lore', 'relationships', 'routine').index(eus_part)))
        eus_hub('map-home', 'map')
        eus_hub('map-room', 'map', hb_place='bedroom', focus='hb_place_bedroom')
        eus_hub('map-school', 'map', minutes=765, place='courtyard')
        eus_hub('map-night', 'map', day=3, minutes=1300, place='forest_lake')

        eus_player('none'); eus_quests('none'); eus_bag('empty')
        eus_hub('overview-new', 'overview', day=1, minutes=420, place='bedroom')
        eus_hub('quests-none', 'quests', day=1, minutes=420, place='bedroom')
        eus_hub('inventory-empty', 'inventory', day=1, minutes=420, place='bedroom')
        eus_hub('collectibles-none', 'collectibles', day=1, minutes=420, place='bedroom')
        # With a frame found, the old hub stops the game on these three (bug #84).
        for eus_coll in ('foxfire_paw_prints', 'dream_fragments', 'mystic_relics'):
            eus_hub('collectibles-' + eus_coll, 'collectibles', hb_coll=eus_coll, focus='hb_coll_' + eus_coll, day=1, minutes=420, place='bedroom')
        eus_hub('achievements-none', 'achievements', day=1, minutes=420, place='bedroom')
        eus_hub('map-day1', 'map', day=1, minutes=420, place='bedroom')
        eus_quests('start')
        ell_world_tutorial_complete, ell_world_tutorial_active, ell_world_tutorial_step = False, True, 2
        eus_hub('overview-tutorial', 'overview', minutes=420, place='bedroom')
        ell_world_tutorial_complete, ell_world_tutorial_active, ell_world_tutorial_step = True, False, 0

        set_mc_gender('male')
        mc_first_name = 'Kaito'
        eus_player('all'); eus_quests('done'); eus_bag('full')
        eus_hub('overview-later', 'overview', day=4, minutes=1100, place='town_centre')
        eus_hub('quests-completed', 'quests', day=4, minutes=1100, place='town_centre', hb_quests='completed', focus='hb_view1')
        eus_hub('inventory-full', 'inventory')
        eus_hub('collectibles-all', 'collectibles')
        eus_hub('achievements-all', 'achievements')
        config.developer = True
        eus_hub('achievements-developer', 'achievements')
        config.developer = False
        with open(eub_os.path.join(config.basedir, 'results.json'), 'w') as _f:
            _f.write(eub_json.dumps(dict(screenshots=eub_shots), indent=2))
        renpy.quit(status=0, save=False)
"""

stage1.HARNESS = stage1.HARNESS[:stage1.HARNESS.index('label _eus_start:')] + STATES
stage1.__doc__ = __doc__

if __name__ == '__main__':
    tool(stage1.main)
