"""Exercise the PC in real, isolated Ren'Py sessions, including a process restart.

python -B tools/test_pc_desktop.py --sdk ../renpy-8.5.1-sdk --output output/pc-tests
Optional --baseline compares lint against an untouched pre-change project.
"""
import argparse
import collections
import json
import os
from pathlib import Path
import shutil
import tempfile

from test_day2_exploration import snapshot, run_hidden
from test_memory_minigame import lint


HARNESS = r'''
define config.default_fullscreen = False
define config.sound = False
define config.autosave_on_choice = False
define config.autosave_on_quit = False
define config.physical_width = 1280
define config.physical_height = 720
define config.image_cache_size_mb = 64
default pct_stage = 0
default pct_visit = 0
default pct_key_wait = 0

init 999 python:
    import json as pct_json
    import os as pct_os
    import pygame_sdl2 as pct_pygame
    pct_checks = []
    pct_captures = set()
    config.default_fullscreen = False
    config.overlay_screens.append('_pc_test_driver')

    def pct_ensure_driver():
        if not renpy.get_screen('_pc_test_driver'):
            renpy.show_screen('_pc_test_driver')
    config.interact_callbacks.append(pct_ensure_driver)

    def pct_check(name, condition):
        if not condition:
            raise AssertionError(name)
        pct_checks.append(name)

    def pct_capture(name):
        if name not in pct_captures:
            renpy.screenshot(pct_os.path.join(config.basedir, name + '.png'))
            pct_captures.add(name)

    def pct_click(widget_id, screen='ell_world_pc'):
        widget = renpy.get_widget(screen, widget_id)
        pct_check('enabled widget: ' + widget_id, widget is not None and widget.is_sensitive())
        renpy.display.screen.push_current_screen(renpy.get_screen(screen))
        try:
            result = renpy.run(widget.clicked)
        finally:
            renpy.display.screen.pop_current_screen()
        if result is not None:
            renpy.end_interaction(result)

    pct_original_say = renpy.exports.say
    def pct_say(who, what, *args, **kwargs):
        kwargs['interact'] = False
        return pct_original_say(who, what, *args, **kwargs)

    def pct_model():
        s = renpy.store
        s.ell_day = 1
        pct_check('Day 1 game access remains locked', not ell_pc_app_available('minigames'))
        s.ell_day = 2
        s.ell_world_tutorial_active = True
        pct_check('tutorial game access remains locked', not ell_pc_app_available('minigames'))
        d = EllPCDesktop()
        d.open('minigames')
        pct_check('locked app cannot be forced open', not d.opened)
        s.ell_world_tutorial_active = False
        pct_check('Day 2 game access available', ell_pc_app_available('minigames'))
        old = persistent.ell_pc_wallpaper
        persistent.ell_pc_wallpaper = 'removed-wallpaper'
        pct_check('removed preference falls back safely', ell_pc_applied_wallpaper()['id'] == 'daylight')
        persistent.ell_pc_wallpaper = old
        original = ELL_PC_WALLPAPERS
        locked = dict(id='test_locked', name='Locked', image=original[0]['image'], unlock=lambda: False)
        unlocked = dict(id='test_unlocked', name='Unlocked', image=original[0]['image'], unlock=lambda: True)
        try:
            s.ELL_PC_WALLPAPERS = original + (locked, unlocked)
            pct_check('optional unlock predicates respected', not ell_pc_wallpaper_unlocked(locked) and ell_pc_wallpaper_unlocked(unlocked))
            before = d.preview
            ell_pc_command(d, ('pc', 'select', 'test_locked'))
            pct_check('locked wallpaper selection refused', d.preview == before)
            d.preview = 'test_locked'
            ell_pc_command(d, ('pc', 'apply', None))
            pct_check('locked wallpaper apply refused', persistent.ell_pc_wallpaper == old)
            ell_pc_command(d, ('pc', 'select', 'test_unlocked'))
            pct_check('new unlocked entries selectable without UI changes', d.preview == 'test_unlocked')
        finally:
            s.ELL_PC_WALLPAPERS = original
        pct_check('desktop state is rollback aware', isinstance(d, renpy.python.RevertableObject))
        pct_check('legacy tab can resume on an explicit app', ell_pc_session(None, 'journal').active == 'journal')

    def pct_drive():
        s = renpy.store
        try:
            if renpy.get_screen('day1_game_ui_popup'):
                renpy.end_interaction(True)
                return
            if renpy.get_screen('showmenu'):
                pct_capture('game-menu')
                renpy.end_interaction(renpy.run(Return()))
                return
            if renpy.get_screen('ell_minigames_menu'):
                if pct_stage == 10:
                    s.pct_stage = 11
                    pct_capture('existing-minigame-library')
                    pct_click('minigame_tsuki_memory', 'ell_minigames_menu')
                elif pct_stage == 12:
                    s.pct_stage = 120
                    pct_click('minigame_forest_fishing', 'ell_minigames_menu')
                else:
                    s.pct_stage = 13
                    pct_click('minigame_back', 'ell_minigames_menu')
                return
            if renpy.get_screen('ell_memory_setup'):
                pct_check('existing game layout and return flow reached', pct_stage == 11)
                s.pct_stage = 12
                pct_capture('existing-game-difficulty')
                pct_click('minigame_back', 'ell_memory_setup')
                return
            if renpy.get_screen('ell_fishing_setup'):
                pct_check('existing fishing layout reached from PC library', pct_stage == 120)
                s.pct_stage = 121
                pct_capture('existing-fishing-setup')
                pct_click('fishing_return', 'ell_fishing_setup')
                return
            screen = renpy.get_screen('ell_world_pc')
            if not screen:
                return
            d = screen.scope['pc']
            if pct_os.environ.get('ELL_PC_RESTART') == '1':
                pct_check('applied wallpaper survives a fresh process', persistent.ell_pc_wallpaper == 'twilight' and ell_pc_applied_wallpaper()['id'] == 'twilight')
                pct_check('fresh process desktop starts clear', not d.opened)
                pct_capture('restarted-desktop')
                pct_click('world_pc_close')
                return
            if pct_visit == 1:
                pct_check('new visit starts without windows', not d.opened)
                pct_check('wallpaper survives leaving and revisiting', persistent.ell_pc_wallpaper == 'twilight')
                pct_check('new visit preserves game clock', ell_world_minutes == 620)
                pct_capture('revisited-desktop')
                renpy.queue_event('game_menu')
                return
            if pct_stage == 0:
                pct_check('initial desktop has no covering apps', not d.opened)
                pct_check('quick menu hidden inside PC', not quick_menu)
                pct_check('clock displays actual game time', renpy.get_widget('ell_world_pc', 'pc_clock').get_all_text() == '10:15')
                pct_check('desktop uses game logical scaling', config.screen_width == 1920 and config.screen_height == 1080)
                pct_capture('desktop')
                s.pct_stage = 1
                pct_click('world_pc_tab_bulletin')
            elif pct_stage == 1:
                pct_check('single click opens bulletin without time cost', d.active == 'bulletin' and ell_world_minutes == 615)
                pct_capture('bulletin')
                s.pct_stage = 2
                pct_click('world_pc_read')
            elif pct_stage == 2:
                pct_check('reading keeps five-minute activity cost and unlocks', ell_world_minutes == 620 and ell_world_bulletin_read and {'library', 'park'} <= set(ell_world_unlocked))
                pct_check('clock refreshes after activity', renpy.get_widget('ell_world_pc', 'pc_clock').get_all_text() == '10:20')
                pct_check('read action removed after first reading', renpy.get_widget('ell_world_pc', 'world_pc_read') is None)
                s.pct_stage = 3
                pct_click('world_pc_tab_routine')
            elif pct_stage == 3:
                pct_check('routines open with existing schedules', d.active == 'routine' and bool(ELL_WORLD_SCHEDULES))
                pct_capture('routines')
                s.pct_stage = 4
                pct_click('world_pc_tab_journal')
            elif pct_stage == 4:
                pct_check('journal brought to front', d.active == 'journal' and len(d.opened) == 3)
                pct_capture('journal')
                s.pct_stage = 5
                pct_click('pc_minimise_journal')
            elif pct_stage == 5:
                pct_check('minimising retains app and reveals previous app', 'journal' in d.opened and 'journal' not in d.visible and d.active == 'routine')
                s.pct_stage = 6
                pct_click('pc_taskbar_journal')
            elif pct_stage == 6:
                pct_check('taskbar restores and activates minimised app', d.active == 'journal' and 'journal' not in d.minimised)
                s.pct_stage = 7
                pct_click('pc_taskbar_bulletin')
            elif pct_stage == 7:
                pct_check('taskbar brings open app in front', d.active == 'bulletin')
                s.pct_stage = 8
                pct_click('pc_close_bulletin')
            elif pct_stage == 8:
                pct_check('close removes app without shutting down', 'bulletin' not in d.opened and bool(d.visible))
                s.pct_stage = 9
                pct_click('world_pc_minigames')
            elif pct_stage == 9:
                pct_check('minigames open in a floating window', d.active == 'minigames')
                pct_capture('minigames-window')
                s.pct_stage = 10
                pct_click('pc_open_game_library')
            elif pct_stage == 13:
                pct_check('return from existing library restores desktop windows', d.active == 'minigames' and {'journal', 'routine', 'minigames'} <= set(d.opened))
                pct_check('game menus preserve clock and bedroom', ell_world_minutes == 620 and ell_world_location == 'bedroom')
                s.pct_stage = 14
                pct_click('pc_taskbar_personalise')
            elif pct_stage == 14:
                pct_check('picture icon opens wallpaper picker', d.active == 'personalise' and d.preview == persistent.ell_pc_wallpaper)
                pct_capture('personalise-moonlight')
                s.pct_stage = 15
                pct_click('pc_wallpaper_daylight')
            elif pct_stage == 15:
                pct_check('thumbnail previews without applying', d.preview == 'daylight' and persistent.ell_pc_wallpaper == 'moonlight')
                pct_capture('personalise-daylight-preview')
                s.pct_stage = 16
                pct_click('pc_close_personalise')
            elif pct_stage == 16:
                pct_check('closing picker cancels uncommitted preview', persistent.ell_pc_wallpaper == 'moonlight')
                s.pct_stage = 17
                pct_click('pc_taskbar_personalise')
            elif pct_stage == 17:
                pct_check('reopened picker starts from applied preference', d.preview == 'moonlight')
                s.pct_stage = 18
                pct_click('pc_wallpaper_twilight')
            elif pct_stage == 18:
                pct_check('twilight selected for preview', d.preview == 'twilight')
                s.pct_stage = 19
                pct_click('pc_apply_wallpaper')
            elif pct_stage == 19:
                pct_check('apply changes desktop and persistent preference', persistent.ell_pc_wallpaper == 'twilight' and ell_pc_applied_wallpaper()['id'] == 'twilight')
                pct_capture('personalise-applied')
                drag = renpy.get_widget('ell_world_pc', 'pc_window_personalise')
                pct_check('drag handle excludes window controls', drag.drag_handle == (0, 0, 938, 66))
                pct_check('drag area excludes taskbar', drag.parent_height == ELL_PC_TASKBAR_Y)
                # Execute the real drop callback and owning script dispatch.
                drag.x, drag.y = -500, 1500
                s.pct_stage = 20
                renpy.end_interaction(ell_pc_dragged([drag], None))
            elif pct_stage == 20:
                pct_check('drag drop clamps full window above taskbar', d.position('personalise') == (16, 218))
                pct_capture('window-drag-bounds')
                s.pct_stage = 21
                pct_click('pc_minimise_personalise')
            elif pct_stage == 21:
                marker = pct_os.path.join(config.basedir, 'pc-save-marker')
                if not pct_os.path.exists(marker):
                    renpy.save('pc-roundtrip')
                    with open(marker, 'w') as stream:
                        stream.write('saved')
                    d.close('journal')
                    d.positions = {}
                    s.ell_world_minutes = 999
                    renpy.load('pc-roundtrip')
                    return
                pct_check('real save/load restores apps and minimised state', {'journal', 'routine', 'minigames', 'personalise'} <= set(d.opened) and 'personalise' in d.minimised)
                pct_check('real save/load restores moved position and clock', d.position('personalise') == (16, 218) and ell_world_minutes == 620)
                s.pct_stage = 22
                pct_click('pc_menu')
            elif pct_stage == 22:
                pct_check('window and wallpaper operations consume no game time', ell_world_minutes == 620)
                s.pct_stage = 23
                pct_pygame.event.post(pct_pygame.event.Event(pct_pygame.KEYDOWN, key=pct_pygame.K_TAB, mod=pct_pygame.KMOD_CTRL, unicode='\t', repeat=False))
            elif pct_stage == 23:
                if d.active != 'routine' and pct_key_wait < 4:
                    s.pct_key_wait += 1
                    pct_pygame.event.post(pct_pygame.event.Event(pct_pygame.KEYDOWN, key=pct_pygame.K_TAB, mod=pct_pygame.KMOD_CTRL, unicode='\t', repeat=False))
                    return
                pct_check('keyboard window cycling activates next visible app: ' + repr((d.opened, d.minimised, d.active)), d.active == 'routine')
                pct_capture('desktop-before-shutdown')
                s.pct_stage = 24
                pct_click('world_pc_close')
        except (renpy.display.core.EndInteraction, renpy.game.JumpException, renpy.game.FullRestartException):
            raise
        except Exception:
            import traceback
            with open(pct_os.path.join(config.basedir, 'test-error.txt'), 'w') as stream:
                traceback.print_exc(file=stream)
            renpy.quit(status=1, save=False)

screen _pc_test_driver():
    zorder 1000
    timer 0.14 repeat True action Function(pct_drive, _update_screens=False)

label _pc_test_start:
    $ _preferences.fullscreen = False
    $ renpy.set_physical_size((1280, 720))
    $ renpy.exports.say = pct_say
    if pct_os.environ.get('ELL_PC_RESTART') != '1':
        $ pct_model()
        $ persistent.ell_pc_wallpaper = 'moonlight'
    $ ell_day = 2
    $ ell_world_minutes = 615
    $ ell_world_location = 'bedroom'
    $ ell_world_tutorial_active = False
    $ ell_world_sync_time()
    $ quick_menu = True
    call ell_world_use_pc
    $ pct_check('shut down returns to original flow and quick menu', quick_menu and ell_world_location == 'bedroom')
    if pct_os.environ.get('ELL_PC_RESTART') != '1':
        $ pct_check('shut down preserves activity clock', ell_world_minutes == 620)
        $ pct_visit = 1
        call ell_world_use_pc
        $ pct_check('keyboard cancel returns from PC', quick_menu and ell_world_minutes == 620)
    $ pct_report = dict(checks=pct_checks, screenshots=sorted(pct_captures))
    $ pct_report_file = 'restart-results.json' if pct_os.environ.get('ELL_PC_RESTART') == '1' else 'results.json'
    $ open(pct_os.path.join(config.basedir, pct_report_file), 'w').write(pct_json.dumps(pct_report, indent=2))
    $ renpy.quit(status=0, save=False)
'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sdk', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--baseline', type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    root = Path(__file__).resolve().parents[1]
    sdk = args.sdk.resolve()
    command = [str(sdk / 'lib/py3-windows-x86_64/python.exe'), str(sdk / 'renpy.py')]
    env = dict(os.environ, PYTHONFAULTHANDLER='1', SDL_VIDEODRIVER='windows', SDL_AUDIODRIVER='dummy', RENPY_RENDERER='gl2', RENPY_DISABLE_SOUND='1', RENPY_SKIP_SPLASHSCREEN='1', RENPY_SKIP_MAIN_MENU='1')
    with tempfile.TemporaryDirectory(prefix='ell-pc-tests-') as temp:
        project = Path(temp)
        snapshot(root / 'game', project / 'game')
        try:
            warnings = lint(command, project, env)
            if args.baseline:
                saved = args.baseline / 'warnings.json'
                baseline = collections.Counter(json.loads(saved.read_text())) if saved.exists() else lint(command, args.baseline, env)
                added = list((warnings - baseline).elements())
                (project / 'lint-comparison.json').write_text(json.dumps(dict(added=added, removed=list((baseline - warnings).elements())), indent=2))
                if added:
                    raise AssertionError('Added lint warnings: ' + '\n\n'.join(added))
            print('RenPy compile/lint passed' + ('; no added warnings' if args.baseline else ''), flush=True)
            start = project / 'game/scripts/script.rpy'
            start.write_text(start.read_text(encoding='utf-8-sig').replace('label start:\n', 'label start:\n    jump _pc_test_start\n', 1), encoding='utf-8')
            (project / 'game/zz_pc_test.rpy').write_text(HARNESS, encoding='utf-8')
            for phase in ('navigation', 'restart'):
                run_env = dict(env, ELL_PC_RESTART='1' if phase == 'restart' else '0')
                completed = run_hidden(command + [str(project), '--savedir', str(project / 'isolated-saves'), 'run'], run_env)
                (project / (phase + '-process.txt')).write_text(completed.stdout + completed.stderr, encoding='utf-8')
                report = project / ('restart-results.json' if phase == 'restart' else 'results.json')
                if completed.returncode or not report.exists():
                    for name in ('test-error.txt', 'errors.txt', 'traceback.txt', phase + '-process.txt'):
                        path = project / name
                        if path.exists():
                            print(path.read_text(encoding='utf-8-sig')[-9000:])
                    raise SystemExit('PC engine checks failed: ' + phase)
                result = json.loads(report.read_text())
                print('{}: {} checks passed, {} screenshots'.format(phase, len(result['checks']), len(result['screenshots'])), flush=True)
        finally:
            for artifact in project.iterdir():
                if artifact.is_file() and artifact.suffix in {'.png', '.json', '.txt'}:
                    shutil.copy2(artifact, args.output / artifact.name)


if __name__ == '__main__':
    main()
