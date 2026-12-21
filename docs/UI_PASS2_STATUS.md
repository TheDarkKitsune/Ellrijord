# UI Pass 2 — status

**Updated:** 2026-12-21.
**Branch:** `ui/pass2`. It is local only; nothing has been pushed.
**Phase A (foundations) is complete and waits for the owner's review.** Phase B has not started.
**Player-visible change so far:** none. No existing game file, screen, style, script, save or
persistent key was changed. Phase A only added new files: the kit, its assets, fonts, tools and docs.

## Checkpoints

| Ref | What |
|---|---|
| tag `ui-pass2-baseline` | `a547cde`, the last commit before the redesign |
| `refs/backup/ui-pass2-wip-2026-12-20` | Snapshot of the owner's uncommitted work as it was on 2026-12-20 |
| `main` @ `195537c` | The owner's work in progress as its own commit. Its tree is identical to the backup ref. |
| `ui/pass2` @ `2adf80c` | Phase 0 docs: audit, plan, baseline lint |
| `ui/pass2` @ `5abac38` | Lora and Nunito fonts, first status file |
| `ui/pass2` Phase A commits, tag `ui-pass2-phase-A` | Asset tool and kit art; tokens, assets, styles, motion; widgets; dev showcase and build rules; test and capture tools; docs and screenshots. See `git log ui-pass2-baseline..ui-pass2-phase-A`. |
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
- A one-time, flagged migration moves players still on the old default "classic" to it, once. Anyone who
  then picks Classic or KOMIC keeps that choice.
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
- **Release builds:**
  - `config.developer` is "auto": True from the SDK, False in built games.
  - `build.classify(pattern, None)` keeps a pattern out of every package; the first match wins.

## Design decisions to confirm at review

1. **Naming.** `eui_` prefix and the `game/ui_kit/` folder, instead of the planned `ell_` and
   `game/ui_pass2`. The game already uses `ell_*`.
2. **Text on primary buttons.** Cocoa, as on the boards, rather than the kit CSS's white. Contrast is about
   4.5:1 instead of 2.5:1.
3. **Selected capsules** use the primary surface, as the boards' pill groups do.
4. **Capsules at heights other than 50 px** are the original art scaled uniformly (40/46/50/64/75 px).
5. **Sizes relative to the kit.** Tabs are drawn at 4/3 of kit size and the select field at 7/6, to match
   the boards at 1080p.
6. **D3 timing.** It lands in B3, with B2 for hiding the old options, using the one-time migration flag
   described above.

## Next exact tasks (Phase B, after review)

1. Get answers to the Phase B decisions in [ui_pass2/UI_PASS2_PLAN.md §6](ui_pass2/UI_PASS2_PLAN.md):
   - D-B1 Continue
   - D-B2 History
   - D-B3 version string
   - D-B4 save metadata
   - D-B5 credits content
   - D-B6 settings bugs
   - D-B7 shortcuts
2. **B1:** main menu, confirm, toasts and pause menu, built from the kit. Each new screen takes the
   canonical name; the old one becomes `<name>_legacy`. Fix the twilight keys (bug #20). Compare with the
   before shots, then stop for review.
3. **B2:** the Settings shell and six tabs. Includes bugs #13–16, the old interface options hidden (D3), and
   Reset with confirmation. Then stop for review.
4. **B3:** save and load, dialogue, choice, quick menu, input, credits, and the D3 default and migration.
   Includes bugs #7 and #8 (ask first). Then stop for review.

## Commands

```
SDK=C:/Users/Galax/Desktop/renpy-8.5.1-sdk   (this is actually 8.5.3)
lint:          <SDK>/lib/py3-windows-x86_64/python.exe <SDK>/renpy.py <project> lint
assets:        python -B tools/build_ui_kit_assets.py [--check]
phase A tests: python -B tools/test_ui_pass2.py --sdk ../renpy-8.5.1-sdk --output output/ui-pass2/phase-A
before shots:  python -B tools/capture_ui_before.py --sdk ../renpy-8.5.1-sdk --output output/ui-pass2/before
showcase:      run the game from the SDK, press Shift+U
```

## Open issues

- **Nothing blocks Phase B** apart from the owner's review and the Phase B decisions.
- **Pre-existing bugs** are tracked in [ui_pass2/BUG_REGISTER.md](ui_pass2/BUG_REGISTER.md).
- **Two developer tools are already visible to players:** #4, the DLC Dev panel (scheduled for C6, after
  D-C4), and #12, the music-room layout select (scheduled for C5). Hiding #4 early would lock players out
  of both bonus stories.
