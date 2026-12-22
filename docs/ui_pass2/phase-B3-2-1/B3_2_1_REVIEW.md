# Phase B3.2.1 review: refinement, data protection and save compatibility

Work on branch `ui/pass2`, on top of `ui-pass2-phase-B3-part2`, which is still in place with every earlier tag. Nothing was pushed
or merged. No story text, genuine save, achievement, unlock, collectible or DLC progress was changed.

**How to read the results.** PASS means the running game was checked by a test, and I looked at the pictures. MANUAL PENDING means it
needs a person. Controller input in the tests is synthetic. No physical controller, sound, speech or translation has been checked.

## 1. Results

| Point of the brief | Result | More |
|---|---|---|
| 1. Player data protection | PASS | [DATA_PROTECTION.md](DATA_PROTECTION.md) |
| 2. Bug #7b | PASS, fixed | section 2 |
| 3. Bug #8 | PASS, fixed | [SAVE_COMPATIBILITY.md](SAVE_COMPATIBILITY.md) |
| 4. Ellrijord style for new players | PASS | section 2 |
| 5. Save and load | PASS; MANUAL PENDING: 1.3 to 1.5, 2.2, 4.2 | section 2 |
| 6. History | PASS; MANUAL PENDING: 1.2, 2.1 | section 2 |
| 7. Player's name | PASS; MANUAL PENDING: 1.1, 2.3, 3.1 | section 2 |
| 8. Credits | PASS; MANUAL PENDING: 3.2 | section 2 |
| 9. Font licences | **Water Lemon is a release blocker.** All others are in order | [FONT_LICENCES.md](FONT_LICENCES.md) |
| 10. Bugs #2, #3, #4, #6 | plan only, nothing changed | [SERIOUS_BUGS_PLAN.md](SERIOUS_BUGS_PLAN.md) |
| 11. Tests | PASS | section 4 |

The manual checks are in [HUMAN_TESTS.md](HUMAN_TESTS.md).

## 2. What changed for players

**Saving and deleting (#7b).** A slot's play time changes only after the save or the deletion has worked. Cancelling changes nothing. If a
save or a deletion fails, the game says so and the old save stays. The play time stored inside a save always comes first.
Play times that were already overwritten can't be brought back.

**Old saves and new content (#8).** Credits and gallery lists now come from the game, not from the save. New contributors and new pictures therefore
also show after loading an old save. What a player has unlocked is stored elsewhere, and is untouched.

**Dialogue style.** A player who starts the game for the first time gets **Ellrijord**. Everybody else keeps what they have, also
players who never opened that setting: they keep Classic. *Reset to defaults* in Settings gives Ellrijord
to anybody who uses it.

**Save and load.**
- *Everything can be read at the largest text.* The details scroll, with a bar, by mouse, keyboard and controller. Delete and Save or Load stay in sight.
- *Day, time and date* stand on the chosen card, so they aren't repeated beside it. When its page isn't the one in view, they are shown there too.
- *Contextual buttons:* Save here, Overwrite save, Load, and Load unavailable with the reason.
- *More saves.* When all twelve slots are used, one more page of six appears, and so on. Existing slots keep their numbers.
- *Questions.* Overwriting, deleting and loading over a running story always ask, even if a player once turned prompts off. Cancel is chosen first. Choosing a slot never asks.
- *A damaged save* is no longer overwritten without asking.
- *A save from another computer:* Ren'Py's safety question now always appears. With prompts turned off it used to be answered "yes" for the player.

**History.** *Back to latest* appears when older lines are in sight. An empty history says so. Narration has a thin line beside it and slightly
quieter ink. Opening and closing it never moves the story, and rollback is unchanged.

**Player's name.** Both characters are solid. The one that isn't chosen is a little darker and less coloured; the chosen one stands on a card.
The field starts empty, and shows the character's own name in grey. *Feniks* was the filled-in name; nothing marked it as intended, so it is gone. Players who already have that name keep it.

**Credits.** The purple crystal landscape is back, blurred and dimmed, behind the cream panel. People are grouped under Game development, Artwork,
Music and More contributors; tools and fonts follow. Every name and role is still exactly as you wrote it. The button now says where it really
goes: this was wrong when Credits was opened from Extras during a story.

## 3. Decisions I need from you

1. **Water Lemon.** Ask its maker for permission, replace it (I suggest **Fredoka**), or remove it?
2. **Bug #4.** Should the free bonus stories belong to every player from the start? That lets me hide the developer panel.
3. **Bug #3.** Should the two codes that erase unlocks exist in the public version? And may I fix `STARFALL`, which **crashes the game**? The Secrets screen shows all of these codes to players.
4. **Bug #6.** Where are the paw prints of Starlit Paws, or is finishing the story once enough? Ten backgrounds and two sounds are missing as well.
5. **Roles.** What do MAMA, PAPA, END, ENDING, STINGER and the others under "More contributors" mean? They look like terms from streaming, but I didn't rename anything.
6. **Prompts.** No screen offers the setting for confirmation prompts any more. Should it come back, or stay away?

## 4. Tests

One run of every suite from the final game build, commit `62cd720`, one game at a time, each on its own throwaway copy. Raw reports are in `reports/`.

| Suite | Result |
|---|---|
| Player data protection (new, `test_isolation.py`) | 40 of 40 checks |
| Saves of five older versions, eight kinds of player, missing font (new, `test_ui_compat.py`) | 198 + 22 + 4, all pass |
| History, name, credits, save and load (`test_ui_b3b.py`) | 363 of 363 checks, 180 screenshots |
| Dialogue, choices and quick menu in all three styles (`test_ui_b3.py`) | 308 of 308 checks, 354 screenshots |
| Settings (`test_ui_b2.py`) | 400 of 400 checks, 856 screenshots |
| Main menu, prompts, pause menu (`test_ui_b1.py`) | 34 of 34 checks |
| Kit, lint, fonts, release build (`test_ui_pass2.py`) | all pass; 0 new lint warnings |
| Player's name in the story (`test_mc_profile.py`) | 5 of 5 cases |
| Day 2, both routes | 39 of 39 checks on each |
| Memory minigame | 242 of 242 in each of three set-ups |
| PC navigation and restart | 76 of 76, 4 of 4 |
| Fishing minigame | 53 of 53 |
| Picture borders | 62 of 62 |
| Contrast ([CONTRAST.md](CONTRAST.md)) | all 78 pairs pass |

**An earlier complete run, on build `bd8971c`,** found no fault in the game. The Settings, name and contrast tests reported five failures and one low
value because the tests still expected the old behaviour: Classic for new players, a button's old function, and a measuring spot where a slider now is.
I corrected the tests. While looking at that run's pictures I also changed how the character who isn't chosen is darkened, because the dark
clothes had turned solid black. The table is a new complete run after both.

**Player data:** all 91 real files were byte for byte the same before and after every suite.

**Faults the tests found, fixed before this run:**
- The details at large text could be scrolled only with the mouse at one point; now keyboard and controller reach them.
- At large text, Up and Down scrolled the details from anywhere on the save screen, so a controller couldn't move between the cards.
- Players on a new computer got Classic, because the engine leaves an entry in the data at its very first start.

**Also needed a change in the tests, not the game:** the older-saves test now brings along the key that signs the saves. Without it the game rightly
asked whether to trust them. It did not ask before only because the earlier tests used your real key.

In the pictures of save slots, a grey checkered picture is a test scene without a background, not a fault.

## 5. Limits

- The *1280×720* pictures are the game in a window of that size. High contrast and the largest text were tested at both sizes.
- Every language was checked for fit and missing letters. The new texts still need native speakers: [TRANSLATIONS_TO_REVIEW.md](TRANSLATIONS_TO_REVIEW.md).
- Ren'Py's own safety questions about saves from another computer are in English in every language.

## 6. What is in this folder

`before-after/` (each screen before and after, at normal and largest text, in standard and high contrast), `sheets/` (all states, five languages, 1280×720,
and `new-in-this-phase`), `screens/` (full size; on disk and in the archive, not in git), `reports/` (raw reports), `CONTRAST.md`, and the documents linked above.
The [bug register](../BUG_REGISTER.md) is up to date. The archive `output/ui-pass2/phase-B3-2-1.zip` also has every screenshot.
