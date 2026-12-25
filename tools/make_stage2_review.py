"""UI Pass 2, Phase C, Stage 2: one sheet for each page of the Player Hub, with the design, and every state before and now.

    python -B tools/make_stage2_review.py --before output/ui-pass2/phase-C/stage2/before --after output/ui-pass2/phase-C/stage2/after

Both folders come from capture_ui_stage2.py. Writes docs/ui_pass2/phase-C/stage2/<page>.jpg and overview.jpg.
"""
from make_stage1_review import BOARDS, PHASE, main

SHEETS = [
    ('hub', 'Player Hub: Overview', BOARDS / 'hub.png', 'overview', [
        ('overview', 'Day 2, in the kitchen'), ('overview-new', 'Day 1, a new game: no place yet, nothing found'), ('overview-tutorial', 'During the tutorial of Day 2, with Mini Tsuki\'s tip'),
        ('overview-later', 'Day 4, in town')]),
    ('quests', 'Quests', BOARDS / 'hub_quests.png', 'quests-active', [
        ('quests-active', 'Active'), ('quests-main', 'Main story'), ('quests-side', 'Side quests'), ('quests-completed', 'Completed'), ('quests-none', 'None yet')]),
    ('inventory', 'Inventory', BOARDS / 'hub_inventory.png', 'inventory-some', [
        ('inventory-some', 'Some things'), ('inventory-item', 'A fish is chosen'), ('inventory-empty', 'Empty'), ('inventory-full', 'Every open place is taken')]),
    ('collectibles', 'Collectibles', BOARDS / 'hub_collectibles.png', 'collectibles-some', [
        ('collectibles-none', 'Nothing found'), ('collectibles-some', 'One found'), ('collectibles-all', 'Everything found that the game has'), ('collectibles-foxfire_paw_prints', 'Foxfire Paw Prints: later'),
        ('collectibles-dream_fragments', 'Dream Fragments: later'), ('collectibles-mystic_relics', 'Mystic Relics: later')]),
    ('characters', 'Characters', BOARDS / 'hub_characters.png', 'characters', [
        ('characters', 'Characters'), ('characters-player', 'The player\'s own character'), ('person-overview', 'One person: overview'), ('person-lore', 'Lore'), ('person-relationships', 'Relationships, without hearts'),
        ('person-routine', 'Routine')]),
    ('achievements', 'Achievements', BOARDS / 'hub_achievements.png', 'achievements-some', [
        ('achievements-none', 'All locked'), ('achievements-some', 'One unlocked'), ('achievements-all', 'All unlocked'), ('achievements-developer', 'In a developer build')]),
    ('map', 'Map', BOARDS / 'hub_map.png', 'map-home', [
        ('map-home', 'At home'), ('map-room', 'Another room is chosen'), ('map-school', 'At school'), ('map-night', 'At the lake, at night'), ('map-day1', 'Day 1: the game doesn\'t keep the place yet')]),
]

if __name__ == '__main__':
    main(SHEETS, PHASE / 'stage2', 'Stage 2', __doc__)
