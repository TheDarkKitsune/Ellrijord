# Phase B3 review, first part: dialogue, choices and quick menu

Work on branch `ui/pass2`, on top of the approved B2.1 (tag `ui-pass2-phase-B2.1`, still in place). Nothing was pushed or
merged. No story text, save, achievement, unlock, collectible or DLC progress was changed.

**How to read the results.** PASS means the running game was checked by a test, and I looked at the pictures. MANUAL PENDING
means it needs a person. Controller input in the tests is synthetic: no physical controller, sound, speech or translation
has been checked.

## 1. Results

| Task | Automated | Needs a person ([HUMAN_TESTS.md](HUMAN_TESTS.md)) |
|---|---|---|
| *Mute game audio* | PASS | MANUAL PENDING: 2.3, 3.1 |
| KOMIC dialogue overflow (#53) | PASS | MANUAL PENDING: 4.1, 4.2 |
| KOMIC story choices (#54) | PASS | MANUAL PENDING: 1.3 |
| KOMIC quick menu (#42) | PASS | MANUAL PENDING: 1.1, 1.2, 1.4 |
| Classic and KOMIC at every text setting | PASS | MANUAL PENDING: 4.2 to 4.5 |
| Settings previews match the story | PASS | MANUAL PENDING: 1.5 |

## 2. What changed for players

**Mute game audio.** The new name and explanation are in five languages. Levels are kept and come back. The engine keeps
reading aloud audible while muted. Ambience still runs through Effects, as you decided.

**KOMIC dialogue.** The window grows upwards with its words. If a line can't fit even then, it turns its pages: *More below*
shows, and continuing goes to the next page. The story moves on only from the last page. Up, down, the d-pad and the wheel
move by a line, and auto-forward gives each page reading time. The player's text size is never reduced. The story's
longest line (165 letters) fits without pages at 150 % size and spacing.

**KOMIC choices.** Light words on dark shapes that grow with them. The one in focus has a coral and cream edge. Long lists
scroll and follow the keyboard and controller.

**KOMIC quick menu.** The overlap was reproduced in the story first (the dresser and breakfast scenes). Two screens each
drew a menu: KOMIC's own six icons, and the shared seven on top. There is now one, with everything either had: Back, Auto,
Skip, Save, Load, Quick save, Quick load, Menu and Settings. Each was used in a running story and did its job. Hiding the
interface (H) works too.

**Classic** keeps its look. Only what failed was changed: lines of about 300 letters or more at 150 % turn pages (#56), choices
grow and scroll (#55), the arrow keys reach every quick button (#58), and those buttons have names in five languages (#57).

**Classic over bright scenes (#60), added after your first look.** The dialogue window and the choice in focus are a little
darker, only where words can stand. Shapes, white lines, portrait frame and fades are the original's, and the original files
are untouched.

| Measured in the game | Before | After |
|---|---|---|
| End of a long dialogue line, bright scene | 1.8 to 1.9:1 | 5.0 to 5.8:1 |
| The same, complex and story scenes | from 1.9:1 | 5.5:1 or more |
| Choice in focus, across its words, bright scene | 2.2 to 4.3:1 | 4.8 to 5.3:1 |
| The same, complex and story scenes | from 2.7:1 | 5.0:1 or more |
| Choice in focus, dark scene | 6.1:1 or more | 6.4:1 or more |

- Over a pure white scene, the worst case, the lowest values are 4.79:1 (dialogue, last line), 4.58:1 (the pink name) and
  4.74:1 (choice in focus).
- The choice in focus still stands out from the others: 3.3:1 between the two surfaces, over white and over black.
- KOMIC and high contrast use other art. All 107 of their dialogue and choice pictures are
  identical to before, pixel for pixel, apart from the little arrow under the words, which is always moving.
- Before and after: `before-after/classic-contrast-dialogue.jpg` and `classic-contrast-focused-choice.jpg`.

**Both.** The Auto-Forward and Skipping signs move out of the way of words and buttons (#59).

## 3. Choices I made; tell me if you want any changed

1. In KOMIC, the gear now opens Settings. The pause menu has its own button beside it.
2. The dark band along the bottom of the screen is gone in KOMIC. It dimmed the text. Classic keeps it.
3. KOMIC's window fades less below 80 % opacity, so that text stays at 4.5:1 or better even over pure white.
4. KOMIC's choices are at least 84 pixels tall instead of 100, and closer together.

## 4. What changed, by file

| File | Change |
|---|---|
| `game/ui_kit/eui_dialogue.rpy` (new) | Measuring lines, page turning, choice lists, KOMIC's look and quick menu |
| `game/screens.rpy` | `say`, `choice`, `quick_menu` and the two signs use it; KOMIC's second icon row is gone |
| `game/ui_kit/screens/eui_settings.rpy`, `eui_settings_logic.rpy` | The preview uses the same parts as the story |
| `game/custom_menus/custom_preferences.rpy` | The KOMIC background is the new stretchable one; the name prompt uses Classic's darker window |
| `game/lang/*.rpy` | 15 new or changed texts: [TRANSLATIONS_TO_REVIEW.md](TRANSLATIONS_TO_REVIEW.md) |
| `game/gui/ellrijord/komic/`, `classic/`, `tools/build_ui_kit_assets.py` | KOMIC art, and two darker copies of Classic art, made by the asset tool |
| `tools/test_ui_b3.py` (new), `test_ui_b2.py`, `check_ui_contrast.py`, `make_b3_review.py` (new) | Tests, contrast, this evidence |

## 5. Tests

One complete run of every suite from one commit, `7aa229b`, with no failures. Later commits change only documents and the
evidence tool. Every suite used isolated copies with their own saves and preferences, one game at a time, on Windows 11 Home
(10.0.26300), Ren'Py 8.5.3 and Python 3.14.2.

| Suite | Result | At B2.1 |
|---|---|---|
| `test_ui_b3.py` (dialogue, choices, quick menu) | **205 of 205**, 214 screenshots | new; its first five parts passed 15 of 47 on the old game |
| `test_ui_b2.py` (Settings) | **389 of 389** in 25 parts, 850 screenshots | 382 of 382 |
| `check_ui_contrast.py` | 55 of 55 pairs: [CONTRAST.md](CONTRAST.md) | 39 of 39 |
| `test_ui_b1.py` (main menu, prompts, pause menu) | 34 of 34 | same |
| `test_ui_pass2.py` (kit, lint, fonts, release build) | lint 0 added, 0 removed; 12 engine checks; 43 renders | same |
| `build_ui_kit_assets.py --check` | 251 files match | 226 files |
| `test_mc_profile.py` | 5 of 5 | same |
| `test_pc_desktop.py` | compile and lint, 76 + 4 checks | same |
| `test_day2_exploration.py` | 39 on each of 2 routes | same |
| `test_memory_minigame.py` | 242 in each of 3 set-ups | same |

| B3 part | Covers | Checks |
|---|---|---|
| `story` | Two real story scenes in each style | 13 |
| `stress` (2 styles) | 5 text settings × 5 lengths × 3 kinds of speaker; 4 more fonts; bright, dark and busy scenes; high contrast; 1280×720 | 26 |
| `choices` (2 styles) | Short, long, 7 and 12 choices, with and without a question, at the same settings | 22 |
| `paging` (2 styles) | Long lines read to the end by keyboard, controller events, mouse and auto-forward; a 12-item list walked and chosen from | 88 |
| `quick` (2 styles) | Every quick button used; hiding; changing style, size and contrast mid-line in Settings and going back | 56 |

Every check by name is in [test-report.json](test-report.json). The Settings and "before" reports are in the archive.

```
python -B tools/test_ui_b3.py --sdk ../renpy-8.5.1-sdk --output output/ui-pass2/b3        (everything, about 7 minutes; --part NAME for one)
python -B tools/test_ui_b2.py --sdk ../renpy-8.5.1-sdk --output output/ui-pass2/b3-settings
python -B tools/check_ui_contrast.py --shots output/ui-pass2/b3-settings/screenshots
python -B tools/make_b3_review.py --shots output/ui-pass2/b3 --before output/ui-pass2/b3-before --classic-before output/ui-pass2/b3-classic-before --settings output/ui-pass2/b3-settings --zip output/ui-pass2/phase-B3.zip
```

## 6. Open points and decisions for you

1. **Classic's choices that are not in focus** reach 4.5:1 everywhere except the outermost ends of the very longest ones, which
   reach 3.8:1 over pure white. The story has none that long. You asked for the one in focus, so I left these alone.
2. **Hands-on checks** are all still pending, those from B2.1 included.
3. **The rest of B3** has not been started: the kit's own dialogue window as the default, history, the name prompt, credits, and
   save and load. Bugs #7 and #8 in save and load need your approval first.

## 7. What is in this folder

`before-after/` (B2.1 beside B3), `sheets/` (every state, by style), `screens/` (42 main screens at full size; on disk and in
the archive, not in git), `CONTRAST.md`, `HUMAN_TESTS.md`, `TRANSLATIONS_TO_REVIEW.md` and `test-report.json`. The archive
`output/ui-pass2/phase-B3.zip` also has all 214 screenshots at full size.
