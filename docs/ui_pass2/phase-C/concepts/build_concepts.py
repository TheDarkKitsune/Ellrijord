"""Phase C concepts: the screens the 32 approved boards don't cover.

python -B docs/ui_pass2/phase-C/concepts/build_concepts.py [name ...]

These are design drawings, not pictures of the game, and nothing here is used by the game. They are drawn with the
kit's own frames, icons, colours and fonts (game/gui/ellrijord, game/fonts) and the game's own art, by the browser
that comes with Windows (Edge, hidden, with an empty temporary profile and no page from the internet).
"@large" draws a board at 150 % text and line spacing, "@contrast" in high contrast.
"""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
import sys
import tempfile

from PIL import Image

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[3] / 'game'
EDGE = Path('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe')


def url(path):
    path = GAME / path
    assert path.exists(), path
    return path.as_uri()


def kit(path):
    return url('gui/ellrijord/' + path + '.png')


CSS = '''
@font-face{font-family:Lora;src:url(%(lora)s);font-weight:400 700}
@font-face{font-family:Nunito;src:url(%(nunito)s);font-weight:200 1000}
:root{--k:1;--lh:1.3;--ink:#4a3631;--muted:#7a625a;--rose:#a33f62;--line:#ecd3cb;--edge:#a98075;--paper:#fffaf4;--tint:#21192fbf;--gold:#e8c27a80}
.large{--k:1.5;--lh:1.72}
.contrast{--ink:#2a1a17;--muted:#2a1a17;--rose:#7a2446;--line:#6e4b44;--edge:#2a1a17;--paper:#fff;--tint:#120c1cf2;--gold:#ffd76a}
*{box-sizing:border-box;margin:0}
body{width:1920px;height:1080px;overflow:hidden;position:relative;background:#21192f;color:var(--ink);font:600 calc(24px*var(--k))/var(--lh) Nunito}
.bg{position:absolute;inset:0;background-size:cover;background-position:center}
.tint{position:absolute;inset:0;background:var(--tint)}
.dim{position:absolute;inset:0;background:#2a1f3299}
.abs{position:absolute}
.row{display:flex;align-items:center;gap:16px}.col{display:flex;flex-direction:column;gap:14px}.wrap{flex-wrap:wrap}.grow{flex:1;min-width:0}
h1{font:400 min(calc(50px*var(--k)),62px)/1.2 Lora;color:#fffaf4}
h2{font:400 calc(36px*var(--k))/1.25 Lora}h3{font:400 calc(30px*var(--k))/1.25 Lora}
.big{font-size:calc(44px*var(--k))}
.m{color:var(--muted)}.s{font-size:calc(21px*var(--k))}.c{font-size:calc(20px*var(--k))}
.g{font-size:calc(20px*var(--k));font-weight:800;color:var(--rose);letter-spacing:.4px}
.hr{height:2px;background:var(--line);width:100%%}
.panel{border:20px solid transparent;border-image:url(%(plain)s) 48 fill / 24px;filter:drop-shadow(0 8px 18px #21192f55)}
.card{border:16px solid transparent;border-image:url(%(card)s) 44 fill / 22px}
.sel{border:16px solid transparent;border-image:url(%(card_selected)s) 50 fill / 25px}
.tinted{border:16px solid transparent;border-image:url(%(choice)s) 40 fill / 20px}
.stitched{border:20px solid transparent;border-image:url(%(stitched)s) 48 48 48 42 fill / 24px 24px 24px 21px;filter:drop-shadow(0 8px 18px #21192f55)}
.contrast .panel,.contrast .card,.contrast .sel,.contrast .tinted,.contrast .stitched{border-image:none;background:#fff;border:3px solid #2a1a17;border-radius:18px;padding:16px}
.contrast .sel{background:#f7d3dc;border-width:5px}
.b{display:inline-flex;align-items:center;justify-content:center;gap:10px;min-height:52px;padding:8px 26px;border-radius:40px;border:2px solid var(--edge);background:var(--paper);color:var(--ink);font-weight:800;font-size:calc(22px*var(--k));line-height:1.2;text-align:center}
.p{background:linear-gradient(#f7a8bc,#e8829d);border-color:#c4567a}
.contrast .p{background:#7a2446;color:#fff;border-color:#2a1a17}
.off{opacity:.55;border-style:dashed}
.focus{outline:4px solid #c4567a;outline-offset:4px}
.contrast .focus{outline-color:#ffd76a}
.key{display:inline-flex;align-items:center;justify-content:center;min-width:34px;min-height:32px;padding:0 8px;border-radius:7px;background:#fff;border:2px solid #dfb9ae;border-bottom-width:5px;font-size:calc(18px*min(var(--k),1.25));font-weight:800;line-height:1.1;color:var(--ink)}
.i{width:32px;height:32px;object-fit:contain;flex:none}.i40{width:40px;height:40px}.i64{width:64px;height:64px}
.badge{width:72px;height:72px;border-radius:50%%;display:flex;align-items:center;justify-content:center;border:2px solid #dfb9ae;background:#ece4f6;flex:none}
.tag{display:inline-block;padding:3px 16px;border-radius:20px;background:#ece4f6;color:#40304e;font-weight:800;font-size:calc(20px*var(--k))}
.gold{background:#f6e5bc;color:#6b4c18}.mint{background:#dff3e8;color:#215c41}.pinkt{background:#f7d3dc;color:#7a2446}
.face{border-radius:50%%;object-fit:cover;flex:none}
.bar{height:14px;border-radius:7px;background:#f5e1dc;border:2px solid #dfb9ae;overflow:hidden}.bar i{display:block;height:100%%;background:#e8829d}
.note{position:absolute;right:20px;bottom:10px;color:#fff;font:700 18px Nunito;background:#21192fd0;padding:5px 14px;border-radius:8px}
.scroll{position:absolute;right:-4px;top:0;width:10px;height:100%%;border-radius:5px;background:#f5e1dc}.scroll i{display:block;width:10px;border-radius:5px;background:#c4567a}
.ring{position:absolute;border:5px solid #ffe69c;border-radius:40px;box-shadow:0 0 0 4px #21192f88,0 0 30px #ffe69c}
''' % dict(lora=url('fonts/lora/Lora-VariableFont_wght.ttf'), nunito=url('fonts/nunito/Nunito-VariableFont_wght.ttf'),
           plain=kit('Nine_Slice/plain'), card=kit('Nine_Slice/card'), card_selected=kit('derived/card_selected'),
           choice=kit('Nine_Slice/choice'), stitched=kit('derived/stitched'))


# ------------------------------------------------------------------------------------------------ pieces

def icon(name, size=32):
    return '<img class="i" style="width:{0}px;height:{0}px" src="{1}">'.format(size, kit('Icons/' + name))


def at(x, y, w, body, cls='', h=None, extra=''):
    return '<div class="abs {}" style="left:{}px;top:{}px;width:{}px;{}{}">{}</div>'.format(
        cls, x, y, w, 'height:{}px;'.format(h) if h else '', extra, body)


def button(label, ic=None, cls='', key=None, extra=''):
    return '<span class="b {}" style="{}">{}{}{}</span>'.format(
        cls, extra, icon(ic, 28) if ic else '', label, '<span class="key">{}</span>'.format(key) if key else '')


def row(*parts, cls='', extra=''):
    return '<div class="row {}" style="{}">{}</div>'.format(cls, extra, ''.join(parts))


def col(*parts, cls='', extra=''):
    return '<div class="col {}" style="{}">{}</div>'.format(cls, extra, ''.join(parts))


def p(text, cls=''):
    return '<div class="{}">{}</div>'.format(cls, text)


def face(name, size):
    return '<img class="face" style="width:{0}px;height:{0}px" src="{1}">'.format(size, url('gui/hud/portraits/{}.png'.format(name)))


def badge(ic, fill='#ece4f6', size=72):
    return '<span class="badge" style="background:{0};width:{1}px;height:{1}px">{2}</span>'.format(fill, size, icon(ic, size * 3 // 5))


def bg(path, tint=False, dim=False, blur=0):
    return '<div class="bg" style="background-image:url({});{}"></div>{}{}'.format(
        url(path).replace(' ', '%20'), 'filter:blur({0}px);inset:-{0}px'.format(blur) if blur else '',
        '<div class="tint"></div>' if tint else '', '<div class="dim"></div>' if dim else '')


def front(title, ic, back):
    """The approved frame of every front-menu board: blurred menu art, title, back capsule, hairline."""
    return (bg('gui/ellrijord/derived/backdrop_dark.jpg', tint=True)
            + at(64, 40, 1200, row(icon(ic, 54), '<h1>{}</h1>'.format(title)))
            + '<div class="abs" style="right:64px;top:48px">{}</div>'.format(button(back))
            + '<div class="abs" style="left:64px;right:64px;top:130px;height:2px;background:var(--gold)"></div>')


ROOM = 'gui/maps/bedroom2.png'
TOWN = 'gui/maps/main_map_day.png'
LAKE = 'images/minigames/fishing/backgrounds/'
DECK = 'images/minigames/memory/tsuki_plushies/'


def room_top(when, place, phase='day', tutorial=None):
    fill = {'day': '#cfe3f4', 'gold': '#f6d3a4', 'night': '#40304e'}[phase]
    clock = at(28, 24, 'auto', row(badge('moon' if phase == 'night' else 'sun', fill, 66),
               col(p(when, 's m'), '<h3>{}</h3>'.format(place), extra='gap:0')), 'panel', extra='width:auto;')
    keys = [('Map', 'map', 'M'), ('Player Hub', 'journal', 'I'), ('Wait', 'moon', 'W'), ('Help', 'note', 'H'), ('Menu', 'gear', 'Esc')]
    out = []
    for label, ic, key in keys:
        cls = 'off' if tutorial and label not in (tutorial, 'Menu') else ''
        cls += ' target' if label == tutorial else ''
        out.append(button(label, ic, cls, key))
    return clock + '<div class="abs row wrap" style="right:28px;top:30px;gap:12px;justify-content:flex-end;max-width:1180px">{}</div>'.format(''.join(out))


def dock(actions, title='Around you', focus=0, off=()):
    cells = ''.join(button(a, ic, ('focus' if i == focus else '') + (' off' if a in off else '')) for i, (a, ic) in enumerate(actions))
    return ('<div class="abs" style="left:0;right:0;bottom:30px;display:flex;justify-content:center"><div class="panel" style="max-width:1500px">'
            + row('<h3 style="white-space:nowrap">{}</h3>'.format(title), '<div class="row wrap" style="gap:14px">{}</div>'.format(cells), extra='gap:28px') + '</div></div>')


HOME = [('PC', 'cards'), ('Dresser', 'ribbon'), ('Bed / Rest', 'bed'), ('Look around', 'sparkle'), ('Home hallway', 'map')]


# ------------------------------------------------------------------------------------------------ boards

def news_article():
    text = 'The text of this entry comes from the game’s news list. Today every entry still holds a placeholder.'
    return front('News', 'note', 'Back to news') + at(260, 170, 1400, (
        '<div style="height:380px;border-radius:12px;background:url({}) center/cover"></div>'.format(url('gui/news/update_image.png'))
        + col('<span><span class="tag pinkt">Main story</span></span>', '<h2 class="big">Main Story</h2>', p(text), p(text, 'm'), extra='margin-top:22px')
        + '<div class="hr" style="margin:22px 0"></div>' + row(button('Previous', None), '<span class="grow"></span>', p('1 of 5', 'm s'), '<span class="grow"></span>', button('Next', None, 'focus'))
    ), 'panel')


def news_roadmap():
    chapters = [
        ('Chapter I', 'Where the Void First Whispers', ['3 Main Romance Routes', '1 Hidden Unlockable Route', '6–8 Hours of Story-Driven Content', 'School, City &amp; Forest Exploration', 'Branching Relationship Paths'], 'pinkt'),
        ('Chapter II', 'When Hearts Deepen and Shadows Stir', ['3 New Romance Routes', 'Expanded Forest &amp; Night Exploration', 'Void Corruption System', 'Dream Sequence Events', 'New City Locations'], ''),
        ('Chapter III', 'When Ellrijord Steps Forward', ['Full Lady Ender Route', 'Major Story-Altering Decisions', 'Supernatural &amp; Political Intrigue Routes', 'Expanded Supporting Cast', 'Multiple Route Outcomes'], 'gold')]
    ends = ['This chapter introduces the core cast, the fragile warmth of budding romance, and the first quiet signs that something unseen is stirring.', 'As relationships strengthen and secrets surface, the balance between light and Void becomes increasingly fragile.', 'This chapter marks a turning point. Long-held mysteries unravel, loyalties are tested.']
    cells = ''.join('<div class="panel" style="flex:1">' + col(
        '<span><span class="tag {}">{}</span></span>'.format(c, t), '<h2>{}</h2>'.format(n), '<div class="hr"></div>',
        ''.join(row(icon('sparkle', 26), p(x, 'grow'), extra='gap:12px;margin-bottom:12px;align-items:flex-start') for x in items), '<div class="hr"></div>', p(e, 's m')) + '</div>'
        for (t, n, items, c), e in zip(chapters, ends))
    return (front('The Chronicle of Ellrijord', 'journal', 'Back to news')
            + at(64, 160, 1792, p('The story of Ellrijord unfolds in three great chapters.', 'c'), extra='color:#f8e9e0;')
            + at(64, 215, 1792, cells, 'row', 720, 'align-items:stretch;gap:24px;'))


def gallery_picture():
    pic = url('secrets/Picture Frames/picture1.png').replace(' ', '%20')
    return ('<div class="bg" style="background:#120c1c"></div>'
            + '<div class="abs" style="left:0;right:0;top:30px;height:900px;background:url({}) center/contain no-repeat"></div>'.format(pic)
            + '<div class="abs" style="left:48px;top:450px">{}</div>'.format(button('Previous', None, 'focus', '&lt;'))
            + '<div class="abs" style="right:48px;top:450px">{}</div>'.format(button('Next', None, '', '&gt;'))
            + '<div class="abs" style="right:48px;top:40px">{}</div>'.format(button('Close', 'close', '', 'Esc'))
            + '<div class="abs" style="left:0;right:0;bottom:36px;display:flex;justify-content:center"><div class="panel row" style="gap:26px"><h3>Picture Frame 1</h3><span class="m">Secret pictures</span><span class="tag">1 of 2</span></div></div>')


def secret_codes():
    entry = col('<h2>Do you know a secret?</h2>', p('Type a code to unlock hidden content.', 'm'),
                '<div style="border:2px solid var(--edge);border-radius:14px;background:#fff;padding:16px 22px;font-size:calc(30px*var(--k));letter-spacing:4px">ABC<span style="color:#c4567a">|</span></div>',
                row(button('Unlock', 'star', 'p focus'), button('Clear')), '<div class="hr" style="margin:12px 0"></div>',
                '<div class="tinted">{}</div>'.format(row(icon('heart', 40), p('The answer appears here: what the code unlocked, or that nothing changed.', 'grow'))), extra='gap:20px')
    art = '<div style="height:100%;border-radius:12px;background:url({}) center/cover"></div>'.format(url('gui/extra/do_not_enter.png'))
    return front('Secret codes', 'lock_rose' if (GAME / 'gui/ellrijord/Icons/lock_rose.png').exists() else 'lock', 'Back to extras') + at(64, 170, 1100, entry, 'panel', 560) + at(1196, 170, 660, art, 'panel', 560)


def popup_quest():
    toast = ('<div class="abs panel" style="left:28px;top:24px">' + row(badge('star', '#f6e5bc'), col(p('Achievement unlocked', 'g'), '<h3>Frame Hunter</h3>', p('Discover 25 hidden picture frames.', 's m'), extra='gap:2px')) + '</div>')
    box = col(row(icon('journal', 40), p('New quest', 'g')), '<h2 class="big">Tsuki’s Lost Plushies</h2>', '<div class="hr"></div>',
              p('Hidden plushies are scattered across different locations. Keep an eye out while exploring and collect them when you find them.'),
              '<div style="text-align:center;margin-top:10px">{}</div>'.format(button('Continue', None, 'p focus')))
    return bg(ROOM, dim=True) + '<div class="abs" style="inset:0;display:flex;align-items:center;justify-content:center"><div class="stitched" style="width:980px">{}</div></div>'.format(box) + toast


def popup_found():
    pic = url('secrets/Picture Frames/picture1.png').replace(' ', '%20')
    box = row('<img style="height:640px;border-radius:12px;border:3px solid #dfb9ae" src="{}">'.format(pic),
              col('<span><span class="tag gold">Secret found</span></span>', '<h2 class="big">You’ve discovered a secret.</h2>', p('It has been added to your gallery.', 'm'),
                  '<div>{}</div>'.format(button('Continue', None, 'p focus')), cls='grow', extra='gap:26px'), extra='gap:44px')
    return bg(ROOM, dim=True) + '<div class="abs" style="inset:0;display:flex;align-items:center;justify-content:center"><div class="panel" style="width:1180px">{}</div></div>'.format(box)


def room_home():
    spot = '<div class="abs" style="left:1110px;top:300px;width:520px;height:330px;border-radius:26px;border:4px solid #ffe69c;background:#ffe69c22"></div>' + at(1250, 640, 'auto', row(icon('bed'), 'Bed / Rest'), 'b', extra='width:auto;display:inline-flex;')
    return bg(ROOM) + room_top('Day 2 · Morning · 07:00', 'Your bedroom') + spot + dock(HOME, focus=2) + at(1530, 180, 360, row(icon('heart'), p('A quiet moment.', 'm')), 'panel')


def room_friends():
    people = [('tsuki', 'Tsuki'), ('Aria', 'Aria'), ('Poko', 'Poko'), ('Mimi', 'Mimi'), ('Kuroe', 'Kuroe'), ('Sakura', 'Sakura'), ('Rika', 'Rika')]
    cells = ''.join('<div class="{}" style="padding:0">{}</div>'.format('sel' if i == 1 else 'card', row(face(f, 64), p(n), extra='gap:12px')) for i, (f, n) in enumerate(people))
    who = '<h3 style="margin-bottom:12px">Who’s here</h3><div class="who">{}</div>'.format(cells)
    return (bg(TOWN) + room_top('Day 2 · Midday · 12:15', 'School courtyard')
            + '<style>.who{display:grid;grid-template-columns:1fr 1fr;gap:10px}.large .who{grid-template-columns:1fr;gap:4px;max-height:540px;overflow:hidden}.large .who .face{width:46px!important;height:46px!important}</style>'
            + '<div class="abs panel" style="right:28px;top:{}px;width:440px">{}</div>'.format(190, who)
            + dock([('Look around', 'sparkle'), ('School gates', 'map'), ('School corridor', 'map')], focus=9)
            + at(1040, 420, 380, col(p('Talk to Aria', 'g'), p('A new conversation takes 10 minutes.', 's')), 'stitched'))


def room_tutorial():
    text = 'The Map button is up there. Open it! You can travel to unlocked places and see which ones are open right now.'
    say = row(face('tsuki', 170), col('<h3>Mini Tsuki</h3>', p(text), row(button('Skip tutorial', None, 'focus'), '<span class="grow"></span>', p('Step 2 of 7', 'c m')), cls='grow'), extra='gap:28px')
    return (bg(ROOM) + '<div class="abs" style="inset:0;background:#2a1f3240"></div>' + '<style>.target{outline:5px solid #ffe69c;outline-offset:6px;box-shadow:0 0 30px 12px #ffe69c}</style>'
            + room_top('Day 2 · Morning · 07:00', 'Your bedroom', tutorial='Map') + dock(HOME, focus=9, off=[a for a, _ in HOME]) + at(60, 470, 1080, say, 'stitched'))


def town_map():
    places = [('Home', 875, 850, 'Free', 'You are here', 1), ('School', 730, 520, '15 min', 'Closed · opens 07:30', 0), ('Town centre', 1330, 580, '15 min', 'Open until 21:00', 1),
              ('Riverside park', 520, 390, '', 'Locked · check the bulletin on your PC', -1), ('Forest path', 700, 250, '15 min', 'Open until 23:00', 1), ('Forest Lake', 960, 250, '15 min', 'Open until 23:00', 1)]
    pins = ''.join('<div class="abs" style="left:{}px;top:{}px;text-align:center;transform:translate(-50%,-50%)">{}</div>'.format(
        120 + (x - 420) * 1.05, y, button(n, 'lock' if s < 0 else ('fox' if n == 'Home' else 'map'), 'focus' if n == 'Town centre' else 'off' if s < 1 else '')) for n, x, y, t, d, s in places)
    items = ''.join('<div class="{}">{}</div>'.format('sel' if n == 'Town centre' else 'card', row(icon('lock' if s < 0 else 'map', 36), col(p(n), p(d, 'c m'), cls='grow', extra='gap:0'), p(t, 's')))
                    for n, x, y, t, d, s in places)
    return (bg(TOWN, dim=True, blur=14) + at(48, 40, 1300, '<div style="height:920px;border-radius:12px;background:url({}) center/cover"></div>'.format(url(TOWN)), 'panel', 960) + pins
            + at(1376, 40, 496, '<div style="display:flex;flex-direction:column;height:100%">' + col('<h2>Midgard</h2>', p('Day 2 · Morning · 07:00', 's m'), '<div class="hr"></div>', extra='gap:8px;margin-bottom:12px')
                 + '<div class="col" style="gap:8px;flex:1;overflow:hidden">' + items + '</div>' + row(button('Travel', 'map', 'p'), button('Back', None, '', 'Esc'), extra='justify-content:center;padding-top:14px') + '</div>', 'panel', 960))


def wait():
    rows = ''.join('<div class="{}">{}</div>'.format(c, row(icon(ic, 40), p(t, 'grow'), p('until ' + u, 's m'))) for t, u, ic, c in
                   [('15 minutes', '12:30', 'mug', 'sel'), ('One hour', '13:15', 'book', 'card'), ('The next part of the day', '13:00', 'sun', 'card')])
    box = col(row(icon('moon', 44), '<h2 class="big">Take a moment</h2>'), p('It is 12:15. People may move while you wait.', 'm'), rows, '<div style="text-align:center">{}</div>'.format(button('Back', None, '', 'Esc')))
    return bg(TOWN, dim=True) + '<div class="abs" style="inset:0;display:flex;align-items:center;justify-content:center"><div class="panel" style="width:900px">{}</div></div>'.format(box)


def help_page():
    tips = [('map', 'Map', 'M', 'Travel to unlocked, open places. Different areas take 15 minutes; nearby rooms are free.'), ('journal', 'Player Hub', 'I', 'Inventory, quests, collectibles and character notes.'),
            ('moon', 'Wait', 'W', 'Pass time. New conversations take 10 minutes.'), ('heart', 'People', '', 'They follow their own routines. Check your PC to see where they usually go.'),
            ('book', 'Classes', '', 'Attend classes from your classroom.'), ('bed', 'Sleep', '', 'You can sleep in your bedroom from 21:00.')]
    cells = ''.join('<div class="card">{}</div>'.format(row(icon(ic, 44), col(row('<b>{}</b>'.format(t), '<span class="key">{}</span>'.format(k) if k else ''), p(d, 's m'), cls='grow', extra='gap:4px'), extra='align-items:flex-start')) for ic, t, k, d in tips)
    box = col(row(face('tsuki', 96), col('<h2>Mini Tsuki’s reminders</h2>', p('Save and load through the pause menu at any time.', 's m'), extra='gap:2px')),
              '<div style="display:grid;grid-template-columns:1fr 1fr;gap:14px">{}</div>'.format(cells), row(button('Replay tutorial', 'fox'), button('Back', None, 'p focus', 'Esc'), extra='justify-content:center'))
    return bg(ROOM, dim=True) + '<div class="abs" style="inset:0;display:flex;align-items:center;justify-content:center"><div class="panel" style="width:1360px">{}</div></div>'.format(box)


def day1_room():
    return (bg('gui/maps/bedroom1.png') + '<div class="abs panel" style="left:28px;top:24px">{}</div>'.format(row(badge('sun', '#cfe3f4', 66), col(p('Day 1', 's m'), '<h3>Your bedroom</h3>', extra='gap:0')))
            + '<div class="abs" style="right:28px;top:30px">{}</div>'.format(button('Menu', 'gear', '', 'Esc'))
            + dock([('Dresser', 'ribbon'), ('Door', 'map'), ('Bed', 'bed'), ('Desk', 'book')]))


def window(x, y, w, h, title, ic, body, active=True):
    head = row(icon(ic, 34), p(title, 'grow'), '<span class="b" style="padding:2px 14px;min-height:40px">–</span>', '<span class="b" style="padding:2px 12px;min-height:40px">{}</span>'.format(icon('close', 22)))
    return at(x, y, w, head + '<div class="hr" style="margin:10px 0 20px"></div>' + body, 'panel', h, '' if active else 'opacity:.93;')


def pc():
    apps = [('note', 'School Bulletin'), ('sun', 'Daily Routines'), ('journal', 'Journal'), ('cards', 'Minigames'), ('frame', 'Personalise')]
    tiles = ''.join('<div style="width:170px;min-height:130px;border-radius:24px;background:{};border:3px solid {};padding:14px 6px;text-align:center;line-height:1.15" class="s">{}<br>{}</div>'.format(
        '#fff' if i == 1 else '#fffaf4e0', '#c4567a' if i == 1 else 'transparent', icon(ic, 50), t) for i, (ic, t) in enumerate(apps))
    hours = [('07:00–09:00', 'Kitchen'), ('09:00–12:00', 'Town centre'), ('12:00–14:00', 'Kitchen'), ('14:00–18:00', 'Home hallway'), ('18:00–21:00', 'Kitchen')]
    faces = ''.join('<div class="{}" style="padding:0">{}</div>'.format('sel' if i == 0 else 'card', row(face(f, 50), p(n), extra='gap:12px')) for i, (f, n) in enumerate([('Hana', 'Hana'), ('tsuki', 'Tsuki'), ('Aria', 'Aria'), ('Poko', 'Poko'), ('Mimi', 'Mimi')]))
    body = '<div class="row" style="align-items:flex-start;gap:26px"><div class="col" style="width:290px;gap:8px">{}</div><div class="grow"><h3>Hana’s usual day</h3>{}</div></div>'.format(
        faces, ''.join('<div class="row" style="padding:13px 0;border-bottom:2px solid var(--line)"><b style="width:calc(170px*var(--k))">{}</b>{}</div>'.format(a, b) for a, b in hours))
    task = row(button('Shut down', None), '<span class="grow"></span>', ''.join('<span class="badge" style="width:60px;height:60px;{}">{}</span>'.format('background:#f7d3dc;border-color:#c4567a' if i == 1 else '', icon(ic, 34)) for i, (ic, t) in enumerate(apps)),
               '<span class="grow"></span>', icon('sun'), p('<b>16:00</b> · Day 2'), button('Menu', 'gear'))
    return (bg('gui/pc/wallpapers/moonlight.png') + '<div class="abs col" style="left:36px;top:36px">{}</div>'.format(tiles)
            + window(330, 60, 900, 600, 'School Bulletin', 'note', '<h3>New term notices</h3>', False) + window(560, 130, 1180, 760, 'Daily Routines', 'sun', body)
            + '<div class="abs" style="left:0;right:0;bottom:0;background:var(--paper);border-top:3px solid #dfb9ae;padding:12px 28px">{}</div>'.format(task))


def games():
    a = col('<img style="width:100%;height:300px;object-fit:contain" src="{}">'.format(url(DECK + 'back.png')), '<h2>Tsuki’s Memory Challenge</h2>', p('Find the matching pairs in Tsuki’s plushie deck.', 'm'), p('Personal best: 9 moves · 00:02', 's'), '<div>{}</div>'.format(button('Play', None, 'p focus')))
    b = col('<div style="height:300px;border-radius:12px;background:url({}) center/cover"></div>'.format(url(LAKE + 'day.png')), '<h2>Forest Lake Fishing</h2>', p('Cast a line beneath the waterfall. Discover what swims below.', 'm'), p('Personal best: 550 · 2 of 8 species', 's'), '<div>{}</div>'.format(button('Play', None, 'p')))
    return (bg('gui/pc/wallpapers/moonlight.png', tint=True, blur=12) + at(64, 40, 1200, row(icon('cards', 54), '<h1>Minigames</h1>'))
            + '<div class="abs row" style="right:64px;top:48px">{}{}{}</div>'.format(button('Save'), button('Menu', 'gear'), button('Back'))
            + '<div class="abs" style="left:64px;right:64px;top:130px;height:2px;background:var(--gold)"></div>'
            + at(180, 180, 764, a, 'panel', 590) + at(976, 180, 764, b, 'panel', 590))


def memory_setup():
    levels = [('Easy', '4 × 3', '6 pairs', 1), ('Normal', '4 × 4', '8 pairs', 1), ('Hard', '6 × 4', '12 pairs', 1), ('Expert', '6 × 6', '18 pairs', 0), ('Tsuki’s Challenge', '8 × 6', '24 pairs', 0)]
    rows = ''.join('<div class="{}" style="padding:0 6px;{}">{}</div>'.format('sel' if i == 1 else 'card', '' if on else 'opacity:.6', row(icon('cards' if on else 'lock', 34), p('<b>{}</b>'.format(n), 'grow'), p(g, 'm'), p(k), extra='gap:22px')) for i, (n, g, k, on) in enumerate(levels))
    left = col('<h2>Choose your challenge</h2>', rows, p('Bigger challenges will open when more plushies arrive.', 's m'), extra='gap:12px')
    right = col('<img style="height:360px;object-fit:contain" src="{}">'.format(url(DECK + 'back.png')), '<h3 style="text-align:center">Tsuki’s plushies</h3>', p('Find each pair. Keep an eye on your moves. Have fun!', 'm s'), extra='text-align:center')
    return (bg('gui/pc/wallpapers/moonlight.png', tint=True, blur=12) + at(64, 40, 1200, row(icon('cards', 54), '<h1>Tsuki’s Memory Challenge</h1>'))
            + '<div class="abs row" style="right:64px;top:48px">{}{}{}</div>'.format(button('Save'), button('Menu', 'gear'), button('Back'))
            + '<div class="abs" style="left:64px;right:64px;top:130px;height:2px;background:var(--gold)"></div>' + at(200, 180, 980, left, 'panel') + at(1210, 180, 510, right, 'stitched'))


def memory_board():
    stats = ''.join('<div class="card grow" style="padding:0 6px">{}</div>'.format(row(icon(ic, 40), col(p(l, 'c m'), p('<b>{}</b>'.format(v)), extra='gap:0'))) for ic, l, v in [('paw', 'Moves', '4'), ('sun', 'Time', '00:32'), ('cards', 'Matched pairs', '2 / 8'), ('star', 'Personal best', '9 moves · 00:48')])
    shown = {1: 1, 4: 2, 6: 1, 9: 3, 11: 2}
    cards = ''.join('<div style="position:relative;width:128px;height:172px"><img style="width:100%;height:100%;{}" src="{}">{}{}</div>'.format(
        'outline:4px solid #c4567a;outline-offset:3px;border-radius:12px' if i == 9 else '', url(DECK + ('front.png' if i in shown else 'back.png')),
        '<img style="position:absolute;left:14px;top:12px;width:100px;height:140px;object-fit:contain" src="{}">'.format(url(DECK + 'illustrations/plush_{:02d}.png'.format(shown[i] + 1))) if i in shown else '',
        '<span style="position:absolute;right:-8px;top:-8px;background:#dff3e8;border:2px solid #6bb08d;border-radius:50%;padding:5px;display:flex">{}</span>'.format(icon('check', 24)) if i in shown and i != 9 else '') for i in range(16))
    board = '<div style="display:grid;grid-template-columns:repeat(4,128px);gap:14px 26px;justify-content:center">{}</div>'.format(cards)
    tsuki = '<div style="height:520px;border-radius:12px;background:url({}) center 12%/cover"></div>'.format(url('gui/inventory_system/collectibles/tsuki_plushies.png').replace(' ', '%20')) + '<div class="tinted" style="margin-top:20px">{}</div>'.format(col('<h3>Tsuki</h3>', p('Ready? Let’s find all their little friends!'), extra='gap:4px'))
    return (bg('gui/pc/wallpapers/moonlight.png', tint=True, blur=12) + at(48, 22, 1000, '<h1 style="font-size:42px">Tsuki’s Memory Challenge</h1>')
            + '<div class="abs row" style="right:48px;top:22px">{}{}{}{}</div>'.format(button('Restart'), button('Instructions', 'note'), button('Save'), button('Exit'))
            + at(48, 96, 1824, stats, 'row') + at(48, 196, 1200, board, 'panel', 830) + at(1272, 196, 600, tsuki, 'stitched', 830))


def fishing_setup():
    rods = [('Wooden Rod', 'A simple, trusty companion.', 1)] + [(n, 'Not available yet', 0) for n in ('Reinforced Rod', 'Silverstream Rod', 'Moonlight Rod', 'Foxfire Rod', 'Yggdrasil Rod')]
    rows = ''.join('<div class="{}" style="padding:0 6px;{}">{}</div>'.format('sel' if on else 'card', '' if on else 'opacity:.6', row(icon('check_rose' if on and (GAME / 'gui/ellrijord/Icons/check_rose.png').exists() else 'lock', 30), p('<b>{}</b>'.format(n), 'grow'), p(d, 'c m'))) for n, d, on in rods)
    left = col('<h2 class="big">Forest Lake</h2>', p('Beneath the waterfall, a quieter kind of adventure.', 'm'), '<div class="hr"></div>', row(icon('sun', 36), p('Day at the lake')), row(icon('heart', 36), p('30 fish, 3 bait lives, up to ×5 score')), row(icon('star', 36), p('Personal best: 550')), row(icon('book', 36), p('Species discovered: 2 / 8')),
               '<div class="tinted s">Catches go to your inventory. If it fills up, the lake keeps the rest safe until you collect them here.</div>')
    right = col('<h2>Choose your rod</h2>', rows, extra='gap:8px')
    return bg(LAKE + 'day.png') + '<div class="abs" style="inset:0;background:#2a1f3250"></div>' + at(150, 90, 780, left, 'panel', 600) + at(960, 90, 810, right, 'panel', 600) + '<div class="abs row" style="left:0;right:0;bottom:250px;justify-content:center;gap:24px">{}{}{}</div>'.format(button('Cast a line', None, 'p focus'), button('Lakekeeper’s Journal', 'book'), button('Return', None, '', 'Esc'))


def fishing_play():
    stat = lambda l, v: '<div>{}</div>'.format(col(p(l, 'c m'), p('<b>{}</b>'.format(v)), extra='gap:0;min-width:110px'))
    lives = ''.join(icon('heart', 30) for _ in range(3))
    top = row(col('<h3>Forest Lake</h3>', p('Day · Wooden Rod', 'c m'), extra='gap:0'), '<span class="grow"></span>', stat('Catch', '4 / 30'), stat('Bait', '<span class="row" style="gap:4px">' + lives + '3 / 5</span>'), stat('Score', '550'), stat('Streak', '2 · ×2'), '<span class="grow"></span>', button('Pause', None, '', 'Space'), button('Help', 'note'), button('Exit'), extra='gap:26px')
    fish = ''.join('<img class="abs" style="left:{}px;top:{}px;width:150px" src="{}">'.format(x, y, url('images/minigames/fishing/fish/{}.png'.format(n))) for x, y, n in [(420, 560, 'goldenfin'), (1240, 700, 'moonfin'), (1500, 480, 'sunset_koi')])
    hook = '<div class="abs" style="left:759px;top:300px;width:2px;height:330px;background:#fff"></div><img class="abs" style="left:738px;top:620px;width:44px" src="{}">'.format(url('images/minigames/fishing/gear/hook.png'))
    return bg(LAKE + 'day.png') + fish + hook + at(28, 20, 1864, top, 'panel') + '<div class="abs" style="left:0;right:0;bottom:26px;display:flex;justify-content:center"><span class="b">Move down to lower the hook. Lift your catch above the water.</span></div>'


def fishing_result():
    fish = ''.join('<div class="card">{}</div>'.format(row('<img style="width:150px" src="{}">'.format(url('images/minigames/fishing/fish/{}.png'.format(f))), col(p('<b>{}</b>'.format(n)), p(r, 'c m'), cls='grow', extra='gap:0'), '<span class="tag">× 1</span>', '<span class="tag gold">New</span>')) for f, n, r in [('goldenfin', 'Goldenfin', 'Common'), ('moonfin', 'Moonfin', 'Rare')])
    facts = ''.join('<div class="row" style="padding:12px 0;border-bottom:2px solid var(--line)"><span class="grow">{}</span><b>{}</b></div>'.format(a, b) for a, b in [('Fish landed', '2'), ('Longest streak', '2'), ('Rare, epic or legendary', '1'), ('Added to inventory', '2'), ('Kept safe at the lake', '0')])
    left = col('<h2>A basket of stories</h2>', p('Back on the shore. Your landed catches are safe.', 'm s'), row('<span style="font:400 calc(72px*var(--k))/1.1 Lora;color:var(--rose)">550</span>', p('points', 'm'), '<span class="tag gold">New best</span>'), facts)
    return bg(LAKE + 'day.png', dim=True, blur=8) + at(150, 90, 780, left, 'panel', 620) + at(960, 90, 810, col('<h2>Your catch</h2>', fish), 'panel', 620) + '<div class="abs row" style="left:0;right:0;bottom:240px;justify-content:center;gap:24px">{}{}{}</div>'.format(button('Play again', None, 'p focus'), button('Lakekeeper’s Journal', 'book'), button('Return', None, '', 'Esc'))


def fishing_journal():
    names = [('goldenfin', 'Goldenfin'), (None, 'Undiscovered'), (None, 'Undiscovered'), (None, 'Undiscovered'), (None, 'Undiscovered'), ('moonfin', 'Moonfin'), (None, 'Undiscovered'), (None, 'Undiscovered')]
    cells = ''.join('<div class="{}" style="text-align:center;padding:0">{}{}</div>'.format('sel' if n == 'Moonfin' else 'card', '<img style="width:150px;height:92px;object-fit:contain" src="{}">'.format(url('images/minigames/fishing/fish/{}.png'.format(f))) if f else '<div style="height:92px;padding-top:26px">{}</div>'.format(icon('lock', 40)), p(n, 's' if f else 's m')) for f, n in names)
    left = '<h2>The Lakekeeper’s Journal</h2>' + p('2 of 8 species discovered', 'm s') + '<div style="display:grid;grid-template-columns:repeat(2,1fr);gap:12px;margin-top:16px">{}</div>'.format(cells)
    right = col('<img style="width:100%;height:250px;object-fit:contain" src="{}">'.format(url('images/minigames/fishing/fish/moonfin.png')), row('<h2>Moonfin</h2>', '<span class="tag">Rare</span>'), p('Moonlight gathers along its crescent fins. Something deep below is listening.'), '<div class="hr"></div>',
                p('Total caught: <b>1</b>'), p('Waters: <b>Forest Lake</b>'), p('Availability: <b>Night</b>'), p('First discovery: <b>Day 2</b>'))
    spine = '<div class="abs" style="left:958px;top:110px;width:4px;height:780px;background:linear-gradient(90deg,#ecd3cb,#fbf4ec)"></div>'
    return bg(LAKE + 'day.png', dim=True, blur=8) + at(120, 70, 840, left, 'panel', 860) + at(960, 70, 840, right, 'panel', 860) + spine + '<div class="abs" style="left:0;right:0;bottom:50px;text-align:center">{}</div>'.format(button('Close journal', None, 'p focus', 'Esc'))


def controller_lost():
    box = col(row(badge('heart', '#f7d3dc', 84), col('<h2>Controller disconnected</h2>', p('The game is waiting for you. Plug it in again, or carry on with the mouse and keyboard.', 'm'), cls='grow', extra='gap:6px'), extra='gap:26px'), '<div style="text-align:center;margin-top:12px">{}</div>'.format(button('Continue', None, 'p focus', 'Enter')))
    return bg(ROOM, dim=True) + '<div class="abs" style="inset:0;display:flex;align-items:center;justify-content:center"><div class="panel" style="width:1000px">{}</div></div>'.format(box)


def controller_keyboard():
    rows = ['1234567890', 'qwertyuiop', 'asdfghjkl’', 'zxcvbnm,.?']
    keys = ''.join('<div class="row" style="gap:10px;justify-content:center">{}</div>'.format(''.join('<span class="b {}" style="width:108px;min-height:72px;border-radius:16px;font-size:calc(30px*min(var(--k),1.25))">{}</span>'.format('focus' if k == 'g' else '', k) for k in r)) for r in rows)
    last = row(*[button(l, None, c, k, 'min-height:72px;border-radius:16px') for l, k, c in [('Shift', 'LT', ''), ('@#:', 'LS', ''), ('Space', 'Y', ''), ('Backspace', 'X', ''), ('Done', 'RT', 'p')]], extra='justify-content:center;gap:10px')
    box = col('<h2 style="text-align:center">First name</h2>', '<div style="border:2px solid var(--edge);border-radius:14px;background:#fff;padding:14px 22px;font-size:calc(34px*var(--k));width:700px;margin:0 auto;text-align:center">Aka<span style="color:#c4567a">|</span></div>', keys, last)
    return bg('gui/ellrijord/derived/backdrop_dark.jpg', tint=True) + '<div class="abs" style="inset:0;display:flex;align-items:center;justify-content:center"><div class="panel" style="width:1340px">{}</div></div>'.format(box)


def controller_calibrate():
    box = col(p('Button 1 of 21', 'g'), '<h2 class="big">Press the button at the bottom</h2>', p('On an Xbox controller this is A, on a PlayStation controller Cross.', 'm'), '<div class="bar"><i style="width:5%"></i></div>',
              row(button('Back', None, 'off'), button('Skip', None, 'focus'), button('Cancel', None, '', 'Esc'), extra='justify-content:center;margin-top:16px'), extra='gap:22px;text-align:center')
    return front('Set up your controller', 'gear_rose', 'Back to settings') + '<div class="abs" style="inset:60px 0 0;display:flex;align-items:center;justify-content:center"><div class="panel" style="width:1100px">{}</div></div>'.format(box)


def press_any_key():
    return bg('gui/menu/Start.png') + '<div class="abs" style="left:0;right:0;bottom:90px;text-align:center;color:#fffaf4;font:400 calc(40px*var(--k))/1.3 Lora;text-shadow:0 2px 10px #000,0 0 4px #000">Press any button to continue</div>'


BOARDS = dict(news_article=news_article, news_roadmap=news_roadmap, gallery_picture=gallery_picture, secret_codes=secret_codes, popup_quest=popup_quest, popup_found=popup_found,
              room_home=room_home, room_friends=room_friends, room_tutorial=room_tutorial, town_map=town_map, wait=wait, help=help_page, day1_room=day1_room, pc=pc, games=games,
              memory_setup=memory_setup, memory_board=memory_board, fishing_setup=fishing_setup, fishing_play=fishing_play, fishing_result=fishing_result, fishing_journal=fishing_journal,
              controller_lost=controller_lost, controller_keyboard=controller_keyboard, controller_calibrate=controller_calibrate, press_any_key=press_any_key)
EXTRA = ['room_friends@large', 'room_friends@contrast', 'town_map@large', 'popup_quest@large', 'memory_setup@large']


def draw(name):
    board, _, look = name.partition('@')
    note = 'Concept, not a picture of the game' + {'large': ' · text and line spacing 150 %', 'contrast': ' · high contrast'}.get(look, '')
    place = 'left:50%;right:auto;top:10px;bottom:auto;transform:translateX(-50%)' if board in ('pc', 'fishing_journal') else ''
    html = '<!doctype html><meta charset="utf-8"><style>{}</style><body class="{}">{}<div class="note" style="{}">{}</div>'.format(CSS, look, BOARDS[board](), place, note)
    out = HERE / (name.replace('@', '-') + '.jpg')
    with tempfile.TemporaryDirectory(prefix='ell-concept-', ignore_cleanup_errors=True) as temp:
        page, shot = Path(temp) / 'page.html', Path(temp) / 'shot.png'
        page.write_text(html, encoding='utf-8')
        subprocess.run([str(EDGE), '--headless=new', '--disable-gpu', '--no-first-run', '--disable-extensions', '--disable-background-networking', '--disable-sync', '--hide-scrollbars', '--allow-file-access-from-files',
                        '--user-data-dir=' + str(Path(temp) / 'profile'), '--window-size=1920,1080', '--screenshot=' + str(shot), page.as_uri()], check=True, timeout=60, capture_output=True)
        with Image.open(shot) as image:
            assert image.size == (1920, 1080), image.size
            image.convert('RGB').save(out, quality=82)
    return name


if __name__ == '__main__':
    names = sys.argv[1:] or list(BOARDS) + EXTRA
    with ThreadPoolExecutor(4) as pool:
        for done in pool.map(draw, names):
            print('drawn', done, flush=True)
