# Ellrijord: status

**31 December 2026.** `main` is on GitHub, up to the frameless portraits and the smooth main menu.

The new interface is finished: every screen a player can open uses it, in five languages. All phases are approved as development
milestones, **not for a public release**. **Phase C is complete**: the owner approved it, with the clean-up, on 30 December 2026.

**New:** frameless portraits in the Ellrijord dialogue style, with the setting *Portrait position*. Only Tsuki has the new
picture; the others keep their round ones until the owner replaces them.
The sliders keep their place when pointed at, and Settings opens on Display each time (a switch in Gameplay brings the
last page back; it is off by default). On the main menu the petals (six kinds) and the title move smoothly.

**In review:** the main menu after the owner's own design (logo, panel, buttons, version panel, three themes). New backgrounds and
characters come only after the owner has approved it. The checkpoint before it is the tag `ui-pass2-before-main-menu`.

## What is open

- [RELEASE_BLOCKERS.md](RELEASE_BLOCKERS.md): what has to be settled before a public release
- [MANUAL_TESTS.md](MANUAL_TESTS.md) and [TRANSLATIONS_TO_REVIEW.md](TRANSLATIONS_TO_REVIEW.md): what needs a person
- [BUG_REGISTER.md](BUG_REGISTER.md), [FEATURE_BACKLOG.md](FEATURE_BACKLOG.md), [STARLIT_PAWS.md](STARLIT_PAWS.md)
- [GAME_CONTENT_STATUS.md](GAME_CONTENT_STATUS.md): story, scenes and art that are still missing; [MISSING_ASSETS.md](MISSING_ASSETS.md): the 48 paths without a file

## Where things are

| Folder | What |
|---|---|
| `game/scripts/`, `game/minigames/` | Story, exploration, quests, DLC stories, minigames. Saves remember these file names: **don't rename them** |
| `game/ui_kit/` | The interface: `screens/` has one file per page; `dev/` is for developers and never in a release |
| `game/core/` | Logic and data behind the pages: achievements, gallery, music, inventory, DLC, saves, secrets, settings, unlocks |
| `game/backend/controller_support/` | Controllers |
| `game/lang/` | The texts of the interface, one file per language |
| `game/gui/` | Interface pictures. `ellrijord/` is drawn by `tools/build_ui_kit_assets.py`, `main_menu/` by `tools/build_main_menu_assets.py`; `Classic/` and `KOMIC/` are the other two styles; `sounds/` its sounds |
| `game/characters/`, `game/images/`, `game/fonts/` | The cast, pictures of the minigames, fonts with their licences |
| `game/scenes/`, `game/secrets/`, `game/movies/`, `game/audio/` | Story pictures, collectibles, films, music. Saves and unlocks remember these paths: **don't move or rename them** |
| `art_source/` | Art that isn't in the game: `not_used_in_game/`, `menu_art/`, and `ui_kit/` and `main_menu/`, from which the interface is drawn |
| `tools/` | Tests and the tools that draw art. Every one starts the game through `engine.py`, on a copy |
| `UI_Review_Archive/` | Pictures of the redesign, before and after; open `index.html`. Only on this computer, not in git. Nothing needs it |

The background packs in `game/scenes/` (1.3 GB) are only on this computer too. Git leaves out every folder there except `plush_quest`; to
add another one, name it in `.gitignore`. `docs`, `tools`, `art_source` and the archive are left out of a release (`game/options.rpy`).

## Decided by the owner

Lora for headings; Classic, KOMIC and Ellrijord keep looks of their own. 15 collectibles per set. "Player Hub" is the name. Hearts are
hidden, their data kept; no pins or steps for quests. Achievements: only the five real ones are shown, no medals are made up, Platinum says
"Coming later". Buttons and labels are translated; story, quests, places, fish and character texts stay English. The five old
music-room layouts stay in developer builds. Starlit Paws is "Coming soon" until the first public test.

## Kept on purpose

- `game/scenes/finish.png` and `mc_to_both.png` are the same picture. Old saves may ask for either, so both stay.
- Unused original artwork stays in `art_source/`. Nothing uses `game/scenes/school_talk.png` and `sit3.png` or `game/gui/maps/casualdoor.png`
  and `forest_map_night.png` either; they stay where they are, because files in these folders aren't moved.
- `tools/vscode/` holds the file with which the VS Code extension "Ren'Py Launch and Sync" connects to the game. The game doesn't need it.
  The extension may put a new copy into `game/`; git ignores it there, and Ren'Py leaves it out of a release.

## Before a push

Only when the owner says so, and only `main`, by name. The `ui-pass2-*` tags and `backup/before-credit-removal` stay on this computer: they hold
the commit messages from before the credit line was removed. **Never use `git push --mirror` or `--all`**: `backup/pre-largefile-fix` holds a film of 559 MB, and hidden
references of other tools (`refs/agents`, `refs/codex`) hold background packs. The old objects in `.git` (4.4 GB) aren't pushed. They
stay until the owner decides.

## Checkpoints

`git tag -l "ui-pass2*"` lists them, from `ui-pass2-baseline` (before the redesign) to `ui-pass2-before-main-menu`. The plans, reviews and
reports of every phase, and the old screens, are in `ui-pass2-before-cleanup`:
`git show ui-pass2-before-cleanup:docs/UI_PASS2_STATUS.md`.

## Guides

[The UI kit](guides/ui-kit.md), [minigames](guides/minigames.md), [fishing](guides/fishing.md), [the PC](guides/pc-desktop.md),
[image borders](guides/image-borders.md), [colours](guides/colour-codes.md), [prompts for the Memory art](guides/memory-art-prompts.md),
[player data](DATA_PROTECTION.md), [old saves](SAVE_COMPATIBILITY.md), [collectibles](COLLECTIBLES.md), [font licences](FONT_LICENCES.md).
