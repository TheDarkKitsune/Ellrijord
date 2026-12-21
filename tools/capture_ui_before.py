"""UI Pass 2 "before" screenshots: every screen the redesign will replace, as players see it today.

python -B tools/capture_ui_before.py --sdk ../renpy-8.5.1-sdk --output output/ui-pass2/before

Two isolated runs of the real game at 1920x1080, one per route (female, male):
- in-game screens in both runs: dialogue with the quick menu, a real story choice, the pause menu, the
  hub on each of its five tabs, a notification, Save, History and in-game Settings;
- front-menu screens once (female run), drawn as from the main menu: the main menu, the five Settings
  tabs, Load, News, Extras and its pages (gallery, music room, achievements, DLC, credits, secret codes)
  and a confirmation prompt.

Phase A changes nothing a player sees, so running this at tag ui-pass2-phase-A reproduces the baseline.
Everything runs in temporary copies (scripts, saves and persistent data are isolated); the project, real
saves and persistent data are never touched.
"""
import argparse
import json
import os
from pathlib import Path
import shutil
import tempfile

from test_day2_exploration import snapshot
from test_ui_pass2 import ROOT, failure_details, patch_start, run_game

HARNESS = r'''
define config.default_fullscreen = False
define config.sound = False
define config.autosave_on_choice = False
define config.autosave_on_quit = False
define config.physical_width = 1920
define config.physical_height = 1080

init 999 python:
    import json as eub_json
    import os as eub_os
    eub_current = ['start']
    eub_shots = []

    def eub_exception(short, full, traceback_fn):
        with open(eub_os.path.join(config.basedir, 'test-error.txt'), 'w') as stream:
            stream.write('while capturing ' + eub_current[0] + '\n' + full)
        eub_os._exit(3)
    config.exception_handler = eub_exception

    def eub_log(message):
        with open(eub_os.path.join(config.basedir, 'progress.txt'), 'a') as stream:
            stream.write(message + '\n')

    def eub_take(name):
        renpy.screenshot(eub_os.path.join(config.basedir, 'shots', name + '.png'))
        eub_shots.append(name)

    def eub_set_scope(screen_name, values):
        shown = renpy.get_screen(screen_name)
        if shown is None:
            raise AssertionError('{} is not showing'.format(screen_name))
        shown.scope.update(values)
        renpy.restart_interaction()

# Many of these screens are modal; a timer on a screen above them still runs. The screenshot is taken
# inside the interaction, so transient screens (say, choice, notify) are still on screen.
screen eub_wait(delay=1.2, shot=None, screen_name=None, scope=None):
    zorder 1000
    if scope:
        timer 0.5 action Function(eub_set_scope, screen_name, scope)
    # Return(None) opens the main menu while store.main_menu is True, so return a value.
    timer delay action [Function(eub_take, shot), Return(True)]

init 999 python:
    def eub_capture(name, screen=None, scope=None, delay=1.2, **kwargs):
        eub_current[0] = name
        eub_log('capture ' + name)
        if screen:
            renpy.show_screen(screen, **kwargs)
        renpy.call_screen('eub_wait', delay=delay, shot=name, screen_name=screen, scope=scope)
        if screen:
            renpy.scene(layer='screens')

label _eub_start:
    # hide: the hang-report file must not land in the store, which renpy.save() pickles.
    python hide:
        import faulthandler
        faulthandler.dump_traceback_later(240, exit=True, file=open(eub_os.path.join(config.basedir, 'hang-traceback.txt'), 'w'))
        eub_os.makedirs(eub_os.path.join(config.basedir, 'shots'), exist_ok=True)
    python:
        eub_gender = eub_os.environ['EUB_GENDER']
        eub_route = eub_gender
    $ _preferences.fullscreen = False
    $ renpy.set_physical_size((1920, 1080))
    # The same story setup tools/test_day2_exploration.py uses.
    $ set_mc_gender(eub_gender)
    $ day1_ensure_characters()
    $ inventory.add_item('uniform_top', notify=False)
    $ inventory.add_item('uniform_skirt', notify=False)
    $ inventory.add_item('uniform_shoes', notify=False)
    $ day1_akari_dream_seen = (mc_gender == 'female')

    # In-game screens, over a real story scene (day1_intro).
    scene expression "scenes/arms_crossed_after.png"
    $ renpy.say(tsuki, "Good morning, sleepyhead.", interact=False)
    $ eub_capture('ingame-say-tsuki-' + eub_route)
    $ renpy.say(mc, "(Might as well start the term properly.)", interact=False)
    $ eub_capture('ingame-say-mc-' + eub_route)
    $ renpy.say(narrator, "Outside the window, a breeze stirs the branches of a nearby tree.", interact=False)
    $ eub_capture('ingame-say-narration-' + eub_route)
    # A save in the isolated save folder, so Save and Load show a filled slot; its thumbnail is this scene.
    $ renpy.take_screenshot()
    $ renpy.save('1-1', extra_info='UI Pass 2 baseline')
    $ renpy.display_menu([("Pay close attention to the lesson.", 1), ("Let my thoughts wander for a moment.", 2)], interact=False)
    $ eub_capture('ingame-choice-' + eub_route)
    $ renpy.notify("Added School Uniform.")
    $ eub_capture('ingame-notify-' + eub_route, delay=0.8)
    $ eub_capture('ingame-pause-menu-' + eub_route, 'showmenu')
    python:
        for _tab in ('quests', 'achievements', 'inventory', 'collectibles', 'characters'):
            eub_capture('ingame-hub-{}-{}'.format(_tab, eub_route), 'inventory_menu', scope=dict(inv_tab=_tab), delay=1.4)
    $ eub_capture('ingame-save-' + eub_route, 'save')
    $ eub_capture('ingame-history-' + eub_route, 'history')
    $ eub_capture('ingame-settings-' + eub_route, 'preferences')

    # Front menus once, drawn as from the main menu.
    if eub_os.environ.get('EUB_FRONT') == '1':
        python:
            store.main_menu = True
            eub_capture('front-main-menu', 'main_menu', delay=1.6)
            for _tab in PREF_TABS:
                eub_capture('front-settings-' + _tab, 'preferences', scope=dict(pref_tab=_tab), delay=1.4)
            eub_capture('front-load', 'load')
            eub_capture('front-news', 'news_updates')
            eub_capture('front-extras', 'extra_menu')
            eub_capture('front-extras-gallery', 'extra_image_gallery')
            eub_capture('front-extras-music-room', 'music_room3', mr=music_room)
            eub_capture('front-extras-achievements', 'achievement_gallery')
            eub_capture('front-extras-dlc', 'extra_dlc_menu')
            eub_capture('front-extras-credits', 'extra_credits_board')
            eub_capture('front-extras-secret-codes', 'secret_codes')
            eub_capture('front-confirm-quit', 'confirm', message=layout.QUIT, yes_action=NullAction(), no_action=NullAction())
            store.main_menu = False
    python:
        with open(eub_os.path.join(config.basedir, 'results.json'), 'w') as _f:
            _f.write(eub_json.dumps(dict(screenshots=eub_shots), indent=2))
        renpy.quit(status=0, save=False)
'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sdk', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    out = args.output.resolve()
    sdk = args.sdk.resolve()
    command = [str(sdk / 'lib/py3-windows-x86_64/python.exe'), str(sdk / 'renpy.py')]
    shots_out = out / 'screenshots'
    if shots_out.exists():
        shutil.rmtree(shots_out)
    shots_out.mkdir(parents=True)
    report = {}
    for gender, front in (('female', '1'), ('male', '0')):
        env = dict(os.environ, PYTHONFAULTHANDLER='1', SDL_VIDEODRIVER='windows', SDL_AUDIODRIVER='dummy',
                   RENPY_RENDERER='gl2', RENPY_DISABLE_SOUND='1', RENPY_SKIP_SPLASHSCREEN='1',
                   RENPY_SKIP_MAIN_MENU='1', EUB_GENDER=gender, EUB_FRONT=front)
        with tempfile.TemporaryDirectory(prefix='ell-ui-before-') as temp:
            project = Path(temp) / 'game-copy'
            snapshot(ROOT / 'game', project / 'game')
            patch_start(project, '_eub_start')
            (project / 'game/zz_eub_capture.rpy').write_text(HARNESS, encoding='utf-8')
            completed = run_game(command, project, env, 'before-' + gender, timeout=420)
            results = project / 'results.json'
            if completed.returncode or not results.exists():
                failure_details(project, 'before-' + gender)
                raise SystemExit('{} run failed (exit {})'.format(gender, completed.returncode))
            shots = json.loads(results.read_text())['screenshots']
            for name in shots:
                shutil.copy2(project / 'shots' / (name + '.png'), shots_out / (name + '.png'))
            report[gender] = shots
            print('{}: {} screenshots'.format(gender, len(shots)), flush=True)
    (out / 'report.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    print('Before screenshots in ' + str(shots_out))


if __name__ == '__main__':
    main()
