# Stage 2: the Player Hub

25 December 2026. Branch `ui/pass2`, local. Nothing pushed, nothing merged, no tag moved.
**Approved as a development milestone on 29 December 2026** (tag `ui-pass2-phase-C-stage2`).

The Player Hub is one journal with seven pages, after your seven designs. Overview and Map are new. Everything on it is read from the game.
**The collectible totals were not changed in this stage.** They were decided at its review, 15 per set, and changed after it: [COLLECTIBLES.md](COLLECTIBLES.md).

![The designs beside the game](overview.jpg)

## Pictures

Each sheet has the design and the page now at the top. Below, every state before and now, in four looks: normal text, maximum text (150 % size and 150 %
line spacing), high contrast, and both together.

| Page | States on the sheet |
|---|---|
| [Overview](hub.jpg) | Day 1, the tutorial of Day 2, Day 2, Day 4 |
| [Quests](quests.jpg) | active, main story, side quests, completed, none |
| [Inventory](inventory.jpg) | some things, a fish chosen, empty, full |
| [Collectibles](collectibles.jpg) | nothing, one, everything found; the three sets that come later |
| [Characters](characters.jpg) | the list, the player's own character, overview, lore, relationships, routine |
| [Achievements](achievements.jpg) | locked, partly and fully unlocked; developer build |
| [Map](map.jpg) | at home, another room chosen, at school, the lake at night, Day 1 |

Overview and Map have no "before", because the old hub didn't have them. The "before" pictures of the last three collections show a player without a picture
frame: with one, the old hub stopped the game there (bug #84, below).

## Your decisions, as built

| Decision | In the game |
|---|---|
| 7, Map | At home your plan of the house, with the three real rooms marked: kitchen, hallway, bedroom. The others are faint and have no name. Elsewhere the town map with its six places, and whether each is open, closed or not unlocked. Choosing a place shows it; nobody travels and no time passes |
| 12, totals | Not touched. Waiting for your choice |
| 13, hearts and portraits | No hearts; their numbers are still in the data. The portraits are those of free roam; the picture with the other game's logo is no longer shown |
| 14, quests | No pins and no steps. Mini Tsuki's tip appears only during the tutorial |
| 15, name | "Player Hub" |
| 16, languages | [67 new texts](TRANSLATIONS_TO_REVIEW.md) in five languages. Quest, item, fish and character texts stay as you wrote them |

Collectibles, Characters and Achievements are drawn by the same parts as in Extras, so both always agree. A test compares them. The approved pages in Extras
look exactly as before, pixel for pixel, except for the slightly darker words on one pink tag (see Tests).

## Where the game differs from a design

| Where | Difference | Why |
|---|---|---|
| All pages | "Player Hub" instead of "Player journal"; the journal is a little taller | Decision 15; room for large text |
| Overview | Collectibles without "/ 75" | Three of the five sets have nothing to find, and the totals are on hold |
| Overview | The active quests as cards, no tracked quest | Decision 14 |
| Overview | On Day 1 and in a DLC the player's portrait instead of a place | The game keeps track of the place from Day 2 |
| Quests | Main story and Side quests as further filters | The old hub had them |
| Inventory | All, Clothing, Fish instead of Everyday, Keepsakes, Food | The kinds of things the game has |
| Inventory | Clothes have no description | The game has no text for them; none was made up |
| Inventory | Open slots and the most per slot are added | The old hub showed them |
| Collectibles | "Coming later" for three sets instead of 0 / 15 | There is nothing to find in them yet |
| Characters | Akari, Kaito, Tsuki and Rika, with four parts each | These are the characters with notes. The parts were in the old hub |
| Characters | No "Status: Met" | The game doesn't record who was met |
| Achievements | The chosen achievement instead of four medals | Decision 11; as in Extras |
| Map | Three rooms instead of six | Decision 7 |

## Good to know

- **Bug #84, found and fixed.** Once a picture frame had been found, opening Paw Prints, Dreams or Relics in the old hub stopped the game. Your own progress has a
  frame, so it would have happened to you.
- **Bug #85, found, not changed:** the frame quest can be missed in a new playthrough. It belongs to the choice in [COLLECTIBLES.md](COLLECTIBLES.md).
- **A correction to Stage 1.** I wrote that the game had never noted `STARFALL` and `MELODYKEY` as redeemed. That is only true from 22 February 2026 until Stage 1.
  Your own data has both, so your vault shows both as found. The [Stage 1 review](../stage1/REVIEW.md) is corrected.
- **Places without a picture.** School, the town centre and the park have no background picture in the game yet. The map then shows none, instead of a stand-in.
- **Bug #83** (half a second without Esc while menus fade) stays open for the final navigation and accessibility review.
- LB and RB turn the pages on a controller.

## Tests

Every suite was run in full on the finished stage. After every run the real player files, 91 of them, were the same byte for byte; they are also the same as in the
backup made before the stage.

| What | Result |
|---|---|
| **New: the Player Hub** (`test_ui_c2.py`): every way in and back, every state, every control by keyboard and controller, 34 views at the largest text in five languages | 224 of 224 |
| Player data protection (`test_isolation.py`) | 40 of 40 |
| News and Extras (`test_ui_c1.py`) | 251 of 251 |
| Serious bugs (`test_serious_bugs.py`) | 315 of 315 |
| Settings (`test_ui_b2.py`) | 401 of 401 |
| Dialogue, choices, quick menus (`test_ui_b3.py`) | 310 of 310 |
| History, character selection, credits, saves, five languages (`test_ui_b3b.py`) | 363 of 363 |
| Saves and players of six earlier versions (`test_ui_compat.py`) | 319 of 319 |
| Main menu, prompts, pause menu; the kit and lint; typed name | all passed, no new lint warning |
| Day 2 on both routes (with the hub opened from a room), PC, Memory, fishing, image borders | all passed |
| Contrast ([CONTRAST.md](CONTRAST.md)), 28 places on the hub among them | 118 of 118; lowest for text 4.62:1, needed 4.5:1 |

Found by these tests and fixed: the words on a pale pink tag, such as "Current location", were a little too pale (4.44:1). The tag beside a character in Extras is the
same one and got the darker rose too. At the largest text, the bag scrolled away from the thing in focus.

## Open

- A person still has to try the hub with a real controller and on their own display. This joins the open manual tests M1 to M3.
- The new texts join the open translation review (M4).
- All release blockers stay open.
