# UI Pass 2 — status

**Updated:** 2026-12-30.
**Branch:** `ui/pass2`. It is local only; nothing has been pushed.
**Phase A (foundations) is approved** (owner review, 2026-12-21).
**Phase B1 is approved.** Its corrections are done (`842466c`, `abac930`).
**Phase B2 (Settings)** was reviewed: the direction is liked, with changes asked for (tag `ui-pass2-phase-B2`).
**Phase B2.1 (those changes) is approved** (tag `ui-pass2-phase-B2.1`).
**Phase B3, first part (KOMIC dialogue, choices and quick menu) is approved** (tag `ui-pass2-phase-B3-dialogue-2`).
**Phase B3, second part (the Ellrijord dialogue style, history, player name, credits, save and load) is approved in principle**
(tag `ui-pass2-phase-B3-part2`).
**Phase B3.2.1 (refinement, data protection, save compatibility) is approved as a development milestone, not for public release**
(tag `ui-pass2-phase-B3.2.1`). What stays open before a release: [ui_pass2/RELEASE_BLOCKERS.md](ui_pass2/RELEASE_BLOCKERS.md).
**The serious bugs #2, #3, #4, #67, #73 and #74 are fixed and approved as a development milestone, not for public release** (tag `ui-pass2-serious-bugs`):
[ui_pass2/serious-bugs/RESULTS.md](ui_pass2/serious-bugs/RESULTS.md). The music room's developer panel (#12) is hidden from
players (`76de749`, [ui_pass2/MUSIC_ROOM_PANEL.md](ui_pass2/MUSIC_ROOM_PANEL.md)); approved on 2026-12-23. Starlit Paws (#6) has its own list: [ui_pass2/STARLIT_PAWS.md](ui_pass2/STARLIT_PAWS.md).
**Phase C (the rest of the interface): the order of work is approved** (2026-12-23): [ui_pass2/phase-C/PLAN.md](ui_pass2/phase-C/PLAN.md), after a
[comparison with the owner's designs](ui_pass2/phase-C/DESIGN_COMPARISON.md), which come before any new concept.
**Stage 0 (the finished screens follow the owner's designs) is approved as a development milestone** (2026-12-23, tag `ui-pass2-phase-C-stage0`):
[ui_pass2/phase-C/stage0/REVIEW.md](ui_pass2/phase-C/stage0/REVIEW.md). **Stage 1 (News and Extras) is approved as
a development milestone** (2026-12-25, tag `ui-pass2-phase-C-stage1`): [ui_pass2/phase-C/stage1/REVIEW.md](ui_pass2/phase-C/stage1/REVIEW.md).
**Stage 2 (the Player Hub) is approved as a development milestone** (2026-12-29, tag `ui-pass2-phase-C-stage2`): [ui_pass2/phase-C/stage2/REVIEW.md](ui_pass2/phase-C/stage2/REVIEW.md).
The owner chose 15 collectibles per set, done together with bug #85: [ui_pass2/phase-C/stage2/COLLECTIBLES.md](ui_pass2/phase-C/stage2/COLLECTIBLES.md). **Stage 3 (free roam, map, Day 1, popups, PC) is approved as a development milestone** (2026-12-29, tag `ui-pass2-phase-C-stage3`):
[ui_pass2/phase-C/stage3/REVIEW.md](ui_pass2/phase-C/stage3/REVIEW.md). **Stage 4 (the minigames) is approved as a development milestone** (2026-12-30, tag `ui-pass2-phase-C-stage4`):
[ui_pass2/phase-C/stage4/REVIEW.md](ui_pass2/phase-C/stage4/REVIEW.md). **Stage 5 (controller, start, review of the whole game) is finished and waits for the owner's final UI review** (2026-12-30):
[ui_pass2/phase-C/stage5/REVIEW.md](ui_pass2/phase-C/stage5/REVIEW.md). The old screens that nobody can reach are listed there for approval; nothing has been removed. The remaining release blockers are set aside until the interface is complete and stay open.
**Player-visible changes so far (B1 to B3, and Phase C Stages 0 to 5):** the controller prompts, calibration, the on-screen keyboard, the start picture, the minigames, free roam, the town map, waiting, help, Day 1's bedroom, the popups, the PC, the Player Hub, News, Extras and everything behind it are new; the main menu, confirmation prompts, notification toasts, the pause menu, Settings,
dialogue, choices, the quick menu, history, player name, credits, save and load use the kit; the player's typed name is kept (bug #1);
the strings of those screens are localised in all five languages. Existing saves load unchanged; new saves also store a small note
(day, time, place, name) for the slot cards. No unlock or story logic was changed. Stage 1 adds one
persistent key, `news_read` (which posts were read), and now notes `STARFALL` and `MELODYKEY` in `secret_codes_redeemed` when they are redeemed.

## Checkpoints

| Ref | What |
|---|---|
| tag `ui-pass2-baseline` | `a547cde`, the last commit before the redesign |
| `refs/backup/ui-pass2-wip-2026-12-20` | Snapshot of the owner's uncommitted work as it was on 2026-12-20 |
| `main` @ `195537c` | The owner's work in progress as its own commit. Its tree is identical to the backup ref. |
| `ui/pass2` @ `2adf80c` | Phase 0 docs: audit, plan, baseline lint |
| `ui/pass2` @ `5abac38` | Lora and Nunito fonts, first status file |
| `ui/pass2` Phase A commits, tag `ui-pass2-phase-A` | Asset tool and kit art; tokens, assets, styles, motion; widgets; dev showcase and build rules; test and capture tools; docs and screenshots. See `git log ui-pass2-baseline..ui-pass2-phase-A`. |
| `ui/pass2` B1 commits, tag `ui-pass2-phase-B1` | Bug #1 fix and test; kit polish; language strings; main menu; confirm, toasts and pause menu; B1 tests and tools; docs and screenshots. See `git log ui-pass2-phase-A..ui-pass2-phase-B1`. |
| `ui/pass2` B2 commits, tag `ui-pass2-phase-B2` | B1 review corrections; Settings; large-text layout; B2 tests; docs and screenshots. See `git log ui-pass2-phase-B1..ui-pass2-phase-B2`. |
| `ui/pass2` B2.1 commits, tag `ui-pass2-phase-B2.1` | High-contrast art; large-text layout and focus; two-step button changes; wording in five languages; tests and evidence. See `git log ui-pass2-phase-B2..ui-pass2-phase-B2.1`. |
| `ui/pass2` B3 commits, tags `ui-pass2-phase-B3-dialogue` and `-2` | Mute game audio; KOMIC art; dialogue that fits; readable choices; one quick menu; tests and evidence. See `git log ui-pass2-phase-B2.1..ui-pass2-phase-B3-dialogue-2`. |
| `ui/pass2` B3 second-part commits, tag `ui-pass2-phase-B3-part2` | Classic's long choices; the Ellrijord dialogue style; history, name, credits, save and load; tests and evidence. See `git log ui-pass2-phase-B3-dialogue-2..ui-pass2-phase-B3-part2`. |
| `ui/pass2` B3.2.1 commits, tag `ui-pass2-phase-B3.2.1` | Tests that can't reach real player data; bugs #7b and #8; Ellrijord for new players; save and load, history, name and credits refined; font licences; plan for the serious bugs. See `git log ui-pass2-phase-B3-part2..ui-pass2-phase-B3.2.1`. |
| `ui/pass2`, tag `ui-pass2-serious-bugs` | Unlock data protected, finished free DLC for everybody, secret codes, the bag. See `git log ui-pass2-phase-B3.2.1..ui-pass2-serious-bugs`. |
| `ui/pass2`, tag `ui-pass2-phase-C-stage0` | The finished screens follow the owner's designs. See `git log ui-pass2-serious-bugs..ui-pass2-phase-C-stage0`. |
| `ui/pass2`, tag `ui-pass2-phase-C-stage1` | News, Extras, Collections, Characters, Gallery, Achievements, Music room, DLC library, Secrets Vault. See `git log ui-pass2-phase-C-stage0..ui-pass2-phase-C-stage1`. |
| `ui/pass2`, tag `ui-pass2-phase-C-stage2` | The Player Hub. See `git log ui-pass2-phase-C-stage1..ui-pass2-phase-C-stage2`. |
| `ui/pass2` Phase C Stage 3 commits, tag `ui-pass2-phase-C-stage3` | 15 collectibles per set and bug #85; free roam, map, Day 1, popups, PC. See `git log ui-pass2-phase-C-stage2..ui-pass2-phase-C-stage3`. |
| `ui/pass2` Phase C Stage 4 commits, tag `ui-pass2-phase-C-stage4` | The minigames; bugs #27, #28, #81, #86, #87; one heading for the town map. See `git log ui-pass2-phase-C-stage3..ui-pass2-phase-C-stage4`. |
| `ui/pass2` Phase C Stage 5 commits (no tag yet) | Controller, on-screen keyboard, start; bugs #10, #21, #23, #83, #88 to #100; review of every screen. See `git log ui-pass2-phase-C-stage4..ui/pass2`. |
| Saves backup | `C:\Users\Galax\Desktop\Ellrijord_backups\ui-pass2-baseline-2026-12-20\` (persistent data and saves, verified byte for byte) |

**Rollback:** `git switch main` returns to the game exactly as it was before Pass 2. Any Pass 2 tag can be
checked out to inspect that checkpoint.

## Phase A results

### Decisions

**D1, fonts: done.**
- Lora and Nunito come from the official `github.com/google/fonts` repository. Every file matches the
  repository's git blob hash.
- Both are SIL OFL 1.1, bundled unmodified with `OFL.txt`. Lora's "Lora" is a Reserved Font Name, so its
  files must never be modified.
- Files:
  - `game/fonts/lora/`: `Lora-VariableFont_wght.ttf` and `Lora-Italic-VariableFont_wght.ttf`, with
    `OFL.txt` and `FONTLOG.txt`
  - `game/fonts/nunito/`: `Nunito-VariableFont_wght.ttf` and `Nunito-Italic-VariableFont_wght.ttf`, with
    `OFL.txt`
- Only the file names changed: the `[wght]` brackets were removed, because Ren'Py would interpolate them.

**D2, checkpoint and branch: done.** The work in progress is committed on `main`. Excluded from it: the kit,
`output/`, and the untracked `game/scenes` packs.

**D3, default dialogue style: agreed, lands in Phase B.** It needs the new say, choice and quick-menu
screens.
- The kit dialogue box becomes "Ellrijord", the default in the existing Dialogue Window Style list.
  Classic and KOMIC stay selectable.
- ~~A one-time, flagged migration moves players still on the old default "classic" to it.~~ Replaced by the owner's decision for
  B3.2.1: only new players start with it.
- B2 hides the old options that only restyled Settings. Their `persistent.pref_*` values stay untouched.

### What was built (all new files; see [ui_pass2/UI_KIT_GUIDE.md](ui_pass2/UI_KIT_GUIDE.md))

- **A2. Kit art.**
  - `tools/build_ui_kit_assets.py` writes `game/gui/ellrijord/`: 155 files, 1.3 MB.
    - 107 kit PNG_2x files, unmodified.
    - 7 pixel-identical crops: the journal halves and spine, and the dashed frames rebuilt to tile at
      their dash period.
    - 38 drawn states the kit doesn't ship.
    - 3 pre-blurred menu backdrops.
  - It also writes `PROVENANCE.md` and `assets.json`. `--check` confirms the folder is current.
  - The drawing code is checked against kit PNGs it can redraw: mean difference 0.02–0.34/255.
- **A3. Style layer.** `game/ui_kit/`:
  - `eui_tokens.rpy`, `eui_assets.rpy`, `eui_styles.rpy`, `eui_motion.rpy`, `eui_widgets.rpy` (34
    reusable screens) and `eui_build.rpy`.
  - Every button style has the six states: normal, hover, pressed, selected, focused and disabled. Pressed
    and focused are added to Ren'Py's single hover state by `EuiHoverSkin`.
- **A4. Developer-only component showcase.** `game/ui_kit/dev/eui_showcase.rpy`.
  - Open it with Shift+U, or `call eui_showcase`, when run from the SDK.
  - Nine pages: Buttons, Controls, Type, Panels, Journal, Story, Icons, Live and Languages.
  - The Languages page shows real `L()` strings in all five languages, the missing keys, and a glyph check
    in both fonts.
- **A5. Tools.**
  - `tools/test_ui_pass2.py`: lint, pixel comparison, showcase screenshots, font coverage and release
    simulation.
  - `tools/capture_ui_before.py`: "before" screenshots of every current screen in both routes.
- **Docs.**
  - [ui_pass2/BUG_REGISTER.md](ui_pass2/BUG_REGISTER.md): 22 pre-existing bugs, each with the phase that
    fixes it. None were fixed in Phase A.
  - [ui_pass2/FEATURE_BACKLOG.md](ui_pass2/FEATURE_BACKLOG.md): board features that don't exist.
  - [ui_pass2/UI_KIT_GUIDE.md](ui_pass2/UI_KIT_GUIDE.md): how to build screens with the kit.

### Verification (latest run, 2026-12-21, all passed)

Command:

```
python -B tools/test_ui_pass2.py --sdk ../renpy-8.5.1-sdk --output output/ui-pass2/phase-A
```

- **Lint.** 0 warnings added and 0 removed compared with `docs/ui_pass2/baseline_lint.txt`. The only
  statistic that changes is the screen count, 155 → 202: 34 kit widgets and 13 showcase screens.
- **Engine.** 12 checks:
  - the window is 1920×1080
  - developer mode is on from the SDK
  - the shortcut is registered
  - the build excludes `game/ui_kit/dev`
  - 43 components render offscreen
  - all 5 language tables are present
  - arrow keys put focus in keyboard mode on a showcase widget
- **Fidelity.** 43 engine renders compared with the kit's own PNG_1x files (limit: mean 1.5/255).
  - Median 0.36.
  - The worst are thin or tiled pieces: loading track 1.31, quest track 1.19, hint 1.06, keycap 1.03,
    capsule focus ring 1.01.
  - Capsules stretched to 240×50 stay within 0.4–0.6.
- **Languages.** The showcase was captured in en_gb, de_de, fr_fr, es_es and pt_br.
  - Every character of every interface string, in all five languages, is in both Lora and Nunito.
  - The only missing keys are the two twilight keys (bug #20).
- **Release builds.**
  - With `script_version.txt` present, as in a built game: developer mode is off, the shortcut isn't
    registered, and the showcase can't open.
  - With `game/ui_kit/dev` removed, as the build rules do: the game still compiles and lints with 0 added
    warnings.
- **Screenshots** (17, viewed at full size):
  - `docs/ui_pass2/phase-A/showcase/`: compact JPG copies.
  - `output/ui-pass2/phase-A/screenshots/`: the PNG originals.
  - They cover every page at 1080p, the Languages page in all 5 languages, keyboard focus on the Live
    page, and three pages at 1280×720.
- **Before screenshots** (44, from `tools/capture_ui_before.py`):
  - Every front menu: main menu, five Settings tabs, Load, News, Extras, Gallery, Music room, Achievements,
    DLC, Credits, Secret codes, confirm.
  - In both routes: dialogue (Tsuki, MC, narration) with the quick menu, a real story choice, notify, the
    pause menu, the five hub tabs, Save, History and Settings.
  - Contact sheets are in `docs/ui_pass2/phase-A/before/`; the originals are in
    `output/ui-pass2/before/screenshots/`.
  - Phase A changes nothing a player sees, so rerunning the tool at tag `ui-pass2-phase-A` reproduces them.

Not covered by automation, so these need a human pass:
- How the controller feels in the Live page.
- The mouse "pressed" state, which the harness can't hold down.
- Self-voicing announcements.

## Phase B1 results

### Owner decisions applied in B1

- **D-B1, Continue:** done. Continue loads the newest save that can be loaded and whose metadata reads,
  from manual slots (`1-N`), autosaves and quick saves. A damaged newer file is skipped. With no such
  save, Continue isn't shown and New game is the main action.
- **D-B3, version:** done. The main menu shows `config.version` ("1.0"); the hard-coded "Ver. 1.0.0" is
  gone. The release version itself wasn't changed.
- **D-B2, D-B4, D-B5, D-B6, D-B7** belong to B2 and B3 and haven't started.

### Phase A polish (from the Phase A review)

- **Clipped focus ring in the scrolling list:** fixed. `eui_scroll` insets its content by `EUI_FOCUS_PAD`
  (8 px, more than the 6 px ring outset), so the ring is whole on every row, including the first and last.
- **Pressed feedback:** stronger. A held button now sinks 2 px instead of 1 (3 px of travel from hover),
  and its surface is shaded 7 % darker (`eui_press_shade`). It applies to every kit control.
- **Small text at 720p and with accessibility settings:** checked and raised.
  - Body 23 → 24, label 21 → 22, small 19 → 21, group 19 → 20, caption 18 → 20 (20 px is 13 px in a
    1280×720 window). Small, muted and caption text use a heavier weight.
  - High contrast (the game's Access setting) now also darkens the kit's muted, caption and value text to
    cocoa, and muted text on plum to cream.
  - Capsules grow with the player's text size and line spacing instead of letting the label spill out.
  - Checked in-engine at 1280×720, at the largest text size and line spacing (150 %), with OpenDyslexic
    and with high contrast; see the screenshots below.
- **Completed objectives:** new `eui_objective` widget. A done objective shows a tick on the kit's mint
  dot, so its meaning doesn't rely on colour alone. The showcase journal uses it.
- **Logo, art and atmosphere:** kept. The menu art, the logo and its bob, the light-mode petals, the
  light / dark / twilight modes and their music are unchanged. The exit and Starlit Paws art stay behind
  confirmation prompts.

### Bug #1: the player's typed name (separate commit `9244388`)

- `finalize_mc_profile()` now restores the typed name (trimmed) after `set_mc_gender()` sets the pronouns.
  An empty or blank name still becomes Akari or Kaito.
- `tools/test_mc_profile.py` drives the real profile screen (route button, name input, Confirm) for five
  cases. All pass with the fix; on the old code, 3 of the 5 fail.
- Side effect found and registered as #23: the dialogue HUD hides the portrait of a speaker whose name
  matches the typed name. That was unreachable before the fix.

### What was built

- **Main menu** (`game/ui_kit/screens/eui_main_menu.rpy`; the old one is `main_menu_legacy`):
  - Board layout: Continue, New game and Load game capsules; the plum strip (Settings, News, Extras,
    Quit); the "Enderfall" byline with the version; Credits.
  - Every previous entry is kept: itch.io, Website, Discord and the mode toggle are in a small strip at
    the bottom left. Their names show when hovered or focused.
  - Kept as before: the mode music, the music-room unlock, the "now playing" note (now a kit toast) and the
    petals. Petals and logo bob stop when menu animations or transitions are off.
  - A plum fade behind the buttons (the board's `#fade`) keeps them readable. It is gentler in light mode.
    The logo and buttons stay clear of all three characters' faces in all three modes.
- **Confirmation prompt** (`confirm`; the old one is `confirm_legacy`):
  - The kit's stitched panel over the existing exit art (Starlit Paws art for its own prompts).
  - Engine prompts get a clear title, a short consequence and specific answers, for example "Quit
    Ellrijord?" with Quit / Cancel, or "Delete this save?" with "This can't be undone." and Delete / Cancel.
  - The safe answer has keyboard and controller focus, so a stray Enter never quits or deletes.
  - Kept: answering yes at once when the player turned prompts off; the single-button form; Esc = no.
- **Toasts** (`notify`; the old one is `notify_legacy`):
  - Kit toast at the top centre. `pm_notify()` passes its kind, so errors show the warning toast and
    successes a tick, matching the sound it already played.
  - Messages are shown as written, brackets and braces included, as before.
- **Pause menu** (`showmenu`; the old one is `showmenu_legacy`): the kit panel over the dimmed scene. Every
  entry is kept in the same order, with the same actions. Return to game has the default focus.
- **Kit additions:**
  - `eui_strip_button` and `eui_strip_icon_button` for the plum strip, with the drawn `menu_strip` frame.
  - The `vfade` gradient.
  - `default_focus` on `eui_button`. Kit buttons now name themselves for self-voicing.
  - See [ui_pass2/UI_KIT_GUIDE.md](ui_pass2/UI_KIT_GUIDE.md).

### Localisation

- 61 strings per language, for every B1 screen, are rewritten in sentence case with full accents and
  natural wording in en_gb, de_de, fr_fr, es_es and pt_br. French uses a non-breaking space before "?"
  and ":".
- The missing twilight keys are added (bug #20). All five tables now have the same 224 keys.
- **Native review still needed:** the translations are careful but not checked by native speakers.
- Strings from other screens that reach a prompt (controller remap, Controls tab, DLC menu) are still the
  English text those screens pass. They're localised when those screens are rebuilt (B2 and C6).

### Verification (2026-12-21, all passed)

- `tools/test_ui_b1.py`: **26 of 26 checks**, in one isolated run of the real game. It covers:
  - every main-menu entry and its action, with and without a save
  - Continue choosing the newest valid save over an older save, an autosave and a damaged newer file,
    then loading it from the main menu and resuming the game
  - accessible names
  - the "now playing" note and the mode toggle cycle
  - reduced motion
  - keyboard focus
  - toast kinds and text
  - the pause menu's entries, order and focus
  - the confirm prompt's focus, Esc = no, and prompts-off = yes
- `tools/test_mc_profile.py`: 5 of 5 cases.
- `tools/build_ui_kit_assets.py --check`: the 159 kit files match their sources.
- The existing game harnesses, which go through the new pause menu, prompts and toasts, all pass:
  - `tools/test_day2_exploration.py`: 39 checks on each route
  - `tools/test_memory_minigame.py`: 242 assertions in each of its three art set-ups
  - `tools/test_pc_desktop.py`: compile and lint, 76 navigation checks, 4 restart checks
- `tools/test_ui_pass2.py` (the Phase A suite, rerun on B1):
  - lint: 0 warnings added or removed against the baseline
  - 12 engine checks
  - 43 fidelity renders, worst mean 1.31 / 255 (unchanged)
  - every character of every interface string, now including the accented B1 strings, is in Lora and
    Nunito
  - the release simulation passed
- **Screenshots:** 54, from `tools/test_ui_b1.py`. Originals are in `output/ui-pass2/b1/screenshots/`;
  contact sheets are in `docs/ui_pass2/phase-B1/` and ten full-size JPG copies in
  `docs/ui_pass2/phase-B1/screens/`. They cover:
  - the main menu with and without a save
  - all three modes in all five languages
  - keyboard focus
  - 1280×720
  - 150 % text and line spacing
  - OpenDyslexic
  - high contrast
  - reduced motion
  - prompts and the pause menu in all five languages
  - toasts
- **Before and after:** side by side with the Phase A "before" shots, in `docs/ui_pass2/phase-B1/before-after/`.

Not covered by automation, so these need a human pass:
- A controller session on the main menu and pause menu.
- Hearing self-voicing read the new names.
- A full playthrough start (New game → profile → Day 1) at your normal settings.

## Phase B2 results (Settings)

### B1 review corrections (done first, commits `842466c`, `abac930`)

- **Credits label.** It couldn't be reproduced: pixel checks found the label in every capture. The button
  is now the plum footer pill with a gold hairline, like the other footer controls, so it can't blend into
  light art.
- **Large text.** At 150 % text and spacing, labels sit centred again (`eui_label_nudge`, plus minimum
  heights).
- **Byline.** The Enderfall byline keeps its spacing (y 1014).
- **Delete and Overwrite prompts.** They have the warning treatment: rose "!" badge, rose title, a danger
  button with an X. Cancel stays the pink default.
- **Pause menu icons.** History, Journal and Extras use note, book and blossom.
- **Inventory toasts.** They say what happened, including partial adds and removals (bugs #24–#26).
- **Bug #23.** Approved for Phase D.

### What was built

- **`game/ui_kit/screens/eui_settings.rpy`.** The new `screen preferences`: a rail, a paper panel and six
  pages. Controls has three subpages. There is also the listening prompt for controller buttons.
- **`game/ui_kit/screens/eui_settings_logic.rpy`.** Everything the pages read and change: tabs, reset,
  window styles, volumes, fonts, keyboard rows from `config.keymap`, controller remapping helpers and the
  input test.
- **Kit additions:**
  - `eui_dropdown` and `eui_dropdown_menu`
  - `eui_select(alt=...)`
  - `eui_nav_rail(dark=True)`
  - the controller's B button closes Settings and dropdowns
- **The previous screen is kept as `preferences_legacy`,** with its tab files, so nothing is lost.

| Page | Controls (each changes a real preference) |
|---|---|
| Display | Screen mode; dialogue window style (Classic, KOMIC; a retired style shows only while in use); window opacity (KOMIC; Classic says it is always solid, bug #29); scene transitions; main-menu scene; pointer; a preview of the real dialogue window |
| Audio | Master (engine main mixer), Music, Ambience, Effects, Voice (when the game has voice) as board volume cards; Mute game audio (named Mute all until B3); pause in the background; pause when minimised; a test sound |
| Story & text | Text speed; auto-forward delay and switch; text size; line spacing; font (OpenDyslexic included); a live preview in the real dialogue window that types at the chosen speed, with Replay |
| Gameplay | Interface language; skip seen or all text; keep skipping after choices; open Settings on the last page |
| Controls | Keyboard and mouse: every shortcut read from `config.keymap`, plus the roaming and Settings keys. Controller buttons: the 12 remappable actions grouped, three buttons each, Change, Clear, Restore default, Restore all. Controller setup: prompt style, calibrate, hold to skip, restore setup, one input test |
| Accessibility | Reduce motion; high contrast; a link to the text options; self-voicing; the reading-aloud ducking |

### Design choices made in B2 (please review)

- **Skipping lives on Gameplay,** not Story & text. This deviates from the board; Story & text had no room
  once the font and live preview were added, and skipping is a play choice.
- **One home for each setting.** Text size, spacing and font are only on Story & text. Accessibility links
  there instead of repeating them.
- **Scene transitions and Reduce motion are separate.** Scene transitions (Display) is the engine's
  transitions preference. Reduce motion (Accessibility) is the kit and menu animations. Before B2, turning
  off engine transitions also stopped kit animations without saying so.
- **Previews show the player's real dialogue window** (Classic or KOMIC, with its art, fonts, colours,
  opacity and high contrast), not the kit box on the boards. B3 makes the kit box the default (D3), and the
  previews will then show it.
- **Changing a controller button needs a connected controller.** Esc and Cancel always leave the listening
  prompt. On a controller, every button can be assigned, so the prompt takes the next button pressed, as
  it always has.
- **Reset to defaults leaves the language alone,** as well as saves and progress.
- **Hidden, with their saved values kept (D-B6):**
  - stick inversion, sensitivity and dead zone, which nothing reads (#34)
  - vibration and trigger effects (#41)
  - Loop music
  - the cursor options that looked the same
  - the seven Interface options (D3)
  - the ICON SET cycle, which duplicated prompt style
  - the second input test and controller readout
  - the action search and filters (#38)

### Localisation

The 202 new `st_*` strings are in all five tables. They still need a native speaker's review.
- German uses Sie.
- French uses vous, with non-breaking spaces before ? : ;
- Spanish uses tú.
- Brazilian Portuguese uses você.

### Large text review (2026-12-21)

Every page and Controls subpage was captured at 150 % text and 150 % line spacing: top and scrolled to the
end in English and German, the top in French, Spanish and Portuguese, and the top in OpenDyslexic.

| Found at 150 % | Now |
|---|---|
| Descenders of page titles crossed the hairline | Titles over a hairline grow to 125 % at most and rise with their size |
| The select field's chevron was stretched (it is part of the kit picture) | The chevron keeps its size and place; only the field grows |
| Done spilled over the panel's bottom edge | Centred in the footer |
| The chosen-action column of Controller buttons ran off the panel | It scrolls, like the action list |
| Subpage bodies ran over the footer hairline | Their height follows the subpage buttons |
| A switch dropped under its label, on the left | Switches and short values stay at the right; the label wraps |
| Key cap and "Button 1" labels sat too high | Centred |
| "Ambience", "Seen text only", "Replay text", German "Auf Standard zurücksetzen" and two restore buttons touched or passed their edges | Pills grow with their label; labels in a fixed width shrink to fit |
| The French footer note ran under Done | It shrinks to fit |
| Uneven gaps after labels at larger line spacing | The extra line room is taken out of the gap |
| The column divider scrolled away with the page | It stays in place |

Also fixed at every size: "Test sound" was drawn double-bold, the input test kept its last result in the
old language after a language change, and the language names lacked accents (Français, Español, Português).

**Still true at 150 %:** pages scroll, so a line can be cut at the bottom edge of the scrolling area.

### Verification (2026-12-21, all passed)

- `tools/test_ui_b2.py`: **101 of 101 checks**, 143 screenshots, in one isolated run of the real game. It
  covers:
  - every page: accessible names, working actions, real sliders, the rail, reset asking first
  - master volume and mixer sync, mute all, ducking
  - reset values, and saves, progress and language surviving a reset
  - shortcut rows, the input test, remapping (change through the prompt, restore one, restore all, Esc)
  - hold to skip, scene transitions against reduce motion
  - keyboard focus and the dropdown
  - the Classic and KOMIC previews against the real say screen (difference 0.00)
  - switches ending exactly at the right end of their rows
- **The Display toggle check that failed at `4d5bef4` was a false alarm in the test.** The Scene transitions
  switch spans x 1093-1152 and its row's hairline also ends at 1152. The old check sampled one pixel, which
  fell on the near-white knob of a switch that is on and read as bare paper. The check now measures both
  edges of five switches (within 1 px). It was confirmed to fail when a switch is moved 40 px.
- `tools/test_ui_b1.py`: 34 of 34 checks.
- `tools/test_ui_pass2.py`: 12 engine checks; 43 fidelity renders, worst mean 1.306 / 255 (unchanged);
  fonts cover every string in all five languages; the release simulation passed.
- `tools/build_ui_kit_assets.py --check`: 159 files match.
- `tools/test_mc_profile.py`: 5 of 5 cases.
- `tools/test_day2_exploration.py`: 39 checks on each route.
- `tools/test_memory_minigame.py`: 242 assertions in each of its three art set-ups.
- `tools/test_pc_desktop.py`: compile and lint, 76 navigation checks, 4 restart checks.
- Lint: 0 warnings added or removed.

**Not verified here:** a physical controller, spoken output and sound by ear. The steps are in
[ui_pass2/phase-B2/HUMAN_TESTS.md](ui_pass2/phase-B2/HUMAN_TESTS.md).

**Screenshots:** `docs/ui_pass2/phase-B2/` has `before-after/`, the contact sheets and `screens/`
(full size). All 143 captures are in `output/ui-pass2/b2/screenshots`, and everything is packed in
`output/ui-pass2/phase-B2.zip`.

## Engine findings (Ren'Py 8.5.3)

- **Variable fonts** work through named instances.
  - Nunito: `light`, `regular`, `medium`, `semibold`, `bold`, `extrabold`, `black`.
  - Lora: `medium`, `semibold`, `bold`; its default is regular.
  - Neither font has the ← and → arrows (U+2190/2192).
- **Fidelity technique:** `Frame(Image(<PNG_2x>, oversample=2), <1x borders>)`.
  - Uniform scaling uses `EuiScaled`, which renders at size/scale and then zooms.
  - Shadows and rings are drawn outside the layout box with `EuiOutset`.
- **Style backgrounds are shared.** A style's background object is used by every button of that style.
  That is fine live, because only one widget is focused, but fixed-state previews must use per-state art
  (`EUI_SKINS`).
- **Screen language:**
  - Python 3 comprehensions and lambdas inside screens can't see screen variables. Use init-time helper
    functions.
  - `[` in text starts interpolation; write `[[` for a literal bracket.
- **Harness lessons:**
  - A modal screen blocks the timer that ends `renpy.pause()`; wait with a higher-zorder timer screen.
  - `Return(None)` opens the main menu while `main_menu` is True; return a value.
  - Objects that can't be pickled must stay out of the store before `renpy.save()`; use `python hide:`.
- **Volumes:** `preferences.get_mixer` returns the slider position on a decibel scale, not the volume (a volume
  of 0.4 sits at 80 %).
- **Dialogue styles:** a `Character` applies `say_window`, `say_label` and `say_dialogue` over the say screen's
  own styles; only explicit properties win.
- **Controller B** is `pad_config.get_event("cancel")`, not `game_menu`.
- **Line spacing** (the preference) adds its room below each line, including the last.
- **Test harnesses:** Page Up rolls back in the main context and reruns the Python block. Use Page Down.
- **Release builds:**
  - `config.developer` is "auto": True from the SDK, False in built games.
  - `build.classify(pattern, None)` keeps a pattern out of every package; the first match wins.

## Phase B2.1 results (Settings refinement)

The issue register (B2R-01 to B2R-13), the changes by file, the test results and the questions for the owner are in
[ui_pass2/phase-B2.1/B2_1_REVIEW.md](ui_pass2/phase-B2.1/B2_1_REVIEW.md). Where that differs from the B2 section above,
B2.1 is right: Voice is always shown, there is one exit instead of two, and a controller can cancel or wait out the
button prompt.

## Phase B3 results, first part (dialogue)

What changed, the test results and the questions for the owner are in
[ui_pass2/phase-B3/B3_REVIEW.md](ui_pass2/phase-B3/B3_REVIEW.md). How the parts work is in the kit guide, under
"Dialogue and choices".

Engine findings: a screen shown again keeps its scroll position unless the scrolling area has a new key; Left and Right pass
over buttons whose boxes overlap by even a pixel; `config.afm_callback` can hold auto-forward back.

## Phase B3 results, second part (new dialogue style, history, name, credits, save and load)

What changed, the test results, the remaining bugs and the decisions for the owner are in
[ui_pass2/phase-B3-2/B3_2_REVIEW.md](ui_pass2/phase-B3-2/B3_2_REVIEW.md); bugs #7 and #8 are written up in
[ui_pass2/phase-B3-2/SAVE_BUGS.md](ui_pass2/phase-B3-2/SAVE_BUGS.md). How the parts work is in the kit guide.

Engine findings: holding Shift while a game launches opens the safe-mode menu, which looks like a hang in a hidden test window (every
test copy now skips that check); `renpy.set_focus()` leaves the focus type as "mouse"; the engine's `save_page_prev` and
`save_page_next` are bound to the wheel only; a save holds the state from the start of the current line.

## Phase B3.2.1 (refinement, data protection, save compatibility)

The brief's twelve points, results and open decisions: `ui_pass2/phase-B3-2-1/B3_2_1_REVIEW.md`. How the test runs reached the real
player data, and what stops it now: `ui_pass2/phase-B3-2-1/DATA_PROTECTION.md`.

- Every tool starts the game through `tools/engine.py`. It refuses to run while the real game is open.
- New players start with the Ellrijord dialogue style; everybody else keeps theirs. D3's one-time move is **not** done.
- `tools/test_ui_compat.py` plays older versions, saves in them, and loads those saves in this one.

## Next exact tasks

1. Wait for the owner's review of Phase C Stage 1 (`ui_pass2/phase-C/stage1/REVIEW.md`). Then Stage 2 (C8, Player Hub), only when approved. Before it:
   decision 12 (collectible totals) needs a check of the actual totals and of players' progress; decisions 7 and 13 to 15 are open.
   Open before a release: `ui_pass2/RELEASE_BLOCKERS.md`.
2. Later, when asked: items that don't fit in the bag go to storage (decision D). Starlit Paws only after its content is agreed with the owner;
   the same goes for story text, places of collectibles and credits.
3. The next phase, only when the owner asks for it.

## Commands

```
SDK=C:/Users/Galax/Desktop/renpy-8.5.1-sdk   (this is actually 8.5.3)
NEVER start renpy.py on this folder from a script, not even for lint or compile: it reads and writes the real player data.
lint:          part of the phase A tests below, on a throwaway copy
isolation:     python -B tools/test_isolation.py --sdk ../renpy-8.5.1-sdk --output output/ui-pass2/b321/isolation
serious bugs:  python -B tools/test_serious_bugs.py --sdk ../renpy-8.5.1-sdk --output output/ui-pass2/serious/now [--part NAME ...]
Stage 1:       python -B tools/test_ui_c1.py --sdk ../renpy-8.5.1-sdk --output output/ui-pass2/c1 [--part NAME ...]
old saves:     python -B tools/test_ui_compat.py --sdk ../renpy-8.5.1-sdk --output output/ui-pass2/b321/compat [--part NAME ...]
assets:        python -B tools/build_ui_kit_assets.py [--check]
phase A tests: python -B tools/test_ui_pass2.py --sdk ../renpy-8.5.1-sdk --output output/ui-pass2/phase-A
before shots:  python -B tools/capture_ui_before.py --sdk ../renpy-8.5.1-sdk --output output/ui-pass2/before
B1 tests:      python -B tools/test_ui_b1.py --sdk ../renpy-8.5.1-sdk --output output/ui-pass2/b1
B2 tests:      python -B tools/test_ui_b2.py --sdk ../renpy-8.5.1-sdk --output output/ui-pass2/b2.1 [--part NAME ...] [--list]
B3 tests:      python -B tools/test_ui_b3.py --sdk ../renpy-8.5.1-sdk --output output/ui-pass2/b3 [--part NAME ...] [--list]
B3 part 2:     python -B tools/test_ui_b3b.py --sdk ../renpy-8.5.1-sdk --output output/ui-pass2/b3f/b3b [--part NAME ...]
contrast:      python -B tools/check_ui_contrast.py --shots output/ui-pass2/b3f/settings/screenshots --choices output/ui-pass2/b3f/b3/screenshots
B2.1 evidence: python -B tools/make_b2_1_review.py --shots output/ui-pass2/b2.1 --before output/ui-pass2/b2/screenshots --zip output/ui-pass2/phase-B2.1.zip
B3 evidence:   python -B tools/make_b3_review.py --shots output/ui-pass2/b3 --before output/ui-pass2/b3-before --classic-before output/ui-pass2/b3-classic-before --settings output/ui-pass2/b3-settings --zip output/ui-pass2/phase-B3.zip
B3.2 evidence: python -B tools/make_b3b_review.py --run output/ui-pass2/b3f --before output/ui-pass2/b3b-before --zip output/ui-pass2/phase-B3-2.zip
stage 0 shots: python -B tools/capture_ui_stage0.py --sdk ../renpy-8.5.1-sdk --output output/ui-pass2/phase-C/stage0/after [--look standard|max|contrast|both] [--only PART,PART]
stage 0 sheets: python -B tools/make_stage0_review.py --before output/ui-pass2/phase-C/stage0/before --after output/ui-pass2/phase-C/stage0/after
name test:     python -B tools/test_mc_profile.py --sdk ../renpy-8.5.1-sdk
sheets:        python -B tools/make_before_after.py --before <dir> --after <dir> --out <dir> NAME=BEFORE:AFTER
showcase:      run the game from the SDK, press Shift+U
```

## Open issues

The complete list of release blockers and manual tests is [ui_pass2/RELEASE_BLOCKERS.md](ui_pass2/RELEASE_BLOCKERS.md).

- **Water Lemon's licence** is a release blocker (`ui_pass2/phase-B3-2-1/FONT_LICENCES.md`).
- **B2.1 and B3 need a person** for the controller, self-voicing, sound, screen and translation checks
  (`ui_pass2/phase-B2.1/HUMAN_TESTS.md`, `ui_pass2/phase-B3/HUMAN_TESTS.md`, `ui_pass2/phase-B3-2/HUMAN_TESTS.md`).
- **Prompt text from other screens** (controller remap, Controls tab, DLC) is still English; see
  Localisation above.
- **Translations** need a native speaker's review.
- **#23**, a portrait side effect of the name fix, is registered for D and needs approval.
- **Pre-existing bugs** are tracked in [ui_pass2/BUG_REGISTER.md](ui_pass2/BUG_REGISTER.md).
- **No known developer tool is visible to players any more:** #12, the music-room layout select, was the last (`76de749`).
