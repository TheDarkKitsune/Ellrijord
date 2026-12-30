"""UI Pass 2, Phase C, Stage 4: one sheet for each screen of the minigames, with the design, and every state before and now.

    python -B tools/make_stage4_review.py --before output/ui-pass2/phase-C/stage4/before --after output/ui-pass2/phase-C/stage4/after

Both folders come from capture_ui_stage4.py. Writes docs/ui_pass2/phase-C/stage4/<screen>.jpg and overview.jpg.
"""
from make_stage1_review import BOARDS, PHASE, main

CONCEPTS = PHASE / 'concepts'
SHEETS = [
    ('games', 'The list of games', BOARDS / 'games.png', 'games', [('games', 'Nothing played yet')]),
    ('memory-setup', 'Memory: choose a challenge', CONCEPTS / 'memory_setup.jpg', 'memory-setup', [('memory-setup', 'Three challenges are open')]),
    ('memory-board', 'Memory: the board', CONCEPTS / 'memory_board.jpg', 'memory-play', [
        ('memory-start', 'A new board'), ('memory-play', 'Two pairs found, a card is turned'), ('memory-miss', 'Two cards that don\'t match'), ('memory-hard', 'Hard'),
        ('memory-done', 'Finished'), ('memory-done-best', 'Finished, with a new best'), ('memory-help', 'How to play'), ('memory-restart', 'Starting again')]),
    ('fishing-setup', 'Fishing: before the first cast', CONCEPTS / 'fishing_setup.jpg', 'fishing-setup', [
        ('fishing-setup', 'By day'), ('fishing-setup-night', 'At night, the lake keeps four fish'), ('fishing-setup-full', 'They don\'t fit into the inventory'), ('fishing-lesson', 'Mini Tsuki\'s lesson')]),
    ('fishing-play', 'Fishing: the lake', CONCEPTS / 'fishing_play.jpg', 'fishing-hooked', [
        ('fishing-day', 'By day'), ('fishing-hooked', 'A fish is hooked'), ('fishing-night', 'At night'), ('fishing-slowed', 'Tangled in weeds'), ('fishing-legend', 'The guardian of the deep')]),
    ('fishing-pause', 'Fishing: pause and questions', CONCEPTS / 'fishing_play.jpg', 'fishing-pause', [
        ('fishing-pause', 'Pause'), ('fishing-help', 'Instructions'), ('fishing-again', 'Starting again'), ('fishing-leave', 'Going back to the shore')]),
    ('fishing-result', 'Fishing: the result', CONCEPTS / 'fishing_result.jpg', 'fishing-result', [
        ('fishing-result', 'A new best, two new species'), ('fishing-result-full', 'Thirty fish, four stay at the lake'), ('fishing-result-none', 'Nothing caught')]),
    ('fishing-journal', 'The Lakekeeper\'s Journal', CONCEPTS / 'fishing_journal.jpg', 'fishing-journal', [
        ('fishing-journal', 'Two species found'), ('fishing-journal-later', 'One that nobody has caught yet'), ('fishing-journal-none', 'Nothing found yet'), ('fishing-journal-all', 'All species found')]),
    ('map-heading', 'Midgard — Town Map', CONCEPTS / 'town_map.jpg', 'map-midday', [('map-midday', 'The town map'), ('hub-map-town', 'The map in the Player Hub')]),
]

if __name__ == '__main__':
    main(SHEETS, PHASE / 'stage4', 'Stage 4', __doc__)
