"""UI Pass 2 Phase C, Stage 5: looks over every screen of the game for what doesn't belong to the new interface.

    python -B tools/audit_ui.py --sdk ../renpy-8.5.1-sdk --output output/ui-pass2/c5/audit [--part de_de]

Opens every screen a player can reach, in every state the Stage 1 to 5 tests know, in German (or, with a look such as audit:1:max, in English
for the archive of pictures), and writes down each text, font, style and picture
that is drawn. Then it lists: words that don't come from the German texts (names, places, quests, fish and story texts stay in English until
they are translated, decision 16), fonts other than Lora and Nunito, styles that aren't the kit's, and pictures from outside the kit.
"""
import json
import re
import sys
from pathlib import Path

from engine import tool
import test_ui_c1 as c1
import test_ui_c5 as c5

PARTS = ['audit:%d%s' % (n, look) for look in ('', ':standard', ':max', ':contrast', ':both') for n in (1, 2, 3, 4)]

HARNESS = c5.HARNESS + r'''
init 1000 python:
    au_found = []

    def au_views():
        store.quick_menu = False
        store.main_menu = True
        yield 'main-menu', 'main_menu', {}, {}
        for tab, sub in EB2_VIEWS:
            persistent.pref_remember_last_tab, persistent.pref_last_settings_tab = True, tab
            yield 'settings-' + tab + ('-' + sub if sub else ''), 'preferences', {}, dict(st_controls=sub) if sub else {}
        yield 'load', 'load', {}, {}
        yield 'credits', 'extra_credits_board', dict(back='extra_menu'), {}
        store.main_menu = False
        yield 'pause', 'showmenu', {}, {}
        yield 'save', 'save', {}, {}
        yield 'history', 'history', {}, {}
        yield 'name', 'mc_profile_setup', {}, {}
        for name, message in (('overwrite', layout.OVERWRITE_SAVE), ('delete', layout.DELETE_SAVE), ('quit', layout.QUIT), ('main-menu', layout.MAIN_MENU), ('unsaved', layout.LOADING), ('end-replay', layout.END_REPLAY), ('slow-skip', layout.SLOW_SKIP), ('fast-skip-seen', layout.FAST_SKIP_SEEN), ('fast-skip-unseen', layout.FAST_SKIP_UNSEEN), ('unknown', layout.UNKNOWN_TOKEN if hasattr(layout, 'UNKNOWN_TOKEN') else layout.ARE_YOU_SURE), ('sure', layout.ARE_YOU_SURE)):
            yield 'confirm-' + name, 'confirm', dict(message=message, yes_action=NullAction(), no_action=NullAction()), {}
        yield 'achievement', 'achievement_popup', dict(a=Achievement.all_achievements[0], tag='au', num=0), {}
        yield 'auto', 'auto_indicator', {}, {}
        yield 'skip', 'skip_indicator', {}, {}
        yield 'access-audio', '_accessibility', {}, {}
        yield 'access-text', '_accessibility', {}, dict(page='text')
        yield 'graphics', '_choose_renderer', {}, {}
        yield 'slow', '_performance_warning', dict(problem='gl2', url='https://www.renpy.org', allow_continue=True), {}

    def au_look(name):
        layers = renpy.display.scenelists.scene_lists().layers
        for screen in layers['screens'] + (layers[config.interface_layer] if config.interface_layer != 'screens' else []):
            d = screen.displayable
            if not isinstance(d, renpy.display.screen.ScreenDisplayable):
                continue
            tag = d.screen_name[0]
            if tag.startswith(('eb', 'ec')) and 'eb3_driver' in tag:
                continue
            seen = set()
            def visit(w):
                if id(w) in seen:
                    return
                seen.add(id(w))
                style = w.style
                names = []
                s = style
                for _i in range(4):
                    n = getattr(s, 'name', None)
                    if n:
                        names.append('.'.join(str(x) for x in n) if isinstance(n, tuple) else str(n))
                    parent = getattr(s, 'parent', None)
                    if not parent or len(names) > 1:
                        break
                    names.append('.'.join(str(x) for x in parent))
                    break
                if isinstance(w, renpy.text.text.Text):
                    au_found.append((name, tag, 'text', ''.join(t if isinstance(t, str) else '' for t in w.text), str(style.font), names[:1], int(style.size)))
                elif isinstance(w, renpy.display.im.Image):
                    au_found.append((name, tag, 'picture', w.filename, '', names[:1], 0))
                elif isinstance(w, renpy.display.behavior.Button):
                    au_found.append((name, tag, 'button', eb2_name(w), '', names[:1], 0))
            d.visit_all(visit)

    def au_run(views):
        yield 0.4
        config.intra_transition = config.enter_transition = config.exit_transition = None
        config.developer = False
        # Without a look: German, for the words. With one: English, for the pictures of the finished interface.
        look = (eb2_part.split(':') + [''])[2]
        persistent.ui_lang = 'en_gb' if look else 'de_de'
        eb3_look('max' if look in ('max', 'both') else '100', hc=look in ('contrast', 'both'))
        for view in views:
            for name, screen, args, scope in view():
                if view is ec1_views:
                    store.main_menu = True
                if screen == 'confirm' or screen.endswith('_indicator') or screen == 'achievement_popup':
                    renpy.show_screen(screen, _transient=True, **args)
                    renpy.restart_interaction()
                    yield 0.7
                else:
                    yield ec1_open(screen, 0.45, **args)
                if scope:
                    yield ec1_scope(screen, **scope)
                au_look(name)
                eb2_take((look + '-' if look else 'audit-') + name)
                yield 0.05
                if screen == 'confirm' or screen.endswith('_indicator') or screen == 'achievement_popup' or screen[0] == '_':
                    renpy.hide_screen(screen)
        with open(ec1_os.path.join(config.basedir, 'shots', 'found-%s.json' % eb2_part.split(':', 1)[1].replace(':', '-')), 'w', encoding='utf-8') as f:
            f.write(eb2_json.dumps(au_found, ensure_ascii=False))
        eb2_check('%d views looked over' % len(set(f[0] for f in au_found)), len(au_found) > 100, len(au_found))
        eb3.goto = '_eb2_done'
        yield 0.3

    import os as ec1_os

label _eb2_part_audit:
    python:
        store.main_menu = False
        store.mc_first_name = 'Mirae'
        eb3_start(au_run({'1': [au_views], '2': [ec1_views], '3': [ec2_views, ec3_views], '4': [ec4_views, ec5_views]}[eb2_part.split(':')[1]]))
    jump _eb4_talk
'''


if __name__ == '__main__':
    tool(lambda: c1.main(HARNESS, PARTS, 'audit', 'audit', __doc__))
