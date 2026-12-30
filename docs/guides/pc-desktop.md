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
unchanged and stay in `game/core/pc_desktop.rpy`; the old screens are
gone. New for the player:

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

## Artwork

The three wallpapers are the lake paintings of the fishing game, `game/images/minigames/fishing/backgrounds/`. For pictures of its own,
put them in `game/gui/pc/wallpapers/` and change `image` in `ELL_PC_WALLPAPERS` (`game/core/pc_desktop.rpy`). Landscape 16:9 art at
1920 x 1080 or larger works well. The app signs are `game/gui/ellrijord/derived/app_*.png`, drawn by
`python tools/build_ui_kit_assets.py`. Everything else comes from the UI kit.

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
python -B tools/test_pc_desktop.py --sdk ../renpy-8.5.1-sdk --output output/desktop
python -B tools/test_ui_c3.py --sdk ../renpy-8.5.1-sdk --output output/c3/now --part work:pc --part reach:3
python -B tools/test_day2_exploration.py --sdk ../renpy-8.5.1-sdk --output output/exploration
python -B tools/test_memory_minigame.py --sdk ../renpy-8.5.1-sdk --output output/memory
python -B tools/test_fishing_renpy.py --sdk ../renpy-8.5.1-sdk --output output/fishing
```

The PC harness compiles/lints and tests actual widget actions, window ordering,
minimise/close/restore, original memory/fishing game-library navigation, clock updates, notice
cost/unlocks, picker preview/apply/cancel, unlock predicates, constrained drop
callbacks, save/load, keyboard switching/cancel, shutdown and revisits. A second
engine process verifies that the applied wallpaper survives restarting the game.
Pass `--baseline <pre-change-project>` to compare existing lint warnings.
Physical controller hardware is not required by these automated checks.
