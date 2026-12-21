"""Bug #1 regression test: the name typed on the profile screen survives Confirm.

python -B tools/test_mc_profile.py --sdk ../renpy-8.5.1-sdk

Drives the real mc_profile_setup screen in an isolated copy of the game:
1. Click the route (gender) button.
2. Type a name into the real input value.
3. Click the real Confirm button.

Checks the stored name, the pronouns, mc_profile_done, and the name as dialogue shows it ([mc_first_name]
and the mc Character). Runs for both routes, plus an empty and a blank name: those still fall back to the
route default, Akari or Kaito, as before the fix.
Nothing outside a temporary copy is touched.
"""
import argparse
import json
import os
from pathlib import Path
import tempfile

from test_day2_exploration import snapshot
from test_ui_pass2 import ROOT, failure_details, patch_start, run_game

HARNESS = r'''
define config.default_fullscreen = False
define config.sound = False
define config.autosave_on_quit = False

# Registered first, so an error while the game starts ends the run at once instead of waiting on the
# (hidden) error screen until the timeout.
init -1000 python:
    def _emp_early_exception(short, full, traceback_fn):
        import os
        with open(os.path.join(config.basedir, 'test-error.txt'), 'w') as stream:
            stream.write('while starting\n' + full)
        os._exit(3)
    config.exception_handler = _emp_early_exception

init 999 python:
    import json as emp_json
    import os as emp_os

    def emp_exception(short, full, traceback_fn):
        with open(emp_os.path.join(config.basedir, 'test-error.txt'), 'w') as stream:
            stream.write(full)
        emp_os._exit(3)
    config.exception_handler = emp_exception

    emp_results = []
    emp_case = {}

    def emp_actions(action):
        return action if isinstance(action, (list, tuple)) else [action]

    def emp_find_button(screen_name, wanted):
        """The button on the screen whose action list contains a Function calling wanted(*args)."""
        shown = renpy.get_screen(screen_name)
        found = []
        def visit(d):
            action = getattr(d, 'action', None)
            if action is None:
                return
            for a in emp_actions(action):
                if isinstance(a, Function) and wanted(a):
                    found.append(d)
        shown.visit_all(visit)
        if not found:
            raise AssertionError('no matching button on ' + screen_name)
        return found[0]

    def emp_click(button):
        renpy.display.screen.push_current_screen(renpy.get_screen('mc_profile_setup'))
        try:
            result = renpy.run(button.action)
        finally:
            renpy.display.screen.pop_current_screen()
        if result is not None:
            renpy.end_interaction(result)

    def emp_step():
        step = emp_case['step']
        emp_case['step'] += 1
        if step == 0:
            emp_click(emp_find_button('mc_profile_setup', lambda a: a.callable is set_mc_gender and a.args == (emp_case['gender'],)))
        elif step == 1:
            # What the input widget does on each keypress.
            VariableInputValue('mc_first_name', returnable=False).set_text(emp_case['typed'])
            renpy.restart_interaction()
        elif step == 2:
            emp_click(emp_find_button('mc_profile_setup', lambda a: a.callable is finalize_mc_profile))

screen emp_driver():
    zorder 1000
    timer 0.3 repeat True action Function(emp_step)

label _emp_start:
    python:
        for gender, typed, expected in (('female', 'Mirae', 'Mirae'), ('male', 'Ren', 'Ren'),
                                        ('female', '  Sora  ', 'Sora'), ('female', '', 'Akari'),
                                        ('male', '   ', 'Kaito')):
            store.mc_profile_done = False
            emp_case.update(step=0, gender=gender, typed=typed)
            renpy.show_screen('emp_driver')
            returned = renpy.call_screen('mc_profile_setup')
            renpy.hide_screen('emp_driver')
            emp_results.append(dict(
                gender=gender, typed=typed, expected=expected, returned=returned,
                name=mc_first_name, last=mc_last_name, done=mc_profile_done,
                pronouns=[mc_pronoun_subject, mc_pronoun_object, mc_pronoun_subject_cap, mc_pronoun_object_cap],
                dialogue=renpy.substitute('[mc_first_name]'),
                speaker=renpy.substitute(mc.name) if getattr(mc, 'name', None) else None,
            ))
        with open(emp_os.path.join(config.basedir, 'results.json'), 'w') as stream:
            stream.write(emp_json.dumps(emp_results, indent=2))
        renpy.quit(status=0, save=False)
'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sdk', type=Path, required=True)
    args = parser.parse_args()
    sdk = args.sdk.resolve()
    command = [str(sdk / 'lib/py3-windows-x86_64/python.exe'), str(sdk / 'renpy.py')]
    env = dict(os.environ, PYTHONFAULTHANDLER='1', SDL_VIDEODRIVER='windows', SDL_AUDIODRIVER='dummy',
               RENPY_RENDERER='gl2', RENPY_DISABLE_SOUND='1', RENPY_SKIP_SPLASHSCREEN='1', RENPY_SKIP_MAIN_MENU='1')
    with tempfile.TemporaryDirectory(prefix='ell-mc-profile-') as temp:
        project = Path(temp) / 'game-copy'
        snapshot(ROOT / 'game', project / 'game')
        patch_start(project, '_emp_start')
        (project / 'game/zz_emp_test.rpy').write_text(HARNESS, encoding='utf-8')
        completed = run_game(command, project, env, 'mc-profile', timeout=180)
        results = project / 'results.json'
        if completed.returncode or not results.exists():
            failure_details(project, 'mc-profile')
            raise SystemExit('profile test run failed (exit {})'.format(completed.returncode))
        rows = json.loads(results.read_text())
    failures = []
    for r in rows:
        pronouns = ['she', 'her', 'She', 'Her'] if r['gender'] == 'female' else ['he', 'him', 'He', 'Him']
        ok = (r['name'] == r['expected'] and r['dialogue'] == r['expected'] and r['pronouns'] == pronouns
              and r['done'] is True and r['returned'] is True and r['last'] == 'Kuzunoha'
              and (r['speaker'] in (None, r['expected'])))
        print('{:6} typed {!r:11} -> name {!r:9} dialogue {!r:9} speaker {!r:9} pronouns {} {}'.format(
            r['gender'], r['typed'], r['name'], r['dialogue'], r['speaker'], '/'.join(r['pronouns'][:2]),
            'ok' if ok else 'FAIL'))
        if not ok:
            failures.append(r)
    if failures:
        raise SystemExit('{} case(s) failed'.format(len(failures)))
    print('All profile cases passed.')


if __name__ == '__main__':
    main()
