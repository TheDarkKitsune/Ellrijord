"""UI Pass 2, Phase C, Stage 5: pictures of the controller's screens, the on-screen keyboard and the start, in every state.

python -B tools/capture_ui_stage5.py --sdk ../renpy-8.5.1-sdk --output output/ui-pass2/phase-C/stage5/before [--look max] [--only keyboard]
    [--root <folder with the game folder of another version>]

Works on the old screens and on the new ones. No controller is needed and none is set up: the calibration's screens are only shown, the engine's
routine, which writes a file, never runs. Looks, options and the way it keeps the project and real saves untouched: see capture_ui_stage1.py.
"""
from pathlib import Path
import sys

import capture_ui_stage1 as stage1
import capture_ui_stage2 as stage2
import capture_ui_stage3 as stage3
from engine import tool

STATES = stage3.STATES[:stage3.STATES.index('        # Free roam')] + r"""
        store.eus_new = renpy.has_screen('onscreen_keyboard_legacy')
        store.eus_typed = ''

        def eus_step5(name, control, done, back='back'):
            # The calibration at the step `control`. The screen has a parameter called name, so it is shown here.
            order = ('a', 'b', 'x', 'y', 'back', 'guide', 'start', 'leftstick', 'rightstick', 'leftshoulder', 'rightshoulder', 'dpup', 'dpdown', 'dpleft', 'dpright',
                     'leftx', 'lefty', 'rightx', 'righty', 'lefttrigger', 'righttrigger')
            mappings = {c: 'b{}'.format(n) for n, c in enumerate(order[:done])}
            if _eus_only and not any(w in name for w in _eus_only):
                return
            renpy.show_screen('_gamepad_control', 'Example controller', control, 'button', mappings, back if done else None, done + 1, 21)
            eub_capture(name)
            renpy.hide_screen('_gamepad_control')

        def eus_keys(name, text='', prompt='name_first', scope=None):
            store.eus_typed = text
            eub_capture(name, 'onscreen_keyboard', prompt=L(prompt), value=VariableInputValue('eus_typed', returnable=False), done_action=NullAction(), scope=scope or {}, delay=1.0)

        eus_at(2, 735, 'courtyard')
        renpy.scene()
        renpy.show('eus_back', what=Transform(ell_world_background(), xysize=(1920, 1080), fit='cover'))
        eub_capture('controller-lost', 'controller_disconnected_prompt')
        eub_capture('controller-again', 'controller_reconnected_prompt', delay=0.5)
        eub_capture('controller-choose', '_gamepad_select', joysticks=[(0, 'Example controller'), (1, 'Second example controller')])
        eub_capture('controller-none', '_gamepad_select', joysticks=[])
        eus_step5('controller-step-first', 'a', 0)
        eus_step5('controller-step-guide', 'guide', 5)
        eus_step5('controller-step-dpad', 'dpleft', 13)
        eus_step5('controller-step-stick', 'rightx', 17)
        eus_step5('controller-step-last', 'righttrigger', 20)
        eus_keys('keyboard', 'Tsuki')
        eus_keys('keyboard-shift', 'Tsuki', scope=dict(holding_shift=True))
        eus_keys('keyboard-symbols', 'SAKURA-2026', prompt='sv_field', scope=dict(which_tab=1))
        eus_keys('keyboard-long', 'The longest code that anybody would ever type in here', prompt='sv_field')
        eub_capture('start', 'intro_press_any_to_continue')
        # The signs while the story reads or skips by itself, over a line in each dialogue style.
        config.overlay_functions[:] = [f for f in config.overlay_functions if f not in (auto_indicator, _skip_indicator)]
        store.quick_menu = True
        for _eus_style, _eus_kind in (('classic', 'auto'), ('ellrijord', 'skip')):
            persistent.pref_dialogue_window_style = _eus_style
            if _eus_only and not any(w in 'sign-' + _eus_kind for w in _eus_only):
                continue
            renpy.say(tsuki, "Good morning, sleepyhead. Breakfast is ready, and if you don't hurry, Mum says I may have yours as well.", interact=False)
            renpy.show_screen(_eus_kind + '_indicator')
            eub_capture('sign-' + _eus_kind)
        with open(eub_os.path.join(config.basedir, 'results.json'), 'w') as _f:
            _f.write(eub_json.dumps(dict(screenshots=eub_shots), indent=2))
        renpy.quit(status=0, save=False)
"""

HUB = stage2.STATES[stage2.STATES.index('    def eus_hub('):stage2.STATES.index('    def eus_quests(')]
stage1.HARNESS = stage1.HARNESS[:stage1.HARNESS.index('\ninit 1000 python:\n    def eus_quests(')] + STATES.replace('init 1000 python:\n', 'init 1000 python:\n' + HUB, 1)
stage1.__doc__ = __doc__

if __name__ == '__main__':
    if '--root' in sys.argv:
        at = sys.argv.index('--root')
        stage1.ROOT = Path(sys.argv[at + 1]).resolve()
        del sys.argv[at:at + 2]
    tool(stage1.main)
