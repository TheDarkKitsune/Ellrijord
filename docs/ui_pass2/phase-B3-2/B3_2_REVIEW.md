# Phase B3 review, second part: a new dialogue style, history, name, credits, save and load

Work on branch `ui/pass2`, on top of the approved `ui-pass2-phase-B3-dialogue-2`, which is still in place with every earlier
tag. Nothing was pushed or merged. No story text, save, achievement, unlock, collectible or DLC progress was changed. Original
assets are untouched.

**How to read the results.** PASS means the running game was checked by a test, and I looked at the pictures. MANUAL PENDING
means it needs a person. Controller input in the tests is synthetic: no physical controller, sound, speech or translation
has been checked.

## 1. Results

| Task | Automated | Needs a person ([HUMAN_TESTS.md](HUMAN_TESTS.md)) |
|---|---|---|
| Classic: long choices that are not in focus | PASS | MANUAL PENDING |
| New dialogue style "Ellrijord" | PASS | MANUAL PENDING: 1.5, 2.4, 3.1, 3.2 |
| History | PASS | MANUAL PENDING: 1.2, 2.1 |
| Player's name | PASS | MANUAL PENDING: 1.1, 2.3 |
| Credits | PASS | MANUAL PENDING: 3.3 |
| Save and load | PASS | MANUAL PENDING: 1.3, 1.4, 2.2, 4.1 |
| Bugs #7b and #8 | written up, **not changed** | your approval: [SAVE_BUGS.md](SAVE_BUGS.md) |

## 2. What changed for players

**Classic.** Long choices that are not in focus are now a little darker behind the words. Measured in the game over a bright scene, every
long choice reaches at least 4.9:1 in all five fonts and up to the largest text, where the outermost ends had 3.8:1. Shapes, gradients and borders are the original's. The choice in focus still stands out (3.3:1).

**A new dialogue style, "Ellrijord".** Cream stitched paper with a small moon and stars from the logo, a night-plum name plate, a gold
ring around the portrait, and a paw that waits at the end of a line. It grows with its words, turns pages when a line is very long,
and has its own choices and one quick menu, which includes History. High contrast, 150 % text and spacing, and every font work. *Window
opacity* works too, and never makes the ink hard to read. The preview in Settings is drawn by the same code as the story.
**Nobody is moved to it.** It is one of three styles in Settings, and new players still start with Classic until you decide.

**History.** The old screen only said that history was disabled. Now it shows the last 250 lines that the game has always kept, speakers in their own
column, and opens at the line you are on. Arrow keys, Page Up and Down, Home, End, the wheel, d-pad and shoulder buttons
scroll. Every way out returns to the same line. It opens from the pause menu, the Ellrijord quick menu and the
controller's left trigger, which was listed as "Open History" but did nothing. Rollback is unchanged.

**Player's name.** The two characters and the background are the same. Names of only signs, or with letters that the story's fonts can't draw,
are refused with the reason. An empty name still means Akari or Kaito, and the screen says so. Enter in the name goes to
Confirm and does not confirm by itself. Choosing the other character keeps a typed name. A controller gets a
button for the on-screen keyboard.

**Credits.** All 20 people with their roles exactly as in your list, grouped by role. Then the music, Ren'Py and its licence, the three controller,
music-room and achievement tools, and the fonts with their copyright lines. "Add contributor details here." is hidden from
players; as soon as you write details, they show. Back returns to where the credits were opened.

**Save and load.** Each slot shows its picture, day, time of day and date; the side panel adds the place, the character's name and the play time.
Quick saves and autosaves have their own pages in Load. Pages go on as far as there are saves. The newest save is marked. Empty and damaged
slots say what they are; a damaged one can be deleted, not loaded. The first press chooses a slot, the second saves or loads. Overwriting, deleting
and loading ask first and name the save, with Cancel in focus.
Existing saves are neither renamed nor rewritten. Saves made by the previous version were loaded in the test, each at its
own line. They show date and play time, but no day or place, because they never stored them.

## 3. Decisions I need from you

1. **Default style.** Should new players start with **Ellrijord** instead of Classic? I recommend it. Players who already have a
   game would keep what they see now. Look at `sheets/dialogue-styles.jpg` first.
2. **Bug #7b.** May I write a slot's play time only after the save or deletion has happened? No risk to saves. ([SAVE_BUGS.md](SAVE_BUGS.md))
3. **Bug #8.** May I move the fixed lists (credits, gallery) out of the saves, under new names? Low risk. Old saves still load. ([SAVE_BUGS.md](SAVE_BUGS.md))
4. **Start name "Feniks".** A new game starts with the name *Feniks* already typed in. A player who only presses Confirm is called that, not Akari
   or Kaito. Is that intended? I left it.
5. **The Water Lemon font** says "All rights reserved" and points to its maker's licence page. Do you have a licence that allows
   it in a game? I can't tell from the files. Cinzel and Cinzel Decorative are under the Open Font License, but their licence text is missing from
   the project; I can add it.
6. **Credits to check:** the people's details are all placeholders, and one role list has "MAMA" and "PAPA". Shown as they are.

## 4. Choices I made; tell me if you want any changed

1. The save screen shows manual slots only, with a note where the other saves are.
2. There are 12 manual slots instead of 11, so that two pages are full. Slots with higher numbers show as well.
3. Names can have up to 20 letters, as before.
4. The pause menu has one more entry, History, and its buttons are slightly closer together.
5. The on-screen keyboard for controllers has the kit's font and colours, because its old font showed small letters as capitals.
6. I corrected old mistakes in the save labels: German, French and Portuguese said "save yourself some time" for the time of a save.

## 5. Tests

One complete run from the final game build, commit `d85ceb6`, one game at a time, on isolated copies with their own saves. Raw reports are in `reports/`.

| Suite | Result |
|---|---|
| History, name, credits, save and load (new, `test_ui_b3b.py`) | 243 of 243 checks, 115 screenshots |
| Dialogue, choices and quick menu in all three styles (`test_ui_b3.py`) | 308 of 308 checks, 354 screenshots |
| Settings (`test_ui_b2.py`), with the new style's preview against its real window | 392 of 392 checks, 860 screenshots; previews differ by 0.00 |
| Main menu, prompts, pause menu (`test_ui_b1.py`) | 34 of 34 checks |
| Kit, lint, fonts, release build (`test_ui_pass2.py`) | all pass; 0 new lint warnings |
| Player's name in the story (`test_mc_profile.py`) | 5 of 5 cases |
| Day 2, both routes | 39 of 39 checks on each |
| Memory minigame | 242 of 242 in each of three set-ups |
| PC navigation and restart | 76 of 76, 4 of 4 |
| Contrast ([CONTRAST.md](CONTRAST.md)) | all 78 pairs pass |

The suites found two last faults, fixed before this run: the typed name sat too high at the largest line spacing, and the main menu's
"Now playing" note covered the title of Load, Credits or Settings for up to four seconds (#43). An earlier run had three suites time out while
starting, and I changed two things in the test tools: they no longer look at the Shift key at launch, and slow starts get 150 seconds instead of 55.
Shift is the likely cause, not a proven one. The final run had no time-outs.

**A mistake in my test tools, now fixed.** The dialogue suite and the new screens' suite ran one compile step without the isolated save folder, so
the engine opened and rewrote your real `persistent` file in AppData, last on 2026-12-22 at 18:44. The dialogue suite has done this since the first part
of B3. I compared that file with the copy in `game/saves` from 14:36 that day: all 97 stored values are the same. Your save files kept their dates. I can't
compare earlier runs the same way. Both suites now use the isolated folder, and a rerun of one part of each left your real files untouched. This changed only
the tools, not the game that was tested.

In the pictures of save slots, a grey checkered picture is a test scene without a background, not a fault.

## 6. Changes by file, and bugs that remain

| File | What |
|---|---|
| `game/ui_kit/eui_story_style.rpy` (new), `eui_dialogue.rpy` | The Ellrijord window, choices and quick menu; it shares the paging and choice layout approved for the other two styles |
| `game/ui_kit/screens/eui_history.rpy`, `eui_profile.rpy`, `eui_credits.rpy`, `eui_saves.rpy` (new) | The new screens |
| `game/ui_kit/screens/eui_overlays.rpy` | Prompts name the save; History in the pause menu |
| `game/ui_kit/screens/eui_settings.rpy`, `eui_settings_logic.rpy` | The third style in the list, and its preview |
| `game/screens.rpy`, `game/scripts/script.rpy`, `game/custom_menus/` (credits, extras, preferences, save files) | The old screens are renamed and kept (`…_legacy`, `…_stock`); links go to the new ones |
| `game/lang/` (five files) | New texts, and corrected save labels |
| `game/gui/ellrijord/` | New art files only. No existing picture was changed |

Bugs that remain, all in the [bug register](../BUG_REGISTER.md):

- **#7b**: cancelling a save still changes the play time shown for that slot. Waits for decision 2.
- **#8**: fixed lists are stored in every save. Waits for decision 3.
- **#23**: a portrait is hidden when a speaker has the player's name. Approved for Phase D.
- Older bugs planned for later phases, unchanged by this work: #2 to #6, #9 to #12, #17, #21, #22, #27 and #28. The serious ones are **#2** (the
  inventory can drop items), **#3** (two secret codes erase unlocks without asking), **#4** (a developer panel players can see) and **#6** (the
  secret epilogue can't be reached).

## 7. What is in this folder

`before-after/` (each screen before and after, at normal and largest text, in standard and high contrast), `sheets/` (every state, five
languages, the new dialogue style), `screens/` (full size; on disk and in the archive, not in git), `reports/` (raw reports of every
suite), `CONTRAST.md`, `SAVE_BUGS.md`, `HUMAN_TESTS.md` and `TRANSLATIONS_TO_REVIEW.md`. The archive `output/ui-pass2/phase-B3-2.zip`
also has every screenshot at full size.
