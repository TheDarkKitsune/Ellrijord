# Open before a public release

B3.2.1 is approved as a development milestone (tag `ui-pass2-phase-B3.2.1`), **not for public release**. Each entry stays open until it has
been resolved by itself. An approval of a phase closes none of them. When one closes, write down the date, who decided or tested it, and the commit.

The fixes of the serious bugs (tag `ui-pass2-serious-bugs`) were approved as a development milestone on 23 December 2026. That closed R2 to R5 and nothing
else: the manual tests and the reviews of the translations stay open.

The music room's panel (R7) was approved the same day. The owner also decided to finish the interface first (Phase C,
[plan](phase-C/PLAN.md)): R1, R6, R8, M1 to M5 and the storage for a full bag are **set aside until then and stay open**.

## Blockers

| | What | Waits for | State |
|---|---|---|---|
| R1 | **Water Lemon**: no confirmed right to ship the font ([FONT_LICENCES](phase-B3-2-1/FONT_LICENCES.md)) | owner: permission, replacement or removal | OPEN |
| R2 | **#3, #73**: codes erased unlocks without asking; unreadable data was overwritten | nothing | **CLOSED** 2026-12-23, approved by the owner; fixed in `4a4b88f`, `96313e7`, `013079e` |
| R3 | **#4, #74**: the developer panel for DLC was open to players | nothing | **CLOSED** 2026-12-23, approved by the owner; fixed in `7fc7a3c` |
| R4 | **#67**: `STARFALL` crashed the game | nothing | **CLOSED** 2026-12-23, approved by the owner; fixed in `96313e7` |
| R5 | **#2**: a bigger bag lost items | nothing | **CLOSED** 2026-12-23, approved by the owner; fixed in `380d373` |
| R6 | **#6**: Starlit Paws is unfinished on purpose and says "Coming soon". It launches with the first public test | [its own list](STARLIT_PAWS.md) | OPEN for the first public test; tracked in its own list (owner, 2026-12-23) |
| R7 | **#12**: a developer panel, "LAYOUT SELECT", showed in the music room ([details](MUSIC_ROOM_PANEL.md)) | nothing | **CLOSED** 2026-12-23, approved by the owner and verified; fixed in `76de749` |
| R8 | **Contributor roles** under "More contributors" (MAMA, PAPA, END, STINGER and others) | owner: confirmation. Nothing is renamed before | OPEN |
| R9 | **#77**: Tsuki's picture in the character details shows the "Koikatsu" logo. Found while planning Phase C | step C8 for the logo; owner: whether pictures made with that program may be published | OPEN. The logo is no longer shown anywhere (Stage 2); the picture file and the question to the owner remain |

## Manual tests

None of these has been done by a person yet. Automated runs don't replace them.

| | List | Open |
|---|---|---|
| M1 | [Settings](phase-B2.1/HUMAN_TESTS.md) | 32 of 32 |
| M2 | [Dialogue and choices](phase-B3/HUMAN_TESTS.md) | 16 of 16 |
| M3 | [History, name, credits, saves](phase-B3-2-1/HUMAN_TESTS.md) (replaces the list in `phase-B3-2`) | 15 of 15 |
| M4 | [New texts](phase-B3-2-1/TRANSLATIONS_TO_REVIEW.md) [27 more from Phase C, Stage 0](phase-C/stage0/TRANSLATIONS_TO_REVIEW.md) , [135 from Stage 1](phase-C/stage1/TRANSLATIONS_TO_REVIEW.md), [67 from Stage 2](phase-C/stage2/TRANSLATIONS_TO_REVIEW.md) , [118 from Stage 3](phase-C/stage3/TRANSLATIONS_TO_REVIEW.md), [173 from Stage 4](phase-C/stage4/TRANSLATIONS_TO_REVIEW.md) and [105 from Stage 5](phase-C/stage5/TRANSLATIONS_TO_REVIEW.md), by a native speaker: German, French, Spanish, Brazilian Portuguese | 4 of 4 |
| M5 | [Serious bugs](serious-bugs/HUMAN_TESTS.md), with six more texts in four languages | 4 of 4 |

## Approved for later

- Items that don't fit in the bag go to storage (decision D), as a separate piece of work. Not started; see [the backlog](FEATURE_BACKLOG.md#inventory).

## Decision that blocks nothing

- Should the setting that turns confirmation prompts off come back?

Every other known fault is in the [bug register](BUG_REGISTER.md).
