# Open before a public release

B3.2.1 is approved as a development milestone (tag `ui-pass2-phase-B3.2.1`), **not for public release**. Each entry stays open until it has
been resolved by itself. An approval of a phase closes none of them. When one closes, write down the date, who decided or tested it, and the commit.

The fixes of the serious bugs (tag `ui-pass2-serious-bugs`) were approved as a development milestone on 23 December 2026. That closed R2 to R5 and nothing
else: the manual tests and the reviews of the translations stay open.

The music room's panel (R7) was approved the same day. The owner also decided to finish the interface first (Phase C, finished on
30 December 2026): R1, R6, R8, M1 to M5 and the storage for a full bag were **set aside until then and stay open**.

## Blockers

| | What | Waits for | State |
|---|---|---|---|
| R1 | **Water Lemon**: no confirmed right to ship the font ([FONT_LICENCES](FONT_LICENCES.md)) | owner: permission, replacement or removal | OPEN |
| R2 | **#3, #73**: codes erased unlocks without asking; unreadable data was overwritten | nothing | **CLOSED** 2026-12-23, approved by the owner; fixed in `4a4b88f`, `96313e7`, `013079e` |
| R3 | **#4, #74**: the developer panel for DLC was open to players | nothing | **CLOSED** 2026-12-23, approved by the owner; fixed in `7fc7a3c` |
| R4 | **#67**: `STARFALL` crashed the game | nothing | **CLOSED** 2026-12-23, approved by the owner; fixed in `96313e7` |
| R5 | **#2**: a bigger bag lost items | nothing | **CLOSED** 2026-12-23, approved by the owner; fixed in `380d373` |
| R6 | **#6**: Starlit Paws is unfinished on purpose and says "Coming soon". It launches with the first public test | [its own list](STARLIT_PAWS.md) | OPEN for the first public test; tracked in its own list (owner, 2026-12-23) |
| R7 | **#12**: a developer panel, "LAYOUT SELECT", showed in the music room | nothing | **CLOSED** 2026-12-23, approved by the owner and verified; fixed in `76de749` |
| R8 | **Contributor roles** under "More contributors" (MAMA, PAPA, END, STINGER and others) | owner: confirmation. Nothing is renamed before | OPEN |
| R9 | **#77**: Tsuki's picture in the character details shows the "Koikatsu" logo. Found while planning Phase C | owner: whether pictures made with that program may be published | OPEN. The logo is no longer shown anywhere (Stage 2); the picture, `game/characters/Family/MC Family/Tsuki Kuzunoha.png`, and the question to the owner remain |

## Manual tests

None of these has been done by a person yet. Seven more, from Phase C, are at the end of the [list](MANUAL_TESTS.md). Automated runs don't replace them.

| | List | Open |
|---|---|---|
| M1 | [Settings](MANUAL_TESTS.md#m1-settings) | 32 of 32 |
| M2 | [Dialogue and choices](MANUAL_TESTS.md#m2-dialogue-and-choices) | 16 of 16 |
| M3 | [History, name, credits, saves](MANUAL_TESTS.md#m3-history-name-credits-saves) | 15 of 15 |
| M4 | [752 texts](TRANSLATIONS_TO_REVIEW.md), by a native speaker: German, French, Spanish, Brazilian Portuguese | 4 of 4 languages |
| M5 | [Serious bugs](MANUAL_TESTS.md#m5-unlocks-dlc-controller) | 4 of 4 |

## Approved for later

- Items that don't fit in the bag go to storage (decision D), as a separate piece of work. Not started; see [the backlog](FEATURE_BACKLOG.md#inventory).

## Decision that blocks nothing

- Should the setting that turns confirmation prompts off come back?

Every other known fault is in the [bug register](BUG_REGISTER.md).
