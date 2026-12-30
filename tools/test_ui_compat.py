"""UI Pass 2 B3.2.1: saves of older versions, and players of older versions, in this version of the game.

    python -B tools/test_ui_compat.py --sdk ../renpy-8.5.1-sdk --output output/ui-pass2/compat            everything
    python -B tools/test_ui_compat.py --sdk ... --output ... --part saves:ui-pass2-baseline --part players

saves:<tag>  An older version of the game (a Git tag) plays the real story and saves in it. Its scripts are then replaced by
             today's, as an update does, with one more contributor and one more secret picture. Every save must load at the same
             line with the same story state, unlocks and progress; the new entries must be there; saving and loading go on.
players      What dialogue style a new player gets, and what players of older versions keep.
font         A player who reads in Water Lemon, and a version of the game without that font.

All of it runs in throwaway copies. The saves are made here; nobody's real saves are used.
"""
import argparse
import io
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import zipfile
import time

from engine import Command, launch, snapshot, tool
from test_ui_pass2 import ROOT, failure_details, patch_start, run_game

TAGS = ['ui-pass2-baseline', 'ui-pass2-phase-B1', 'ui-pass2-phase-B2.1', 'ui-pass2-phase-B3-dialogue-2', 'ui-pass2-phase-B3-part2', 'ui-pass2-phase-B3.2.1']
WITH_LISTS = TAGS[-2]       # the last version whose saves held the credits and gallery lists, and in which new players had Classic
PARTS = ['saves:' + t for t in TAGS] + ['players', 'font']

HARNESS = r'''
define config.default_fullscreen = False
define config.autosave_on_choice = False
define config.autosave_on_quit = False
define config.has_autosave = False
define config.physical_width = 1920
define config.physical_height = 1080

init 999 python:
    import json as cx_json
    import os as cx_os
    import types as cx_types

    def cx_error(short, full, *_rest):
        with open(cx_os.path.join(config.basedir, 'test-error.txt'), 'w') as f:
            f.write(full)
        cx_os._exit(3)
    config.exception_handler = cx_error

    cx = cx_types.SimpleNamespace(run=None, until=0, goto=None, checks=[], shots=0)
    cx_os.makedirs(cx_os.path.join(config.basedir, 'shots'), exist_ok=True)

    def cx_read(name):
        return cx_json.load(open(cx_os.path.join(config.basedir, name)))

    def cx_write(name, data):
        with open(cx_os.path.join(config.basedir, name), 'w') as f:
            f.write(cx_json.dumps(data, indent=1))

    def cx_check(name, ok, detail=''):
        cx.checks.append(dict(name=name, ok=bool(ok), detail='' if ok else str(detail)[:1500]))

    def cx_plain(v):
        """A value as plain data that can be compared, or raises."""
        if v is None or isinstance(v, (bool, int, float, str)):
            return v
        if isinstance(v, (set, frozenset)):
            return ['set'] + sorted((cx_plain(i) for i in v), key=repr)
        if isinstance(v, (list, tuple)):
            return [cx_plain(i) for i in v]
        if isinstance(v, dict):
            return [[cx_plain(k), cx_plain(v[k])] for k in sorted(v, key=repr)]
        raise ValueError

    def cx_all(pairs):
        rv = {}
        for k, v in pairs:
            try:
                rv[k] = cx_plain(v)
            except ValueError:
                pass
        return rv

    def cx_story():
        """Where the story is, and everything it remembers."""
        rv = cx_all((k, v) for k, v in vars(store).items() if k.startswith(('day1_', 'day2_', 'ell_', 'mc_', 'starlit_', 'bedroom_')))
        rv['(inventory)'] = cx_plain([dict(s) for s in inventory.slots] + [inventory.slot_count, inventory.unlocked_slots])
        shown = renpy.get_screen('say')
        rv['(line)'] = [str(shown.scope.get('who')), str(shown.scope.get('what'))] if shown else None
        rv['(read)'] = len(_history_list)
        return rv

    def cx_player():
        """What is kept for all saves together: unlocks, achievements, collectibles, DLC, settings."""
        rv = cx_all((k, v) for k, v in vars(persistent).items() if not k.startswith('_'))
        rv['(lines seen)'] = len(persistent._seen_ever or ())
        rv['(achievement)'] = bool(ell_fishing_first_achievement.has())
        return rv

    def cx_step():
        import time
        if cx.run is None or time.time() < cx.until:
            return None
        try:
            wait = next(cx.run)
        except StopIteration:
            cx.run = None
            return None
        if wait == 'next':                  # ends the line or pause that is waiting
            cx.until = time.time() + 0.12
            return True
        if callable(wait):                  # something that leaves this interaction, such as loading
            cx.until = time.time() + 1.0
            return wait()
        cx.until = time.time() + wait
        return None

    def cx_shot(name):
        renpy.screenshot(cx_os.path.join(config.basedir, 'shots', name + '.png'))

    def cx_save(slot):
        renpy.take_screenshot()
        renpy.save(slot, extra_info='')

    # (slot, label, lines to read before saving)
    CX_POINTS = [('1-1', 'day1_opening', 3), ('1-7', 'day1_school_gate', 4), ('auto-1', 'day1_lunch', 2), ('1-11', 'day1_evening_home', 3), ('quick-1', 'dlc_starlit_paws_start', 4), ('1-26', 'day2_opening', 2)]

    def cx_make():
        yield 0.5
        states = {}
        for slot, label, lines in CX_POINTS:
            yield lambda label=label: renpy.jump(label)
            read, tries = 0, 0
            while read < lines or not (renpy.get_screen('say') and cx_story()['(line)'][1]):
                read += bool(renpy.get_screen('say'))
                tries += 1
                if tries > 200:
                    raise Exception('never reached a line in ' + label)
                yield 'next'
            yield 0.3
            cx_save(slot)
            states[slot] = cx_story()
            yield 0.1
        renpy.save_persistent()
        cx_write('made.json', dict(states=states, player=cx_player(), version=config.version))
        yield lambda: renpy.quit()

    def cx_files():
        import hashlib
        return {f: hashlib.sha256(open(cx_os.path.join(config.savedir, f), 'rb').read()).hexdigest() for f in sorted(cx_os.listdir(config.savedir)) if f.endswith('.save')}

    def cx_differs(before, after, leave=()):
        return {k: (v, after.get(k)) for k, v in before.items() if k not in leave and after.get(k) != v}

    def cx_lists(where):
        """The game's own lists are today's, whatever the save held."""
        names = [e['name'] for _role, entries in eui_credits_groups() for e in entries]
        cx_check(where + ': the new contributor is in the credits, and nobody is missing', '@NewContributor' in names and len(names) == 21, names)
        items = _gallery_items_from_list(GALLERY_SECRET_IMAGES)
        found = {i['name']: i['unlocked'] for i in items}
        cx_check(where + ': the new secret picture is in the gallery, what was unlocked still is, and nothing else is',
                 found == {'Picture Frame 1': True, 'Kittycat Plush': False, 'New Picture': False}, found)

    def cx_load():
        yield 0.6
        made = cx_read('made.json')
        start = cx_files()
        now = cx_player()
        changed = cx_differs(made['player'], now, ('(lines seen)',))
        cx_check('unlocks, achievements, collectibles, DLC and settings are as they were', not changed and now['(lines seen)'] >= made['player']['(lines seen)'], changed)
        old_note = made['version_tag'] not in ('ui-pass2-phase-B3-part2', 'ui-pass2-phase-B3.2.1')      # the versions whose saves note day and name
        for what, name, want in (('DLC ownership', 'dlc_owned_ids', ['set', 'starlit_paws_dlc']), ('redeemed codes', 'secret_codes_redeemed', ['set', 'VOIDMODE']), ('the flag of a code that is no longer offered', 'secret_cheats_unlocked', True)):
            cx_check(what + ': stored as it was', now[name] == made['player'][name] == want, (made['player'][name], now[name]))
        cx_check('every save is found', sorted(renpy.list_slots()) == sorted(made['states']), renpy.list_slots())
        for slot in made['states']:
            info = eui_save_info(slot)
            facts = dict(eui_save_facts(info, False))
            cx_check(slot + ': picture, date and play time are shown', info.state == 'used' and info.picture is not None and info.when and info.played, vars(info))
            if old_note:
                cx_check(slot + ': what it never held is "not recorded"', [facts[L(k)] for k in ('save_where', 'save_place', 'save_who')] == [L('save_unknown')] * 3, facts)
            else:
                cx_check(slot + ': its day and name are shown', info.title and info.name == 'Zoë', facts)
        for kind in ('manual', 'quick', 'auto'):
            _eui_sv.slot.pop(('load', kind), None)
        for slot, before in made['states'].items():
            yield lambda slot=slot: renpy.load(slot)
            yield 0.6
            changed = cx_differs(before, cx_story())
            cx_check(slot + ': loads at the same line with the same story, inventory and relationships', not changed, changed)
            cx_lists(slot)
            renpy.show_screen('inventory_menu')
            yield 0.5
            renpy.hide_screen('inventory_menu')
            yield 0.2
            bag = cx_story()['(inventory)']
            quests = (ell_active_quests, ell_completed_quests, ell_quest_progress)
            cx_check(slot + ': the picture frame found before counts, 1 of 15, and the quests of the save stay (bug #85)', quests == ({'a quest', 'picture_frames_25'}, set(), {'a quest': 2, 'picture_frames_25': 1}), quests)
            cx_check(slot + ': opening the inventory leaves the bag of 32 slots and everything in it as it was', bag == before['(inventory)'] and bag[-2:] == [32, 32] and inventory.slots[31] == {'something_31': 1}, (before['(inventory)'][-2:], bag[-2:]))
        cx_check('looking at the saves and loading them changed none of them', cx_files() == start, [k for k in start if cx_files().get(k) != start[k]])
        # And on: a line further, save, load, save again.
        yield lambda: renpy.load('1-7')
        yield 0.5
        yield 'next'
        yield 0.5
        here = cx_story()
        cx_check('the story goes on from an older save', here['(line)'] and here['(line)'] != made['states']['1-7']['(line)'], here['(line)'])
        cx_save('1-2')
        yield lambda: renpy.load('1-1')
        yield 0.5
        yield lambda: renpy.load('1-2')
        yield 0.5
        changed = cx_differs(here, cx_story())
        cx_check('a save made from there loads again, the same', not changed, changed)
        cx_lists('after saving again')
        changed = cx_differs(now, cx_player(), ('(lines seen)', 'music_room_unlocked_keys', 'pref_last_settings_tab'))
        cx_check('and unlocks, achievements, collectibles, DLC and settings are still as they were', not changed, changed)
        cx_write('results.json', dict(checks=cx.checks, resaved=here))
        yield lambda: renpy.quit()

    def cx_size():
        """The same scene, played from its start, saved without the old lists or with them (as `default` stored them). They are set
        before the scene: a save holds what was there when the current line began."""
        yield 0.5
        if cx_read('plan.json')['lists']:
            store.credits_entries = renpy.revertable.RevertableList(renpy.revertable.RevertableDict(e) for e in CREDITS_ENTRIES)
            store.gallery_secret_images = renpy.revertable.RevertableList(renpy.revertable.RevertableDict(e) for e in GALLERY_SECRET_IMAGES)
            store.gallery_character_images, store.gallery_gameplay_images, store.gallery_extra_images = [], [], []
            store.gallery_character_thumbs = {}
        yield lambda: renpy.jump('day1_opening')
        for _i in range(6):
            yield 'next'
        yield 0.3
        renpy.save('1-1', extra_info='', include_screenshot=False)
        cx_write('sizes.json', dict(size=cx_os.path.getsize(cx_os.path.join(config.savedir, '1-1-LT1.save')), line=cx_story()['(line)']))
        yield lambda: renpy.quit()

    def cx_back():
        """The older version again, with a save of today's version."""
        yield 0.5
        yield lambda: renpy.load('1-2')
        yield 0.6
        changed = cx_differs(cx_read('results.json')['resaved'], cx_story())
        cx_check('going back: the version before this one loads a save of this one, the same', not changed, changed)
        lists = (credits_entries, gallery_secret_images) if cx_read('made.json')['version_tag'] == 'ui-pass2-phase-B3-part2' else (CREDITS_ENTRIES, GALLERY_SECRET_IMAGES)
        cx_check('going back: it has its credits and gallery', [len(i) for i in lists] == [20, 2], [len(i) for i in lists])
        cx_write('back.json', cx.checks)
        yield lambda: renpy.quit()

    def cx_texts(d):
        rv = []
        d.visit_all(lambda w: rv.append([str(t) for t in w.text]) if isinstance(w, Text) else None)
        return rv

    def cx_style():
        yield 0.3
        plan = cx_read('plan.json')
        if 'set' in plan:
            for k, v in plan['set'].items():
                setattr(persistent, k, v)
        for k in plan.get('forget', ()):
            vars(persistent).pop(k, None)
        rv = dict(style=pref_dialogue_window_style_key(), stored=persistent.pref_dialogue_window_style)
        if plan.get('font'):
            if plan['font'] == 'choose':
                preferences.font_transform = 'water_lemon'
            rv['font'] = dict(stored=preferences.font_transform, offered=[o[0] for o in eui_font_options()], chosen=[o[0] for o in eui_font_options() if o[2]], label=eui_font_label(preferences.font_transform))
            yield 'next'
            yield 0.4
            rv['font']['line'] = cx_story()['(line)']
            renpy.show_screen('extra_credits_board')
            yield 0.4
            words = [t for w in cx_texts(renpy.get_screen('extra_credits_board')) for t in w]
            rv['font']['credited'] = 'Water Lemon' in words
            rv['font']['credits'] = len(words)
            renpy.hide_screen('extra_credits_board')
            yield 0.2
        if plan.get('save'):
            for _i in range(4):
                yield 'next'
            cx_save('1-1')
        if plan.get('reset'):
            before = cx_player()
            reset_preferences()
            yield 0.3
            rv['after reset'] = persistent.pref_dialogue_window_style
            after = cx_player()
            # Ren'Py adds the line on the screen to those seen when it likes, also right now. Reset may not take any away.
            rv['changed by reset'] = sorted(k for k in cx_differs(before, after, ('(lines seen)',)) if not k.startswith(('pref_', 'left_stick', 'right_stick')))
            if after['(lines seen)'] < before['(lines seen)']:
                rv['changed by reset'].append('lines seen: %d, before %d' % (after['(lines seen)'], before['(lines seen)']))
            rv['lines seen'] = (before['(lines seen)'], after['(lines seen)'])
        renpy.save_persistent()
        rv['player'] = cx_player()
        cx_write('said.json', rv)
        yield lambda: renpy.quit()

screen cx_driver():
    zorder 9999
    timer 0.05 repeat True action Function(cx_step)

init 999 python:
    config.always_shown_screens.append('cx_driver')

label _cx_start:
    python:
        main_menu = False
        _cx_part = open(cx_os.path.join(config.basedir, 'part.txt')).read()
        if _cx_part == 'make':
            # As the game itself does all of this.
            set_mc_gender('female')
            mc_first_name = 'Zoë'
            mc_profile_done = True
            unlock_gallery_image('secrets/Picture Frames/picture1.png')
            unlock_music_track('Magical_Hallways')
            persistent.plushies_found = {'kittycat_plush'}
            persistent.picture_frames_found = {'picture1'}
            ell_fishing_first_achievement.grant()
            dlc_set_owned('starlit_paws_dlc')
            persistent.ell_fishing_best = 1234
            inventory.add_item('paper lantern', 3, notify=False)
            inventory.add_item('goldenfin', 101, notify=False)
            # A bag made bigger, as a later chapter could do: the last slot is used too.
            inventory.increase_slot_count(4)
            inventory.unlock_slots(25)
            for _n in range(3, 32):
                inventory.slots[_n]['something_%02d' % _n] = 1
            persistent.secret_codes_redeemed = {'VOIDMODE'}
            persistent.secret_cheats_unlocked = True
            ell_active_quests = {'a quest'}
            ell_quest_progress = {'a quest': 2}
        elif _cx_part == 'style' and not mc_profile_done:
            mc_profile_done = True
        cx.run = dict(make=cx_make, load=cx_load, size=cx_size, back=cx_back, style=cx_style)[_cx_part]()
    if _cx_part == 'style':
        jump day1_opening
    "..."
    while True:
        "..."
'''


def git(*args):
    return subprocess.run(['git', *args], cwd=ROOT, capture_output=True, check=True).stdout


def scripts_of(game):
    return [p for p in game.rglob('*') if p.suffix in ('.rpy', '.rpym') and p.name not in ('zz_cx_test.rpy', 'zz_test_no_safe_mode.rpy')]


def holds_credits(save):
    """Whether a save file has its own copy of the credits list in it: one of the names is in its stored state."""
    with zipfile.ZipFile(save) as z:
        return b'@YorshCP' in z.read('log')


def put_version(game, tag):
    """Today's copy becomes the version of `tag`: its scripts, and its own art where that changed."""
    for p in scripts_of(game):
        p.unlink()
    changed = [f for f in git('diff', '--name-only', '--no-renames', '-z', tag, '--', 'game').decode('utf-8').split('\0') if f]
    known = set(git('ls-tree', '-r', '--name-only', '-z', tag, '--', 'game').decode('utf-8').split('\0'))
    wanted = [f for f in known if f.endswith(('.rpy', '.rpym'))] + [f for f in changed if f in known and not f.endswith(('.rpy', '.rpym'))]
    for p in game.rglob('*.rpy*c'):            # a script that this version doesn't have
        if p.with_name(p.name[:-1]).name != 'zz_cx_test.rpy' and 'game/' + p.relative_to(game).as_posix()[:-1] not in known and p.suffix in ('.rpyc', '.rpymc'):
            p.unlink()
    for start in range(0, len(wanted), 200):
        with tarfile.open(fileobj=io.BytesIO(git('archive', tag, '--', *wanted[start:start + 200]))) as tar:
            for member in tar.getmembers():
                if member.isfile():
                    target = game.parent / member.name
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.unlink(missing_ok=True)      # it may be a hard link to the project's own file
                    target.write_bytes(tar.extractfile(member).read())


def put_today(game, source, extra=False):
    """The update: today's scripts over the old ones. Compiled files stay, as on a player's computer that is updated."""
    today = {p.relative_to(source) for p in source.rglob('*') if p.suffix in ('.rpy', '.rpym')}
    for p in scripts_of(game):
        if p.relative_to(game) not in today:
            p.unlink()
            p.with_name(p.name + 'c').unlink(missing_ok=True)
    for rel in today:
        (game / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source / rel, game / rel)
    for p in source.rglob('*'):
        rel = p.relative_to(source)
        if p.is_file() and p.suffix not in ('.rpy', '.rpym', '.rpyc', '.rpymc', '.bak') and not {'saves', 'cache'} & set(rel.parts):
            if (game / rel).exists() and not os.path.samefile(p, game / rel):      # art of the older version
                (game / rel).unlink()
                os.link(p, game / rel)
    if extra:
        for rel, head, new in (('custom_menus/custom_credits_menu.rpy', 'define CREDITS_ENTRIES = [\n', '    {"role": "BGM", "name": "@NewContributor", "avatar": None, "details": ""},\n'),
                               ('Gallery/gallery_secret.rpy', 'define GALLERY_SECRET_IMAGES = [\n', '    {"name": "New Picture", "path": "gui/menu/logo.png", "unlock_key": "gui/menu/logo.png"},\n')):
            text = (game / rel).read_text(encoding='utf-8-sig')
            at = text.rindex(head) + len(head)
            (game / rel).write_text(text[:at] + new + text[at:], encoding='utf-8')
    patch_start(game.parent, '_cx_start')


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--sdk', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--part', action='append', help='run only this part (can be repeated)')
    parser.add_argument('--game', type=Path, default=ROOT / 'game')
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    out, command = args.output.resolve(), Command(args.sdk)
    (out / 'screenshots').mkdir(parents=True, exist_ok=True)
    report_path = out / 'report.json'
    report = json.loads(report_path.read_text(encoding='utf-8')) if report_path.exists() and args.part else {}
    env = dict(os.environ, SDL_VIDEODRIVER='windows', SDL_AUDIODRIVER='dummy', RENPY_RENDERER='gl2', RENPY_SKIP_SPLASHSCREEN='1', RENPY_SKIP_MAIN_MENU='1')
    parts, failed = args.part or PARTS, []

    def run(project, part, wants, timeout=150):
        (project / 'part.txt').write_text(part)
        (project / wants).unlink(missing_ok=True)
        done = run_game(command, project, env, 'compat', timeout)
        if done.returncode or not (project / wants).exists():
            failure_details(project, 'compat')
            raise SystemExit('{}: the run "{}" stopped (exit {})'.format(project.name, part, done.returncode))
        return json.loads((project / wants).read_text())

    def compiled(project):
        done = launch(command, project, 'compile', env, 150)
        if done.returncode or (project / 'errors.txt').exists():
            failure_details(project, 'compat')
            raise SystemExit(project.name + ' does not compile')

    def fresh(temp, name, tag=None):
        project = Path(temp) / name
        snapshot(args.game, project / 'game')
        if tag:
            put_version(project / 'game', tag)
        (project / 'game/zz_cx_test.rpy').write_text(HARNESS, encoding='utf-8')
        patch_start(project, '_cx_start')
        compiled(project)
        return project

    for part in parts:
        began, checks, extra = time.time(), [], {}
        with tempfile.TemporaryDirectory(prefix='ell-ui-compat-') as temp:
            if part.startswith('saves:'):
                tag = part.split(':', 1)[1]
                project = fresh(temp, 'updated', tag)
                made = run(project, 'make', 'made.json')
                made['version_tag'] = tag
                (project / 'made.json').write_text(json.dumps(made))
                own = {p.name: holds_credits(p) for p in sorted((project / 'isolated-saves').glob('*.save'))}
                put_today(project / 'game', args.game, extra=True)
                compiled(project)
                if tag == TAGS[-1]:
                    checks = [dict(name='no save of that version has a credits list in it', ok=bool(own) and not any(own.values()), detail=str(own))]
                else:
                    checks = [dict(name='every save of the older version has its own old credits list in it', ok=bool(own) and all(own.values()), detail=str(own))]
                checks += run(project, 'load', 'results.json')['checks']
                if tag in (WITH_LISTS, TAGS[-1]):
                    put_version(project / 'game', tag)
                    patch_start(project, '_cx_start')
                    compiled(project)
                    checks += run(project, 'back', 'back.json')
                if tag == WITH_LISTS:
                    put_today(project / 'game', args.game)
                    compiled(project)
                    sizes, held, lines = {}, {}, set()
                    for name in ('without', 'with'):
                        (project / 'plan.json').write_text(json.dumps(dict(lists=name == 'with')))
                        shutil.rmtree(project / 'isolated-saves')
                        got = run(project, 'size', 'sizes.json')
                        sizes[name] = got['size']
                        lines.add(str(got['line']))
                        held[name] = holds_credits(project / 'isolated-saves/1-1-LT1.save')
                    checks.append(dict(name='a new game\'s save no longer has the credits list in it', ok=held == {'without': False, 'with': True} and len(lines) == 1, detail=str((held, lines))))
                    extra['save size in bytes, same moment'] = sizes
            elif part == 'font':
                project = fresh(temp, 'font')
                said = {}
                for when in ('choose', 'without'):
                    if when == 'without':
                        shutil.rmtree(project / 'game/fonts/water_lemon')      # links to the project's files: those stay
                    (project / 'plan.json').write_text(json.dumps(dict(font=when)))
                    said[when] = run(project, 'style', 'said.json')['font']
                a, b = said['choose'], said['without']
                checks = [
                    dict(name='with the font there: offered, chosen and credited', ok=a['offered'].count('Water Lemon') == 1 and a['chosen'] == ['Water Lemon'] and a['credited'], detail=str(a)),
                    dict(name='without it: a player who had chosen it sees the normal font chosen; it is neither offered nor credited',
                         ok=b['stored'] == 'water_lemon' and 'Water Lemon' not in b['offered'] and len(b['chosen']) == 1 and b['chosen'][0] == b['offered'][0] == b['label'] and not b['credited'] and b['credits'] > 20, detail=str(b)),
                    dict(name='without it: the story is shown and goes on', ok=bool(b['line'] and b['line'][1]), detail=str(b['line'])),
                    dict(name="the project's own font files are untouched", ok=len(list((args.game / 'fonts/water_lemon').iterdir())) == 2, detail=''),
                ]
            else:
                old, late, now = fresh(temp, 'old', TAGS[0]), fresh(temp, 'late', WITH_LISTS), fresh(temp, 'now')
                clear = lambda p: [shutil.rmtree(p / d, ignore_errors=True) for d in ('isolated-saves', 'isolated-data', 'isolated-home', 'game/saves')]

                def play(project, **plan):
                    (project / 'plan.json').write_text(json.dumps(plan))
                    return run(project, 'style', 'said.json')
                # (who, the version they had, what they did there, the style they must have now)
                people = [
                    ('a new player', None, None, 'ellrijord'),
                    ('a player with Classic, chosen', old, dict(set={'pref_dialogue_window_style': 'classic'}, save=True), 'classic'),
                    ('a player with KOMIC', old, dict(set={'pref_dialogue_window_style': 'komic'}), 'komic'),
                    ('a player with Ellrijord', late, dict(set={'pref_dialogue_window_style': 'ellrijord'}), 'ellrijord'),
                    ('a player with the older Light Glass style', old, dict(set={'pref_dialogue_window_style': 'bright'}), 'bright'),
                    ('a player with a style name from an even older version', old, dict(set={'pref_dialogue_window_style': 'dark_glass'}), 'komic'),
                    ('a player who never opened Settings', old, dict(), 'classic'),
                    ('the same, from the first version with the Ellrijord style', late, dict(), 'classic'),
                    ('a player from before the choice existed', old, dict(forget=['pref_dialogue_window_style']), 'classic'),
                    ('a player whose settings file is lost but whose saves are there', old, dict(save=True, lose=True), 'classic'),
                ]
                for who, project, plan, want in people:
                    clear(now)
                    before = {}
                    if project:
                        clear(project)
                        plan, lose = dict(plan), plan.pop('lose', False) if plan else False
                        before = play(project, **plan)['player']
                        if lose:
                            (project / 'isolated-saves/persistent').unlink()
                            before = {}
                        shutil.copytree(project / 'isolated-saves', now / 'isolated-saves')
                        shutil.copytree(project / 'isolated-data', now / 'isolated-data')
                    first, second = play(now), play(now)
                    got = (first['style'], second['style'])
                    checks.append(dict(name='{} has {}, at the first start and the next'.format(who, want), ok=got == (want, want), detail=str(got)))
                    if before:
                        lost = {k: (v, first['player'].get(k)) for k, v in before.items() if first['player'].get(k) != v and k not in ('(lines seen)', 'pref_dialogue_window_style')}
                        checks.append(dict(name='{}: nothing else that was stored changed'.format(who), ok=not lost, detail=str(lost)[:800]))
                    if who in ('a new player', 'a player with KOMIC'):
                        third = play(now, reset=True)
                        fourth = play(now)
                        checks.append(dict(name=who + ': Reset to defaults gives Ellrijord, and it stays', ok=third['after reset'] == fourth['style'] == 'ellrijord', detail=str((third['after reset'], fourth['style']))))
                        checks.append(dict(name=who + ': Reset touches settings only', ok=not third['changed by reset'], detail=str((third['changed by reset'], third['lines seen']))))
                        print('{}: lines seen before and after Reset: {}'.format(who, third['lines seen']))
            for shot in (Path(temp) / 'updated/shots').glob('*.png'):
                shutil.copy2(shot, out / 'screenshots' / (part.replace(':', '-') + '-' + shot.name))
        bad = [c for c in checks if not c['ok']]
        failed += bad
        for c in bad:
            print('FAIL [{}] {}  {}'.format(part, c['name'], c['detail'][:1200]))
        print('{:<36} {:>3} of {:>3} checks passed, {:.0f} s  {}'.format(part, len(checks) - len(bad), len(checks), time.time() - began, extra or ''), flush=True)
        report[part] = dict(checks=checks, seconds=round(time.time() - began, 1), **extra)
        report_path.write_text(json.dumps(report, indent=1), encoding='utf-8')
    if failed:
        raise SystemExit('{} check(s) failed'.format(len(failed)))
    print('All compatibility checks passed.')


if __name__ == '__main__':
    tool(main)
