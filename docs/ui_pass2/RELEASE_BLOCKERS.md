# Open before a public release

B3.2.1 is approved as a development milestone (tag `ui-pass2-phase-B3.2.1`), **not for public release**. Each entry stays open until it has
been resolved by itself. An approval of a phase closes none of them. When one closes, write down the date, who decided or tested it, and the commit.

## Blockers

| | What | Waits for | State |
|---|---|---|---|
| R1 | **Water Lemon**: no confirmed right to ship the font ([FONT_LICENCES](phase-B3-2-1/FONT_LICENCES.md)) | owner: permission, replacement or removal | OPEN |
| R2 | **#3, #73**: codes erase unlocks without asking; unreadable data is overwritten ([plan](serious-bugs/PLAN.md), step 1) | approval | OPEN |
| R3 | **#4, #74**: the developer panel for DLC is open to players (step 2) | approval | OPEN |
| R4 | **#67**: `STARFALL` crashes the game (step 3) | approval | OPEN |
| R5 | **#2**: a bigger bag loses items (step 4). Can't happen in today's story | approval | OPEN |
| R6 | **#6**: Starlit Paws has no backgrounds, two missing sounds and an epilogue nobody can reach (step 5) | owner: content | OPEN |
| R7 | **#12**: a developer panel, "LAYOUT SELECT", shows in the music room | its planned phase (C5), or earlier if you want | OPEN |
| R8 | **Contributor roles** under "More contributors" (MAMA, PAPA, END, STINGER and others) | owner: confirmation. Nothing is renamed before | OPEN |

## Manual tests

None of these has been done by a person yet. Automated runs don't replace them.

| | List | Open |
|---|---|---|
| M1 | [Settings](phase-B2.1/HUMAN_TESTS.md) | 32 of 32 |
| M2 | [Dialogue and choices](phase-B3/HUMAN_TESTS.md) | 16 of 16 |
| M3 | [History, name, credits, saves](phase-B3-2-1/HUMAN_TESTS.md) (replaces the list in `phase-B3-2`) | 15 of 15 |
| M4 | [New texts](phase-B3-2-1/TRANSLATIONS_TO_REVIEW.md), by a native speaker: German, French, Spanish, Brazilian Portuguese | 4 of 4 |

## Decision that blocks nothing

- Should the setting that turns confirmation prompts off come back?

Every other known fault is in the [bug register](BUG_REGISTER.md).
