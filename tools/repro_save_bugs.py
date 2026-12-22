"""Reproduces bugs #7 and #8 (docs/ui_pass2/BUG_REGISTER.md) in the real game, without changing anything.

    python -B tools/repro_save_bugs.py --sdk ../renpy-8.5.1-sdk --output output/ui-pass2/b3-bugs [--game OLDER/game]

Everything happens in a temporary copy with its own saves. For #8 the copy's credits list is edited the way an update of
the game would (one more name), and a save made before the edit is loaded after it: with the list as it is now (`default`),
with `default` simply changed to `define`, and with the list under a new name. It prints what happened; it judges nothing. Both bugs are fixed since B3.2.1, so it needs --game with an older version.
"""
import argparse
import json
import os
from pathlib import Path
import tempfile

from engine import Command, snapshot, tool
from test_ui_b3 import HARNESS as B3_HARNESS, busy_picture
from test_ui_pass2 import ROOT, failure_details, patch_start, run_game

HARNESS = B3_HARNESS + r'''
init 999 python:
    eb5 = eb3_types.SimpleNamespace(do=None, seen={})

    def eb3_step():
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
        if eb5.do:
            # Outside the generator: opening a menu runs a new context in here, which goes on driving it.
            action, eb5.do = eb5.do, None
            return renpy.run(action)
        return None

    def eb5_save(slot):
        renpy.take_screenshot()
        renpy.save(slot, extra_info='')

    def eb5_bug7():
        yield 0.6
        for slot in ('1-1', 'quick-1', 'auto-1'):
            eb5_save(slot)
        yield 0.3
        eb5.seen['saves on disk'] = sorted(renpy.list_slots())
        eb5.do = ShowMenu('load')
        yield 1.0
        eb2_take('bug7-load')
        eb5.seen['slots on the load screen'] = [b[1] for b in eb2_walk('load')[0]]
        eb2_post_key(27)
        yield 0.8
        # The saved play time of slot 1 is known; then an overwrite and a deletion are asked for and cancelled.
        for what, action in (('overwrite', FileSave), ('delete', FileDelete)):
            persistent.save_slot_playtime = {1: 3600}
            before = (renpy.slot_mtime('1-1'), persistent.save_slot_playtime.get(1))
            eb5.do = ShowMenu('save')
            yield 1.0
            found = [b for b in eb2_walk('save')[0] if isinstance(b[3].action, list) and any(isinstance(a, action) for a in b[3].action)]
            eb5.do = found[0][3].action
            yield 0.8
            asked = renpy.get_screen('confirm') is not None
            eb2_take('bug7-' + what)
            eb2_post_key(27)
            yield 0.8
            eb5.seen['cancelled ' + what] = dict(asked=asked, play_time_before=before[1], play_time_after=persistent.save_slot_playtime.get(1),
                                                 save_changed=renpy.slot_mtime('1-1') != before[0])
            eb2_post_key(27)
            yield 0.8
        eb3.goto = '_eb5_done'
        yield 1

    def eb5_bug8_save():
        yield 0.6
        # A real save comes after the first line; before it the game has nowhere to go back to but its start.
        for _i in range(2):
            eb2_post_key(13)
            yield 0.4
        eb5_save('1-1')
        eb5.seen['names in the game that saved'] = len(credits_entries)
        eb3.goto = '_eb5_done'
        yield 1

    def eb5_bug8_load():
        yield 0.6
        eb5.seen['names in the updated game'] = len(getattr(store, 'CREDITS_NEW', None) or credits_entries)
        eb2_log('loading, can_load %s' % renpy.can_load('1-1'))
        eb3_start(eb5_bug8_loaded())
        eb5.do = Function(renpy.load, '1-1')
        yield 1

    def eb5_bug8_loaded():
        yield 1.5
        eb2_log('loaded; screens: %s' % [n for n in ('say', 'confirm', 'load') if renpy.get_screen(n)])
        eb5.seen['names after loading the older save'] = len(getattr(store, 'CREDITS_NEW', None) or credits_entries)
        eb3.goto = '_eb5_done'
        yield 1

label _eb5_done:
    python:
        with open(eb2_os.path.join(eb2_base, 'seen.json'), 'w') as _f:
            _f.write(eb2_json.dumps(eb5.seen, indent=1))
    jump _eb2_done

label _eb2_part_bug7:
    $ store.main_menu = False
    $ eb3_start(eb5_bug7())
    jump _eb3_lines

label _eb2_part_bug8save:
    $ store.main_menu = False
    $ eb3_start(eb5_bug8_save())
    jump _eb3_lines

label _eb2_part_bug8load:
    $ store.main_menu = False
    $ eb3_start(eb5_bug8_load())
    jump _eb3_lines
'''


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--sdk', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--game', type=Path, default=ROOT / 'game')
    args = parser.parse_args()
    out = args.output.resolve()
    (out / 'screenshots').mkdir(parents=True, exist_ok=True)
    command = Command(args.sdk)
    env = dict(os.environ, SDL_VIDEODRIVER='windows', SDL_AUDIODRIVER='dummy', RENPY_RENDERER='gl2', RENPY_SKIP_SPLASHSCREEN='1', RENPY_SKIP_MAIN_MENU='1')
    env.pop('RENPY_DISABLE_SOUND', None)
    report = {}
    with tempfile.TemporaryDirectory(prefix='ell-bugs-') as temp:
        project = Path(temp) / 'game-copy'
        snapshot(args.game, project / 'game')
        patch_start(project, '_eb2_start')
        busy_picture(project / 'game/eb3_busy.png')
        (project / 'game/zz_eb2_test.rpy').write_text(HARNESS, encoding='utf-8')
        credits = project / 'game/custom_menus/custom_credits_menu.rpy'
        original = credits.read_text(encoding='utf-8-sig')
        head = 'default credits_entries = ['
        more = '\n    {"role": "BGM", "name": "@added_by_an_update", "avatar": None, "details": ""},'
        if original.count(head) != 1:
            raise SystemExit('Bugs #7 and #8 are fixed in this version (tools/test_ui_b3b.py and test_ui_compat.py test that). For this tool give --game an older one.')

        def play(part, name):
            (project / 'progress.txt').unlink(missing_ok=True)
            (project / 'part.txt').write_text(part)
            (project / 'seen.json').unlink(missing_ok=True)
            done = run_game(command, project, env, 'bugs', timeout=45)
            if not (project / 'seen.json').exists():
                failure_details(project, 'bugs')
                raise SystemExit('{} stopped (exit {})'.format(name, done.returncode))
            report[name] = json.loads((project / 'seen.json').read_text())
            for shot in (project / 'shots').glob('bug*.png'):
                (out / 'screenshots' / shot.name).write_bytes(shot.read_bytes())
            print(name, json.dumps(report[name], indent=1, ensure_ascii=False), flush=True)

        play('bug7', '#7')
        play('bug8save', '#8, the save')
        for name, text in (('#8, updated game, list still "default"', original.replace(head, head + more)),
                           ('#8, updated game, only changed to "define"', original.replace(head, head.replace('default', 'define') + more)),
                           ('#8, updated game, "define" under a new name', original + '\n\ndefine CREDITS_NEW = credits_new_list()\ninit -1 python:\n    def credits_new_list():\n        return [dict(name=str(i)) for i in range(21)]\n')):
            credits.write_text(text, encoding='utf-8')
            play('bug8load', name)
    (out / 'report.json').write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding='utf-8')


if __name__ == '__main__':
    tool(main)
