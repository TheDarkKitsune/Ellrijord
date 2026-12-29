"""UI Pass 2, Phase C, Stage 3: pictures of the world (free roam, town map, waiting, help, Day 1, popups, PC), in every state.

python -B tools/capture_ui_stage3.py --sdk ../renpy-8.5.1-sdk --output output/ui-pass2/phase-C/stage3/before [--look max] [--only map]
    [--root <folder with the game folder of another version>]

Works on the old screens and on the new ones, with the same players, so both sets can be compared. Looks, options and the way it
keeps the project and real saves untouched: see capture_ui_stage1.py, which does the work.
"""
from pathlib import Path
import sys

import capture_ui_stage1 as stage1
import capture_ui_stage2 as stage2
from engine import tool

START = stage2.STATES[stage2.STATES.index('label _eus_start:'):stage2.STATES.index('        # The new hub, or the old one.')]

STATES = stage2.STATES[stage2.STATES.index('    def eus_quests('):stage2.STATES.index('label _eus_start:')]
STATES = '\ninit 1000 python:\n' + STATES + r"""
    def eus_at(day, minutes, place):
        store.ell_day, store.ell_world_minutes, store.ell_world_location = day, minutes, place
        ell_world_sync_time()

    def eus_world(name, screen, day=2, minutes=480, place='kitchen', focus=None, **kwargs):
        # One picture. focus: the control the player is on, by its id.
        eus_at(day, minutes, place)
        # Otherwise a screen that is opened twice in a row keeps the focus of the first time.
        renpy.display.focus.clear_focus()
        eub_capture(name, screen, scope=dict(_focus=focus) if focus else None, delay=1.3 if focus else 0.8, **kwargs)

    def eus_step(key):
        store.ell_world_tutorial_active = True
        store.ell_world_tutorial_step = [k for k, _m in ELL_WORLD_TUTORIAL].index(key)

    def eus_pc(name, *apps, **more):
        # The PC with these windows open, the last one in front.
        focus = more.pop('focus', None)
        paper = more.pop('paper', 'moonlight')
        persistent.ell_pc_wallpaper = paper
        pc = EllPCDesktop()
        for app in apps:
            pc.open(app)
        for app in more.pop('minimised', ()):
            pc.minimise(app)
        if 'preview' in more:
            pc.preview = more.pop('preview')
        eus_at(more.pop('day', 2), more.pop('minutes', 960), 'bedroom')
        eub_capture(name, 'ell_world_pc', desktop=pc, scope=dict(_focus=focus) if focus else None)

""" + START + r"""        quick_menu = False
        mc_first_name = 'Akari'
        ell_world_tutorial_complete = True
        ell_world_tutorial_active = False
        bedroom_clothes_taken = True
        day1_plushie_system_introduced = True
    scene expression im.Scale("scenes/Kitchen_open.png", 1920, 1080)
    pause 0.1
    python:
        eus_player('none'); eus_quests('some'); eus_bag('some')
        # Free roam
        eus_world('room-home', 'ell_world_room', minutes=420, place='bedroom')
        eus_world('room-home-bed', 'ell_world_room', minutes=420, place='bedroom', focus='world_hotspot_rest')
        eus_world('room-friends', 'ell_world_room', minutes=735, place='courtyard')
        eus_world('room-friends-aria', 'ell_world_room', minutes=735, place='courtyard', focus='world_npc_aria')
        eus_world('room-kitchen', 'ell_world_room', minutes=430, place='kitchen')
        eus_world('room-corridor', 'ell_world_room', minutes=495, place='school_corridor')
        eus_world('room-classroom', 'ell_world_room', minutes=510, place='classroom')
        eus_world('room-night', 'ell_world_room', minutes=1290, place='bedroom')
        eus_world('room-lake', 'ell_world_room', minutes=1110, place='forest_lake')
        for eus_key in ('welcome', 'map', 'inventory', 'pc', 'time', 'door', 'finish'):
            eus_step(eus_key)
            eus_world('tutorial-' + eus_key, 'ell_world_room', minutes=425, place='bedroom')
        eus_step('map')
        eus_world('map-tutorial', 'ell_world_map', minutes=420, place='bedroom', tutorial=True)
        ell_world_tutorial_active, ell_world_tutorial_step = False, 0
        eus_world('map-morning', 'ell_world_map', minutes=420, place='bedroom')
        ell_world_unlocked = set(ell_world_unlocked) | {'park', 'library'}
        eus_world('map-midday', 'ell_world_map', minutes=735, place='courtyard')
        eus_world('map-night', 'ell_world_map', minutes=1290, place='forest_lake')
        eus_world('wait', 'ell_world_wait', minutes=735, place='courtyard')
        eus_world('wait-late', 'ell_world_wait', minutes=1380, place='bedroom')
        eus_world('help-home', 'ell_world_help', minutes=420, place='bedroom')
        eus_world('help-away', 'ell_world_help', minutes=735, place='courtyard')
        # Day 1
        bedroom_clothes_taken = False
        eus_world('day1-room', 'bedroom_day1_screen', day=1, minutes=420, place='bedroom')
        bedroom_clothes_taken = True
        eus_world('day1-room-dressed', 'bedroom_day1_screen', day=1, minutes=420, place='bedroom')
    scene expression im.Scale("gui/maps/bedroom2.png", 1920, 1080)
    pause 0.1
    python:
        eub_capture('popup-quest', 'day1_game_ui_popup', title='NEW QUEST OBTAINED', subtitle="Tsuki's Lost Plushies", body='Hidden plushies are scattered across different locations. Keep an eye out while exploring and collect them when you find them.')
        eub_capture('popup-routes', 'day1_game_ui_popup', title='NEW ROUTES AVAILABLE', subtitle='Library and Riverside Park', body='You can reach the library through the school corridor and the park from your map.')
        eub_capture('popup-plushie', 'day1_game_ui_popup', title='PLUSHIE FOUND', subtitle="Tsuki's Cat Plush", body="You found one of Tsuki's lost plushies.")
        eub_capture('popup-secret', 'day1_secret_discovered_popup', image_path='secrets/Picture Frames/picture1.png', message="You've discovered a secret.")
        # PC
        eus_pc('pc-desktop')
        eus_pc('pc-desktop-daylight', paper='daylight', minutes=430)
        eus_pc('pc-desktop-twilight', paper='twilight', minutes=1110, focus='world_pc_tab_routine')
        eus_pc('pc-windows', 'bulletin', 'journal', 'routine', minimised=('journal',))
        eus_pc('pc-bulletin', 'bulletin')
        ell_world_bulletin_read = True
        eus_pc('pc-bulletin-read', 'bulletin')
        eus_pc('pc-routine', 'routine')
        eus_pc('pc-journal', 'journal')
        day1_akari_dream_seen = True
        eus_pc('pc-journal-dream', 'journal')
        eus_pc('pc-minigames', 'minigames')
        eus_pc('pc-personalise', 'personalise')
        eus_pc('pc-personalise-preview', 'personalise', preview='daylight')
        eus_step('pc')
        eus_pc('pc-tutorial', minutes=425)
        with open(eub_os.path.join(config.basedir, 'results.json'), 'w') as _f:
            _f.write(eub_json.dumps(dict(screenshots=eub_shots), indent=2))
        renpy.quit(status=0, save=False)
"""

stage1.HARNESS = stage2.stage1.HARNESS[:stage1.HARNESS.index('\ninit 1000 python:\n    def eus_hub(')] + STATES
stage1.__doc__ = __doc__

if __name__ == '__main__':
    if '--root' in sys.argv:
        at = sys.argv.index('--root')
        stage1.ROOT = Path(sys.argv[at + 1]).resolve()
        del sys.argv[at:at + 2]
    tool(stage1.main)
