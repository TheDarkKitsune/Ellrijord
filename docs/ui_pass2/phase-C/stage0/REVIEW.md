# Stage 0: the finished screens follow your designs

23 December 2026. Branch `ui/pass2`, local. Nothing pushed, nothing merged, no tag moved. **Approved by the owner as a development milestone on 2026-12-23**
(tag `ui-pass2-phase-C-stage0`), not for public release.

All 17 screens and states with a design are done: the 16 supplied ones and character selection (option 4).

![Your designs beside the game](overview.jpg)

## Pictures

Each sheet has your design and the screen now at the top, then before and now in four looks: normal text, maximum text (150 % size and 150 % line
spacing), high contrast, and both together.

| Prompts | Settings and History | Dialogue |
|---|---|---|
| [Pause menu](pause-menu.jpg) | [Settings from the story](settings-from-story.jpg) | [Classic dialogue](classic-dialogue.jpg) |
| [Quit](quit-confirmation.jpg) | [Large text and high contrast](large-text-high-contrast.jpg) | [Classic choices](classic-choices.jpg) |
| [Reset settings](reset-confirmation.jpg) | [Change a button: waiting](remap-waiting.jpg) | [KOMIC dialogue](komic-dialogue.jpg) |
| [Notification](notification.jpg) | [Change a button: confirm](remap-confirm.jpg) | [KOMIC choices](komic-choices.jpg) |
| **[Character selection](character-selection.jpg)** | [History](history.jpg) | [Player's character](protagonist-dialogue.jpg) |
| | | [Narration](narration.jpg) |
| | | [Ellrijord choices](ellrijord-choices.jpg) |

Without a design of their own, so you can see that they match: [another character speaking](ellrijord-dialogue.jpg), [Kaito](character-selection-kaito.jpg),
[Classic narration](classic-narration.jpg), [the longest KOMIC line](komic-long.jpg), [a button that is already used](remap-taken.jpg),
[returning to the main menu](main-menu-confirmation.jpg), [plain notification](notification-plain.jpg), [warning](notification-warning.jpg).

In the "before" pictures of the pause menu and the prompts, the quick menu shows behind them. That comes from how those pictures were taken.

## Where the game differs from a design

| Where | Difference | Why |
|---|---|---|
| Everywhere | Lora instead of the finer serif | Your decision |
| Change a button | Focus starts on Cancel; "Confirm binding" keeps the emphasis | A second press by accident changes nothing (decision 5) |
| Change a button | "Choose another" stays, below the two buttons | It exists today; the design leaves it out |
| Settings | The styles are listed Ellrijord, Classic, KOMIC, and the opacity slider works for Ellrijord too | Ellrijord is the default style; its opacity has been adjustable since B3 |
| Quit from the main menu | No sentence about unsaved progress | Nothing can be lost there (decision 6) |
| Reset settings | Says "Controls (controller buttons too)" | It resets them; the design doesn't say so |
| Notification | Text is at least 20 px | Readable on a small screen; the card keeps the compact shape |
| Quick menus | Ten different signs | The designs repeat placeholder signs |
| Names | Characters keep their own colours from the script, so Tsuki is lavender, not pink | Your existing identities. A colour is adjusted only as far as it needs to be read |
| Ellrijord | The round portrait stays | It is part of the approved style |
| KOMIC | The dark fade starts a little higher | Names stay readable over a bright scene |
| Classic and KOMIC | Names, and Classic's choices, in capitals | As drawn in your designs. The plan's text said "normal case"; the design decided |
| Character selection | "Leave it empty to be called Akari." stays | It explains what the game does |
| Character selection | Back asks before it returns to the main menu | The new game has already started |
| Large text | Boxes grow, and subtitles or decorations make room | Nothing is cut off at 150 % |

## Kept as it was

Every button, shortcut, controller action, page and warning of the old screens is still there. Long lines still turn their pages, long choice lists still
scroll. Reduce motion turns off the new movement of the characters and the scene. No save, setting, unlock or story value has a new meaning. No story text,
collectible, requirement, achievement or credit was changed.

Settings has one text less: the caption under the live preview, which the design doesn't have. The preview shows the real window of the chosen style.

## Recorded for later stages, nothing built yet

- DLC library: option 2, with real availability. "Play" for Summer Festival, "Coming soon" for the other three. No replacement for missing artwork.
- Secrets Vault: option 1, with real states. Codes that haven't been redeemed aren't shown.
- Collectible requirements stay as they are. The hub counts to 15, two quests ask for 25; totals and players' progress are checked before the Player Hub.
- No medal tiers. The place stays empty until you name them.

The remaining concepts are in [../concepts](../concepts/) ([overview](../concepts-overview.jpg)). All 20 decisions: [../PLAN.md](../PLAN.md#4-decisions).

## Tests

Every suite was run in full. After the last change (long prompts get a wider panel at large text), the suites and parts that show prompts were
run again; dialogue, Day 2 and the fishing rules were not, because that change doesn't touch them. The real player files, 91 of them, were the same byte for byte after every run.

| What | Result |
|---|---|
| Player data protection (`test_isolation.py`) | 40 of 40 |
| Settings (`test_ui_b2.py`) | 401 of 401 |
| Dialogue, choices, quick menus in the three styles (`test_ui_b3.py`) | 310 of 310 |
| History, character selection, credits, saves, five languages (`test_ui_b3b.py`) | 363 of 363 |
| Saves and players of six earlier versions (`test_ui_compat.py`) | 319 of 319 |
| Serious bugs and the music room's panel (`test_serious_bugs.py`) | 308 of 308 |
| Main menu, prompts, pause menu (`test_ui_b1.py`); the kit and lint (`test_ui_pass2.py`); typed name (`test_mc_profile.py`) | all passed, no new lint warning |
| Day 2 on both routes, PC, Memory, fishing, image borders | all passed |
| Contrast ([CONTRAST.md](CONTRAST.md)) | 84 of 84 pairs; lowest for text 4.90:1, needed 4.5:1 |

Found by these tests and fixed: very long names and lines ran under KOMIC's quick menu; the message about a damaged unlock file was taller than the
screen in German at maximum text.

Changed in the tests, because the design changed what is right: where the focus starts when a button is confirmed, that Settings has its way back twice,
Classic's two additional quick buttons, the sizes of choices, and the places the contrast tool measures. The auto-forward check now asks that the last
page stays as long as the others; before, it asked for a fixed 0.6 seconds.

The game was opened by hand during one run. The tests stopped as they should and were repeated after it was closed.

## Open

- A person still has to try these screens with a real controller and look at them on their own display. This joins the open manual tests M1 to M3.
- [27 new or changed texts](TRANSLATIONS_TO_REVIEW.md) in four languages join the open translation review (M4).
- All release blockers stay open.
