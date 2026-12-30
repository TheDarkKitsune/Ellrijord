# Ellrijord: status

**30 December 2026.** Branch `ui/pass2`, on this computer only: nothing has been pushed or merged.

The new interface is finished: every screen a player can open uses it, in five languages. All phases are approved as development
milestones, **not for a public release**. Phase C ends with this clean-up, which waits for the owner's approval.

## What is open

- [RELEASE_BLOCKERS.md](RELEASE_BLOCKERS.md): what has to be settled before a public release
- [MANUAL_TESTS.md](MANUAL_TESTS.md) and [TRANSLATIONS_TO_REVIEW.md](TRANSLATIONS_TO_REVIEW.md): what needs a person
- [BUG_REGISTER.md](BUG_REGISTER.md), [FEATURE_BACKLOG.md](FEATURE_BACKLOG.md), [STARLIT_PAWS.md](STARLIT_PAWS.md)
- [GAME_CONTENT_STATUS.md](GAME_CONTENT_STATUS.md): story, scenes and art that are still missing

## Where things are

| Folder | What |
|---|---|
| `game/scripts/`, `game/minigames/` | Story, exploration, quests, DLC stories, minigames. Saves remember these file names: **don't rename them** |
| `game/ui_kit/` | The interface: `screens/` has one file per page; `dev/` is for developers and never in a release |
| `game/core/` | Logic and data behind the pages: achievements, gallery, music, inventory, DLC, saves, secrets, settings, unlocks |
| `game/backend/controller_support/` | Controllers |
| `game/lang/` | The texts of the interface, one file per language |
| `game/gui/` | Interface pictures. `ellrijord/` is drawn by `tools/build_ui_kit_assets.py`; `Classic/` and `KOMIC/` are the other two styles; `sounds/` its sounds |
| `game/characters/`, `game/images/`, `game/fonts/` | The cast, pictures of the minigames, fonts with their licences |
| `game/scenes/`, `game/secrets/`, `game/movies/`, `game/audio/` | Story pictures, collectibles, films, music. Saves and unlocks remember these paths: **don't move or rename them** |
| `art_source/` | Art that isn't in the game: `not_used_in_game/`, `menu_art/`, and `ui_kit/`, from which the interface is drawn |
| `tools/` | Tests and the tools that draw art. Every one starts the game through `engine.py`, on a copy |
| `UI_Review_Archive/` | Pictures of the redesign, before and after; open `index.html`. Only on this computer, not in git. Nothing needs it |

The background packs in `game/scenes/` (1.3 GB) are only on this computer too. Git leaves out every folder there except `plush_quest`; to
add another one, name it in `.gitignore`. `docs`, `tools`, `art_source` and the archive are left out of a release (`game/options.rpy`).

## Decided by the owner

Lora for headings; Classic, KOMIC and Ellrijord keep looks of their own. 15 collectibles per set. "Player Hub" is the name. Hearts are
hidden, their data kept; no pins or steps for quests. Achievements: only the five real ones are shown, no medals are made up, Platinum says
"Coming later". Buttons and labels are translated; story, quests, places, fish and character texts stay English. The five old
music-room layouts stay in developer builds. Starlit Paws is "Coming soon" until the first public test.

## Checkpoints

`git tag -l "ui-pass2*"` lists them, from `ui-pass2-baseline` (before the redesign) to `ui-pass2-before-cleanup`. The plans, reviews and
reports of every phase, and the old screens, are in that last one:
`git show ui-pass2-before-cleanup:docs/UI_PASS2_STATUS.md`.

## Guides

[The UI kit](guides/ui-kit.md), [minigames](guides/minigames.md), [fishing](guides/fishing.md), [the PC](guides/pc-desktop.md),
[image borders](guides/image-borders.md), [colours](guides/colour-codes.md), [prompts for the Memory art](guides/memory-art-prompts.md),
[player data](DATA_PROTECTION.md), [old saves](SAVE_COMPATIBILITY.md), [collectibles](COLLECTIBLES.md), [font licences](FONT_LICENCES.md).
