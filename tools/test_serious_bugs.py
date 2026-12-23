"""The serious bugs of docs/ui_pass2/serious-bugs/PLAN.md: #2 (bag), #3 and #67 (secret codes), #4 and #74 (DLC), #73 (unlock data).
And #12 (the music room's layout panel) of docs/ui_pass2/MUSIC_ROOM_PANEL.md.

    python -B tools/test_serious_bugs.py --sdk ../renpy-8.5.1-sdk --output output/ui-pass2/serious/now           every part
    python -B tools/test_serious_bugs.py --sdk ... --output ... --part bag --part dlc:release                     only these

data                 Unlock data that can't be read stays, also when something new is unlocked; screens and story go on.
file                 A damaged file of unlocks and settings: a copy is kept before the engine writes over it, and the player is told.
notice               The new messages in five languages, at normal and at the largest text.
codes:developer      Reset codes ask first, clear what they say and can be undone. STARFALL works. (as the game runs from Ren'Py)
codes:release        The same screen in a built game: no reset codes, no list of codes.
dlc:developer        Who can play which bonus story, and what is stored. The developer panel.
dlc:release          The same in a built game: finished free stories for everybody, no panel.
bag                  Opening the inventory never takes away slots or items.
music:developer      The music room from the main menu: a button to the old layouts, and their panel leads to all five.
music:release        No panel and no way to the other layouts; Return is on the screen at every text size and leads to Extras.

":release" simulates a built game (script_version.txt), where developer mode is off. All of it runs in throwaway copies.
"""
import argparse
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import time

from engine import Command, launch, snapshot, tool
from test_ui_compat import HARNESS as COMPAT_HARNESS
from test_ui_pass2 import ROOT, failure_details, patch_start, run_game

PARTS = ['data', 'file', 'notice', 'codes:developer', 'codes:release', 'dlc:developer', 'dlc:release', 'bag', 'music:developer', 'music:release']

HARNESS = COMPAT_HARNESS + r'''
python early:
    # A full disk, for one of the "file" tests.
    import os as sb_os
    if sb_os.path.exists(sb_os.path.join(config.basedir, 'disk-full.txt')):
        import shutil as sb_shutil
        def sb_full(*_args, **_more):
            raise OSError('No space left on device')
        sb_shutil.copy2 = sb_full

init 999 python:
    def sb_check(name, test):
        """test: a function that returns (ok, detail). An error is a failed check, so that one bug doesn't hide the others."""
        try:
            ok, detail = test()
        except Exception as e:
            ok, detail = False, 'error: %r' % (e,)
        cx_check(name, ok, detail)

    def sb_texts(screen):
        s = renpy.get_screen(screen)
        return ' | '.join(' '.join(w) for w in cx_texts(s)) if s else None

    def sb_actions(screen):
        """Every action that can be used on a screen, as (class name, action)."""
        rv = []
        def visit(d):
            action = getattr(d, 'action', None)
            for a in (action if isinstance(action, (list, tuple)) else [action]):
                if a is not None:
                    rv.append((type(a).__name__, a))
        renpy.get_screen(screen).visit_all(visit)
        return rv

    def sb_code(code):
        """A code, typed and submitted."""
        redeem_secret_code(code)

    def sb_answer(yes):
        shown = renpy.get_screen('confirm')
        renpy.run(shown.scope['yes_action' if yes else 'no_action'])

    def sb_unlocks():
        return {k: cx_plain(getattr(persistent, k)) for k in ('gallery_unlocked_images', 'music_room_unlocked_keys', 'picture_frames_found', 'plushies_found', 'secret_unlocked', 'secret_codes_redeemed',
                'secret_cheats_unlocked', 'dlc_owned_ids', 'first_plush_found')}

    SB_FRAME, SB_PLUSH, SB_OTHER = 'secrets/picture frames/picture1.png', 'secrets/plushies/kittycat_plush.png', 'gui/gallery/characters/aurora/one.png'

    def sb_player():
        """A player who found both things, one other picture and two tracks."""
        for k in ('unlock_data_kept', 'unlock_reset_backup'):
            setattr(persistent, k, None)
        persistent.gallery_unlocked_images = {SB_FRAME, SB_PLUSH, SB_OTHER}
        persistent.picture_frames_found, persistent.plushies_found = {'picture1'}, {'cat_plush_1'}
        persistent.music_room_unlocked_keys = {'academy_window', 'little_lights'}
        persistent.secret_unlocked, persistent.secret_cheats_unlocked, persistent.secret_codes_redeemed = True, False, set()

    # ---- data
    SB_ENTRIES = ('gallery_unlocked_images', 'music_room_unlocked_keys', 'picture_frames_found', 'plushies_found', 'secret_codes_redeemed', 'dlc_owned_ids')
    SB_ODD = (7, 'one long text', {'an id': 3}, ['a', ['b']])

    def sb_look():
        """Everything that only looks at unlocks."""
        gallery_image_unlocked('x.png')
        music_track_unlocked('x')
        dlc_is_owned('void_chronicles_expansion')
        ell_inventory_summary_rows()
        ell_inventory_collectible_items()
        ell_collectible_preview_slots('plushies')
        ell_collectible_preview_slots('picture_frames')
        ell_sync_collectible_quests()
        _gallery_items_from_list(GALLERY_SECRET_IMAGES)
        redeem_secret_code('NOSUCHCODE')

    def sb_data():
        yield 0.5
        for odd in SB_ODD:
            for name in SB_ENTRIES:
                def looked():
                    sb_player()
                    persistent.dlc_owned_ids = set()
                    setattr(persistent, name, odd)
                    sb_look()
                    return getattr(persistent, name) == odd, getattr(persistent, name)
                sb_check('%s = %r: looking at it works and leaves it as it is' % (name, odd), looked)
        adds = dict(gallery_unlocked_images=lambda: unlock_gallery_image('New.png'), music_room_unlocked_keys=lambda: unlock_music_track('audio/New_Track.mp3'),
                    picture_frames_found=lambda: day1_unlock_picture_frame('picture1', 'secrets/Picture Frames/picture1.png'),
                    plushies_found=lambda: day1_unlock_plushie('cat_plush_1', 'secrets/plushies/kittycat_plush.png'), dlc_owned_ids=lambda: dlc_set_owned('city_nights_pack'))
        new = dict(gallery_unlocked_images='new.png', music_room_unlocked_keys='new_track', picture_frames_found='picture1', plushies_found='cat_plush_1', dlc_owned_ids='city_nights_pack')
        for odd in SB_ODD:
            for name, add in adds.items():
                def added():
                    sb_player()
                    setattr(persistent, name, odd)
                    add()
                    now, kept = getattr(persistent, name), persistent.unlock_data_kept
                    return new[name] in now and kept and kept.get(name) == [odd], (now, kept)
                sb_check('%s = %r: something new is unlocked, and what was there is kept beside it' % (name, odd), added)
        def normal():
            sb_player()
            persistent.dlc_owned_ids = {'city_nights_pack'}
            before = sb_unlocks()
            held = {n: getattr(persistent, n) for n in SB_ENTRIES}
            sb_look()
            same = all(getattr(persistent, n) is held[n] for n in SB_ENTRIES)
            unlock_gallery_image('New.png')
            after = sb_unlocks()
            return same and persistent.unlock_data_kept is None and set(persistent.gallery_unlocked_images) == {SB_FRAME, SB_PLUSH, SB_OTHER, 'new.png'} and all(after[k] == v for k, v in before.items() if k != 'gallery_unlocked_images'), (same, after)
        sb_check('normal unlock data: looking writes nothing, unlocking adds one entry and nothing else', normal)
        for screen in ('extra_menu', 'extra_image_gallery', 'extra_image_gallery_grid', 'extra_character_gallery', 'extra_collections', 'extra_dlc_menu', 'secret_codes'):
            def shows():
                return renpy.get_screen(screen) is not None, 'not shown'
            sb_player()
            for name in SB_ENTRIES:
                setattr(persistent, name, 7)
            renpy.show_screen(screen)
            yield 0.4
            sb_check('the screen %s opens with unreadable data' % screen, shows)
            renpy.hide_screen(screen)
            yield 0.1
        cx_write('results.json', cx.checks)
        yield lambda: renpy.quit(save=False)

    # ---- file: runs in the main menu
    def sb_file():
        plan = cx_read('plan.json')
        yield 1.2
        shown = renpy.get_screen('confirm')
        said = dict(told=sb_texts('confirm'), unlocks=sb_unlocks(), developer=config.developer)
        if shown:
            cx_shot('file-notice-' + plan['name'])
            yield 0.3
            yield lambda: renpy.run(shown.scope['yes_action'])
            yield 1.0
        said['main menu'] = renpy.get_screen('main_menu') is not None
        if plan.get('unlock'):
            sb_player()
        if plan.get('odd'):
            persistent.plushies_found = 7
        said['plushies'] = persistent.plushies_found if persistent.plushies_found == 7 else None
        renpy.save_persistent()
        cx_write('said.json', said)
        yield lambda: renpy.quit()

    # ---- notice
    def sb_notice():
        yield 0.5
        EUI_CONFIRM_FILL['unlock_lost_file'] = dict(name='persistent-unreadable-2026-12-23-235959')
        for lang in ('en_gb', 'de_de', 'fr_fr', 'es_es', 'pt_br'):
            persistent.ui_lang = lang
            for size, big in (('normal', 1.0), ('max', 1.5)):
                renpy.run(Preference('font size', big))          # as Settings does
                renpy.run(Preference('font line spacing', big))
                yield 0.4
                for key in ('unlock_lost_file', 'unlock_lost_file_no_copy', 'unlock_lost_entries'):
                    renpy.show_screen('confirm', key, NullAction())
                    renpy.restart_interaction()
                    yield 0.7
                    shown = renpy.get_screen('confirm')
                    frames = []
                    shown.visit_all(lambda d: frames.append(getattr(d, 'window_size', None)) if type(d).__name__ == 'Window' else None)
                    tall = max(f[1] for f in frames if f)
                    if key == 'unlock_lost_file':
                        heights = globals().setdefault('sb_heights', {})
                        heights[lang, size] = tall
                        if size == 'max':
                            cx_check(lang + ': the text really is larger', tall > heights[lang, 'normal'] * 1.1, heights)
                    words = sb_texts('confirm')
                    own = UI_TEXT[lang]
                    what = '%s, %s, %s: ' % (key, lang, size)
                    cx_check(what + 'fits on the screen', 100 < tall <= 1080 - 40, tall)
                    cx_check(what + 'is in this language, with nothing left open', '{' not in words and own[EUI_CONFIRM_TEXT[key][0]] in words and (key != 'unlock_lost_file' or '235959' in words) and (lang == 'en_gb' or own[EUI_CONFIRM_TEXT[key][1]] != UI_TEXT['en_gb'][EUI_CONFIRM_TEXT[key][1]]), words)
                    if key != 'unlock_lost_entries':
                        cx_shot('%s-%s-%s' % (key, lang, size))
                        yield 0.2
                    renpy.hide_screen('confirm')
                    yield 0.1
        cx_write('results.json', cx.checks)
        yield lambda: renpy.quit(save=False)

    # ---- codes
    def sb_codes():
        plan = cx_read('plan.json')
        release = plan['release']
        yield 0.5
        sb_check('developer mode is ' + ('off' if release else 'on'), lambda: (bool(config.developer) != release, config.developer))
        clears = dict(FOGRESET=dict(gallery_unlocked_images=['set', SB_OTHER], picture_frames_found=['set'], plushies_found=['set'], secret_unlocked=False), MUTEVAULT=dict(music_room_unlocked_keys=['set']))
        for prompts in (True, False):
            persistent.pref_confirm_prompts = prompts
            for code, want in clears.items():
                what = '%s, prompts %s: ' % (code, 'on' if prompts else 'off')
                sb_player()
                before = sb_unlocks()
                sb_code(code)
                yield 0.5
                if release:
                    sb_check(what + 'is not a code in a built game, and nothing changes', lambda: (not renpy.get_screen('confirm') and sb_unlocks() == before and secrets_feedback == L('sv_wrong'), (secrets_feedback, cx_differs(before, sb_unlocks()))))
                    continue
                sb_check(what + 'asks first; nothing has changed yet', lambda: (renpy.get_screen('confirm') is not None and sb_unlocks() == before, (sb_texts('confirm'), cx_differs(before, sb_unlocks()))))
                if prompts and renpy.get_screen('confirm'):
                    cx_shot('ask-' + code.lower())
                    yield 0.3
                if renpy.get_screen('confirm'):
                    sb_answer(False)
                    yield 0.3
                sb_check(what + 'Cancel changes nothing', lambda: (not renpy.get_screen('confirm') and sb_unlocks() == before and not persistent.unlock_reset_backup, cx_differs(before, sb_unlocks())))
                sb_player()
                sb_code(code)
                yield 0.3
                if renpy.get_screen('confirm'):
                    sb_answer(True)
                    yield 0.3
                sb_check(what + 'Yes clears exactly what it names', lambda: (sb_unlocks() == dict(before, **want), cx_differs(dict(before, **want), sb_unlocks())))
                def undone():
                    unlock_gallery_image('Later.png')
                    unlock_music_track('Later_Track')
                    unlock_reset_undo()
                    now = sb_unlocks()
                    expected = dict(before, gallery_unlocked_images=cx_plain({SB_FRAME, SB_PLUSH, SB_OTHER, 'later.png'}), music_room_unlocked_keys=cx_plain({'academy_window', 'little_lights', 'later_track'}))
                    return now == expected and not persistent.unlock_reset_backup, cx_differs(expected, now)
                sb_check(what + 'Undo brings all of it back and keeps what was found since', undone)
        persistent.pref_confirm_prompts = True
        if not release:
            def twice():
                sb_player()
                unlock_reset('FOGRESET')
                unlock_gallery_image('secrets/Picture Frames/picture1.png')
                unlock_reset('FOGRESET')
                unlock_reset('MUTEVAULT')
                unlock_reset_undo()
                return set(persistent.gallery_unlocked_images) == {SB_FRAME, SB_PLUSH, SB_OTHER} and set(persistent.plushies_found) == {'cat_plush_1'} and set(persistent.music_room_unlocked_keys) == {'academy_window', 'little_lights'}, sb_unlocks()
            sb_check('two resets in a row, of both kinds: Undo still brings everything back', twice)
            def odd():
                sb_player()
                persistent.plushies_found = 7
                unlock_reset('FOGRESET')
                return set(persistent.plushies_found) == set() and persistent.unlock_data_kept == {'plushies_found': [7]}, (persistent.plushies_found, persistent.unlock_data_kept)
            sb_check('a reset keeps a copy of data it can\'t read', odd)
        # STARFALL, on a new profile and on a used one
        for used in (False, True):
            who = 'a used profile' if used else 'a new profile'
            sb_player()
            if not used:
                persistent.gallery_unlocked_images, persistent.picture_frames_found, persistent.plushies_found, persistent.secret_unlocked = set(), set(), set(), False
            before, story = sb_unlocks(), cx_story()
            frames = cx_plain(persistent.achievement_sets)
            def star():
                sb_code('STARFALL')
                items = {i['name']: i['unlocked'] for i in _gallery_items_from_list(GALLERY_SECRET_IMAGES)}
                return items == {'Picture Frame 1': True, 'Kittycat Plush': True}, items
            sb_check('STARFALL, %s: both secret pictures are unlocked' % who, star)
            sb_check('STARFALL, %s: the Secret Images card opens' % who, lambda: (persistent.secret_unlocked is True, persistent.secret_unlocked))
            def rest():
                now = sb_unlocks()
                leave = ('gallery_unlocked_images', 'secret_unlocked', 'secret_codes_redeemed')
                return not cx_differs(before, now, leave) and cx_story() == story and cx_plain(persistent.achievement_sets) == frames and set(before['gallery_unlocked_images'][1:]) <= set(persistent.gallery_unlocked_images), (cx_differs(before, now, leave), cx_differs(story, cx_story()))
            sb_check('STARFALL, %s: collectibles, quests, achievements and everything else are as they were' % who, rest)
            sb_check('STARFALL, %s: it is written down as redeemed, and nothing else is' % who, lambda: (persistent.secret_codes_redeemed == {'STARFALL'}, persistent.secret_codes_redeemed))
            sb_check('STARFALL, %s: a second time does no harm' % who, star)
            def message():
                return '2' in secrets_feedback, secrets_feedback
            sb_check('STARFALL, %s: the screen says how many' % who, message)
        def melody():
            sb_player()
            sb_code('MELODYKEY')
            return {'academy_window', 'little_lights', 'magical_hallways'} <= set(persistent.music_room_unlocked_keys), len(persistent.music_room_unlocked_keys)
        sb_check('MELODYKEY still unlocks the music', melody)
        for flag in (False, True):
            def void():
                sb_player()
                persistent.secret_cheats_unlocked = flag
                sb_code('VOIDMODE')
                return persistent.secret_cheats_unlocked is flag and secrets_feedback == L('sv_wrong') and not persistent.secret_codes_redeemed, (persistent.secret_cheats_unlocked, secrets_feedback)
            sb_check('VOIDMODE is not offered; a stored flag (%s) stays' % flag, void)
        # The screen
        sb_player()
        persistent.unlock_reset_backup = None
        store.secrets_feedback = 'Enter a secret code to unlock special content.'
        renpy.show_screen('secret_codes')
        yield 0.6
        words = sb_texts('secret_codes')
        cx_shot('secrets')
        yield 0.3
        if release:
            sb_check('the screen names no code; the two that work are not discovered yet', lambda: (not any(c in words for c in SECRET_CODE_DATA) and words.count(L('sv_unknown')) == 2 and 'Developer' not in words, words))
        else:
            sb_check('the screen lists the codes that work, for the developer', lambda: (all(c in words for c in ('STARFALL', 'MELODYKEY', 'FOGRESET', 'MUTEVAULT')) and 'VOIDMODE' not in words, words))
        sb_check('no Undo button while there is nothing to undo', lambda: ('undo' not in words.lower(), words))
        if not release:
            def reset_now():
                unlock_reset('FOGRESET')
                return True, ''
            sb_check('a reset for the screen test', reset_now)
            renpy.restart_interaction()
            yield 0.5
            cx_shot('secrets-undo')
            yield 0.3
            words = sb_texts('secret_codes')
            sb_check('the Undo button is there after a reset', lambda: ('undo' in words.lower(), words))
        renpy.hide_screen('secret_codes')
        cx_write('results.json', cx.checks)
        yield lambda: renpy.quit(save=False)

    # ---- dlc
    def sb_dlc():
        release = cx_read('plan.json')['release']
        yield 0.5
        sb_check('developer mode is ' + ('off' if release else 'on'), lambda: (bool(config.developer) != release, config.developer))
        def playable(i):
            action = dlc_item_action(i, dlc_is_owned(i))
            return type(action).__name__ == 'Confirm'
        paid = [i['id'] for i in DLC_ITEMS if i['type'] != 'free']
        people = [('a new player', set()), ('somebody with entries from the panel', {'starlit_paws_dlc', 'void_chronicles_expansion'}), ('somebody with the old name of Summer Festival', {'academy_window_pack'}), ('somebody with every entry', {i['id'] for i in DLC_ITEMS})]
        for who, stored in people:
            persistent.dlc_owned_ids = set(stored)
            sb_check(who + ': Summer Festival can be played', lambda: (playable('summer_festival_dlc'), dlc_is_owned('summer_festival_dlc')))
            starlit = not release and 'starlit_paws_dlc' in stored
            sb_check(who + (': Starlit Paws can be played, as this is the developer and it was granted in the panel' if starlit else ': Starlit Paws can\'t be started yet'), lambda: (playable('starlit_paws_dlc') == starlit, playable('starlit_paws_dlc')))
            sb_check(who + ': nothing else can be started', lambda: (not any(playable(i['id']) for i in DLC_ITEMS if i['id'] not in ('summer_festival_dlc', 'starlit_paws_dlc')), ''))
            sb_check(who + ': paid and supporter entries are owned only where that is stored', lambda: ([i for i in paid if dlc_is_owned(i)] == [i for i in paid if i in stored], [i for i in paid if dlc_is_owned(i)]))
            renpy.show_screen('extra_dlc_menu')
            yield 0.5
            words = sb_texts('extra_dlc_menu')
            sb_check(who + ': the three free entries without a finished story say Coming soon', lambda: (words.count(L('dlc_coming_soon')) == 3 and words.count(L('dl_available')) == 2 and 'Not Owned' not in words, words))
            if who == people[0][0]:
                cx_shot('dlc')
                yield 0.3
            for name, action in sb_actions('extra_dlc_menu'):
                if name == 'ToggleScreenVariable':
                    break
            else:
                action = None
            if release:
                sb_check(who + ': there is no developer button', lambda: (action is None and 'Developer' not in words, words))
                renpy.hide_screen('extra_dlc_menu')
                renpy.show_screen('extra_dlc_menu')
                yield 0.3
                renpy.get_screen('extra_dlc_menu').scope['show_dlc_dev'] = True
                renpy.restart_interaction()
                yield 0.3
                sb_check(who + ': and no panel, even when it is asked for', lambda: ('Debug' not in sb_texts('extra_dlc_menu'), ''))
            else:
                sb_check(who + ': the developer button is there', lambda: (action is not None, words))
            renpy.hide_screen('extra_dlc_menu')
            yield 0.2
            sb_check(who + ': what is stored is exactly as it was', lambda: (persistent.dlc_owned_ids == stored, persistent.dlc_owned_ids))
        # Summer Festival really starts, from a player who owns nothing.
        persistent.dlc_owned_ids = set()
        yield lambda: renpy.run(ShowMenu('extra_dlc_menu'))
        yield 0.5
        def start():
            action = dlc_item_action('summer_festival_dlc', dlc_is_owned('summer_festival_dlc'))
            renpy.run(action)
            return True, ''
        sb_check('Summer Festival is asked for', start)
        yield 0.4
        shown = renpy.get_screen('confirm')
        if shown:
            yield lambda: renpy.run(shown.scope['yes_action'])
            yield 1.0
            for _i in range(3):
                if renpy.get_screen('say') and cx_story()['(line)'][1]:
                    break
                yield 'next'
                yield 0.4
        sb_check('and its first line is on the screen', lambda: (persistent.last_played_dlc == 'summer_festival_dlc' and cx_story()['(line)'] is not None and 'Summer Festival' in cx_story()['(line)'][1], cx_story()['(line)']))
        # Every route to its end; at the end "play another route" goes back to the choice of heroine.
        for route in range(3):
            chosen, lines, end = [], [], None
            for _i in range(120):
                choice = renpy.get_screen('choice')
                if choice:
                    items = choice.scope['items']
                    pick = route if len(items) == 3 and not chosen else 0
                    chosen.append(items[pick].caption)
                    if end:
                        yield lambda: renpy.run(items[0].action)
                        yield 0.8
                        break
                    yield lambda: renpy.run(items[pick].action)
                    yield 0.3
                    continue
                line = cx_story()['(line)']
                if line and line[1] and (not lines or lines[-1] != line[1]):
                    lines.append(line[1])
                    end = end or ('Route Completed' in line[1] and line[1])
                yield 'next'
                yield 0.12
            sb_check('Summer Festival, route %d can be played to its end' % (route + 1), lambda: (end and chosen[0] in end and len(lines) > 5, (chosen, lines[-3:])))
        sb_check('playing it stores no ownership', lambda: (persistent.dlc_owned_ids == set(), persistent.dlc_owned_ids))
        cx_write('results.json', cx.checks)
        yield lambda: renpy.quit(save=False)

    # ---- bag
    def sb_bag():
        yield 0.5
        def bag(slots=28, usable=7, items=0):
            store.inventory = Inventory(slot_count=slots, unlocked_slots=usable)
            for n in range(items):
                inventory.slots[n]['thing_%02d' % n] = n + 1
        def facts():
            return [inventory.slot_count, inventory.unlocked_slots, [dict(s) for s in inventory.slots]]
        screen = [s for s in ('inventory_menu', 'ell_inventory_menu', 'custom_inventory_menu', 'inventory_screen', 'inventory_hub') if renpy.has_screen(s)]
        cx_check('the inventory screen is known', len(screen) == 1, screen)
        def opened():
            renpy.show_screen(screen[0])
        cases = [('32 slots, all usable and full', dict(slots=32, usable=32, items=32), None), ('28 slots, 12 usable, 12 items', dict(usable=12, items=12), None), ('the normal bag, 5 items', dict(items=5), None),
                 ('the normal bag, empty', dict(), None), ('the normal bag, full', dict(items=7), None), ('12 slots from damaged data', dict(slots=12, usable=3, items=3), (28, 7)), ('40 slots, 20 usable', dict(slots=40, usable=20, items=20), None)]
        for name, made, want in cases:
            bag(**made)
            before = facts()
            for _i in range(2):
                opened()
                yield 0.5
                renpy.hide_screen(screen[0])
                yield 0.2
            after = facts()
            if want is None:
                cx_check(name + ': opened twice, not changed at all', after == before, (before[:2], after[:2], sum(map(len, before[2])), sum(map(len, after[2]))))
            else:
                cx_check(name + ': grows to the normal size and keeps every item', tuple(after[:2]) == want and len(after[2]) == want[0] and after[2][:12] == before[2], after)
        bag(items=5)
        inventory.slots[2].clear()
        before = facts()
        opened()
        yield 0.4
        renpy.hide_screen(screen[0])
        yield 0.2
        cx_check('an empty place between two items stays where it is', facts() == before, facts())
        bag()
        inventory.increase_slot_count(4)
        inventory.unlock_slots(25)
        for n in range(32):
            inventory.add_item('thing_%02d' % n, 1, notify=False)
        opened()
        yield 0.4
        renpy.hide_screen(screen[0])
        yield 0.2
        cx_check('a bag made bigger by the story: all 32 items, all 32 slots, and 1 more of an item fits', inventory.total_item_count() == 32 and inventory.unlocked_slots == 32 and inventory.add_item('thing_00', 1, notify=False) == 1, facts()[:2])
        before = facts()
        yield 'next'
        yield 0.3
        cx_save('1-1')
        bag()
        yield lambda: renpy.load('1-1')
        yield 0.8
        cx_check('and it is the same after saving and loading', facts() == before, facts()[:2])
        cx_write('results.json', cx.checks)
        yield lambda: renpy.quit(save=False)

    # ---- music
    SB_LAYOUTS = ('music_room3_legacy', 'music_room2', 'music_room', 'music_room4', 'music_room5')      # Layout 1 to 5

    def sb_music():
        release = cx_read('plan.json')['release']
        yield 1.0
        sb_check('developer mode is ' + ('off' if release else 'on'), lambda: (bool(config.developer) != release, config.developer))
        persistent.music_room_unlocked_keys = {'academy_window'}
        before = cx_player()

        def button(screen, words):
            found = []
            renpy.get_screen(screen).visit_all(lambda d: found.append(d) if getattr(d, 'action', None) is not None and ' '.join(' '.join(w) for w in cx_texts(d)).strip().lower() == words else None)
            return found[0] if found else None

        def usable(widget):
            # Whole on the screen, reached by keyboard and controller, and what a click on its middle lands on.
            at = [f for f in renpy.display.focus.focus_list if f.widget is widget and f.x is not None]
            if not at:
                return False, 'not on the screen'
            f = at[0]
            hit = renpy.display.render.focus_at_point(int(f.x + f.w / 2), int(f.y + f.h / 2))
            return f.x >= 0 and f.y >= 0 and f.x + f.w <= config.screen_width and f.y + f.h <= config.screen_height and f.h >= 40 and hit is not None and hit.widget is widget, (f.x, f.y, f.w, f.h, hit and hit.widget is widget)

        def opened():
            # Extras, then its own music button.
            renpy.run([a for n, a in sb_actions('extra_menu') if n == 'ShowMenu' and a.screen == 'music_room3'][0])

        for name, size, spacing in (('normal', 1.0, 1.0), ('125 %', 1.25, 1.0), ('150 %', 1.5, 1.0), ('largest', 1.5, 1.5)):
            if name != 'normal' and not release:
                break
            renpy.run(Preference('font size', size))
            renpy.run(Preference('font line spacing', spacing))
            yield lambda: renpy.run(ShowMenu('extra_menu'))
            yield 0.2
            yield opened
            yield 0.3
            what = 'text ' + name + ': '
            words = sb_texts('music_room3')
            ways = [a.screen for n, a in sb_actions('music_room3') if n == 'ShowMenu']
            cx_shot('music-' + name.replace(' %', ''))
            yield 0.2
            if release:
                sb_check(what + 'there is no layout panel', lambda: ('layout' not in words.lower() and 'Developer' not in words, words))
                sb_check(what + 'the only way out is to Extras', lambda: (ways == ['extra_menu'], ways))
            else:
                sb_check(what + 'a developer has a button to the five old layouts', lambda: ('five old layouts' in words and set(ways) == {'extra_menu', 'music_room3_legacy'}, ways))
            back = renpy.get_widget('music_room3', 'mu_back')
            sb_check(what + 'Return is whole on the screen and can be clicked and focused', lambda: usable(back))
            sb_check(what + 'the three categories can be used', lambda: (all(usable(renpy.get_widget('music_room3', 'mu_kind%d' % n))[0] for n in range(3)), [usable(renpy.get_widget('music_room3', 'mu_kind%d' % n)) for n in range(3)]))
            yield lambda: renpy.run(back.action)
            yield 0.2
            sb_check(what + 'Return leads to Extras', lambda: (renpy.get_screen('extra_menu') and not renpy.get_screen('music_room3') and not renpy.get_screen('main_menu'), ''))
        renpy.run(Preference('font size', 1.0))
        renpy.run(Preference('font line spacing', 1.0))
        for number, screen in enumerate(SB_LAYOUTS, 1):
            if release:             # nothing leads here; even so, no panel
                yield lambda: renpy.run(ShowMenu(screen, mr=music_room))
                yield 0.2
                sb_check('Layout %d, opened by the test: no panel' % number, lambda: (renpy.get_screen(screen) and 'LAYOUT SELECT' not in sb_texts(screen), ''))
            else:
                yield lambda: renpy.run(ShowMenu('music_room3_legacy', mr=music_room))
                yield 0.2
                yield lambda: renpy.run(button('music_room3_legacy', 'layout %d' % number).action)
                yield 0.2
                sb_check('Layout %d opens from the panel and has the panel too' % number, lambda: (renpy.get_screen(screen) and 'LAYOUT SELECT' in sb_texts(screen), ''))
        changed = cx_differs(cx_player(), before, ())
        cx_check('unlocks, achievements, collectibles, DLC and settings are as they were', not changed, changed)
        cx_write('results.json', cx.checks)
        yield lambda: renpy.quit(save=False)

    if cx_os.path.exists(cx_os.path.join(config.basedir, 'at-main-menu.txt')):
        cx.run = (sb_music if open(cx_os.path.join(config.basedir, 'part.txt')).read() == 'music' else sb_file)()

label _sb_start:
    python:
        main_menu = False
        set_mc_gender('female')
        mc_first_name = 'Mirae'
        mc_profile_done = True
        _sb_part = open(cx_os.path.join(config.basedir, 'part.txt')).read()
        cx.run = dict(data=sb_data, notice=sb_notice, codes=sb_codes, dlc=sb_dlc, bag=sb_bag)[_sb_part]()
    "..."
    while True:
        "..."
'''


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
    at_menu = {k: v for k, v in env.items() if k != 'RENPY_SKIP_MAIN_MENU'}
    failed = []

    def run(project, part, wants, env=env):
        (project / 'part.txt').write_text(part)
        (project / wants).unlink(missing_ok=True)
        done = run_game(command, project, env, 'serious', 240)
        if done.returncode or not (project / wants).exists():
            failure_details(project, 'serious')
            raise SystemExit('the run "{}" stopped (exit {})'.format(part, done.returncode))
        return json.loads((project / wants).read_text())

    def damaged_file(project):
        """The file of unlocks and settings, damaged in three ways, between two starts of the game."""
        checks = []
        saves = project / 'isolated-saves'
        (project / 'at-main-menu.txt').write_text('')

        def start(name, **plan):
            (project / 'plan.json').write_text(json.dumps(dict(plan, name=name)))
            return run(project, 'file', 'said.json', at_menu)

        def copies():
            return sorted(p for p in saves.glob('persistent-unreadable-*'))

        def check(name, ok, detail=''):
            checks.append(dict(name=name, ok=bool(ok), detail='' if ok else str(detail)[:1200]))

        first = start('first')
        check('a first start: the main menu, no message, no copy', first['main menu'] and not first['told'] and not copies(), (first, copies()))
        start('used', unlock=True)
        good = (saves / 'persistent').read_bytes()
        again = start('again')
        check('a normal start: the unlocks are there, no message, no copy', again['unlocks']['plushies_found'] == ['set', 'cat_plush_1'] and not again['told'] and not copies(), (again, copies()))
        ways = [('cut short', good[:len(good) // 2]), ('filled with zeros, as after a power cut', b'\0' * len(good)), ('changed in the middle', good[:200] + bytes(b ^ 0x55 for b in good[200:400]) + good[400:])]
        for number, (name, data) in enumerate(ways, 1):
            for p in copies():
                p.unlink()
            shutil.rmtree(project / 'game/saves', ignore_errors=True)          # the engine's second copy
            (saves / 'persistent').write_bytes(data)
            (saves / 'persistent.new').unlink(missing_ok=True)
            said = start('damaged-%d' % number)
            kept = copies()
            check(name + ': exactly one copy was kept, byte for byte', len(kept) == 1 and kept[0].read_bytes() == data, [(p.name, p.stat().st_size) for p in kept])
            check(name + ': the player is told, with the name of the copy, and the main menu opens after that', said['told'] and kept and kept[0].name in said['told'] and said['main menu'], said)
            said = start('after-%d' % number)
            check(name + ': the next start is normal, and the copy is still there', not said['told'] and copies() == kept and said['main menu'], (said['told'], copies()))
        # The second copy in <game>/saves is good: nothing is lost, so there is nothing to tell.
        for p in copies():
            p.unlink()
        (saves / 'persistent').write_bytes(ways[0][1])
        (project / 'game/saves').mkdir(exist_ok=True)
        (project / 'game/saves/persistent').write_bytes(good)
        said = start('second')
        check('damaged, but the engine\'s second copy is good: unlocks are there, the damaged one is kept, no message', said['unlocks']['plushies_found'] == ['set', 'cat_plush_1'] and not said['told'] and len(copies()) == 1, (said, copies()))
        for p in copies():
            p.unlink()
        # No copy can be made.
        shutil.rmtree(project / 'game/saves', ignore_errors=True)
        (saves / 'persistent').write_bytes(ways[0][1])
        (project / 'disk-full.txt').write_text('')
        said = start('disk-full', unlock=True)
        (project / 'disk-full.txt').unlink()
        check('no copy can be made: the player is told, and the only file is not written over', said['told'] and 'No copy could be made' in said['told'] and said['main menu'] and (saves / 'persistent').read_bytes() == ways[0][1] and not copies(), (said, (saves / 'persistent').stat().st_size))
        # One entry that can't be read, in a good file.
        (saves / 'persistent').write_bytes(good)
        start('odd', odd=True)
        said, later = start('entry'), start('entry-later')
        check('one unreadable entry: the player is told once', said['told'] and 'Nothing was erased' in said['told'] and said['main menu'] and not later['told'] and later['main menu'], (said['told'], later['told']))
        check('and it is still there, as it was', said['plushies'] == later['plushies'] == 7, (said['plushies'], later['plushies']))
        return checks

    for part in args.part or PARTS:
        began = time.time()
        kind, _, build = part.partition(':')
        with tempfile.TemporaryDirectory(prefix='ell-serious-') as temp:
            project = Path(temp) / 'project'
            snapshot(args.game, project / 'game')
            if build == 'release':
                (project / 'game/script_version.txt').write_text('(8, 5, 3, 26051504)', encoding='utf-8')
            (project / 'game/zz_sb_test.rpy').write_text(HARNESS, encoding='utf-8')
            patch_start(project, '_sb_start')
            (project / 'plan.json').write_text(json.dumps(dict(release=build == 'release')))
            done = launch(command, project, 'compile', env, 150)
            if done.returncode or (project / 'errors.txt').exists():
                failure_details(project, 'serious')
                raise SystemExit('does not compile')
            if kind == 'music':
                (project / 'at-main-menu.txt').write_text('')
            checks = damaged_file(project) if kind == 'file' else run(project, kind, 'results.json', at_menu if kind == 'music' else env)
            for shot in (project / 'shots').glob('*.png'):
                shutil.copy2(shot, out / 'screenshots' / (part.replace(':', '-') + '-' + shot.name))
        bad = [c for c in checks if not c['ok']]
        failed += bad
        for c in bad:
            print('FAIL [{}] {}  {}'.format(part, c['name'], c['detail'][:600]))
        print('{:<18} {:>3} of {:>3} checks passed, {:.0f} s'.format(part, len(checks) - len(bad), len(checks), time.time() - began), flush=True)
        report[part] = dict(checks=checks, seconds=round(time.time() - began, 1))
        report_path.write_text(json.dumps(report, indent=1), encoding='utf-8')
    total = sum(len(r['checks']) for r in report.values())
    print('{} of {} checks passed'.format(total - sum(not c['ok'] for r in report.values() for c in r['checks']), total))
    if failed:
        raise SystemExit('{} check(s) failed'.format(len(failed)))
    print('All checks for the serious bugs passed.')


if __name__ == '__main__':
    tool(main)
