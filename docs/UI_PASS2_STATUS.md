# UI Pass 2 — status

**Updated:** 2026-12-20, written because the session usage limit was reached partway through Phase A.
**Branch:** `ui/pass2` (local only, nothing pushed).
**Last finished:** Phase 0 (audit and plan) and Phase A step A1. Phase A step A2 is partly done: the fonts are done, the kit assets are not.
**Phase A is NOT complete.** No game screen, style or script has changed yet.

## Checkpoints

| Ref | What |
|---|---|
| tag `ui-pass2-baseline` | `a547cde`, the last commit before the redesign |
| `refs/backup/ui-pass2-wip-2026-12-20` | snapshot of the owner's uncommitted work |
| `main` @ `195537c` | the owner's work-in-progress as its own commit. Its tree is identical to the backup ref. Excluded: the kit, `output/pc-tests`, the untracked `game/scenes` packs. |
| `ui/pass2` @ `2adf80c` | Phase 0 docs (audit, plan, baseline lint) |
| `ui/pass2` next commit | the fonts and this status file |
| Saves backup | `C:\Users\Galax\Desktop\Ellrijord_backups\ui-pass2-baseline-2026-12-20\` |

## Done in Phase A so far

- **D2.** The owner's work-in-progress was committed on `main` (33 files, checked against the backup snapshot), then the `ui/pass2` branch was created.
- **D1, fonts.** Lora and Nunito came from the official `github.com/google/fonts` repository: `ofl/lora` (folder last changed in commit `169b5d65`) and `ofl/nunito` (commit `8b0a1d0f`).
  - Every file matches the repository's git blob hash and size.
  - Both are SIL OFL 1.1. Lora's licence names "Lora" as a Reserved Font Name, so the font files must never be modified; they are bundled unmodified.
  - Installed in `game/fonts/lora/` as `Lora-VariableFont_wght.ttf` and `Lora-Italic-VariableFont_wght.ttf`, with `OFL.txt` and `FONTLOG.txt`.
  - Installed in `game/fonts/nunito/` as `Nunito-VariableFont_wght.ttf` and `Nunito-Italic-VariableFont_wght.ttf`, with `OFL.txt`.
  - Only the file names were changed: the `[wght]` brackets were removed, because Ren'Py interpolates square brackets in strings.
  - sha256 (first 16 characters): Lora `822a6621ccbe8d97`, Lora Italic `22d8d8854b53807a`, Nunito `bb55a5ca5c204233`, Nunito Italic `b520cc871868b0ac`.
  - Glyph coverage: every de/fr/es/pt-BR test character is present in all four files. The ← and → arrows are missing (U+2190/2192), so arrow glyphs must not be used.

## Engine findings (Ren'Py 8.5.3, verified with a probe run at 1920×1080)

- **Variable fonts.** They work with the default harfbuzz shaper.
  - Named instances: Nunito has `light`, `regular`, `medium`, `semibold`, `bold`, `extrabold` and `black`. Lora has `medium`, `semibold` and `bold`, and its default weight is regular.
  - `bold True` maps to the `bold` instance, and `axis {"weight": 800}` also works.
- **Component fidelity.**
  - Technique: `Frame(Image(<PNG_2x>, oversample=2), <1x borders>)`.
  - Result: a capsule drawn at 240×50 has a mean per-pixel difference of 0.41/255 from the kit's own 1x `Buttons/normal.png`. The stitched panel at 460×220 differs by 0.52/255.
  - Uniform scaling for other heights: a small custom displayable renders the frame at `size/scale` and uses `Render.zoom(scale, scale)`. Zoom and oversample gave identical results, a difference of 0.
- **Pressed and focus states.** Ren'Py buttons have no "pressed" state.
  - Plan: a hover-background displayable that checks the mouse button, which shows the kit's pressed surface 1 px lower.
  - Keyboard and controller focus come from `renpy.display.focus.focus_type == "keyboard"`. When it is set, the kit's `Buttons/focus` ring is drawn, as with CSS `:focus-visible`.
- **Release builds.** `config.developer` is "auto" in this game: True when run from the SDK, False in built games.
  - Developer tools will live in `game/ui_kit/dev/`.
  - That folder will also be excluded with `build.classify("game/ui_kit/dev/**", None)`.
- **Tiled frames.** `Frame(tile="integer")` exists, so dashed (stitched) borders can tile at a constant dash period instead of stretching. The period is 10 px at 2x for stitched, hint and the dialogue box.
- **Stretch margins.** These are the minimum margins that stretch cleanly, measured automatically, in 1x px:
  - capsules 25/24
  - Buttons/small 20
  - icon_normal 23
  - tabs (12, 12, 12, 0)
  - choice 14, card 16, plain 18 (the manifest values 20, 22 and 24 are also safe)
  - select (10, 21, 16, 21)
  - nameplate 38, with an 18 px shadow outset
  - toasts (77, 74), with a 48 px outset
  - shadowed panels `Panels/plain`, `confirm` and `modal`: (73, 82, 73, 66), with a 48 px outset
  - progress bars 4/3; loading bar 6
  - keycap 6; stat card 16
- **Items needing derived assets:**
  - Stitched, hint and dialogue_box need tiled-period versions, because their dashes are not uniform.
  - The journal needs splitting at the spine, because of its horizontal gradient.
  - Card hover and selected states, focus rings, sliders, toggles and the scrollbar are not in the kit. They will be drawn from the CSS specification (`Original_Source/styles.css`) and the board renderer's `dial`/`toggle` helpers. That drawing will be checked against the kit's own card, choice and plain PNGs before use.

## Design decisions taken (to confirm at review)

- **Naming.** The foundation uses the `eui_` prefix and the folder `game/ui_kit/`, instead of the planned `ell_`/`game/ui_pass2`. The game already has 18 `ell_*` styles and 30 `ell_*` screens, and the folder name should still make sense after this pass.
- **Primary buttons use cocoa text, as on the boards.** The CSS's white text on pink has a contrast of 2.5:1 and fails accessibility guidelines. Cocoa reaches about 4.5:1.
- **Capsules at heights other than 50 px** are the original PNG scaled uniformly, so the proportions are kept, as on the boards.
- **D3 timing.** Making the new dialogue style the default needs the say, choice and quick-menu work, so it lands in B3. Hiding the old Settings-only options lands in B2.
  - Planned migration: one-time, using a persistent flag. Players still on the old default "classic" move to "ellrijord" once. Anyone who picks Classic or KOMIC afterwards keeps their choice.
  - The existing `persistent.pref_*` values stay untouched.

## Next exact tasks (rest of Phase A)

1. Write `tools/build_ui_kit_assets.py`. It copies the curated PNG_2x subset to `game/gui/ellrijord/` (original folder names; about 110 files) and generates `game/gui/ellrijord/derived/`. The derived files are:
   - tiled stitched/hint/dialogue_box frames
   - the two journal halves
   - card hover and selected states
   - focus rings
   - slider and toggle pieces
   - the scrollbar
   - pill, circle and rounded masks
   - three blurred menu backdrops

   It also writes a sha256 manifest and `PROVENANCE.md`, and has a `--check` mode that verifies the drawing against the kit.
2. Add `game/ui_kit/eui_tokens.rpy`, `eui_assets.rpy`, `eui_styles.rpy`, `eui_widgets.rpy`, `eui_motion.rpy` and `eui_build.rpy` (the dev-folder exclusion).
3. Add `game/ui_kit/dev/eui_showcase.rpy`: a developer-only component sheet, with a key binding only when `config.developer` is on. It shows:
   - every state: normal, hover, pressed, selected, focused, disabled
   - type scale, sliders, toggles, tabs, journal pages, dialogue box and nameplate, icons, progress bars, toasts, modal, keycaps
   - real `L()` strings in all 5 languages
4. Write `tools/test_ui_pass2.py`. It produces showcase screenshots at 1920×1080 and 1280×720, measures pixel differences against the kit PNGs, and compares lint with `docs/ui_pass2/baseline_lint.txt` (no added warnings).
5. Write `docs/ui_pass2/BUG_REGISTER.md` (17 issues from plan §7 plus the exposed developer tools, each with the phase that fixes it) and `docs/ui_pass2/FEATURE_BACKLOG.md` (features shown on the boards that don't exist, from audit §6).
6. Commit and tag `ui-pass2-phase-A`, then stop for review.

## Commands

```
SDK=C:/Users/Galax/Desktop/renpy-8.5.1-sdk   (this is actually 8.5.3)
lint:   <SDK>/lib/py3-windows-x86_64/python.exe <SDK>/renpy.py <project> lint
harness pattern: tools/test_pc_desktop.py (temporary project copy + zz_ file + run_hidden)
```

## Open issues
- None blocking. The pre-existing bugs are still listed in the plan, §7.
