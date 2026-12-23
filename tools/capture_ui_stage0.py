"""UI Pass 2, Phase C, Stage 0: pictures of the finished screens that follow the owner's designs.

python -B tools/capture_ui_stage0.py --sdk ../renpy-8.5.1-sdk --output output/ui-pass2/phase-C/stage0/before [--look max]

Every state in four looks, one short run each, all at the same time:
- standard: text and spacing 100 %;
- max: text size and line spacing at 150 %, the largest the Settings offer;
- contrast: high contrast on;
- both: high contrast with the largest text.
The names of the pictures are those of the designs in docs/ui_pass2/phase-C/supplied. The same scene, names and words are
shown as in the designs. report.json lists the pictures; they are looked at by a person, nothing here is a pass or a fail.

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
from engine import Command, launch, snapshot, tool
from test_ui_pass2 import ROOT, failure_details, patch_start, run_game

LOOKS = ('standard', 'max', 'contrast', 'both')

HARNESS = r'''
init 1000 python:
    def eus_history():
        rv = []
        for who, what in (('Tsuki', "It's nice to be home, isn't it?"), (None, "The kettle clicks off. Nobody gets up to pour it."),
                          ('Hana', "So we sat beneath the night sky with the empty candles, the half-eaten cake, and the kind of silence that felt like it already knew every word we could have said."),
                          ('Mirae', "I remember the lanterns. I just don't remember who lit them.")):
            h = renpy.character.HistoryEntry()
            h.who, h.what, h.who_args, h.what_args = who, what, {}, {}
            rv.append(h)
        return rv

    def eus_say(style, name, who, what):
        persistent.pref_dialogue_window_style = style
        renpy.say(who, what, interact=False)
        eub_capture(name)

    def eus_choices(style, name):
        persistent.pref_dialogue_window_style = style
        # The first choice has the keyboard's focus, as in the designs.
        renpy.display.focus.focus_type = renpy.display.focus.pending_focus_type = 'keyboard'
        renpy.display_menu([('Talk about Aria', 1), ('Talk about Poko', 2), ('Talk about Mimi', 3)], interact=False)
        eub_capture(name, focus=True)

    EUS_LONG = "So we sat beneath the night sky with the empty candles, the half-eaten cake, and the kind of silence that felt like it already knew every word we could have said."

    _eus_plain = eub_capture
    _eus_only = [w for w in eub_os.environ.get('EUS_ONLY', '').split(',') if w]
    def eub_capture(name, screen=None, focus=False, **kwargs):
        if _eus_only and not any(w in name for w in _eus_only):
            renpy.scene(layer='screens')
            return
        # Menus open without the story's quick menu, as they do in the game.
        store.suppress_overlay = screen is not None
        if focus:
            renpy.show_screen('eus_first_focus')
        _eus_plain(name, screen, **kwargs)
        renpy.hide_screen('eus_first_focus')
        renpy.scene(layer='screens')

    def eus_focus_choice():
        found = []
        renpy.get_screen('choice').visit_all(lambda d: found.append(d) if isinstance(d, renpy.display.behavior.Button) else None)
        renpy.display.focus.focus_type = renpy.display.focus.pending_focus_type = 'keyboard'
        renpy.display.focus.force_focus(found[0])
        renpy.display.focus.focus_type = renpy.display.focus.pending_focus_type = 'keyboard'

screen eus_first_focus():
    zorder 999
    timer 0.45 action Function(eus_focus_choice)

screen eus_first_button(screen_name):
    # Prompts and menus: the button that has the focus shows it, as it does for a player with the keyboard.
    zorder 999
    timer 0.3 action Function(eus_keyboard)

init 1000 python:
    def eus_keyboard():
        renpy.display.focus.focus_type = renpy.display.focus.pending_focus_type = 'keyboard'
        renpy.display.interface.force_redraw = True

    def eus_shot(name, screen, **kwargs):
        renpy.show_screen('eus_first_button', screen)
        eub_capture(name, screen, **kwargs)

label _eus_start:
    python hide:
        import faulthandler
        faulthandler.dump_traceback_later(170, exit=True, file=open(eub_os.path.join(config.basedir, 'hang-traceback.txt'), 'w'))
        eub_os.makedirs(eub_os.path.join(config.basedir, 'shots'), exist_ok=True)
    $ _preferences.fullscreen = False
    $ renpy.set_physical_size((1920, 1080))
    $ set_mc_gender('female')
    $ day1_ensure_characters()
    $ _preferences.text_cps = 0
    python:
        eus_look = eub_os.environ['EUS_LOOK']
        if eus_look in ('max', 'both'):
            renpy.run(Preference('font size', 1.5))
            renpy.run(Preference('font line spacing', 1.5))
        if eus_look in ('contrast', 'both'):
            pref_set_custom_high_contrast(True)
        eui_pad_connected = lambda: True
        persistent.pref_dialogue_window_style = 'ellrijord'
    scene expression im.Scale("scenes/arms_crossed_after.png", 1920, 1080)
    pause 0.1
    python:
        eus_say('classic', 'classic-dialogue', tsuki, EUS_LONG)
        eus_say('classic', 'classic-narration', None, "Outside the window, a breeze stirs the branches of a nearby tree.")
        eus_choices('classic', 'classic-choices')
        eus_say('komic', 'komic-dialogue', tsuki, "It’s nice to be home, isn’t it?")
        eus_say('komic', 'komic-long', tsuki, EUS_LONG)
        eus_choices('komic', 'komic-choices')
        eus_choices('ellrijord', 'ellrijord-choices')
        eus_say('ellrijord', 'ellrijord-dialogue', tsuki, "It’s nice to be home, isn’t it?")
        eus_say('ellrijord', 'protagonist-dialogue', mc, "(Might as well start the term properly.)")
        eus_say('ellrijord', 'narration', None, "Outside the window, a breeze stirs the branches of a nearby tree.")
        eus_shot('pause-menu', 'showmenu')
        eus_shot('quit-confirmation', 'confirm', message=layout.QUIT, yes_action=NullAction(), no_action=NullAction())
        eus_shot('main-menu-confirmation', 'confirm', message=layout.MAIN_MENU, yes_action=NullAction(), no_action=NullAction())
        inventory.add_item('school_uniform')
        eub_capture('notification', delay=1.3)
        pm_notify("Quick save complete.", sound_type="success")
        eub_capture('notification-plain', delay=1.3)
        inventory.unlocked_slots = 0
        inventory.add_item('school_uniform')
        eub_capture('notification-warning', delay=1.3)
        quick_menu = False
        _history_list[:] = eus_history()
        eus_shot('history', 'history')
        eui_settings_remember('display')
        eub_capture('settings-from-story', 'preferences')
        eui_settings_remember('text')
        eub_capture('large-text-high-contrast', 'preferences')
        eui_settings_remember('display')
        renpy.show_screen('preferences')
        eus_shot('reset-confirmation', 'confirm', message=EUI_PROMPT_RESET_SETTINGS, yes_action=NullAction(), no_action=NullAction())
        store.main_menu = True
        eui_settings_remember('controls')
        eui_settings_remember_controls('buttons')
        eus_rm = pad_remap.ControllerRemap()
        for _name, _key in (('remap-waiting', None), ('remap-confirm', 'pad_x_press'), ('remap-taken', 'pad_b_press')):
            renpy.show_screen('preferences')
            _eui_remap_closed[0] = 0
            eui_remap_change('dismiss', 0, eus_rm)
            if _key:
                eui_remap_captured(_key)
            renpy.show_screen('eus_first_button', '')
            eub_capture(_name, delay=2.6)
            eui_remap_now['stage'] = None
        store.main_menu = False
        eui_name_start()
        eub_capture('character-selection', 'mc_profile_setup')
        eui_name_choose('male')
        eub_capture('character-selection-kaito', 'mc_profile_setup')
        with open(eub_os.path.join(config.basedir, 'results.json'), 'w') as _f:
            _f.write(eub_json.dumps(dict(screenshots=eub_shots), indent=2))
        renpy.quit(status=0, save=False)
'''


def capture(command, look, out, only=''):
    env = dict(os.environ, PYTHONFAULTHANDLER='1', SDL_VIDEODRIVER='windows', SDL_AUDIODRIVER='dummy',
               RENPY_RENDERER='gl2', RENPY_DISABLE_SOUND='1', RENPY_SKIP_SPLASHSCREEN='1',
               RENPY_SKIP_MAIN_MENU='1', EUS_LOOK=look, EUS_ONLY=only)
    with tempfile.TemporaryDirectory(prefix='ell-ui-stage0-') as temp:
        project = Path(temp) / 'game-copy'
        snapshot(ROOT / 'game', project / 'game')
        patch_start(project, '_eus_start')
        (project / 'game/zz_eub_capture.rpy').write_text(BASE, encoding='utf-8')
        (project / 'game/zz_eus_capture.rpy').write_text(HARNESS, encoding='utf-8')
        # A script error would leave the game waiting on its error window; compiling first reports it in seconds.
        compiled = launch(command, project, 'compile', env, 120)
        if compiled.returncode or (project / 'errors.txt').exists():
            failure_details(project, look)
            raise SystemExit('The game does not compile.')
        completed = run_game(command, project, env, look, timeout=100)
        results = project / 'results.json'
        if completed.returncode or not results.exists():
            failure_details(project, look)
            raise SystemExit('{} failed (exit {})'.format(look, completed.returncode))
        shots = json.loads(results.read_text())['screenshots']
        (out / look).mkdir(parents=True, exist_ok=True)
        for shot in shots:
            shutil.copy2(project / 'shots' / (shot + '.png'), out / look / (shot + '.png'))
    print('{}: {} pictures'.format(look, len(shots)), flush=True)
    return look, shots


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--sdk', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--look', choices=LOOKS, action='append')
    parser.add_argument('--only', default='', help='parts of picture names, with commas: only those pictures (while working on them)')
    args = parser.parse_args()
    out = args.output.resolve()
    command = Command(args.sdk)
    looks = args.look or LOOKS
    with ThreadPoolExecutor(len(looks)) as pool:
        found = dict(pool.map(lambda look: capture(command, look, out, args.only), looks))
    report = out / 'report.json'
    known = json.loads(report.read_text(encoding='utf-8')) if report.exists() else {}
    report.write_text(json.dumps(dict(known, **found), indent=1), encoding='utf-8')


if __name__ == '__main__':
    tool(main)
