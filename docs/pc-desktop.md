# Bedroom PC desktop

The bedroom PC still enters through `ell_world_use_pc`. Each visit starts with
an unobstructed desktop. Single-click a shortcut or taskbar icon to open an app.
The title-bar controls close or minimise it; its taskbar icon restores it and
brings it in front. Drag the title bar to move a window. The full window stays
inside the desktop, above the taskbar. Shut down or Escape/controller Back
returns to the room. Menu/F1 opens the existing game menu.

**Since UI Pass 2, Phase C, Stage 3** (December 2026) the game shows the new desktop
in `game/ui_kit/screens/eui_pc.rpy`: the owner's desktop design 1 (icons on the left,
cream taskbar) with cream windows. State, commands, wallpapers and rules below are
unchanged and stay in `game/components/pc_desktop.rpy`; the old screens are kept
there with `_legacy` in their names. New for the player:

- The interface is in all five languages. The journal's entries belong to the story
  and stay as they are written.
- Large text gets larger windows (1500 x 880); high contrast is supported.
- Arrow keys and the controller go to the window in front only, and start there when
  a window opens. The mouse reaches every window; Ctrl+Tab and the taskbar bring any
  of them to the front.
- The line under an app in the taskbar shows whether it is in front (wide), or open
  or minimised (short). A screen reader hears it in words.
- Daily routines show one person's day at a time.

All controls use Ren'Py buttons, focus navigation and accessible labels.
Routines and wallpaper collections support wheel, drag, arrow and page scrolling.
The interface uses the game's 1920 x 1080 logical canvas and normal screen scaling.
Ctrl+Tab cycles visible windows. Dragging is optional; every app is usable with
the existing keyboard/controller focus controls and taskbar.

## Preserved game behavior

- Bulletin text, routines, journal branches and tutorial/Day 2 game restrictions
  are preserved. Opening the bulletin does not mark it read.
- **Read notice - 5 min** still invokes `ell_world_read_bulletin`, unlocks the
  library/park once, and keeps the original narrative and route popup.
- The Minigames window's **Open game library** calls the original `ell_minigames`
  label. Its selection screens, game layouts, results and return loop are
  unchanged. Back restores the desktop's windows and their positions.
- The taskbar reads `ell_world_clock()` and `ell_day`. Window operations and
  wallpaper changes never advance world time. The PC restores `quick_menu`
  when returning to exploration.
- UI commands return to the owning script before mutating the rollback-aware
  `EllPCDesktop` state. Saving during a visit preserves the visible/minimised
  apps, stacking order, preview and positions. The old explicit initial-tab
  parameter and old activity return values are accepted for older saves.

## Artwork replacement

The wallpapers are in use. The icons, frames and the taskbar in this table belong to
the old look; the new app signs are `game/gui/ellrijord/derived/app_*.png`, drawn by
`python tools/build_ui_kit_assets.py`, and everything else comes from the UI kit.

| Location under `game/gui/pc/` | Replaceable artwork |
| --- | --- |
| `wallpapers/daylight.png` | Daylight lake painting, copied unchanged from the existing fishing background |
| `wallpapers/twilight.png` | Twilight lake painting, copied unchanged from the existing fishing background |
| `wallpapers/moonlight.png` | Night lake painting, copied unchanged from the existing fishing background |
| `icons/bulletin.svg`, `routine.svg`, `journal.svg`, `minigames.svg`, `personalise.svg` | Individual 128 x 128 purple/gold shortcut illustrations; also used in the taskbar and title bars |
| `icons/close.svg`, `minimise.svg`, `power.svg`, `sun.svg`, `moon.svg`, `check.svg` | Separate 36 x 36 control glyphs |
| `window.svg`, `window_active.svg`, `button.svg`, `button_hover.svg`, `tile_hover.svg` | 160 x 160 scalable frames, with corners preserved by Ren'Py `Frame` |
| `taskbar.svg` | Translucent 1920 x 96 bottom bar |

The reference screenshot is not a runtime asset. The initial wallpapers reuse
available game paintings as temporary choices; replace them with your preferred
fantasy garden artwork. Landscape 16:9 art at 1920 x 1080 or larger works well.
Wallpapers and thumbnails use `fit="cover"` to retain proportions. Replacing
files under these paths requires no screen edits. To change an extension, update
the registry or `ell_pc_icon`. All SVGs are editable vector placeholders.

`python tools/build_pc_assets.py` rebuilds the SVGs and **overwrites** the three
wallpaper copies from the existing lake paintings. Do not run it over custom
replacement artwork unless that is intended.

## Adding wallpapers

Append an entry to `ELL_PC_WALLPAPERS` in `pc_desktop.rpy`. Its name and description are shown as
written; for translations add `pc_wp_<id>` and `pc_wp_<id>_body` to the language files. Stable IDs are saved
in the account-wide `persistent.ell_pc_wallpaper` preference, following the
project's existing `default persistent...` / `renpy.save_persistent()` pattern.
Applying saves immediately; previewing does not change the preference. Closing
an unapplied picker discards its preview; minimising retains it. Invalid/removed
IDs fall back to an available entry without an exception. Keep at least one
wallpaper permanently available.

```python
dict(
    id="festival",
    name="Festival Night",
    image="gui/pc/wallpapers/festival.png",
    description="Lanterns over the water.",
    unlock=lambda: "festival_complete" in ell_completed_quests,
    unlock_hint="Complete the festival quest.",
)
```

Omit `unlock` for always-available art. Predicates must only inspect state and
have no side effects. Locked entries are shown with their hint and cannot be
selected or applied. The picker scrolls additional rows automatically.

## Validation

Use the installed Ren'Py SDK, with isolated saves and runtime snapshots:

```powershell
python -B tools/test_pc_desktop.py --sdk ../renpy-8.5.1-sdk --output output/pc-tests/desktop
python -B tools/test_ui_c3.py --sdk ../renpy-8.5.1-sdk --output output/ui-pass2/c3/now --part work:pc --part reach:3
python -B tools/test_day2_exploration.py --sdk ../renpy-8.5.1-sdk --output output/pc-tests/exploration
python -B tools/test_memory_minigame.py --sdk ../renpy-8.5.1-sdk --output output/pc-tests/memory
python -B tools/test_fishing_renpy.py --sdk ../renpy-8.5.1-sdk --output output/pc-tests/fishing
```

The PC harness compiles/lints and tests actual widget actions, window ordering,
minimise/close/restore, original memory/fishing game-library navigation, clock updates, notice
cost/unlocks, picker preview/apply/cancel, unlock predicates, constrained drop
callbacks, save/load, keyboard switching/cancel, shutdown and revisits. A second
engine process verifies that the applied wallpaper survives restarting the game.
Pass `--baseline <pre-change-project>` to compare existing lint warnings.
Physical controller hardware is not required by these automated checks.

Verified with the installed Ren'Py 8.5.3 engine:

- Compile/lint: no added warnings against a pre-change snapshot; existing
  project warnings remain. `git diff --check` passes.
- PC navigation/state: 76 assertions, plus 4 in a fresh engine process.
- Day 2 exploration: 39 checks per protagonist.
- Memory game: 93 distinct checks in each of installed-art, fixture-art and
  missing-art runs.
- Fishing: 53 assertions, including rewards, save/load and return flow.
- Original game scripts compared against the snapshot: only the removed PC
  screen and its Day 2 dispatcher changed. Day 1 remains byte-identical.

Reports/screenshots are under `output/pc-tests/`. The automated keyboard tests
exercise engine input events; physical controller hardware was not tested.
Previews: [desktop](previews/pc-desktop.png),
[Personalise and window stacking](previews/pc-personalise.png).

## Changed files

- Added `game/components/pc_desktop.rpy`, the 20 assets in `game/gui/pc/`,
  `tools/build_pc_assets.py`, `tools/test_pc_desktop.py`, this guide, and the two
  preview images in `docs/previews/`.
- Updated `game/components/exploration.rpy` to remove the former PC screen;
  `game/scripts/day2_intro.rpy` to own desktop commands and preserve app state;
  `tools/test_day2_exploration.py` and `tools/test_memory_minigame.py` to navigate
  the new desktop; and `docs/minigames.md` for the new entry flow.
