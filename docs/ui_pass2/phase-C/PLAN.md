# Phase C: the rest of the interface. Plan for approval

23 December 2026. Branch `ui/pass2`, local. **Nothing in the game has changed for this plan.** Work starts after the owner's approval.

- Every screen, with its state today: [SCREENS.md](SCREENS.md)
- New concepts for the screens the 32 approved boards don't cover: [concepts/](concepts/), overview below
- Pictures of today: `before-*.jpg` here (normal and largest text); all 156 full-size pictures are in `output/ui-pass2/phase-C/before`

This plan joins the old phases C (News and Extras), D (journal) and E (final pass) and adds what they left out: free roam, map, PC, minigames,
Day 1, popups and the controller screens. C1 to C7 keep their numbers, so earlier notes such as "C5, music room" stay right.

## 1. What the review found

- **36 screens or groups of screens that players can reach still have the old look.** 14 are covered by approved boards; 22 had no design and have a
  concept now.
- **Large text:** at 150 % text and line spacing, text overlaps or buttons leave their box on almost all of them.
- **High contrast:** the game's setting changes nothing on them. Compared picture by picture. Only the redesigned screens follow it.
- **Languages:** free roam, PC, minigames, Player Hub, music room and popups are only in English, about 230 texts.
- **Fishing can only be steered with the mouse.**
- **Another game's logo is visible:** Tsuki's picture in the character details says "Koikatsu".
- **7 of the 12 places have no background** (all five school places, town centre, riverside park); the town map stands in. That is content, not interface.

## 2. Order of work

Each step is one or more small commits that start and run. Work stops for a review after each of the five stages.

| Step | Screens | Design |
|---|---|---|
| **C0 Shared parts** | Nothing visible. Status card, action bar, person and place buttons, popup, two-page book, picture viewer, PC window; key caps that turn into controller buttons; high-contrast versions | kit |
| **Stage 1: News and Extras** | | |
| C1 News | News, article, roadmap | board `news`; concepts `news_article`, `news_roadmap` |
| C2 Extras | The hub | board `extras` |
| C3 Gallery | Overview, four categories, picture view | board `gallery`; concept `gallery_picture` |
| C4 Achievements | List and the popup when one is earned | board `awards`; concept `popup_quest` (top left) |
| C5 Music room | Player layout, all sizes (#75) | board `music` |
| C6 Bonus stories | List with "Coming soon" | board `bonus` |
| C7 Secret codes | Entry and answer | concept `secret_codes` |
| **Stage 2: Player Hub** | | |
| C8 Player Hub | Overview, Quests, Inventory, Collectibles (five displays), Characters with details, Achievements, Map | boards `hub`, `hub_*` |
| **Stage 3: The world** | | |
| C9 Free roam | Room, people, tutorial, town map, wait, help | concepts `room_*`, `town_map`, `wait`, `help` |
| C10 Day 1 and popups | Bedroom, quest/route/plushie popup, secret found | concepts `day1_room`, `popup_*` |
| C11 PC | Desktop, five windows, taskbar | concept `pc` |
| **Stage 4: Minigames** | | |
| C12 Games and Memory | Game list, setup, board, instructions, restart | concepts `games`, `memory_*` |
| C13 Fishing | Setup, lesson, play with pause/help/exit, result, journal; #27, #28 | concepts `fishing_*` |
| **Stage 5: Controller, start, whole game** | | |
| C14 Controller and start | Disconnected/reconnected, on-screen keyboard, calibration, "press any button" | concepts `controller_*`, `press_any_key` |
| C15 Whole game | Every screen again in all looks and languages, all old saves, #10, #21, #22, report | |

Stage 1 comes first because it is self-contained and touches no save. The Player Hub follows because free roam opens it. The minigames come after
the PC they are opened from.

## 3. When a step is done

- [ ] It fits at 150 % text with 150 % line spacing, also in German and French, at 1920×1080 and 1280×720.
- [ ] High contrast works, measured with `tools/check_ui_contrast.py`. Nothing is told by colour alone.
- [ ] Every action works by mouse, by keyboard and by controller events, including scrolled lists and going back. Focus is always visible.
- [ ] Every function of the old screen is there. Names, hand-offs and labels that saves and other files use are the same.
- [ ] No save, setting, unlock or story value has a new meaning. Saves from all six earlier versions load.
- [ ] Before-and-after pictures: normal, largest text, high contrast.
- [ ] Tests: the step's own, those of every screen it touches, isolation. The complete set before each review stop. No new lint warning.
- [ ] The real player files are the same byte for byte after every run. Tests start the game only through `tools/engine.py`.

Automated runs send controller events; a real controller in a person's hands stays a manual test.

## 4. Decisions

The recommendations apply if the plan is approved as it is.

| | Question | Recommendation |
|---|---|---|
| 1 | **News texts** are still placeholders, and News announces a "Version 1.0 release" | Players see "No news yet" and the roadmap until the owner sends real texts. Optional date and category, shown only when filled in; an unread mark saved in one new value |
| 2 | **Extras** on the board shows pages the game doesn't have | Leave the World Codex out (there is no lore text); Secret codes takes its place. Collections and Characters as read-only pages. No Minigames there, because the games belong to a story in progress |
| 3 | **25 of 30 achievements** are samples or placeholders, and Platinum needs all of them | Players see only the 5 real ones; all definitions and IDs stay. No bronze/silver/gold. Platinum can't be earned until the owner decides what it needs |
| 4 | **Collectible totals** disagree: 15 in the hub, 25 in quests and the achievement; 1 plushie and 1 frame exist | **The owner names the numbers before C8.** Until then "1 found", without a total. The three sets without content say "Coming later" |
| 5 | **Characters:** fixed hearts that mean nothing; the "Koikatsu" picture | Hide the hearts. Use the game's own portraits instead of the pictures with the logo |
| 6 | **Quest pins, steps, tips** on the boards | Leave out; the game has no such data. Mini Tsuki's tip appears only during the tutorial |
| 7 | **"Player journal" or "Player Hub"?** The board says the first, the tutorial and a quest the second | Keep "Player Hub"; the PC and the lake already have a "Journal" each |
| 8 | **English-only screens** | Translate buttons, labels and instructions with each step; new texts join the open translation review (M4). Story, quests, places, fish and character texts stay as they are |
| 9 | **Fishing without a mouse** | Up and down on keyboard and controller move the hook; the rules and scores don't change |
| 10 | **PC:** cream windows instead of dark purple | As in the concept. Wallpapers, windows, dragging and saved choices stay |
| 11 | **Music room layouts** | Players get the board's design. All five old layouts stay in developer builds; decide on them at the Stage 1 review |
| 12 | **Old screens nobody can open** | Keep them until C15, then propose a list for removal |

## 5. Set aside until the interface is complete

Decided by the owner on 23 December 2026. All stay **open** in [RELEASE_BLOCKERS.md](../RELEASE_BLOCKERS.md): Water Lemon (R1), contributor roles
(R8), manual tests and translation reviews (M1 to M5), Starlit Paws (R6, "Coming soon", nothing touched), storage for a full bag.

Not part of this phase: story text, collectible places, backgrounds for the seven places, layouts for phones, the intro videos.

## 6. Concepts

They are drawings made from the kit's frames, icons and fonts and the game's own art, by [build_concepts.py](concepts/build_concepts.py).
Scores and times in them are examples. The real screens follow the game's data.

![Concepts](concepts-overview.jpg)

Shown at 150 % text: `room_friends`, `town_map`, `popup_quest`, `memory_setup`. In high contrast: `room_friends`.
