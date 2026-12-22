# Phase B2.1 review: Settings refinement

Work on branch `ui/pass2`, on top of B2 (`0d66d1e`). Nothing was pushed or merged, and B3 has not started.
No story text, save, unlock or progress was changed.

**How to read the results.** PASS means the running game was checked by `tools/test_ui_b2.py`, and the screenshots were
looked at. MANUAL PENDING means it needs a person: a real controller, sound, speech, a physical screen or a native
speaker. Controller input in the tests is synthetic.

## 1. Issue register

| ID | Topic | Automated | Needs a person |
|---|---|---|---|
| B2R-01 | Voice and audio | PASS | MANUAL PENDING: 2.3–2.5, 3.1–3.5 |
| B2R-02 | High contrast | PASS | MANUAL PENDING: section 4 |
| B2R-03 | Large text | PASS in Settings; **DEFERRED: KOMIC story dialogue** | MANUAL PENDING: 1.1, section 4 |
| B2R-04 | Controller recovery | PASS | MANUAL PENDING: 1.4–1.12 |
| B2R-05 | Display | PASS | MANUAL PENDING: section 4 |
| B2R-06 | Mixer meaning | PASS | MANUAL PENDING: 3.1–3.5 |
| B2R-07 | Story & text | PASS; same KOMIC exception | — |
| B2R-08 | Gameplay | PASS | — |
| B2R-09 | Controls | PASS | MANUAL PENDING: 1.13–1.16 |
| B2R-10 | Accessibility | PASS | MANUAL PENDING: section 2 |
| B2R-11 | Exit, reset, prompts | PASS | — |
| B2R-12 | Shared styling | PASS | MANUAL PENDING: 4.1 |
| B2R-13 | Languages | PASS for fit, missing strings and glyphs | MANUAL PENDING: native speakers |

Item numbers refer to [HUMAN_TESTS.md](HUMAN_TESTS.md).

### B2R-01 Voice and audio

- **Seen in the screenshots:** four sliders, no Voice, while Accessibility pointed to one.
- **Found in the source:** the game always had the slider. The screenshot tool ran with sound switched off, and Ren'Py
  then reports that the game has no voice. Players had it; the evidence was wrong. The tool now runs with sound on.
- **Now:** Master, Music, Ambience, Effects and Voice are always shown: cards at normal text, rows at large text.
- Voice is the engine's own voice mixer, the one reading aloud uses. The story has no recorded voice lines yet.
- **Mute all** keeps every level and says so above the mixer. Reading aloud can still be heard while muted. That is
  the engine's behaviour, and the page says it.
- **The test sound** is off, with the reason beside it, while muted or while Master or Effects is at zero. Pressing it
  quickly starts it over; it never piles up.
- **Pausing:** a real test window was minimised and restored by a separate probe. Both settings paused and
  resumed the audio, and with both off it kept playing. The suite repeats the focus case with a synthetic event.

### B2R-02 High contrast

- **Seen:** only some text changed.
- **Now:** buttons, fields, sliders, switches, scrollbars, keycaps, prompts, notifications, the dialogue window and
  story choices all change, at once and without a restart.
- Chosen items have a tick or bar as well as a colour. Switches say On or Off. Focus has a separate ring.
- All 39 measured pairs pass: [CONTRAST.md](CONTRAST.md). This is measurement, not an accessibility certificate.
- The normal theme also has stronger outlines on controls (3.35:1).

### B2R-03 Large text

- **Seen:** important controls below the fold, wide gaps, two scrollbars side by side.
- **Found in the source, worse than it looked:** keyboard and controller focus could not reach any control scrolled out of
  view (bug #47, introduced in B2). Focus now moves through the whole page and scrolls it.
- **Now:** above 120 % text, pages use one wide column. Story & text keeps the preview beside its controls.
  Controller buttons opens the editor under the chosen action, with one scrollbar.
- Text size, spacing and font come first on Story & text, and the Accessibility button goes straight to Text size.
- **Line spacing still applies to all text, menus included.** That is its existing meaning, so it was kept.
- **DEFERRED, needs your approval:** in the story itself, KOMIC dialogue at 150 % runs off the bottom of the screen
  (bug #53). It was so before B2. The dialogue window belongs to B3. Classic is fine.

### B2R-04 Controller recovery

- Changing a button now has two steps. Press a button, see what it would do, then choose *Use this button*,
  *Choose another* or *Cancel*. Nothing changes before that.
- With only a controller you can cancel with B (Circle) in the second step, or wait: the prompt closes by itself after 10
  seconds without changing anything. Unplugging the controller also closes it.
- No button is reserved for cancelling. The prompt names any action that would lose its button.
- If an action that needs a button has none, the last working layout stays in use. The page says which action it is, and
  leaving Settings drops the unfinished change with a message.
- LB and RB are refused, with the reason, when that would take away changing pages.
- Three older faults were fixed on the way: bugs #49, #50 and #51.

### B2R-05 to B2R-13

- **05 Display:** Classic says its opacity is built in; only KOMIC has the slider, and it gets its saved value back. The
  preview matches the real dialogue window. Pointer choices change at once. The preview background was not replaced
  (optional in the brief).
- **06 Mixer:** Ambience still runs through Effects, and the page says "Ambience is also affected by Effects." Separating
  them would change how every scene sounds. "Pause in the background" already covers minimising, and the page says so.
- **07 Story & text:** a sample with several lines, Replay at the chosen speed, and the delay shown as approximate.
- **08 Gameplay:** the large language box is now one line. "All text, also unread" warns about unread story.
- **09 Controls:** the keyboard page says the shortcuts are fixed. Empty slots say "Not assigned". "Prompt style" is now
  "Button icon style". The input test names the real actions and doesn't trigger them.
- **10 Accessibility:** the way to text settings is first. The reading-aloud slider ends in "Silent" and "Unchanged".
- **11 Exit and reset:** one exit, named "Back to main menu" or "Return to game". Reset is an outlined button. Prompts open
  over the dimmed Settings page, start on Cancel, and give focus back afterwards.
- **12 Styling:** same look, clearer outlines, equal heights, and no dotted inset on the cards.
- **13 Languages:** button names, "Generic", percentages and decimals follow each language. The 95 new or changed texts are
  listed in [TRANSLATIONS_TO_REVIEW.md](TRANSLATIONS_TO_REVIEW.md).

## 2. Settings before Pass 2 and now

| Before | Now |
|---|---|
| Window mode, text speed, auto-forward, skipping, language | Kept: Display, Story & text, Gameplay |
| Mute, Music, Ambience, Effects, Voice, pause when unfocused or minimised | Kept: Audio. Master was added in B2 |
| "Voice ducking" and its strength on Audio, and the same setting on Accessibility | Kept once, on Accessibility, as "Other audio while reading aloud". Both old controls changed that one value |
| Fonts, text size, line spacing, high contrast, self-voicing | Kept: Story & text, Accessibility |
| Controller buttons, icon style, calibration, hold to skip, input test | Kept: Controls |
| Loop music; stick inversion, sensitivity and dead zone; vibration | Hidden since B2 because nothing used them. Saved values are kept |
| Light Glass, Fantasy, Minimal | Shown only to players who already use one |

## 3. What changed, by file

| File | Change |
|---|---|
| `game/ui_kit/screens/eui_settings.rpy` | The pages: one-column layout, five-part mixer, one exit, two-step button prompt |
| `game/ui_kit/screens/eui_settings_logic.rpy` | Remapping steps and checks, muted and test-sound reasons, number formats, remembered subpage |
| `game/ui_kit/eui_scroll.rpy` (new) | Keyboard and controller movement in scrolling pages |
| `game/ui_kit/eui_tokens.rpy`, `eui_assets.rpy`, `eui_styles.rpy`, `eui_widgets.rpy` | High-contrast colours and art, stronger outlines, wrapping rows |
| `game/ui_kit/screens/eui_overlays.rpy` | Settings prompts open in place, and grow with the text |
| `game/screens.rpy` | High contrast only: the Classic dialogue background and both choice styles |
| `game/backend/controller_support/controller_remap.rpy` | Unfinished layouts notice conflicts; one unused action is no longer required |
| `game/lang/*.rpy` | Texts in five languages |
| `game/gui/ellrijord/`, `tools/build_ui_kit_assets.py` | Rebuilt control art and the high-contrast set |
| `tools/test_ui_b2.py`, `check_ui_contrast.py`, `make_b2_1_review.py` | Tests, contrast measurement, this evidence |

## 4. Where this differs from the brief

- **Voice was not missing for players.** The tests hid it (B2R-01).
- **LB and RB can be refused.** The brief asks that every button stays assignable. They are, except where a menu would
  lose Previous or Next page, which has no other button.
- **The button prompt's timeout is 10 seconds** and shown as a shrinking line, not a spoken countdown.
- **Reduce motion also stops the dialogue window's fade,** and the page says so.
- **KOMIC at large text was not fixed** (bug #53). It changes the story's dialogue window, so it waits for you.

## 5. Tests

All suites ran on isolated copies with their own saves and preferences, on Windows 11 Home (10.0.26300), Ren'Py 8.5.3 and
Python 3.14.2. No controller was connected. Your own saves and settings were not touched.

| Suite | Result | B2 baseline |
|---|---|---|
| `test_ui_b2.py` (Settings) | **382 of 382** in 25 parts, 847 captures (835 different) | 101 of 101 |
| `check_ui_contrast.py` | 39 of 39 pairs | new |
| `test_ui_b1.py` (main menu, prompts, pause menu) | 34 of 34, 56 screenshots | 34 of 34 |
| `test_ui_pass2.py` (kit, lint, fonts, release build) | lint 0 added, 0 removed; 12 engine checks; 43 renders, worst mean 1.306 of 255 | same |
| `build_ui_kit_assets.py --check` | 226 files match | 159 files |
| `test_mc_profile.py` | 5 of 5 | 5 of 5 |
| `test_pc_desktop.py` | compile and lint, 76 + 4 checks | same |
| `test_day2_exploration.py` | 39 on each of 2 routes | 39 on each route |
| `test_memory_minigame.py` | 242 in each of 3 set-ups | 242 in each of 3 set-ups |

No suite had a failure before this work.

| Settings part | Covers | Checks |
|---|---|---|
| `pages` | Every page: names, actions, real sliders, focus, both entry points | 64 of 64 |
| `flow` | Exit, reset prompt, focus return, lists, shortcuts, spoken names | 30 of 30 |
| `audio` | Voice, mixer, mute, test sound, pausing, window styles, motion, number formats | 63 of 63 |
| `remap` | Changing, conflicts, cancel, timeout, unplugging, restoring | 41 of 41 |
| `contrast` | High contrast on every page, prompts and both dialogue styles | 4 of 4 |
| `reset` | Defaults, and progress, saves and language left alone | 11 of 11 |
| `persist` | Values saved for the restart | 1 of 1 |
| `restart` | Values, retired styles, fonts and old settings after a restart | 39 of 39 |
| `fonts` | OpenDyslexic and the other fonts | 4 of 4 |
| `probe` | Preview against the real dialogue window | 10 of 10 |
| `layout` (10 parts) | 8 views × 4 text settings × 5 languages × 2 sizes, with scrolled ends | 35 of 35 |
| `reach` (5 parts) | Every control reached with direction presses alone, by keys and by controller | 80 of 80 |

Every check by name, with its result, is in `test-report.json` in the archive.

**What went wrong during the final run.** The full run passed 381 of 382. The one failure was in the test: a key press
arrived late and moved the walk off course. The walk now waits for each press, and all five walks were run again. The
developer-only component page had also stopped working, because a new colour didn't fit its grid; that is fixed, and the
suites it affected were run again. My first fix had a syntax error, so the commits from `28b5896` to `20982b9` do not
start; `ce5a615` and later do. After the full run only that page and the test tool changed.

```
python -B tools/test_ui_b2.py --sdk ../renpy-8.5.1-sdk --output output/ui-pass2/b2.1        (everything, about 17 minutes)
python -B tools/test_ui_b2.py --sdk ../renpy-8.5.1-sdk --output output/ui-pass2/b2.1 --part audio        (one part)
python -B tools/check_ui_contrast.py --shots output/ui-pass2/b2.1/screenshots
python -B tools/make_b2_1_review.py --shots output/ui-pass2/b2.1 --before output/ui-pass2/b2/screenshots --zip output/ui-pass2/phase-B2.1.zip
```

## 6. For you to decide

1. **KOMIC in the story (bugs #53 and #54).** At 150 % text its dialogue runs off the screen, and its normal choice text is
   almost unreadable. I suggest making these the first jobs of B3.
2. **Ambience through Effects.** Keep it, or give it its own level? A separate level changes the balance of every scene.
3. **Mute all and reading aloud.** Reading aloud stays audible while muted, so that nobody is locked out. Is that right?
4. **Voice volume for reading aloud** follows the engine on Windows, Mac and Linux, but no computer has been checked by ear.
   Android and iPhone use the phone's own speech volume.
5. **Hands-on checks:** which controllers can you try, and who can read the German, French, Spanish and Portuguese?

## 7. What is in this folder

`before-after/` (B2 beside B2.1), `layout/` (every page, language, size and text setting) (on disk and in the archive, but not in git: 30 MB), `states/`, `screens/` (full
size), the high-contrast and dialogue sheets, `CONTRAST.md`, `HUMAN_TESTS.md` and `TRANSLATIONS_TO_REVIEW.md`. The archive
`output/ui-pass2/phase-B2.1.zip` also holds every screenshot at full size and the test report.
