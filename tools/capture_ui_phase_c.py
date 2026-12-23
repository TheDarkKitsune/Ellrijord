"""UI Pass 2, Phase C: pictures of every screen that is still to be redesigned.

python -B tools/capture_ui_phase_c.py --sdk ../renpy-8.5.1-sdk --output output/ui-pass2/phase-C/before [--part front] [--look largest]

Four parts (front, world, play, games), each in three looks:
- standard: the game as it starts;
- largest: text size and line spacing at 150 %, the largest the Settings offer;
- contrast: high contrast on.
Twelve short runs, three at a time. The same command after a step gives the "after" pictures.

report.json lists the pictures. They are looked at by a person; nothing here is a pass or a fail.

Everything runs in temporary copies through tools/engine.py; the project, real saves and unlocks are not touched.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import shutil
import tempfile

from capture_ui_before import HARNESS as BASE
from engine import Command, snapshot, tool
from test_ui_pass2 import ROOT, failure_details, patch_start, run_game

PARTS = ('front', 'world', 'play', 'games')
LOOKS = ('standard', 'largest', 'contrast')

HARNESS = r'''
init 1000 python:
    def eupc_look(look):
        if look == 'largest':
            renpy.run(Preference('font size', 1.5))
            renpy.run(Preference('font line spacing', 1.5))
        elif look == 'contrast':
            # The game's own setting. It keeps the engine's boxes behind the text switched off.
            pref_set_custom_high_contrast(True)
        renpy.restart_interaction()

label _eupc_start:
    python hide:
        import faulthandler
        faulthandler.dump_traceback_later(150, exit=True, file=open(eub_os.path.join(config.basedir, 'hang-traceback.txt'), 'w'))
        eub_os.makedirs(eub_os.path.join(config.basedir, 'shots'), exist_ok=True)
    $ _preferences.fullscreen = False
    $ renpy.set_physical_size((1920, 1080))
    $ set_mc_gender('female')
    $ day1_ensure_characters()
    $ inventory.add_item('uniform_top', notify=False)
    $ inventory.add_item('uniform_skirt', notify=False)
    $ inventory.add_item('uniform_shoes', notify=False)
    $ quick_menu = False
    $ eupc_look(eub_os.environ['EUPC_LOOK'])
    pause 0.1
    $ renpy.jump('_eupc_' + eub_os.environ['EUPC_PART'])

label _eupc_front:
    python:
        unlock_gallery_image('secrets/Picture Frames/picture1.png')
        unlock_gallery_image('secrets/plushies/kittycat_plush.png')
        persistent.secret_unlocked = True
        store.main_menu = True
        eub_capture('news', 'news_updates')
        eub_capture('news-article', 'news_updates_detail', news_id='main_story')
        eub_capture('news-roadmap', 'roadmap_updates_detail')
        eub_capture('extras', 'extra_menu')
        eub_capture('gallery', 'extra_image_gallery')
        eub_capture('gallery-characters', 'extra_character_gallery')
        eub_capture('gallery-gameplay', 'extra_image_gallery_grid', initial_tab='gameplay')
        eub_capture('gallery-secret', 'extra_image_gallery_grid', initial_tab='secret')
        eub_capture('gallery-picture', 'extra_gallery_lightbox', image_path='secrets/Picture Frames/picture1.png', image_list=['secrets/Picture Frames/picture1.png', 'secrets/plushies/kittycat_plush.png'], image_index=0)
        eub_capture('achievements', 'achievement_gallery')
        eub_capture('music', 'music_room3', mr=music_room)
        eub_capture('bonus-stories', 'extra_dlc_menu')
        eub_capture('secret-codes', 'secret_codes')
        eub_capture('credits', 'extra_credits_board')
        eub_capture('credits-person', 'extra_credits_detail', entry_index=0)
        eub_capture('controller-lost', 'controller_disconnected_prompt')
        eub_capture('controller-keyboard', 'onscreen_keyboard', prompt='Name', value=None)
        eub_capture('press-any-key', 'intro_press_any_to_continue')
    jump _eupc_end

label _eupc_world:
    $ ell_day = 2
    $ ell_world_location = 'bedroom'
    $ ell_accept_quest('day2_get_your_bearings')
    $ ell_accept_quest('day2_school_day')
    $ ell_world_minutes = 420
    $ ell_world_sync_time()
    scene expression ell_world_background()
    $ ell_world_tutorial_active = True
    $ ell_world_tutorial_step = 1
    $ eub_capture('room-tutorial', 'ell_world_room')
    $ ell_world_tutorial_active = False
    $ eub_capture('room-home', 'ell_world_room')
    $ ell_world_location = 'courtyard'
    $ ell_world_minutes = 735
    $ ell_world_sync_time()
    $ eub_capture('room-friends', 'ell_world_room')
    $ eub_capture('map', 'ell_world_map')
    $ eub_capture('wait', 'ell_world_wait')
    $ eub_capture('help', 'ell_world_help')
    python:
        for _tab in ('quests', 'achievements', 'inventory', 'collectibles', 'characters'):
            eub_capture('hub-' + _tab, 'inventory_menu', scope=dict(inv_tab=_tab), delay=1.4)
        eub_capture('hub-character', 'inventory_character_detail', character=ell_inventory_character_items()[2])
    jump _eupc_end

label _eupc_play:
    $ ell_day = 2
    $ ell_world_location = 'bedroom'
    $ ell_world_minutes = 960
    $ ell_world_sync_time()
    scene expression ell_world_background()
    $ eub_capture('day1-room', 'bedroom_day1_screen')
    $ eub_capture('popup-quest', 'day1_game_ui_popup', title='NEW QUEST OBTAINED', subtitle="Tsuki's Lost Plushies", body='Hidden plushies are scattered across different locations. Keep an eye out while exploring and collect them when you find them.')
    $ eub_capture('popup-secret', 'day1_secret_discovered_popup', image_path='secrets/Picture Frames/picture1.png')
    $ eub_capture('popup-achievement', 'achievement_popup', a=Achievement.all_achievements[0], tag='eupc', num=0, delay=2.0)
    $ _eupc_pc = EllPCDesktop()
    $ eub_capture('pc', 'ell_world_pc', desktop=_eupc_pc)
    python:
        for _app in ('bulletin', 'routine', 'journal', 'minigames', 'personalise'):
            eub_capture('pc-' + _app, 'ell_world_pc', desktop=EllPCDesktop(_app))
    $ eub_capture('controller-choose', '_gamepad_select', joysticks=[(0, 'Example controller')])
    # The screen has a parameter called name, so it is shown here and not by eub_capture.
    $ renpy.show_screen('_gamepad_control', 'Example controller', 'a', 'button', {}, None, 1, 21)
    $ eub_capture('controller-calibrate')
    hide screen _gamepad_control
    jump _eupc_end

label _eupc_games:
    $ ell_day = 2
    $ ell_world_location = 'bedroom'
    $ ell_world_minutes = 960
    $ ell_world_sync_time()
    scene expression ell_world_background()
    $ eub_capture('games', 'ell_minigames_menu')
    $ eub_capture('memory-setup', 'ell_memory_setup', deck_id='tsuki_plushies')
    $ ell_memory_game = EllrijordMemory('normal', 'tsuki_plushies', 'classic')
    $ ell_memory_game.prepare()
    # The board's clock ends the interaction after one second, so this picture is taken before that.
    $ eub_capture('memory', 'ellrijord_memory_screen', game=ell_memory_game, delay=0.7)
    $ eub_capture('memory-help', 'ell_memory_instructions')
    $ eub_capture('memory-restart', 'ell_memory_restart_confirm')
    $ eub_capture('fishing-setup', 'ell_fishing_setup')
    $ eub_capture('fishing-tutorial', 'ell_fishing_tutorial')
    $ eub_capture('fishing', 'ell_fishing_play', period=ell_fishing_period(), rod=ell_fishing_rod)
    $ eub_capture('fishing-journal', 'ell_fishing_journal_screen')
    $ eub_capture('fishing-result', 'ell_fishing_results', result=dict(reason='bait', score=550, caught=2, longest_streak=2, rare_caught=1, personal_best=550, new_best=True, legendary=False, catches={'goldenfin': 1, 'moonfin': 1}, rewards=dict(inventory=2, stored=0, discoveries=['Goldenfin', 'Moonfin'])))
    jump _eupc_end

label _eupc_end:
    python:
        store.main_menu = False
        with open(eub_os.path.join(config.basedir, 'results.json'), 'w') as _f:
            _f.write(eub_json.dumps(dict(screenshots=eub_shots), indent=2))
        renpy.quit(status=0, save=False)
'''


def capture(command, part, look, out):
    env = dict(os.environ, PYTHONFAULTHANDLER='1', SDL_VIDEODRIVER='windows', SDL_AUDIODRIVER='dummy',
               RENPY_RENDERER='gl2', RENPY_DISABLE_SOUND='1', RENPY_SKIP_SPLASHSCREEN='1',
               RENPY_SKIP_MAIN_MENU='1', EUPC_PART=part, EUPC_LOOK=look)
    name = part + '-' + look
    with tempfile.TemporaryDirectory(prefix='ell-ui-phase-c-') as temp:
        project = Path(temp) / 'game-copy'
        snapshot(ROOT / 'game', project / 'game')
        patch_start(project, '_eupc_start')
        (project / 'game/zz_eub_capture.rpy').write_text(BASE, encoding='utf-8')
        (project / 'game/zz_eupc_capture.rpy').write_text(HARNESS, encoding='utf-8')
        completed = run_game(command, project, env, name, timeout=240)
        results = project / 'results.json'
        if completed.returncode or not results.exists():
            failure_details(project, name)
            raise SystemExit('{} failed (exit {})'.format(name, completed.returncode))
        found = json.loads(results.read_text())
        target = out / look
        target.mkdir(parents=True, exist_ok=True)
        for shot in found['screenshots']:
            shutil.copy2(project / 'shots' / (shot + '.png'), target / (shot + '.png'))
    print('{}: {} pictures'.format(name, len(found['screenshots'])), flush=True)
    return name, found


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sdk', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--part', choices=PARTS)
    parser.add_argument('--look', choices=LOOKS)
    args = parser.parse_args()
    out = args.output.resolve()
    command = Command(args.sdk)
    jobs = [(p, l) for p in PARTS for l in LOOKS if args.part in (None, p) and args.look in (None, l)]
    with ThreadPoolExecutor(3) as pool:
        found = dict(pool.map(lambda job: capture(command, job[0], job[1], out), jobs))
    out.mkdir(parents=True, exist_ok=True)
    report = out / 'report.json'
    known = json.loads(report.read_text(encoding='utf-8')) if report.exists() else {}
    report.write_text(json.dumps(dict(known, **found), indent=1), encoding='utf-8')


if __name__ == '__main__':
    tool(main)
