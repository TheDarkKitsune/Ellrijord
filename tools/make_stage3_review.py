"""UI Pass 2, Phase C, Stage 3: one sheet for each screen of the world, with the design, and every state before and now.

    python -B tools/make_stage3_review.py --before output/ui-pass2/phase-C/stage3/before --after output/ui-pass2/phase-C/stage3/after

Both folders come from capture_ui_stage3.py. Writes docs/ui_pass2/phase-C/stage3/<screen>.jpg and overview.jpg.
"""
from make_stage1_review import PHASE, main

CONCEPTS = PHASE / 'concepts'
SHEETS = [
    ('free-roam', 'Free roam', CONCEPTS / 'room_friends.jpg', 'room-friends-aria', [
        ('room-friends', 'The courtyard at noon, with friends'), ('room-friends-aria', 'One of them is chosen'), ('room-kitchen', 'The kitchen at breakfast'), ('room-corridor', 'The school corridor, with a place that is still closed'),
        ('room-classroom', 'The classroom, before lessons'), ('room-lake', 'The lake in the evening'), ('room-night', 'The bedroom at night')]),
    ('bedroom', 'The bedroom', CONCEPTS / 'room_home.jpg', 'room-home-bed', [
        ('room-home', 'In the morning'), ('room-home-bed', 'Something in the room is chosen')]),
    ('tutorial', 'Mini Tsuki\'s tutorial', CONCEPTS / 'room_tutorial.jpg', 'tutorial-map', [
        ('tutorial-welcome', 'Welcome'), ('tutorial-map', 'Map'), ('tutorial-inventory', 'Player Hub'), ('tutorial-pc', 'PC'), ('tutorial-time', 'Time'), ('tutorial-door', 'Door'), ('tutorial-finish', 'The end')]),
    ('map', 'Town map', CONCEPTS / 'town_map.jpg', 'map-midday', [
        ('map-morning', 'At home, in the morning'), ('map-midday', 'At school, at noon'), ('map-night', 'At the lake, at night'), ('map-tutorial', 'During the tutorial')]),
    ('wait', 'Waiting', CONCEPTS / 'wait.jpg', 'wait', [('wait', 'At noon'), ('wait-late', 'Too late to wait')]),
    ('help', 'Help', CONCEPTS / 'help.jpg', 'help-home', [('help-home', 'At home: the tutorial can be played again'), ('help-away', 'Somewhere else')]),
    ('day1', 'Day 1: the bedroom', CONCEPTS / 'day1_room.jpg', 'day1-room', [('day1-room', 'Before dressing'), ('day1-room-dressed', 'After dressing')]),
    ('popups', 'Popups', CONCEPTS / 'popup_quest.jpg', 'popup-quest', [('popup-quest', 'A new quest'), ('popup-routes', 'New routes'), ('popup-plushie', 'A plushie was found')]),
    ('popup-found', 'A secret was found', CONCEPTS / 'popup_found.jpg', 'popup-secret', [('popup-secret', 'A picture frame')]),
    ('pc-desktop', 'PC: the desktop', PHASE / 'supplied/pc-desktop-1-icons-taskbar.jpg', 'pc-desktop-daylight', [
        ('pc-desktop', 'Moonlight'), ('pc-desktop-daylight', 'Daylight'), ('pc-desktop-twilight', 'Twilight, an app is chosen'), ('pc-tutorial', 'During the tutorial: no minigames yet')]),
    ('pc-windows', 'PC: the windows', CONCEPTS / 'pc.jpg', 'pc-windows', [
        ('pc-windows', 'Several windows'), ('pc-bulletin', 'School bulletin'), ('pc-bulletin-read', 'The same, read'), ('pc-routine', 'Daily routines'), ('pc-journal', 'Journal'), ('pc-journal-dream', 'Journal, after the dream'),
        ('pc-minigames', 'Minigames'), ('pc-personalise', 'Wallpaper'), ('pc-personalise-preview', 'Another wallpaper as a preview')]),
]

if __name__ == '__main__':
    main(SHEETS, PHASE / 'stage3', 'Stage 3', __doc__)
