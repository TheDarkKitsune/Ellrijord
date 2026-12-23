"""UI Pass 2, Phase C, Stage 1: pictures of News, Extras and everything behind it, in every state a player can meet.

python -B tools/capture_ui_stage1.py --sdk ../renpy-8.5.1-sdk --output output/ui-pass2/phase-C/stage1/before [--look max] [--only gallery]

Each screen is taken with nothing unlocked, with a part of it and with all of it, where that changes the screen, in four looks:
standard, max (text and spacing 150 %), contrast (high contrast) and both. It works on the screens before this stage and on the
new ones, so both sets show the same player. Players see the pictures without "-developer" in their name: developer mode is off.

"news-posts" and "news-posts-read" need news to show. The game has none yet, so this tool puts three example posts into its own
copy of the game. They are not in the game.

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

START_FILE = "scripts/script.rpy"      # the one that patch_start() changes
LOOKS = ('standard', 'max', 'contrast', 'both')

HARNESS = r"""
# Sound runs into nothing (SDL's dummy driver), so that the music room has a track that plays.
define config.sound = True

init 1000 python:
    _eus_plain = eub_capture
    _eus_only = [w for w in eub_os.environ.get('EUS_ONLY', '').split(',') if w]
    def eub_capture(name, screen=None, delay=0.8, **kwargs):
        if _eus_only and not any(w in name for w in _eus_only):
            return
        store.suppress_overlay = screen is not None
        _eus_plain(name, screen, delay=delay, **kwargs)
        renpy.scene(layer='screens')

    _eus_scope = eub_set_scope
    def eub_set_scope(screen, scope):
        # '_focus': the button that is focused after it was pressed, as it would be for a player.
        scope = dict(scope)
        focus = scope.pop('_focus', None)
        _eus_scope(screen, scope)
        if focus and renpy.get_widget(screen, focus):
            renpy.set_focus(screen, focus)

    EUS_FRAME, EUS_PLUSH = 'secrets/picture frames/picture1.png', 'secrets/plushies/kittycat_plush.png'
    EUS_REAL = ('ell_fishing_first', 'ell_fishing_full', 'ell_fishing_legend', 'picture_frame_hunter_25')
    EUS_POSTS = [
        dict(id='example_1', title='Example post one', category='update', date='20 Dec', image='gui/news/update_image.png',
             body='This is an example. It is only in the capture tool, never in the game. It shows how a longer post looks, with enough words to need more than one line.\n\nA second paragraph follows after a blank line.',
             points=['A first point', 'A second point']),
        dict(id='example_2', title='Example post two', category='dev', date='17 Dec', body='A short example without a picture.'),
        dict(id='example_3', title='Example post three', body='An example without a date, a category or a picture.'),
    ]

    def eus_player(kind):
        # none: a new player. some: one frame, two tracks, one achievement. all: everything there is.
        persistent.gallery_unlocked_images = dict(none=set(), some={EUS_FRAME}, all={EUS_FRAME, EUS_PLUSH})[kind]
        persistent.secret_unlocked = kind != 'none'
        persistent.picture_frames_found = set() if kind == 'none' else {'picture1'}
        persistent.plushies_found = {'cat_plush_1'} if kind == 'all' else set()
        keys = [music_track_key(s.path) for s in music_room.get_tracklist(all_tracks=True)]
        persistent.music_room_unlocked_keys = dict(none=set(), some={'academy_window', 'rooftop_universe'}, all=set(keys))[kind]
        persistent.secret_codes_redeemed = dict(none=set(), some={'STARFALL'}, all={'STARFALL', 'MELODYKEY'})[kind]
        persistent.achievement_timestamp = {}
        persistent.achievement_sets = {}
        for a in Achievement.all_achievements:
            achievement.clear(a.id)
        if kind != 'none':
            persistent.achievement_sets['picture_frame_hunter_25'] = {'picture1'}
            achievement.progress('picture_frame_hunter_25', 1)
            for i, a in enumerate(EUS_REAL[:1] if kind == 'some' else EUS_REAL):
                achievement.grant(a)
                persistent.achievement_timestamp[a] = 1766480000 + 86400 * i

    def eus_secret(text):
        redeem_secret_code(text)

label _eus_start:
    python hide:
        import faulthandler
        faulthandler.dump_traceback_later(int(eub_os.environ['EUS_LIMIT']), exit=True, file=open(eub_os.path.join(config.basedir, 'hang-traceback.txt'), 'w'))
        eub_os.makedirs(eub_os.path.join(config.basedir, 'shots'), exist_ok=True)
    $ _preferences.fullscreen = False
    $ renpy.set_physical_size((1920, 1080))
    $ set_mc_gender('female')
    $ day1_ensure_characters()
    python:
        config.developer = False
        eus_look = eub_os.environ['EUS_LOOK']
        if eus_look in ('max', 'both'):
            renpy.run(Preference('font size', 1.5))
            renpy.run(Preference('font line spacing', 1.5))
        if eus_look in ('contrast', 'both'):
            pref_set_custom_high_contrast(True)
        if eub_os.environ.get('EUS_LANG'):
            set_ui_lang(eub_os.environ['EUS_LANG'])
        # The screens of Stage 1, or those they replace.
        eus_new = hasattr(store, 'NEWS_POSTS')
        quick_menu = False
    scene expression im.Scale("scenes/arms_crossed_after.png", 1920, 1080)
    pause 0.1
    python:
        eus_player('some')
        eub_capture('achievement-popup', 'achievement_popup', a=Achievement.achievement_dict['ell_fishing_first'], tag='eus', num=0, delay=1.6)
        store.main_menu = True
        renpy.music.stop(fadeout=0)

        eus_player('none')
        eub_capture('news-empty', 'news_updates')
        if eus_new:
            store.NEWS_POSTS = EUS_POSTS
            eub_capture('news-posts', 'news_updates')
            persistent.news_read = {'example_1', 'example_2', 'example_3'}
            eub_capture('news-posts-read', 'news_updates', scope=dict(nw_id='example_3', _focus='nw_row_example_3'))
            persistent.news_read = None
            store.NEWS_POSTS = []
            eub_capture('roadmap', 'roadmap_updates_detail')
        else:
            eub_capture('news-posts', 'news_updates_detail', news_id='main_story')
            eub_capture('roadmap', 'roadmap_updates_detail')
        eub_capture('extras', 'extra_menu')
        for eus_kind in ('none', 'some', 'all'):
            eus_player(eus_kind)
            if eus_new:
                eub_capture('collections-' + eus_kind, 'extra_collections', scope=(dict(cl_id='picture_frames', _focus='cl_picture_frames') if eus_kind == 'some' else None))
            elif eus_kind != 'none':
                eub_capture('collections-' + eus_kind, 'inventory_menu', scope=dict(inv_tab='collectibles'), delay=1.4)
            eub_capture('gallery-' + eus_kind, 'extra_image_gallery')
            eub_capture('gallery-secret-' + eus_kind, 'extra_image_gallery_grid', initial_tab='secret')
            eub_capture('achievements-' + eus_kind, 'achievement_gallery')
            eub_capture('music-' + eus_kind, 'music_room3', mr=music_room)
            store.secrets_feedback = "Enter a secret code to unlock special content."
            eub_capture('vault-' + eus_kind, 'secret_codes')
        if eus_new:
            eub_capture('characters', 'extra_characters')
            eub_capture('collections-later', 'extra_collections', scope=dict(cl_id='mystic_relics', _focus='cl_mystic_relics'))
        else:
            eub_capture('characters', 'inventory_menu', scope=dict(inv_tab='characters'), delay=1.4)
        eub_capture('gallery-characters', 'extra_character_gallery')
        eub_capture('gallery-gameplay', 'extra_image_gallery_grid', initial_tab='gameplay')
        eub_capture('gallery-extra', 'extra_image_gallery_grid', initial_tab='extra')
        eub_capture('gallery-picture', 'extra_gallery_lightbox', image_path='secrets/Picture Frames/picture1.png', image_list=['secrets/Picture Frames/picture1.png', 'secrets/plushies/kittycat_plush.png'], image_index=0, **(dict(titles=['Picture Frame 1', 'Kittycat Plush'], category=L('gl_one_secret')) if eus_new else {}))
        eub_capture('music-story', 'music_room3', mr=music_room, scope=(dict(mu_kind='story') if eus_new else dict(category_filter='story')))
        renpy.music.play([s.path for s in music_room.get_tracklist() if 'rooftop' in s.path][:1], channel='music')
        eub_capture('music-playing', 'music_room3', mr=music_room, delay=2.2)
        eus_player('some')
        eub_capture('music-some-story', 'music_room3', mr=music_room, scope=(dict(mu_kind='story') if eus_new else dict(category_filter='story')))
        renpy.music.stop(fadeout=0)
        eub_capture('dlc-free', 'extra_dlc_menu')
        if eus_new:
            eub_capture('dlc-starlit', 'extra_dlc_menu', scope=dict(dl_id='starlit_paws_dlc', _focus='dl_starlit_paws_dlc'))
        for eus_tab in ('paid', 'supporter'):
            eub_capture('dlc-' + eus_tab, 'extra_dlc_menu', scope=(dict(dl_tab=eus_tab) if eus_new else dict(dlc_tab=eus_tab)))
        eus_player('none')
        eus_secret('NOSUCHCODE')
        eub_capture('vault-wrong', 'secret_codes')
        eus_secret('STARFALL')
        eub_capture('vault-right', 'secret_codes')
        config.developer = True
        eus_player('some')
        eub_capture('achievements-developer', 'achievement_gallery')
        eub_capture('music-developer', 'music_room3', mr=music_room)
        eub_capture('dlc-developer', 'extra_dlc_menu')
        store.secrets_feedback = "Enter a secret code to unlock special content."
        eub_capture('vault-developer', 'secret_codes')
        config.developer = False
        store.main_menu = False
        with open(eub_os.path.join(config.basedir, 'results.json'), 'w') as _f:
            _f.write(eub_json.dumps(dict(screenshots=eub_shots), indent=2))
        renpy.quit(status=0, save=False)
"""


def prepare(command, project):
    """A copy of the game with this tool's scripts in it, compiled. A copy that is there already only gets what changed."""
    if (project / 'game').is_dir():
        source = {p.relative_to(ROOT / 'game') for p in (ROOT / 'game').rglob('*.rpy')}
        for old in (project / 'game').rglob('*.rpy'):
            name = old.relative_to(project / 'game')
            if name not in source and not name.name.startswith('zz_'):
                old.unlink()
                old.with_suffix('.rpyc').unlink(missing_ok=True)
        (project / 'errors.txt').unlink(missing_ok=True)
        for name in source:
            new, old = ROOT / 'game' / name, project / 'game' / name
            if name.as_posix() != START_FILE and (not old.exists() or old.read_bytes() != new.read_bytes()):
                old.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(new, old)
    else:
        snapshot(ROOT / 'game', project / 'game')
        patch_start(project, '_eus_start')
    for name, text in (('zz_eub_capture.rpy', BASE), ('zz_eus_capture.rpy', HARNESS)):
        (project / 'game' / name).write_text(text, encoding='utf-8')
    env = dict(os.environ, SDL_VIDEODRIVER='windows', SDL_AUDIODRIVER='dummy', RENPY_RENDERER='gl2')
    # A script error would leave the game waiting on its error window; compiling first reports it in seconds.
    compiled = launch(command, project, 'compile', env, 120)
    if compiled.returncode or (project / 'errors.txt').exists():
        failure_details(project, 'compile')
        raise SystemExit('The game does not compile.')


def capture(command, look, out, only='', lang='', project=None):
    if project is None:
        with tempfile.TemporaryDirectory(prefix='ell-ui-stage1-') as temp:
            prepare(command, Path(temp) / 'game-copy')
            return capture(command, look, out, only, lang, Path(temp) / 'game-copy')
    env = dict(os.environ, PYTHONFAULTHANDLER='1', SDL_VIDEODRIVER='windows', SDL_AUDIODRIVER='dummy',
               RENPY_RENDERER='gl2', RENPY_SKIP_SPLASHSCREEN='1',
               RENPY_SKIP_MAIN_MENU='1', EUS_LOOK=look, EUS_ONLY=only, EUS_LANG=lang, EUS_LIMIT='45' if only else '170')
    # Every look starts as a new player, also in a copy that is used again.
    for name in ('shots', 'isolated-saves', 'isolated-data', 'isolated-home', 'game/saves'):
        if (project / name).exists():
            shutil.rmtree(project / name)
    results = project / 'results.json'
    for left in (results, project / 'traceback.txt', project / 'errors.txt', project / 'hang-traceback.txt'):
        left.unlink(missing_ok=True)
    completed = run_game(command, project, env, look, timeout=60 if only else 180)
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
    parser.add_argument('--lang', default='', help='en_gb, de_de, fr_fr, es_es or pt_br')
    parser.add_argument('--work', type=Path, help='while working on screens: a folder in the temporary folder that keeps the copy of the game, so the next run is faster')
    args = parser.parse_args()
    out = args.output.resolve()
    command = Command(args.sdk)
    looks = args.look or LOOKS
    if args.work:
        project = args.work.resolve() / 'game-copy'
        prepare(command, project)
        found = dict(capture(command, look, out, args.only, args.lang, project) for look in looks)
    else:
        with ThreadPoolExecutor(len(looks)) as pool:
            found = dict(pool.map(lambda look: capture(command, look, out, args.only, args.lang), looks))
    report = out / 'report.json'
    known = json.loads(report.read_text(encoding='utf-8')) if report.exists() else {}
    report.write_text(json.dumps(dict(known, **found), indent=1), encoding='utf-8')


if __name__ == '__main__':
    tool(main)
