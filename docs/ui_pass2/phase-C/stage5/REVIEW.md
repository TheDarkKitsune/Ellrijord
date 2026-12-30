# Stage 5: controller, start and the review of the whole game

30 December 2026. Branch `ui/pass2`, local. Nothing pushed, nothing merged, no tag moved.

The last old screens are done: every screen a player can reach on a computer now has the new look, follows large text and high contrast, speaks the chosen
language and can be used with the mouse, the keyboard or a controller. **This is a development milestone for your final UI review, not a release.** The
manual tests, the translation reviews and the release blockers are open.

![The designs beside the game](overview.jpg)

## The new screens

Each sheet has the design and the game now at the top. Below, every state before and now, in four looks: normal text, maximum text (150 % size and 150 %
line spacing), high contrast, and both together.

| Screen | Design | States on the sheet |
|---|---|---|
| [Controller disconnected and back](controller-lost.jpg) | concept | gone, connected again |
| [Which controller?](controller-choose.jpg) | concept of the calibration | two controllers, none |
| [Controller calibration](controller-calibrate.jpg) | concept | first step, a button not every controller has, directional buttons, a stick, last step |
| [On-screen keyboard](keyboard.jpg) | concept | a name, with Shift, symbols, a very long text |
| [Press any button](start.jpg) | concept | the picture after the story film |
| [Auto-forward and Skipping](signs.jpg) | your notification | Classic, Ellrijord |

## What works differently

| Where | Difference | Why |
|---|---|---|
| Controller unplugged | The clock of Memory and the lake wait too | Before, they ran on |
| Calibration | A skips, B goes one step back, X cancels | The old screen said "Cancel (X)", but X did nothing |
| Calibration | If the setup can't be saved, the game says so and goes on | Before, it stopped with an error |
| Choosing a controller | Works | Before, the game stopped: a picture was missing |
| Press any button | Any key, any button or a click | Before, only a few keys |
| Menus | **Bug #83 is fixed.** Esc and the back button work from the first moment a page appears. A double click still presses nothing on the next page | As you asked |
| Pause menu | B closes it, as Esc does | |
| Questions in the minigames | The safe answer is on the right and has the focus, as in all other questions | One order everywhere, as in your designs |
| Dialogue | **Bug #23 is fixed:** a character keeps the portrait when the player has chosen the same name, for example Aria | You approved this fix after B1 |
| Ren'Py's own messages | In the five languages: screenshots, self-voicing, the menus behind Shift+A and Shift+G | They were always English |

## The review of the whole game

Every screen was opened in every state that can be reached: 209 views, in four looks. I compared them with your designs and with each other, and a script read each one for texts that
are not translated and for fonts, styles and pictures from outside the kit.

| Looked at | Result |
|---|---|
| Typography | Lora for headings and dialogue, Nunito for everything else, or the font the player has chosen |
| Icons and pictures | All from the kit or from your artwork |
| Colours and contrast | 225 of 225 pairs pass. One value was too low, the safe answer in focus (4.44:1). It is 5.53:1 now |
| Buttons, spacing, notifications | Consistent. Corrected: the order of answers in the minigames, the date in the Lakekeeper's Journal, the signs for Auto-forward and Skipping |
| Texts | Left in English are only names, places, quests, fish, characters, credits, the roadmap and the story, as decided (decision 16) |
| Navigation | Every control is reached with the arrow keys and with a controller; back always goes one page back |

**The finished game at a glance**, 24 screens on a sheet: [final/](final/), at normal text (`standard-*.jpg`) and at maximum text with high contrast (`both-*.jpg`). Three messages of the lake share a name, so there are 206 pictures of the 209 views in each look; dialogue and choices in all three styles
follow at the end.

## Left as it is

- **"Inventory" in the pause menu** opens the screen called "Player Hub". The word is from your design of the pause menu, so I kept it.
- **The quick menu for touch screens** (phones and tablets) has the old look. A computer never shows it. In the [backlog](../../FEATURE_BACKLOG.md#controller-and-touch).
- **Letters with accents** (ä, é, ñ) can't be typed with a controller, only with a keyboard. Also in the backlog.
- **Ren'Py's own emergency menus** behind Shift+A and Shift+G keep their plain look on purpose: they must work even if something in the kit doesn't. They are translated. At the largest text a line of the graphics menu (Shift+G) overlaps a button; that is Ren'Py's own.
- **Seven places without a picture** of their own (school gates, corridor, classroom, courtyard, library, town centre, riverside park) show the town (bug #76, waits for your pictures).
- **World Codex, medals, Platinum's requirements, three sets of collectibles** are not there or say "Coming later", as you decided. Starlit Paws says "Coming soon" and was not touched.

## Old screens

138 screens that nobody can reach, about 7,700 lines, with the reason for each: [OLD_SCREENS.md](OLD_SCREENS.md). **Nothing has been removed.** In a throwaway
copy without them the whole interface works.

## Pictures

The archive with every picture of every phase and stage is on your computer: `output/ui-pass2/archive/index.html`. What is in it: [SCREENSHOTS.md](../../SCREENSHOTS.md).

## Tests

Every suite was run in full on the finished stage. After every run the real player files, 91 of them, were the same byte for byte.

| What | Result |
|---|---|
| **New: this stage** (`test_ui_c5.py`): controller, calibration, on-screen keyboard, start, the way back (bug #83), the player with somebody's name (bug #23), signs, Ren'Py's words, every control, five languages at normal and largest text | 282 of 282 |
| Player data protection (`test_isolation.py`) | 40 of 40 |
| Minigames (`test_ui_c4.py`) | 327 of 327 |
| Free roam, map, Day 1, popups, PC (`test_ui_c3.py`) | 347 of 347 |
| Player Hub (`test_ui_c2.py`) | 256 of 256 |
| News and Extras (`test_ui_c1.py`) | 251 of 251 |
| Serious bugs (`test_serious_bugs.py`) | 315 of 315 |
| Settings (`test_ui_b2.py`) | 401 of 401 |
| Dialogue, choices, quick menus (`test_ui_b3.py`) | 310 of 310 |
| History, character selection, credits, saves, five languages (`test_ui_b3b.py`) | 363 of 363 (see below) |
| Saves and players of earlier versions (`test_ui_compat.py`) | 355 of 355 (see below) |
| Memory, with three kinds of card art | 242 of 242 on each |
| Fishing in the game, and its rules alone | all passed |
| Day 2 from start to end on both routes | 39 of 39 on each |
| PC, also after a restart | 80 of 80 |
| Image borders, main menu, prompts, typed name, the kit | all passed; lint has no new warning |
| Every view of the game in four looks (`audit_ui.py`) | 209 of 209 open in each |
| Contrast ([CONTRAST.md](CONTRAST.md)) | 225 of 225; lowest for text anywhere in the measured screens 4.62:1, needed 4.5:1 |
| Each commit of this stage by itself | compiles |

**Two checks failed in the first full run.** Both were faults of the tests, which are corrected.

- `test_ui_b3b.py` (362 of 363): it pressed Enter while the save page was still fading in, because the computer was busy with several
tests. The game ignores Enter at that moment on purpose. The picture taken just before shows it. The test now waits for the page; then the whole suite passed.
- `test_ui_compat.py` (354 of 355): "Reset touches settings only" noticed a change in the number of lines the player has seen. Reset doesn't touch that list; Ren'Py adds the line on the screen to it, at that
  moment too. The test now fails only if Reset takes lines away. That part, all 22 checks, was run again and passed.

## A mistake of mine in git

The commit `ab97627` also took in 1,417 of your pictures from `game/scenes` (1.3 GB), which are not in git on purpose. A later commit takes them out again. **The files in your game folder were never changed.**
The pictures are still in the local history, so a push would upload them. Removing them there means making the last commits anew, which I only do if you say so. Nothing has been pushed, and no tag is affected.

## Open

- **Manual tests M1 to M3 and M5**: a person with a real controller, on their own display. The tests press simulated buttons. New for this list: unplug a controller in the story, in a menu and at the lake;
  calibrate a real one; type a name with it.
- **Translations (M4)**: 105 more texts, [TRANSLATIONS_TO_REVIEW.md](TRANSLATIONS_TO_REVIEW.md).
- **Release blockers**: R1 (Water Lemon), R6 (Starlit Paws), R8 (contributors) and R9 (the "Koikatsu" picture) stay open. See [RELEASE_BLOCKERS.md](../../RELEASE_BLOCKERS.md).
- **Bugs**: the [register](../../BUG_REGISTER.md) starts with a list of what is open: seven small things, none of which stops anybody from playing, and three that end when the old screens go.
