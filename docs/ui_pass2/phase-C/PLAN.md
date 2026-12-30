# Phase C: the rest of the interface. Plan

23 December 2026. Branch `ui/pass2`, local. **Stage 0 is approved as a development milestone** ([stage0/REVIEW.md](stage0/REVIEW.md),
tag `ui-pass2-phase-C-stage0`). **Stage 1, News and Extras, is approved as a development milestone** (2026-12-25, [stage1/REVIEW.md](stage1/REVIEW.md), tag `ui-pass2-phase-C-stage1`). **Stage 2, the Player Hub, is approved as a development milestone** (2026-12-29, [stage2/REVIEW.md](stage2/REVIEW.md), tag `ui-pass2-phase-C-stage2`). **Stage 3, free roam, map, Day 1, popups and PC, is approved as a development milestone** (2026-12-29, [stage3/REVIEW.md](stage3/REVIEW.md), tag `ui-pass2-phase-C-stage3`). **Stage 4, the minigames, is approved as a development milestone** (2026-12-30, [stage4/REVIEW.md](stage4/REVIEW.md), tag `ui-pass2-phase-C-stage4`). **Stage 5, controller, start and the review of the whole game, is finished and waits for the owner's final UI review** (2026-12-30, [stage5/REVIEW.md](stage5/REVIEW.md)).

The owner's designs come first: the supplied designs in [supplied/](supplied/), then the 32 boards, then my concepts where neither covers a screen.
The comparison: [DESIGN_COMPARISON.md](DESIGN_COMPARISON.md).

- Every screen, with its state today: [SCREENS.md](SCREENS.md)
- Concepts for the screens the owner's designs don't cover, or only in part: [concepts/](concepts/), overview below
- Pictures of today: `before-*.jpg` here (normal and largest text); all 156 full-size pictures are in `output/ui-pass2/phase-C/before`

This plan joins the old phases C (News and Extras), D (journal) and E (final pass) and adds what they left out: free roam, map, PC, minigames,
Day 1, popups and the controller screens. C1 to C7 keep their numbers, so earlier notes such as "C5, music room" stay right.

## 1. What the review found

- **39 screens or groups of screens that players can reach still have the old look.** For 14 the owner's designs are complete, for 13 they fit in part, for
  12 there is none.
- **16 finished screens or states have a newer design** and are brought in line with it first.
- **Large text:** at 150 % text and line spacing, text overlaps or buttons leave their box on almost all of them.
- **High contrast:** the game's setting changes nothing on them. Compared picture by picture. Only the redesigned screens follow it.
- **Languages:** free roam, PC, minigames, Player Hub, music room and popups are only in English, about 230 texts.
- **Fishing can only be steered with the mouse.**
- **Another game's logo is visible:** Tsuki's picture in the character details says "Koikatsu".
- **7 of the 12 places have no background** (all five school places, town centre, riverside park); the town map stands in. That is content, not interface.

## 2. Order of work

Each step is one or more small commits that start and run. Work stops for a review after each of the six stages.

| Step | Screens | Design |
|---|---|---|
| **Stage 0: finished screens follow the new designs** | | |
| B4.1 Prompts and notifications | Shared prompt, focus ring in gold and rose, observatory backdrop; pause, quit, reset, notification | `pause-menu`, `quit-confirmation`, `reset-confirmation`, `notification` |
| B4.2 Settings and History | Settings from the story, changing a button, large text and high contrast; History | `settings-from-story`, `remap-*`, `large-text-high-contrast`, `history` |
| B4.3 Dialogue | Classic, KOMIC, Ellrijord, protagonist, narration, quick menus | `classic-*`, `komic-*`, `ellrijord-choices`, `protagonist-dialogue`, `narration` |
| B4.4 Character selection | Large character, sliding change between the two, light and depth effects that Reduce motion turns off | `character-selection` |
| **C0 Shared parts** | Nothing visible. Status card, action bar, person and place buttons, popup, two-page book, picture viewer, PC window; key caps that turn into controller buttons; high-contrast versions | kit |
| **Stage 1: News and Extras** | | |
| C1 News | News with the article beside the list, roadmap | board `news`; concept `news_roadmap` |
| C2 Extras | The hub | board `extras` |
| C3 Gallery | Overview, four categories, picture view | board `gallery`; concept `gallery_picture` |
| C4 Achievements | List and the popup when one is earned | board `awards`; `notification`, concept `popup_quest` (top left) |
| C5 Music room | Player layout, all sizes (#75) | board `music` |
| C6 DLC library | Chosen story large, list beside it, "Coming soon" | approved option 2, `dlc-library` (replaces board `bonus`) |
| C7 Secrets Vault | Entry, answer, known codes | approved option 1, `secrets-vault` |
| **Stage 2: Player Hub** | | |
| C8 Player Hub | Overview, Quests, Inventory, Collectibles (five displays), Characters with details, Achievements, Map | boards `hub`, `hub_*` |
| **Stage 3: The world** | | |
| C9 Free roam | Room, people, tutorial, town map, wait, help | concepts `room_*`, `town_map`, `wait`, `help` |
| C10 Day 1 and popups | Bedroom, quest/route/plushie popup, secret found | concepts `day1_room`, `popup_*` |
| C11 PC | Desktop, five windows, taskbar | design `pc-desktop-1-icons-taskbar`; concept `pc` for the windows |
| **Stage 4: Minigames** | | |
| C12 Games and Memory | Game list, setup, board, instructions, restart | board `games`; concepts `memory_*` |
| C13 Fishing | Setup, lesson, play with pause/help/exit, result, journal; #27, #28 | concepts `fishing_*` |
| **Stage 5: Controller, start, whole game** | | |
| C14 Controller and start | Disconnected/reconnected, on-screen keyboard, calibration, "press any button" | concepts `controller_*`, `press_any_key` |
| C15 Whole game | Every screen again in all looks and languages, all old saves, #10, #21, #22, report | |

Stage 0 comes first because every later screen uses its prompt, focus ring and notification. Stage 1 is self-contained and touches no save. The Player Hub follows because free roam opens it. The minigames come after
the PC they are opened from.

## 3. When a step is done

Checked for every stage, and again for the whole game in Stage 5 (2026-12-30). What only a person can judge stays open as M1 to M5.

- [x] It fits at 150 % text with 150 % line spacing, also in German and French, at 1920×1080 and 1280×720.
- [x] It matches its supplied design in layout, order and emphasis. A difference is named in the report with its reason.
- [x] High contrast works, measured with `tools/check_ui_contrast.py`. Nothing is told by colour alone.
- [x] Every action works by mouse, by keyboard and by controller events, including scrolled lists and going back. Focus is always visible.
- [x] Every function of the old screen is there. Names, hand-offs and labels that saves and other files use are the same.
- [x] No save, setting, unlock or story value has a new meaning. Saves from all six earlier versions load.
- [x] Before-and-after pictures: normal, largest text, high contrast.
- [x] Tests: the step's own, those of every screen it touches, isolation. The complete set before each review stop. No new lint warning.
- [x] The real player files are the same byte for byte after every run. Tests start the game only through `tools/engine.py`.

Automated runs send controller events; a real controller in a person's hands stays a manual test.

## 4. Decisions

**The owner approved the order of work on 2026-12-23** and started Stage 0. Where each decision stands:

| Answer | Decisions |
|---|---|
| **Decided** | 1 (Lora) and 2 (Classic, KOMIC and Ellrijord keep identities of their own; done in Stage 0 after the designs, which do show names and Classic's choices in capitals). 3: the Secrets Vault follows option 1, with accurate states. 4: the DLC library follows option 2, with accurate availability and no replacement artwork. Character selection follows option 4 |
| **On hold** | 12: **collectible requirements stay as they are** until the owner has chosen. The totals and the existing progress have been verified: [stage2/COLLECTIBLES.md](stage2/COLLECTIBLES.md) |
| **Limited** | 11: no medal tiers are made up. The place for medals stays empty until the owner names them |
| **Done in Stage 0, approved** | 5, 6 |
| **Approved on 2026-12-23, done in Stage 1** | 3, 4, 8, 9, 10, 19; 16 for the pages of Stage 1 (it applies to every stage) |
| **Approved on 2026-12-25, done in Stage 2** | 7, 13, 14, 15 |
| **Approved on 2026-12-29, done** | 12: 15 per set |
| **Decided on 2026-12-29, done in Stage 3** | 18: cream windows, desktop layout 1 |
| **Approved on 2026-12-29, done in Stage 4** | 17: fishing with the keyboard and a controller |
| **Waits for the owner** | 20: the list of old screens is ready ([stage5/OLD_SCREENS.md](stage5/OLD_SCREENS.md)); nothing has been removed |

The recommendations below are proposals until then. The concepts in [concepts/](concepts/) stay available for review before their stages.

| | Question | Recommendation |
|---|---|---|
| | **New, from the supplied designs** | |
| 1 | **Heading font:** the 16 new designs use another serif than the approved ones | Keep Lora everywhere |
| 2 | **Classic and KOMIC** lose their decorative capitals in the designs. That changes the look for players who chose them | Follow the designs: Lora in Classic, Nunito in KOMIC. Names in both, and Classic's choices, are in capitals there, everything else in normal case |
| 3 | **Secrets Vault** lists the codes before they are redeemed | Show the name and reward of a code only once it has been redeemed, others as "Not discovered yet". Leave `VOIDMODE` out while it does nothing **Approved** (option 1) |
| 4 | **DLC library** says "Not owned"; its art is a placeholder | Keep today's rules: "Play" for Summer Festival, "Coming soon" for the rest. Starlit Paws with its own picture, a plain kit frame for the others **until the owner sends art** |
| 5 | **Confirming a new button:** the design puts the focus on "Confirm binding" | Highlight it as in the design, but start on Cancel. "Choose another" and the warnings stay |
| 6 | **Quit** from the main menu, where nothing can be lost | The design in the story; in the main menu the same prompt without that sentence, over today's picture |
| 7 | **Map page of the Player Hub:** the plan of the house shows rooms nobody can visit | House plan at home with only the real rooms marked, town map elsewhere. For information only, no travel |
| | **From the first plan** | |
| 8 | **News texts** are still placeholders, and News announces a "Version 1.0 release" | Players see "No news yet" and the roadmap until the owner sends real texts. Optional date and category, shown only when filled in; an unread mark saved in one new value **Approved** |
| 9 | **Extras:** World codex and Minigames are on the board but have no content there | Leave the codex out until the owner has texts; the Secrets Vault takes its place. Collections and Characters as read-only pages. No Minigames there, because the games belong to a story in progress **Approved.** The World codex goes to the [backlog](../FEATURE_BACKLOG.md) |
| 10 | **25 of 30 achievements** are samples or placeholders, and Platinum needs all of them | Players see only the 5 real ones; all definitions and IDs stay. Platinum can't be earned until the owner decides what it needs **Approved.** Platinum is not shown as something to earn until its requirements are decided |
| 11 | **Medals** on the board | Build them once **the owner names bronze, silver or gold for each real achievement**. Until then the overall progress stands there |
| 12 | **Collectible totals:** every design and the hub say 15 per set; two quests and one achievement say 25 | 15. That changes the goal of the two quests and the achievement, so **it needs the owner's yes before C8**. The three sets without content say "Coming later" **Approved on 2026-12-29: 15 per set.** Done: [stage2/COLLECTIBLES.md](stage2/COLLECTIBLES.md) |
| 13 | **Characters:** fixed hearts that mean nothing; the "Koikatsu" picture | Hide the hearts, as the boards do. Use the game's own portraits |
| 14 | **Quest pins and steps** on the boards | Leave out; the game has no such data. Mini Tsuki's tip appears only during the tutorial |
| 15 | **"Player journal" or "Player Hub"?** The boards say the first; the game's texts and the older designs the second | Keep "Player Hub"; the PC and the lake already have a "Journal" each |
| 16 | **English-only screens** | Translate buttons, labels and instructions with each step; new texts join the open translation review (M4). Story, quests, places, fish and character texts stay as they are **Approved.** Story dialogue is not changed |
| 17 | **Fishing without a mouse** | Up and down on keyboard and controller move the hook; the rules and scores don't change **Approved on 2026-12-29** |
| 18 | **PC:** cream windows instead of dark purple | As in the concept. Wallpapers, windows, dragging and saved choices stay **Decided on 2026-12-29:** of the four desktop designs, layout 1 (icons on the left, cream taskbar) |
| 19 | **Music room layouts** | Players get the board's design. All five old layouts stay in developer builds; decide on them at the Stage 1 review **Approved** |
| 20 | **Old screens nobody can open** | Keep them until C15, then propose a list for removal |

## 5. Set aside until the interface is complete

Decided by the owner on 23 December 2026. All stay **open** in [RELEASE_BLOCKERS.md](../RELEASE_BLOCKERS.md): Water Lemon (R1), contributor roles
(R8), manual tests and translation reviews (M1 to M5), Starlit Paws (R6, "Coming soon", nothing touched), storage for a full bag.

Not part of this phase: story text, collectible places, backgrounds for the seven places, layouts for phones, the intro videos.

## 6. My concepts

Only for screens without a supplied design, or with one that fits in part. Three were withdrawn, eight redrawn after the comparison.

They are drawings made from the kit's frames, icons and fonts and the game's own art, by [build_concepts.py](concepts/build_concepts.py).
Scores and times in them are examples. The real screens follow the game's data.

![Concepts](concepts-overview.jpg)

Shown at 150 % text: `room_friends`, `town_map`, `popup_quest`, `memory_setup`. In high contrast: `room_friends`.
