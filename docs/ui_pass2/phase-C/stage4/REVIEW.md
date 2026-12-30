# Stage 4: the minigames

29 December 2026. Branch `ui/pass2`, local. Nothing pushed, nothing merged, no tag moved.

The list of games, Tsuki's Memory Challenge and fishing have the new look, and all of it can be played without a mouse. The rules are the same: the cards and
moves of Memory, the fish, dangers, rods, points and rewards of the lake. Scores, species, achievements and stored fish are read and kept as before.

![The designs beside the game](overview.jpg)

## Pictures

Each sheet has the design and the game now at the top. Below, every state before and now, in four looks: normal text, maximum text (150 % size and 150 %
line spacing), high contrast, and both together.

| Screen | Design | States on the sheet |
|---|---|---|
| [The list of games](games.jpg) | **your board** | nothing played yet |
| [Memory: choose a challenge](memory-setup.jpg) | concept | three challenges are open |
| [Memory: the board](memory-board.jpg) | concept | new, in play, no match, hard, finished, new best, rules, starting again |
| [Fishing: before the first cast](fishing-setup.jpg) | concept | day, night, inventory full, the lesson |
| [Fishing: the lake](fishing-play.jpg) | concept | day, a fish hooked, night, tangled in weeds, the guardian |
| [Fishing: pause and questions](fishing-pause.jpg) | concept | pause, instructions, starting again, going back |
| [Fishing: the result](fishing-result.jpg) | concept | a new best, thirty fish, nothing caught |
| [The Lakekeeper's Journal](fishing-journal.jpg) | concept | some species, one not caught yet, none, all |
| [Midgard — Town Map](map-heading.jpg) | concept | the town map, the map in the Player Hub |

## Fishing without a mouse

| | Moves the hook | Pauses |
|---|---|---|
| Keyboard | Up and Down | Esc or Space |
| Controller | directional buttons, or either stick; half a stick moves it more slowly | Start |
| Mouse | as before | as before |

Keys and buttons only say where the hook should go, as the mouse does. How fast it gets there, and what slows it or turns it around, is still decided by the
game's own rules, which were not changed. A controller's own settings for the sticks (dead zone, turned around) count here too.

## What works differently

| Where | Difference | Why |
|---|---|---|
| Town map | "Midgard — Town Map" on the map and in the Player Hub, in five languages. At home the Player Hub shows the plan of the house and says so | As you asked |
| List of games | Two cards instead of the four on your board | Cooking with Hana and Classroom quizzes don't exist yet, so they are not shown |
| Memory | "Play again" after a finished board keeps the result | Before, a new best was lost unless the player pressed Finish (bug #86) |
| Memory | A key pressed at the moment the clock moves is no longer lost | About 1 in 40 did nothing (bug #87) |
| Fishing | "Collect stored fish" says how many were collected, and how many stay because the inventory is full | Before, nothing seemed to happen (bug #27) |
| Fishing, result | Fish kept from earlier visits have a line of their own | Before, they were counted as if caught now (bug #28) |
| Fishing | If the game's window loses the focus, the pause opens with "Resume fishing" chosen | So that it can be continued without a mouse |

## Good to know

- **At the largest text** some repeated lines are left out, such as the hint beneath Tsuki on the Memory board. The same words are in the instructions.
- **Names stay as the game has them:** fish, rods, the stories of the fish and what Tsuki says during Memory are in English in every language, as decided (decision 16).
- **Bug #83** (half a second without Esc while menus fade) stays open for the final navigation and accessibility review.
- The old screens are still in the project with `_legacy` in their names. Nobody can open them. Stage 5 proposes what to remove.
- **`C:\c`** held 2,586 files. All of them were checked: only copies made by earlier tests. The folder is removed.

## Tests

Every suite was run in full on the finished stage. After every run the real player files, 91 of them, were the same byte for byte.

| What | Result |
|---|---|
| **New: this stage** (`test_ui_c4.py`): whole games of Memory and fishing without a mouse, the same lake once with the mouse and once with the keys, results and stored fish, every control, five languages at normal and largest text | 327 of 327 |
| Player data protection (`test_isolation.py`) | 40 of 40 |
| Free roam, map, Day 1, popups, PC (`test_ui_c3.py`) | 347 of 347 |
| Player Hub (`test_ui_c2.py`) | 256 of 256 |
| News and Extras (`test_ui_c1.py`) | 251 of 251 |
| Serious bugs (`test_serious_bugs.py`) | 315 of 315 |
| Settings (`test_ui_b2.py`) | 401 of 401 |
| Dialogue, choices, quick menus (`test_ui_b3.py`) | 310 of 310 |
| History, character selection, credits, saves, five languages (`test_ui_b3b.py`) | 363 of 363 |
| Saves and players of earlier versions (`test_ui_compat.py`) | 355 of 355 |
| Memory, with three kinds of card art | 242 of 242 on each |
| Fishing in the game, and its rules alone | all passed |
| Day 2 from start to end on both routes | 39 of 39 on each |
| PC, also after a restart | 80 of 80 |
| Image borders, main menu, prompts, typed name, the kit | all passed; lint has no new warning |
| Contrast ([CONTRAST.md](CONTRAST.md)) | 224 of 224; lowest for text on these screens 5.44:1, needed 4.5:1 |

Found while testing the new screens, and fixed before you see them:

- On the Memory board the focus could jump to another card after two that didn't match, and stayed on the last card at the end.
- Half a controller stick moved the hook too fast, and weeds didn't slow it.
- At the largest text, "Collect stored fish" couldn't be reached with the arrow keys.
- One of my new texts had changed "Quit" in the English main menu to "Exit".

## Your own play during this stage

You played for a few minutes on 29 December (23:19 to 23:27), while Stage 4 was not finished. That changed ten autosaves, the file with your settings and unlocks, and the index the Ren'Py launcher keeps
(`navigation.json`), as playing always does. The tests didn't touch them: your files are the same as in the copy I made right after you closed the game.

## Open

- A person still has to play both games with a real controller and on their own display. The tests press simulated buttons. This joins the open manual tests M1 to M3.
- The new texts join the open translation review (M4): [TRANSLATIONS_TO_REVIEW.md](TRANSLATIONS_TO_REVIEW.md).
- All release blockers stay open. Starlit Paws was not touched.
- For Stage 5, decision 20: what happens to the old screens nobody can open.
