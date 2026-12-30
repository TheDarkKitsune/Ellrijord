"""UI Pass 2 Phase C, Stage 1: News, Extras, Collections, Characters, Gallery, Achievements, Music room, DLC library, Secrets Vault.

    python -B tools/test_ui_c1.py --sdk ../renpy-8.5.1-sdk --output output/ui-pass2/c1/now                     every part
    python -B tools/test_ui_c1.py --sdk ... --output ... --part work:ways --part fit:de_de                     only these

work:ways        Every page opens from Extras and leads back to it: with its button, Esc and the controller. News too. Looking changes no data.
work:states      Empty, locked and unlocked in News, Gallery, Collections and Achievements; the earned popup; Platinum is never shown as earnable.
work:use         The Music room, the DLC library and the Secrets Vault are used as a player uses them; nothing of the developer's is there.
reach:<n>        Every control of a third of the pages is reached with the arrow keys and with a controller, and is in view when it is.
fit:<language>   Nothing leaves its card, its button or the screen in this language, at normal and at the largest text; high contrast too.

What a built game shows is also in test_serious_bugs.py (codes, dlc and music, ":release").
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
from test_ui_b2 import check_size
from test_ui_b3 import busy_picture
from test_ui_b3b import HARNESS as B3B_HARNESS
from test_ui_pass2 import ROOT, failure_details, patch_start, run_game

LANGUAGES = ['en_gb', 'de_de', 'fr_fr', 'es_es', 'pt_br']
PARTS = ['work:ways', 'work:states', 'work:use', 'reach:1', 'reach:2', 'reach:3'] + ['fit:' + code for code in LANGUAGES]

HARNESS = B3B_HARNESS + r'''
init 1000 python:
    EC1_FRAME, EC1_PLUSH = 'secrets/picture frames/picture1.png', 'secrets/plushies/kittycat_plush.png'
    EC1_REAL = ['ell_fishing_first', 'ell_fishing_full', 'ell_fishing_legend', 'picture_frame_hunter_25']
    EC1_POSTS = [dict(id='t1', title='Example post one', category='update', date='20 Dec', image='gui/news/update_image.png', body='An example of a longer post, with enough words to need more than one line. ' * 2, points=['A first point', 'A second point']),
                 dict(id='t2', title='Example post two', body='Without a date, a category or a picture.')]
    EC1_PAGES = [('gallery', 'extra_image_gallery', 'gl_back'), ('dlc', 'extra_dlc_menu', 'dl_back'), ('vault', 'secret_codes', 'sv_back'), ('achievements', 'achievement_gallery', 'ac_back'),
                 ('collections', 'extra_collections', 'cl_back'), ('characters', 'extra_characters', 'ch_back'), ('music', 'music_room3', 'mu_back')]

    def ec1_player(kind):
        persistent.gallery_unlocked_images = dict(none=set(), some={EC1_FRAME}, all={EC1_FRAME, EC1_PLUSH})[kind]
        persistent.secret_unlocked = kind != 'none'
        persistent.picture_frames_found = set() if kind == 'none' else {'picture1'}
        persistent.plushies_found = {'cat_plush_1'} if kind == 'all' else set()
        keys = [music_track_key(s.path) for s in music_room.get_tracklist(all_tracks=True)]
        persistent.music_room_unlocked_keys = dict(none=set(), some={'academy_window', 'rooftop_universe'}, all=set(keys))[kind]
        persistent.secret_codes_redeemed = dict(none=set(), some={'STARFALL'}, all={'STARFALL', 'MELODYKEY'})[kind]
        persistent.achievement_timestamp, persistent.achievement_sets = {}, {}
        for a in Achievement.all_achievements:
            achievement.clear(a.id)
        if kind != 'none':
            persistent.achievement_sets['picture_frame_hunter_25'] = {'picture1'}
            achievement.progress('picture_frame_hunter_25', 1)
            for i, a in enumerate(EC1_REAL[:1] if kind == 'some' else EC1_REAL):
                achievement.grant(a)
                persistent.achievement_timestamp[a] = 1766480000 + 86400 * i

    def ec1_data():
        """What is kept for all saves together, and which achievements are earned."""
        rv = {}
        for k, v in vars(persistent).items():
            if not k.startswith('_'):
                rv[k] = sorted(map(repr, v)) if isinstance(v, (set, frozenset)) or type(v).__name__ == 'RevertableSet' else repr(v)
        rv['(earned)'] = [a.id for a in Achievement.all_achievements if a.has()]
        return rv

    def ec1_differs(a, b):
        return {k: (a.get(k), b.get(k)) for k in set(a) | set(b) if a.get(k) != b.get(k)}

    def ec1_scope(screen, **values):
        renpy.get_screen(screen).scope.update(values)
        renpy.restart_interaction()
        return 0.35

    def ec1_open(screen, wait=0.7, **kwargs):
        eb4.do = ShowMenu(screen, **kwargs)
        return wait

    def ec1_text(screen):
        return ' | '.join(eb4_words(screen)) if renpy.get_screen(screen) else ''

    def ec1_ids(screen):
        return [i for i in renpy.get_screen(screen).widgets if i]

    # ------------------------------------------------------------ ways
    def ec1_ways():
        yield 0.4
        config.developer = False
        for kind in ('none', 'all'):
            ec1_player(kind)
            store.main_menu = True
            before = ec1_data()
            yield ec1_open('extra_menu')
            for page, screen, back in EC1_PAGES + ([('credits', 'extra_credits_board', 'cr_back')] if kind == 'none' else []):
                for way, leave in (('its button', None), ('Esc', lambda: eb4_key(EB4_ESC, 0.5)), ('the controller', lambda: eb2_pad('pad_b_press'))):
                    if way != 'its button' and kind == 'all':
                        continue
                    # The menus fade into each other for half a second (config.intra_transition), and take no key while they do.
                    yield from eb4_press_id('extra_menu', 'ex_' + page, 0.8 if leave else 0.5)
                    eb2_check('%s: %s opens from Extras' % (kind, page), renpy.get_screen(screen) and not renpy.get_screen('extra_menu'), sorted(renpy.get_showing_tags('screens')))
                    if leave:
                        leave()
                        yield 0.5
                    else:
                        yield from eb4_press_id(screen, back, 0.5)
                    eb2_check('%s: %s leads back to Extras with %s' % (kind, page, way), renpy.get_screen('extra_menu') and not renpy.get_screen(screen), sorted(renpy.get_showing_tags('screens')))
                    if not renpy.get_screen('extra_menu'):
                        yield ec1_open('extra_menu')
            changed = ec1_differs(before, ec1_data())
            eb2_check(kind + ': looking at every page changed no unlocks, achievements or settings', not changed, changed)
        for screen, back in (('extra_menu', 'ex_back'), ('news_updates', 'nw_back')):
            for way in ('its button', 'Esc', 'the controller'):
                yield ec1_open(screen)
                if way == 'its button':
                    yield from eb4_press_id(screen, back, 1.0)
                elif way == 'Esc':
                    yield eb4_key(EB4_ESC, 1.0)
                else:
                    eb2_pad('pad_b_press')
                    yield 1.0
                eb2_check('%s leads to the main menu with %s' % (screen, way), renpy.get_screen('main_menu') and not renpy.get_screen(screen), sorted(renpy.get_showing_tags('screens')))
        # The old names still open the new pages.
        for screen, args, kind in (('extra_character_gallery', {}, 'gl_characters'), ('extra_image_gallery_grid', dict(initial_tab='secret'), 'gl_secret'), ('extra_image_gallery_grid', dict(initial_tab='nonsense'), 'gl_all')):
            yield ec1_open(screen, **args)
            eb2_check('%s %s opens the Gallery there' % (screen, args), L(kind) in ec1_text(screen), ec1_text(screen))
        eb3.goto = '_eb2_done'
        yield 0.3

    # ------------------------------------------------------------ states
    def ec1_states():
        yield 0.4
        config.developer = False
        store.main_menu = True
        # News
        ec1_player('none')
        persistent.news_read = None
        before = ec1_data()
        yield ec1_open('news_updates')
        eb2_check('News without posts says so, and offers the roadmap', L('nw_none') in ec1_text('news_updates') and 'nw_roadmap' in ec1_ids('news_updates'), ec1_text('news_updates'))
        eb2_check('looking at News without posts writes nothing', not ec1_differs(before, ec1_data()), ec1_differs(before, ec1_data()))
        store.NEWS_POSTS = EC1_POSTS
        yield ec1_open('news_updates')
        text = ec1_text('news_updates')
        eb2_check('News shows the posts', 'Example post one' in text and 'Example post two' in text, text)
        yield from eb4_press_id('news_updates', 'nw_row_t2', 0.4)
        eb2_check('an opened post counts as read', 't2' in set(persistent.news_read or ()), persistent.news_read)
        yield from eb4_press_id('news_updates', 'nw_mark', 0.4) if 't1' not in set(persistent.news_read or ()) else iter(())
        eb2_check('all of them can be marked as read', set(persistent.news_read) >= {'t1', 't2'}, persistent.news_read)
        eb2_check('News changed nothing but what was read', set(ec1_differs(before, ec1_data())) == {'news_read'}, ec1_differs(before, ec1_data()))
        store.NEWS_POSTS, persistent.news_read = [], None

        # Gallery
        for kind, have in (('none', 0), ('some', 1), ('all', 2)):
            ec1_player(kind)
            yield ec1_open('extra_image_gallery')
            s, text = 'extra_image_gallery', ec1_text('extra_image_gallery')
            eb2_check('Gallery, %s: %d of 2' % (kind, have), L('gl_count').format(count=have, total=2) in text, text)
            eb2_check('Gallery, %s: a locked picture has no name' % kind, ('Picture Frame 1' in text, 'Kittycat Plush' in text) == (have > 0, have > 1), text)
            eb2_check('Gallery, %s: View full screen only for a picture that was found' % kind, (renpy.get_widget(s, 'gl_open') is not None) == (have > 0), '')
            for show, count in (('unlocked', have), ('locked', 2 - have)):
                yield ec1_scope(s, gl_show=show)
                tiles = [i for i in ec1_ids(s) if i in ('gl_secret0', 'gl_secret1')]
                eb2_check('Gallery, %s: the filter "%s" shows %d' % (kind, show, count), len(tiles) == count and (count or L('gl_none_' + show) in ec1_text(s)), (tiles, ec1_text(s)))
            yield ec1_scope(s, gl_show='all')
            if have == 1:
                yield from eb4_press_id(s, 'gl_secret1', 0.3)
                yield from eb4_press_id(s, 'gl_secret1', 0.4)
                eb2_check('Gallery: a locked picture can\'t be opened', not renpy.get_screen('extra_gallery_lightbox'), '')
                yield from eb4_press_id(s, 'gl_secret0', 0.3)
                yield from eb4_press_id(s, 'gl_open', 0.5)
                eb2_check('viewer: the only picture has no Previous and Next', renpy.get_screen('extra_gallery_lightbox') and renpy.get_widget('extra_gallery_lightbox', 'lb_after') is None, '')
                yield eb4_key(EB4_ESC, 0.4)
            if have == 2:
                box = 'extra_gallery_lightbox'
                yield from eb4_press_id(s, 'gl_secret0', 0.4)      # it is the chosen one already: this opens it
                eb2_check('viewer: pressing the chosen picture opens it', renpy.get_screen(box) and 'Picture Frame 1' in ec1_text(box), ec1_text(box))
                import pygame_sdl2 as pygame
                for name, press, want in (('Right', lambda: eb4_key(pygame.K_RIGHT, 0), 'Kittycat Plush'), ('Right at the end', lambda: eb4_key(pygame.K_RIGHT, 0), 'Picture Frame 1'), ('Left at the start', lambda: eb4_key(pygame.K_LEFT, 0), 'Kittycat Plush'),
                                          ('right shoulder', lambda: eb2_pad('pad_rightshoulder_press'), 'Picture Frame 1'), ('left shoulder', lambda: eb2_pad('pad_leftshoulder_press'), 'Kittycat Plush')):
                    press()
                    yield 0.4
                    eb2_check('viewer: ' + name, want in ec1_text(box), ec1_text(box))
                for name, press in (('Esc', lambda: eb4_key(EB4_ESC, 0)), ('the controller', lambda: eb2_pad('pad_b_press'))):
                    if not renpy.get_screen(box):
                        yield from eb4_press_id(s, 'gl_open', 0.5)
                    press()
                    yield 0.5
                    eb2_check('viewer: %s closes it, and only it' % name, renpy.get_screen(s) and not renpy.get_screen(box), sorted(renpy.get_showing_tags('screens')))
            for tab in ('character', 'gameplay', 'extra'):
                yield ec1_scope(s, gl_kind=tab, gl_key=None)
                eb2_check('Gallery, %s: %s has no made-up pictures' % (kind, tab), len(eui_gallery_pictures(tab)) or (L('gl_none_body') in ec1_text(s) and not [i for i in ec1_ids(s) if i.startswith('gl_' + tab)]), ec1_ids(s))

            # Collections
            yield ec1_open('extra_collections')
            text = ec1_text('extra_collections')
            eb2_check('Collections, %s: what was found is counted' % kind, L('coll_found').format(count=have) in text, text)
            eb2_check('Collections, %s: three say they come later' % kind, text.count(L('coll_later')) >= 3, text)

            # Achievements
            yield ec1_open('achievement_gallery')
            earned = dict(none=0, some=1, all=4)[kind]
            text = ec1_text('achievement_gallery')
            rows = [i for i in ec1_ids('achievement_gallery') if i in ['ac_' + a.id for a in Achievement.all_achievements]]
            eb2_check('Achievements, %s: %d of 4, Platinum is not counted' % (kind, earned), L('ach_count').format(count=earned, total=4) in text, text)
            eb2_check('Achievements, %s: exactly the five real ones are listed' % kind, sorted(rows) == sorted('ac_' + i for i in EC1_REAL + ['platinum_achievement']), rows)
            eb2_check('Achievements, %s: Platinum says that it can\'t be earned yet' % kind, L('ach_later_body') in text and dict((a.id, st) for a, st in eui_achievements())['platinum_achievement'] == 'later', text)
            eb2_check('Achievements, %s: the hidden one keeps its secret until it is earned' % kind, (L('ach_hidden') in text) == (kind != 'all') and ('A Gift of Moonlight' in text) == (kind == 'all'), text)
            eb2_check('Achievements, %s: no developer button' % kind, 'ac_dev' not in ec1_ids('achievement_gallery') and 'Developer' not in text, text)
            yield ec1_scope('achievement_gallery', ac_show='locked')
            text = ec1_text('achievement_gallery')
            eb2_check('Achievements, %s: the filter "locked" doesn\'t offer Platinum' % kind, 'ac_platinum_achievement' not in ec1_ids('achievement_gallery') and (earned < 4 or L('ach_none_locked') in text), text)
        # Somebody who has Platinum from before keeps it.
        achievement.grant('platinum_achievement')
        yield ec1_open('achievement_gallery')
        text = ec1_text('achievement_gallery')
        eb2_check('Platinum that was earned before is shown as unlocked, and counted', L('ach_count').format(count=5, total=5) in text and L('ach_later_body') not in text, text)
        achievement.clear('platinum_achievement')
        config.developer = True
        yield ec1_open('achievement_gallery')
        eb2_check('a developer build has the button to all 30 definitions', 'ac_dev' in ec1_ids('achievement_gallery') and Achievement.num_total() == 30, Achievement.num_total())
        yield from eb4_press_id('achievement_gallery', 'ac_dev', 0.6)
        eb2_check('and it opens them', renpy.get_screen('achievement_gallery_legacy') is not None, sorted(renpy.get_showing_tags('screens')))
        config.developer = False

        # The popup, over the story, for two at once
        ec1_player('none')
        eb4.do = Return()
        store.main_menu = False
        yield 0.8
        said = eb4_said()
        Achievement.achievement_dict['ell_fishing_first'].grant()
        yield 0.2
        Achievement.achievement_dict['ell_fishing_full'].grant()
        yield 1.0
        def popups():
            return [s for s in renpy.exports.scene_lists().get_all_displayables() if getattr(s, 'screen_name', ('',))[0] == 'achievement_popup']
        shown = popups()
        words = [' '.join(''.join(str(t) for t in w.text) for w in ec1_all_texts(s)) for s in shown]
        eb2_check('popup: both achievements are announced by name', len(shown) == 2 and any('A Quiet Cast' in w for w in words) and any('Lakekeeper' in w for w in words) and all(L('ach_popup') in w for w in words), words)
        boxes = [eb3_rect(ec1_all_texts(s)[-1]) for s in shown]
        eb2_check('popup: one under the other, at the top left', len(boxes) == 2 and all(boxes) and abs(boxes[0][1] - boxes[1][1]) >= 70 and all(b[0] < 480 and b[1] < 300 for b in boxes), boxes)
        eb2_take('popup-two')
        yield 5.5
        eb2_check('popup: both are gone after five seconds, and the story is where it was', not popups() and eb4_said() == said, (len(popups()), eb4_said()))
        Achievement.achievement_dict['ell_fishing_first'].grant()
        yield 0.5
        eb2_check('popup: an achievement that is there already isn\'t announced again', not popups(), '')
        eb3.goto = '_eb2_done'
        yield 0.3

    def ec1_all_texts(s):
        found = []
        s.visit_all(lambda d: found.append(d) if isinstance(d, renpy.text.text.Text) else None)
        return found

    # ------------------------------------------------------------ use
    def ec1_use():
        yield 0.4
        config.developer = False
        store.main_menu = True
        s = 'music_room3'
        playing = lambda: strip_playback(renpy.music.get_playing('music')) if renpy.music.get_playing('music') else None
        renpy.music.stop(channel='music', fadeout=0)
        ec1_player('none')
        yield ec1_open(s, mr=music_room)
        eb2_check('Music, none: nothing can be played', not eb4_button(s, 'mu_play')[1] and not eb4_button(s, 'mu_next')[1] and L('mu_count').format(count=0, total=5) in ec1_text(s), ec1_text(s))
        hints = [L('mu_hint_' + m) for m in ('light', 'dark', 'twilight')]
        eb2_check('Music, none: each menu track has its own hint', all(ec1_text(s).count(h) == 1 for h in hints), ec1_text(s))
        ec1_player('some')
        yield ec1_open(s, mr=music_room)
        yield from eb4_press_id(s, 'mu_play', 0.8)
        first = playing()
        eb2_check('Music: Play starts an unlocked track, and the button says Pause', first and music_track_key(first) in persistent.music_room_unlocked_keys and L('mu_pause') in ec1_text(s), (first, ec1_text(s)))
        yield from eb4_press_id(s, 'mu_next', 0.8)
        eb2_check('Music: Next plays the other unlocked track, never a locked one', playing() and playing() != first and music_track_key(playing()) in persistent.music_room_unlocked_keys, (first, playing()))
        now = music_room.music_dictionary[playing()].name
        eb2_check('Music: its name is on the player', ec1_text(s).count(now) >= 2, (now, ec1_text(s)))
        yield from eb4_press_id(s, 'mu_play', 0.6)
        eb2_check('Music: Pause pauses it', renpy.music.get_pause('music') and L('mu_paused') in ec1_text(s) and L('mu_play') in ec1_text(s), ec1_text(s))
        yield from eb4_press_id(s, 'mu_play', 0.6)
        eb2_check('Music: and Play goes on', not renpy.music.get_pause('music') and L('mu_now') in ec1_text(s), ec1_text(s))
        for wid, texts in (('mu_shuffle', ('mu_shuffle_on', 'mu_shuffle_off')), ('mu_repeat', ('mu_repeat_one', 'mu_repeat_off', 'mu_repeat_all'))):
            said = [w for w in texts if L(w) in ec1_text(s)]
            for _i in texts:
                yield from eb4_press_id(s, wid, 0.35)
                said += [w for w in texts if L(w) in ec1_text(s)]
            eb2_check('Music: %s goes through its settings and says which' % wid, set(said) == set(texts) and said[0] == said[-1], said)
        yield from eb4_press_id(s, 'mu_kind2', 0.4)
        eb2_check('Music: the DLC tracks have their own list', renpy.get_screen(s).scope['mu_kind'] == 'dlc', '')
        eb2_check('Music: no developer button', 'mu_dev' not in ec1_ids(s) and 'Developer' not in ec1_text(s), ec1_text(s))
        renpy.music.stop(channel='music', fadeout=0)

        # DLC
        s = 'extra_dlc_menu'
        persistent.dlc_owned_ids = set()
        yield ec1_open(s)
        eb2_check('DLC: Summer Festival can be played', 'dl_play' in ec1_ids(s) and L('dl_available') in ec1_text(s), ec1_text(s))
        for tab in ('free', 'paid', 'supporter'):
            yield from eb4_press_id(s, 'dl_tab_' + tab, 0.35)
            for item in _dlc_items_for(tab):
                yield from eb4_press_id(s, 'dl_' + item['id'], 0.3)
                ok = item['id'] == 'summer_festival_dlc'
                eb2_check('DLC: %s, %s' % (item['name'], 'Play' if ok else 'Coming soon and no Play button'), item['desc'] in ec1_text(s) and ('dl_play' in ec1_ids(s)) == ok and (ok or L('dlc_coming_soon') in ec1_text(s)), ec1_text(s))
        persistent.dlc_owned_ids = {'city_nights_pack', 'starlit_paws_dlc'}
        for tab, wid in (('paid', 'city_nights_pack'), ('free', 'starlit_paws_dlc')):
            yield from eb4_press_id(s, 'dl_tab_' + tab, 0.35)
            yield from eb4_press_id(s, 'dl_' + wid, 0.35)
            eb2_check('DLC: %s stored as owned says so, and still can\'t be started' % wid, L('dl_owned') in ec1_text(s) and 'dl_play' not in ec1_ids(s), ec1_text(s))
        eb2_check('DLC: what is stored is as it was', set(persistent.dlc_owned_ids) == {'city_nights_pack', 'starlit_paws_dlc'}, persistent.dlc_owned_ids)
        yield from eb4_press_id(s, 'dl_tab_free', 0.35)
        yield from eb4_press_id(s, 'dl_play', 0.7)
        eb2_check('DLC: Play asks first, by name', 'Summer Festival DLC' in ec1_text('confirm'), ec1_text('confirm'))
        yield eb4_key(EB4_ESC, 0.5)
        eb2_check('DLC: Esc goes back to the library', renpy.get_screen(s) and not renpy.get_screen('confirm'), sorted(renpy.get_showing_tags('screens')))

        # Vault
        s = 'secret_codes'
        ec1_player('none')
        before = ec1_data()
        yield ec1_open(s)
        for code, note in (('FOGRESET', 'sv_wrong'), ('MUTEVAULT', 'sv_wrong'), ('VOIDMODE', 'sv_wrong'), ('nonsense', 'sv_wrong'), ('', 'sv_empty')):
            yield from eb4_type(code, 0.04)
            yield eb4_key(13, 0.4)
            eb2_check('Vault: "%s" typed and Enter: %s, nothing changes' % (code, note), L(note) in ec1_text(s) and not renpy.get_screen('confirm') and not ec1_differs(before, ec1_data()), (ec1_text(s), ec1_differs(before, ec1_data())))
        yield from eb4_type('starfall', 0.04)
        eb2_check('Vault: letters go into the field', renpy.get_screen(s).scope['secret_code_input'] == 'starfall', renpy.get_screen(s).scope['secret_code_input'])
        yield from eb4_press_id(s, 'sv_submit', 0.5)
        text = ec1_text(s)
        eb2_check('Vault: Submit redeems it; its name and reward appear, the other stays unknown', L('sv_star_done').format(count=2) in text and 'STARFALL' in text and L('sv_star_reward') in text and 'MELODYKEY' not in text and text.count(L('sv_unknown')) == 1 and set(ec1_differs(before, ec1_data())) == {'gallery_unlocked_images', 'secret_unlocked', 'secret_codes_redeemed'}, (text, ec1_differs(before, ec1_data())))
        yield from eb4_type('MelodyKey', 0.04)
        yield eb4_key(13, 0.5)
        eb2_check('Vault: Enter redeems the second one', 'MELODYKEY' in ec1_text(s) and L('sv_unknown') not in ec1_text(s) and L('sv_music_done') in ec1_text(s), ec1_text(s))
        import pygame_sdl2 as pygame
        eb2_plug(True)
        yield 0.4
        seen = []
        for _i in range(6):
            yield eb4_key(pygame.K_DOWN, 0.2)
            now = renpy.display.focus.get_focused()
            seen += [i for i in ('sv_back', 'sv_keyboard', 'sv_submit') if renpy.get_widget(s, i) is now]
        eb2_check('Vault: Down goes through every button', set(seen) == {'sv_back', 'sv_keyboard', 'sv_submit'}, seen)
        yield from eb4_press_id(s, 'sv_keyboard', 0.8)
        eb2_check('Vault: a controller gets the on-screen keyboard', renpy.get_screen('onscreen_keyboard') is not None, sorted(renpy.get_showing_tags('screens')))
        renpy.hide_screen('onscreen_keyboard')
        eb2_plug(False)
        yield 0.3
        yield eb4_key(EB4_ESC, 0.5)
        yield ec1_open(s)
        eb2_check('Vault: the message is gone when the page is opened again', L('sv_music_done') not in ec1_text(s), ec1_text(s))
        eb3.goto = '_eb2_done'
        yield 0.3

    # ------------------------------------------------------------ reach
    EC1_REACH = [
        [('news_updates', {}, {}, 'eui_news_keys'), ('extra_menu', {}, {}, None), ('extra_collections', {}, {}, 'eui_coll_keys')],
        [('extra_image_gallery', {}, {}, 'gallery'), ('achievement_gallery', {}, {}, 'eui_ach_keys'), ('extra_characters', {}, {}, 'eui_char_keys')],
        [('music_room3', 'mr', dict(mu_kind='menu'), 'eui_music_keys'), ('extra_dlc_menu', {}, {}, 'eui_dlc_keys')]]

    def ec1_reach(group):
        yield 0.4
        config.developer = False
        store.main_menu = True
        ec1_player('some')
        store.NEWS_POSTS = EC1_POSTS
        for size in ('100', 'max'):
            eb3_look(size)
            for screen, args, scope, keys in EC1_REACH[group]:
                yield ec1_open(screen, 0.9, **(dict(mr=music_room) if args == 'mr' else args))
                if scope:
                    yield ec1_scope(screen, **scope)
                keys = eui_gallery_keys[screen] if keys == 'gallery' else getattr(store, keys) if keys else None
                for name, send in (('keys', eb2_send_key), ('controller', eb2_send_pad)):
                    if name == 'controller' and size == 'max':
                        continue
                    yield from ec1_walk('%s, text %s, %s' % (screen, size, name), screen, keys, send)
        eb3.goto = '_eb2_done'
        yield 0.3

    def ec1_walk(where, screen, keys, send):
        """Only presses of a direction: every control must be found, and be whole in view when it has the focus."""
        import types
        reader = keys or EuiScrollKeys(screen, [])
        def controls():
            found, inside = {}, []
            for n, vp in reader.views():
                for f in reader.content(vp):
                    inside.append(f.widget)
                    found[(eb2_name(f.widget), n, int(f.x), int(f.y))] = (f, vp)
            for f in renpy.display.focus.focus_list:
                if f.x is not None and f.x is not False and f.widget not in inside and f.widget.style.keyboard_focus and not isinstance(f.widget, renpy.display.viewport.Viewport):
                    found[(eb2_name(f.widget), None, int(f.x), int(f.y))] = (f, None)
            return found
        def focused():
            now = renpy.display.focus.get_focused()
            return next((k for k, (f, vp) in controls().items() if f.widget is now), None)
        def put(key):
            f, vp = controls()[key]
            reader.go(f)
            if vp is not None:
                reader.show(vp, f)
        def places():
            return [vp.yadjustment.value for n, vp in reader.views()]
        first = focused() or sorted(controls())[0]
        put(first)
        yield 0.15
        seen, queue, hidden = [first], [first], []
        while queue and [k for k in controls() if k not in seen]:
            here = queue.pop(0)
            for direction in ('down', 'right', 'up', 'left'):
                if focused() != here:
                    if here not in controls():
                        break
                    put(here)
                    yield 0.08
                for again in range(8):
                    before = places()
                    send(direction)
                    yield 0.14
                    now = focused()
                    if now != here or before == places():
                        break
                if now is None:
                    continue
                f, vp = controls()[now]
                if vp is not None:
                    top = vp.yadjustment.value
                    if f.h <= vp.height and not (f.y >= top - 1 and f.y + f.h <= top + vp.height + 1):
                        hidden.append(now[0][:40])
                if now not in seen:
                    seen.append(now)
                    queue.append(now)
        missed = [k for k in controls() if k not in seen]
        eb2_check(where + ': every control is reached with direction presses alone', not missed and len(seen) >= min(3, len(controls())), (missed, len(seen)))
        eb2_check(where + ': the focused control is always fully in view', not hidden, hidden)

    # ------------------------------------------------------------ fit
    # Where the letters of each text were when it was drawn: {id of the drawing: (id of the text, [(x, y, w, h) of a line])}.
    # A text can be laid out more than once, for different widths; its own get_layout() then gives the last one tried, not
    # the one on the screen. Never keep a drawing or a layout here, only numbers: the engine reuses their pictures, and
    # what it draws after that is black.
    EC1_DRAWN = {}
    def ec1_watch():
        render = renpy.text.text.Text.render
        def watched(self, width, height, st, at):
            rv = render(self, width, height, st, at)
            layout, lines = self.get_layout(), []
            if layout is not None:
                big, spacing = float(layout.oversample), max(1.0, _preferences.font_line_spacing)
                for line in layout.lines:
                    if line.glyphs:
                        left, right = min(g.x for g in line.glyphs) / big, max(g.x + g.width for g in line.glyphs) / big
                        top, high = line.y / big, line.height / big / spacing
                        lines.append((left, top + high / 6, right - left, high * 5 / 6))
            EC1_DRAWN[id(rv)] = (id(self), lines)
            return rv
        renpy.text.text.Text.render = watched

    def ec1_words(screen, where):
        """No two texts of one button lie on each other. Each line counts as wide as its letters, without the empty room of
        the line spacing, and without a sixth above, where only accents reach."""
        bad = []
        def lines(t):
            found = []
            def look(r, x, y, depth):
                if depth < 80 and not found:
                    if any(d is t for d in (r.render_of or ())) and EC1_DRAWN.get(id(r), (None,))[0] == id(t):
                        found.append([(int(x + a), int(y + b), int(w), int(h)) for a, b, w, h in EC1_DRAWN[id(r)][1]])
                        return
                    for child, cx, cy, _f, _m in r.children:
                        if hasattr(child, 'children'):
                            look(child, x + cx, y + cy, depth + 1)
            look(renpy.display.interface.surftree, 0, 0, 0)
            return found[0] if found else []       # nothing: not drawn, for example outside a scrolled list
        def visit(d):
            if isinstance(d, renpy.display.behavior.Button):
                inner = []
                d.visit_all(lambda t: inner.append(t) if isinstance(t, renpy.text.text.Text) and ''.join(str(x) for x in t.text).strip() else None)
                boxes = [(''.join(str(x) for x in t.text)[:40], lines(t)) for t in inner]
                for i, a in enumerate(boxes):
                    for b in boxes[i + 1:]:
                        if any(eb3_overlap(x, y) for x in a[1] for y in b[1]):
                            bad.append('%s: "%s" and "%s" lie on each other: %s %s' % (where, a[0], b[0], a[1], b[1]))
        renpy.get_screen(screen).visit_all(visit)
        return bad

    def ec1_views():
        ec1_player('none')
        store.NEWS_POSTS = []
        yield 'news-empty', 'news_updates', {}, {}
        store.NEWS_POSTS = EC1_POSTS
        yield 'news', 'news_updates', {}, {}
        yield 'roadmap', 'roadmap_updates_detail', {}, {}
        yield 'extras', 'extra_menu', {}, {}
        yield 'gallery-none', 'extra_image_gallery', {}, {}
        yield 'gallery-empty', 'extra_image_gallery', {}, dict(gl_kind='gameplay', gl_key=None)
        yield 'collections-none', 'extra_collections', {}, {}
        yield 'achievements-none', 'achievement_gallery', {}, {}
        yield 'music-none', 'music_room3', dict(mr=music_room), {}
        eui_vault_note.update(text=None, kind=None)
        yield 'vault-none', 'secret_codes', {}, {}
        redeem_secret_code('NOSUCHCODE')
        yield 'vault-wrong', 'secret_codes', {}, {}
        redeem_secret_code('STARFALL')
        yield 'vault-right', 'secret_codes', {}, {}
        redeem_secret_code('MELODYKEY')
        yield 'vault-both', 'secret_codes', {}, {}
        ec1_player('all')
        yield 'gallery', 'extra_image_gallery', {}, {}
        yield 'collections', 'extra_collections', {}, dict(cl_id='picture_frames')
        yield 'collections-later', 'extra_collections', {}, dict(cl_id='mystic_relics')
        yield 'characters', 'extra_characters', {}, {}
        yield 'achievements', 'achievement_gallery', {}, {}
        yield 'achievements-platinum', 'achievement_gallery', {}, dict(ac_id='platinum_achievement')
        yield 'achievements-locked', 'achievement_gallery', {}, dict(ac_show='locked')
        yield 'music', 'music_room3', dict(mr=music_room), dict(mu_kind='story')
        for tab in ('free', 'paid', 'supporter'):
            yield 'dlc-' + tab, 'extra_dlc_menu', {}, dict(dl_tab=tab)
        yield 'dlc-starlit', 'extra_dlc_menu', {}, dict(dl_id='starlit_paws_dlc')

    def ec1_viewer(look, bad):
        yield ec1_open('extra_image_gallery', 0.4)
        yield from eb4_press_id('extra_image_gallery', 'gl_open', 0.5)
        eb2_take('viewer' + look)
        yield 0.1
        bad.extend(b for b in eb4_fits('extra_gallery_lightbox', 'viewer') if '(0, 0, 1920, 1080)' not in b)
        yield eb4_key(EB4_ESC, 0.3)

    def ec1_fit(lang, views=None, close_up=None, prefixes=('nw_', 'ex_', 'coll_', 'ch_', 'gl_', 'ach_', 'mu_', 'dl_', 'sv_'), least=100):
        """views: a generator of (name, screen, arguments, scope), which can also change what the player has. close_up: more checks after them."""
        views, close_up = views or ec1_views, close_up or ec1_viewer
        yield 0.4
        # Without the fade between two menus, so that every picture shows one page.
        config.intra_transition = config.enter_transition = config.exit_transition = None
        ec1_watch()
        config.developer = False
        store.main_menu = views is ec1_views
        persistent.ui_lang = lang
        renpy.music.stop(channel='music', fadeout=0)
        for size, hc in (('100', False), ('max', False), ('max', True)) if lang == 'de_de' else (('100', False), ('max', lang == 'fr_fr')):
            eb3_look(size, hc=hc)
            look = '-%s-%s%s' % (lang, size, '-hc' if hc else '')
            bad, count, texts = [], 0, 0
            for name, screen, args, scope in views():
                yield ec1_open(screen, 0.5, **args)
                if scope:
                    yield ec1_scope(screen, **scope)
                eb2_take(name + look)
                yield 0.1
                bad += eb4_fits(screen, name) + ec1_words(screen, name)
                texts = len(EC1_DRAWN)
                count += 1
            yield from close_up(look, bad)
            count += 1
            eb2_check('%s, text %s%s: everything on %d views fits' % (lang, size, ', high contrast' if hc else '', count), not bad and texts > 200, eb2_json.dumps(bad, ensure_ascii=False)[:6000])
        keys = [k for k in UI_TEXT['en_gb'] if k.startswith(prefixes)]
        lacking = [k for k in keys if not UI_TEXT[lang].get(k)]
        import re
        broken = [k for k in keys if sorted(re.findall(r'\{\w+\}', UI_TEXT[lang].get(k, ''))) != sorted(re.findall(r'\{\w+\}', UI_TEXT['en_gb'][k]))]
        eb2_check('%s has every new text (%d), each with the same gaps to fill' % (lang, len(keys)), not lacking and not broken and len(keys) > least, (lacking, broken))
        eb3.goto = '_eb2_done'
        yield 0.3

label _eb2_part_work:
    python:
        store.main_menu = False
        store.mc_first_name = 'Mirae'
        eb3_start({'ways': ec1_ways, 'states': ec1_states, 'use': ec1_use}[eb2_part.split(':')[1]]())
    jump _eb4_talk

label _eb2_part_reach:
    python:
        store.main_menu = False
        eb3_start(ec1_reach(int(eb2_part.split(':')[1]) - 1))
    jump _eb4_talk

label _eb2_part_fit:
    python:
        store.main_menu = False
        eb3_start(ec1_fit(eb2_part.split(':')[1]))
    jump _eb4_talk
'''
# Its own "reach" replaces the one for Settings.
HARNESS = HARNESS.replace('label _eb2_part_reach:', 'label _eb2_part_settings_reach:', 1)


def main(harness=HARNESS, parts=PARTS, name='c1', stage='Stage 1', doc=__doc__):
    parser = argparse.ArgumentParser(description=doc, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--sdk', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--part', action='append', choices=parts, help='run only this part (can be repeated)')
    parser.add_argument('--game', type=Path, default=ROOT / 'game')
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    out, command = args.output.resolve(), Command(args.sdk)
    shots = out / 'screenshots'
    shots.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, PYTHONFAULTHANDLER='1', SDL_VIDEODRIVER='windows', SDL_AUDIODRIVER='dummy', RENPY_RENDERER='gl2', RENPY_SKIP_SPLASHSCREEN='1', RENPY_SKIP_MAIN_MENU='1')
    failed = total = 0
    with tempfile.TemporaryDirectory(prefix='ell-ui-' + name + '-') as temp:
        project = Path(temp) / 'game-copy'
        snapshot(args.game, project / 'game')
        patch_start(project, '_eb2_start')
        busy_picture(project / 'game/eb3_busy.png')
        (project / 'game/zz_eb2_test.rpy').write_text(harness, encoding='utf-8')
        done = launch(command, project, 'compile', env, 120)
        if done.returncode or (project / 'errors.txt').exists():
            failure_details(project, name)
            raise SystemExit('The game does not compile (exit {}).'.format(done.returncode))
        for part in args.part or parts:
            began = time.time()
            for saved in (project / 'isolated-saves', project / 'game/saves', project / 'shots'):
                shutil.rmtree(saved, ignore_errors=True)
            for left in ('results.json', 'progress.txt', 'test-error.txt', 'hang-traceback.txt'):
                (project / left).unlink(missing_ok=True)
            (project / 'part.txt').write_text(part)
            done = run_game(command, project, env, name, timeout=300)
            for shot in [*(project / 'shots').glob('*.png'), *(project / 'shots').glob('*.json')] if (project / 'shots').exists() else []:
                shutil.copy2(shot, shots / shot.name)
            if done.returncode or not (project / 'results.json').exists():
                failure_details(project, name)
                checks, pictures = [dict(name=part + ' runs to its end', ok=False, detail='the run stopped (exit {})'.format(done.returncode))], []
            else:
                data = json.loads((project / 'results.json').read_text())
                checks, pictures = data['checks'], data['screenshots']
                if pictures:
                    checks.append(check_size(shots, pictures))
            bad = [c for c in checks if not c['ok']]
            failed, total = failed + len(bad), total + len(checks)
            for c in bad:
                print('FAIL [{}] {}  {}'.format(part, c['name'], c['detail'][:3000]))
            print('{:<14} {:>3} of {:>3} checks passed, {:>3} screenshots, {:.0f} s'.format(part, len(checks) - len(bad), len(checks), len(pictures), time.time() - began), flush=True)
            (out / (part.replace(':', '-') + '.json')).write_text(json.dumps(checks, indent=1), encoding='utf-8')
    print('{} of {} checks passed'.format(total - failed, total))
    if failed:
        raise SystemExit('{} check(s) failed'.format(failed))
    print('All {} checks passed.'.format(stage))


if __name__ == '__main__':
    tool(main)
