"""UI Pass 2 B3, second part: history, player name, credits, save and load. (The Ellrijord dialogue style is tested by
tools/test_ui_b3.py, like Classic and KOMIC.)

    python -B tools/test_ui_b3b.py --sdk ../renpy-8.5.1-sdk --output output/ui-pass2/b3b                every part
    python -B tools/test_ui_b3b.py --sdk ... --output ... --part saves --part history                   only these
    python -B tools/test_ui_b3b.py --sdk ... --output ... --part before --game OLDER/game               "before" pictures
    python -B tools/test_ui_b3b.py --list

Each part is one short run of the real game in an isolated copy with its own saves and persistent data; the project and
real saves are never touched. One game at a time.
"""
import argparse
import json
import os
from pathlib import Path
import shutil
import tempfile
import time

from test_day2_exploration import snapshot
from test_ui_b2 import check_size
from test_ui_b3 import HARNESS as B3_HARNESS, busy_picture
from test_ui_pass2 import ROOT, failure_details, patch_start, run_game, run_hidden

PARTS = []

HARNESS = B3_HARNESS + r'''
init 999 python:
    eb4 = eb3_types.SimpleNamespace(do=None, data={})

    def eb3_step():
        """The driver of test_ui_b3, which can also open menus (eb4.do): those run a new context inside the call."""
        import time
        if eb3.run is None or time.time() < eb3.until:
            return None
        try:
            wait = next(eb3.run)
        except StopIteration:
            eb3.run, wait = None, 0
        eb3.until = time.time() + (0.12 if wait is None else wait)
        if eb3.goto:
            label, eb3.goto = eb3.goto, None
            renpy.jump(label)
        if eb4.do:
            action, eb4.do = eb4.do, None
            return renpy.run(action)
        return None

    def eb4_open(screen, wait=0.9, *args):
        eb4.do = ShowMenu(screen, *args)
        return wait

    def eb4_key(key, wait=0.25, char='', mod=0):
        import pygame_sdl2 as pygame
        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=key, mod=mod, unicode=char, scancode=0, repeat=False))
        if char:
            pygame.event.post(pygame.event.Event(pygame.TEXTINPUT, text=char))
        pygame.event.post(pygame.event.Event(pygame.KEYUP, key=key, mod=mod, unicode='', scancode=0, repeat=False))
        return wait

    EB4_ESC = 27
    EB4_LOOKS = (('', '100', False), ('-max', 'max', False), ('-high-contrast', '100', True), ('-high-contrast-max', 'max', True))
    EB4_SCENES = ('scenes/Kitchen_open.png', 'scenes/school_courtyard.png', 'scenes/Hallway.png', 'scenes/food.png', 'scenes/park.png', 'scenes/classroom.png')
    EB4_TALK = [('Tsuki', "It's nice to be home, isn't it?"), (None, "The kettle clicks off. Nobody gets up to pour it."),
                ('Hana', EB3_LINES['story']), ('Mirae', "I remember the lanterns. I just don't remember who lit them."),
                ('Tsuki', EB3_LINES['long']), (None, "Rain starts, quietly at first."), ('Hana', "Eat before it gets cold, both of you.")]

    def eb4_scene(path):
        renpy.scene()
        renpy.show('eb3_back', what=im.Scale(path, 1920, 1080))
        renpy.restart_interaction()

    def eb4_save(slot, scene, minutes=0):
        """A real save of the running game, with the picture the game itself takes."""
        eb4_scene(scene)
        yield 0.25
        renpy.take_screenshot()
        renpy.save(slot, extra_info='')
        yield 0.05

    def eb4_before():
        yield 0.5
        for _i in range(len(EB4_TALK)):
            yield eb4_key(13, 0.12)
        for slot, scene in (('1-1', EB4_SCENES[0]), ('1-2', EB4_SCENES[1]), ('1-4', EB4_SCENES[4]), ('quick-1', EB4_SCENES[2]), ('auto-1', EB4_SCENES[5])):
            yield from eb4_save(slot, scene)
        for look, size, hc in EB4_LOOKS:
            eb3_look(size, None, hc)
            for name, screen in (('history', 'history'), ('save', 'save'), ('load', 'load'), ('credits', 'extra_credits_board')):
                eb2_current[0] = name + look
                yield eb4_open(screen)
                eb2_take('before-%s%s' % (name, look))
                yield eb4_key(EB4_ESC, 0.6)
                if renpy.get_screen(screen):
                    eb4.do = Return()
                    yield 0.6
        eb3.goto = '_eb4_before_name'
        yield 0.5

    def eb4_before_name():
        yield 0.8
        for look, size, hc in EB4_LOOKS:
            eb3_look(size, None, hc)
            yield 0.5
            eb2_take('before-name' + look)
        eb3.goto = '_eb2_done'
        yield 1

label _eb2_part_before:
    $ store.main_menu = False
    $ eb3_start(eb4_before())
    jump _eb4_talk

label _eb4_before_name:
    python:
        renpy.scene()
        store.mc_gender = 'male'
        store.mc_first_name = 'Feniks'       # as a new game starts
        eb3_start(eb4_before_name())
    call screen mc_profile_setup
    jump _eb2_done

label _eb4_talk:
    scene eb3_scene
    $ eb4.line = 0
label _eb4_talk_next:
    $ eb3_name = EB4_TALK[eb4.line % len(EB4_TALK)][0]
    $ (eb3_talker if eb3_name else narrator)(EB4_TALK[eb4.line % len(EB4_TALK)][1])
    $ eb4.line += 1
    jump _eb4_talk_next
'''


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--sdk', type=Path)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--part', action='append', help='run only this part (can be repeated)')
    parser.add_argument('--game', type=Path, default=ROOT / 'game', help='the game folder to copy (an older checkout, for "before" pictures)')
    parser.add_argument('--timeout', type=int, default=150, help='seconds before a part that is stuck is stopped')
    parser.add_argument('--list', action='store_true')
    args = parser.parse_args()
    if args.list:
        print('\n'.join(PARTS))
        return
    if not args.sdk or not args.output:
        parser.error('--sdk and --output are needed')
    parts = args.part or list(PARTS)
    out, sdk = args.output.resolve(), args.sdk.resolve()
    command = [str(sdk / 'lib/py3-windows-x86_64/python.exe'), str(sdk / 'renpy.py')]
    shots_out = out / 'screenshots'
    shots_out.mkdir(parents=True, exist_ok=True)
    (out / 'logs').mkdir(exist_ok=True)
    report_path = out / 'report.json'
    report = json.loads(report_path.read_text(encoding='utf-8')) if report_path.exists() and args.part else {}
    if not args.part:
        for old in shots_out.glob('*.png'):
            old.unlink()
    env = dict(os.environ, PYTHONFAULTHANDLER='1', SDL_VIDEODRIVER='windows', SDL_AUDIODRIVER='dummy',
               RENPY_RENDERER='gl2', RENPY_SKIP_SPLASHSCREEN='1', RENPY_SKIP_MAIN_MENU='1')
    env.pop('RENPY_DISABLE_SOUND', None)
    failed = []
    with tempfile.TemporaryDirectory(prefix='ell-ui-b3b-') as temp:
        project = Path(temp) / 'game-copy'
        snapshot(args.game, project / 'game')
        patch_start(project, '_eb2_start')
        busy_picture(project / 'game/eb3_busy.png')
        (project / 'game/zz_eb2_test.rpy').write_text(HARNESS, encoding='utf-8')
        compiled = run_hidden(command + [str(project), 'compile'], env, 120)
        if compiled.returncode or (project / 'errors.txt').exists():
            failure_details(project, 'b3b')
            raise SystemExit('The game does not compile (exit {}).'.format(compiled.returncode))
        for part in parts:
            began = time.time()
            for saved in (project / 'isolated-saves', project / 'game/saves'):
                shutil.rmtree(saved, ignore_errors=True)
            for name in ('results.json', 'progress.txt', 'test-error.txt', 'hang-traceback.txt'):
                (project / name).unlink(missing_ok=True)
            shutil.rmtree(project / 'shots', ignore_errors=True)
            (project / 'part.txt').write_text(part)
            for old in report.get(part, {}).get('screenshots', []):
                (shots_out / (old + '.png')).unlink(missing_ok=True)
            completed = run_game(command, project, env, 'b3b', timeout=args.timeout)
            if (project / 'progress.txt').exists():
                shutil.copy2(project / 'progress.txt', out / 'logs' / (part.replace(':', '-') + '.txt'))
            for shot in (project / 'shots').glob('*.png') if (project / 'shots').exists() else []:
                shutil.copy2(shot, shots_out / shot.name)
            if completed.returncode or not (project / 'results.json').exists():
                failure_details(project, 'b3b')
                data = dict(screenshots=[], checks=[dict(name=part + ' runs to its end', ok=False,
                                                        detail='the run stopped (exit {})'.format(completed.returncode))])
            else:
                data = json.loads((project / 'results.json').read_text())
                if data['screenshots']:
                    data['checks'].append(check_size(shots_out, data['screenshots']))
            data['seconds'] = round(time.time() - began, 1)
            report[part] = data
            bad = [c for c in data['checks'] if not c['ok']]
            failed += [(part, c['name']) for c in bad]
            for c in bad:
                print('FAIL [{}] {}  {}'.format(part, c['name'], c['detail'][:1200]))
            print('{:<22} {:>3} of {:>3} checks passed, {:>3} screenshots, {:.0f} s'.format(
                part, len(data['checks']) - len(bad), len(data['checks']), len(data['screenshots']), data['seconds']), flush=True)
            report_path.write_text(json.dumps(report, indent=1), encoding='utf-8')
    total = sum(len(report[p]['checks']) for p in parts)
    print('{} of {} checks passed; {} screenshots in {}'.format(
        total - len(failed), total, sum(len(report[p]['screenshots']) for p in parts), shots_out))
    if failed:
        raise SystemExit('{} check(s) failed'.format(len(failed)))
    print('All B3 part 2 checks passed.')


if __name__ == '__main__':
    main()
