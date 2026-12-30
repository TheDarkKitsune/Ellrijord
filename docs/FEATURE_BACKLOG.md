# UI Pass 2 — feature backlog (shown on the boards, not in the game)

The 32 reference boards show features the game does not have. The rules for Pass 2:
- **Nothing here will be faked:** no placeholder data dressed up as a working feature.
- **Nothing that does exist will be removed** to match a board.
- Each item stays in this backlog until the owner decides to build it. Many need new data, content or
  saved state, so they are listed for future updates rather than this pass.

The decision ids (D-B1 and so on) refer to [STATUS.md §6](STATUS.md), where several items
come with a recommendation. "Pass 2 handles it as" says what the redesigned screen shows until the
feature exists.

## Main menu

| Feature on the board | What exists today | What building it needs | Pass 2 handles it as |
|---|---|---|---|
| A real Continue (load the newest save) | Continue opens the Load screen | Pick the newest manual, quick or auto save (D-B1) | Decided at B1 |
| News unread marker on the main menu | News itself shows what is unread since Phase C, C1 (`persistent.news_read`) | A small mark on the menu's News button | **Built** with the new main menu. It shows as soon as `NEWS_POSTS` holds a post the player hasn't opened |

## Settings

The engine supports these, and B2 now exposes them (D-B6):
- **Master volume.** `Preference("main volume")`, the engine's main mixer.
- **Reduce motion.** The game's menu animations setting, on Accessibility. Scene transitions (the engine's
  transitions preference) are a separate switch on Display.

The boards show these, but nothing in the game or engine does them, so B2 leaves them out:
- **"System" appearance.** The main-menu scene choice is Light, Dark or Twilight; there is no system theme
  to follow.
- **Display preview with a character portrait, and a nameplate reading a character name.** The previews show
  the player's real dialogue window over a game scene, with "Sample text" as the name.
- **Controller search box and filters.** The 12 remappable actions are grouped (Story, Menus, System)
  instead; the old search field also trapped the arrow keys (bug #38).
- **Stick inversion, stick sensitivity, dead zone, vibration and trigger effects.** They are saved, but
  nothing reads them (bugs #34, #41). Hidden, with their values kept.
- **A second input test and a second "controller detected" readout.** One input test remains, on
  Controller setup.

These have no support in the engine or the game:
- **Resolution list and UI scale.** This needs a scaling design, because the game is fixed at 1920×1080.
  Pass 2 leaves it out.
- **Character animations toggle.** There are no character animations to toggle. Pass 2 leaves it out.
- **Voice sustain and voice language.** The game has no voice acting. Pass 2 leaves it out.
- **Quick-save toggle and wheel-rollback option.** These need new preferences. Pass 2 leaves them out.
- **Collection notifications toggle.** This needs a new preference that the notify calls check. Pass 2
  leaves it out.
- **Keyboard rebinding.** This needs a rebinding UI over `config.keymap`. Pass 2 shows the shortcuts
  read-only (D-B7), and controller remapping keeps working.
- **Reduce flashing, larger pointer and subtitles.** These need content and assets. Pass 2 leaves them
  out.

## News

| Feature on the board | What exists today | What building it needs | Pass 2 handles it as |
|---|---|---|---|
| Categories, dates, authors | `NEWS_ITEMS` has a title, body and art only | Optional fields on `NEWS_ITEMS` (D-C1) | Decided at C1 |
| Pinned posts | None | A field in a post | Not built. Unread marks and "mark all as read" were built in C1 |
| Real article text | Placeholder body text in all languages | Owner writes the news | Owner content |

## Extras

| Feature on the board | What exists today | What building it needs | Pass 2 handles it as |
|---|---|---|---|
| **World Codex** (future development, kept by the owner on 2026-12-23) | No lore data anywhere | The owner's texts, a lore data set and unlock rules | Not shown. The Secrets Vault has its place in Extras; the board `extras` keeps the design |
| Collections, Characters, Minigames pages in Extras | They exist only in-game (journal, two minigames) | Read-only views over the same persistent data; a safe minigame replay launcher | D-C2 |
| Achievement tiers (bronze to platinum medals) | No tier data | A small `tier` map per achievement (D-C3) | D-C3 |
| Cooking with Hana; classroom quizzes | Not in the game | New minigames | Left out |
| Track durations | Not stored as data | Read from the engine where it can report it | Shown where available (C5) |
| DLC cover art other than Starlit Paws | Only `gui/menu/starlit_paws.png` | Cover art per story | Real art only (C6) |
| Real DLC ownership | Dev toggle (bug #4) | Ownership rules for the two real stories (D-C4) | D-C4 |

## Player journal (hub)

**Quests:**
- Objectives and steps, a timeline, optional, locked and failed states, pins and tracking.
- Today, quests have a description, giver, progress count and completion only.
- Building these needs per-quest objective data and a per-save `ell_pinned_quest` (D-D3).
- Pass 2 leaves them out (D-D3).

**Inventory:**
- Categories, descriptions (except fish), use, equip, drop, and quantity display.
- Today there are slots and item ids; fish have metadata in `ELL_FISHING_SPECIES`.
- Building these needs item metadata and action rules.
- Pass 2 shows quantities and fish metadata (D4), with no invented actions.

**Characters:**
- Relationship and affection values.
- Today the hub hearts are static, and there are 4 hard-coded profiles.
- Building this needs a relationship system.
- Pass 2 hides the hearts (D-D2).

**Collectibles:**
- Paw Prints, Dream Fragments and Mystic Relics content.
- Today only plushies and picture frames have storage.
- Building them needs content, storage and totals (D-D1).
- Pass 2 shows them as "coming later" or hides them (D-D1).

**Travel from the journal:**
- Today travel is free-roam only.
- Pass 2 leaves it out: the map is for information only (D8), with no teleporting.

**Playtime and chapter progress:**
- Today only per-slot playtime exists in persistent data.
- Building it needs save metadata (D-B4).
- Pass 2 shows it where D-B4 records it.

**Mini Tsuki hint:**
- Today only the free-roam tutorial state exists.
- Building more needs hint content per situation.
- Pass 2 shows it only when the tutorial has a step (D-D4).

## Controller and touch

Found in Phase C, Stage 5. None was started.

- **Letters with accents on the on-screen keyboard** (bug #101). Someone with a controller alone can't type "Zoë". It needs a second page of letters.
- **The quick menu for touch screens** (bug #102) has the old look. A computer never shows it. It belongs to a layout for phones and tablets, which doesn't exist.

## Dialogue

| Feature on the board | What exists today | What building it needs | Pass 2 handles it as |
|---|---|---|---|
| History screen | History is recorded (`config.history_length = 250`), but the screen says "History is disabled" | A styled History screen (D-B2) | D-B2 |

## Inventory

**Items that don't fit in the bag go to storage** (decision D, approved on 2026-12-23 for a separate implementation; not started).

- Today, what the story gives to a full bag is lost, and the game says so. So far that can only happen with the uniform on Day 1. The fishing game
  already keeps what doesn't fit and hands it over later.
- The messages about new slots (`inventory_core.rpy:136-153`, bug #103) are English only. Nothing calls them yet; they belong to this work.
- Building it needs a storage that is saved with the game, a way to take items out, a message to the player, and old saves that still load.
