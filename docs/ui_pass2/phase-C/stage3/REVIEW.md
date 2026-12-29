# Stage 3: free roam, map, Day 1, popups and PC

29 December 2026. Branch `ui/pass2`, local. Nothing pushed, nothing merged, no tag moved.

Everything the player uses while walking through the world has the new look. The rules are the same: opening hours, travel times, conversations, classes,
the tutorial's steps, what the PC unlocks. The story scripts were not changed.

![The designs beside the game](overview.jpg)

## Before this stage: 15 collectibles per set

Done and committed on its own (`ed60620`), as you decided: both quests, the counters and Frame Hunter ask for 15. Everything a player has found stays found.
Frames found earlier count at once, and the frame quest starts with them (bug #85). The counters say how many of the 15 exist in this version. Unfinished sets stay
"Coming later". No collectible was added. Details: [COLLECTIBLES.md](../stage2/COLLECTIBLES.md).

## Pictures

Each sheet has the design and the game now at the top. Below, every state before and now, in four looks: normal text, maximum text (150 % size and 150 %
line spacing), high contrast, and both together.

| Screen | Design | States on the sheet |
|---|---|---|
| [Free roam](free-roam.jpg) | concept | courtyard, someone chosen, kitchen, corridor with a closed place, classroom, lake, night |
| [The bedroom](bedroom.jpg) | concept | in the morning, something in the room chosen |
| [Tutorial](tutorial.jpg) | concept | all seven steps |
| [Town map](map.jpg) | concept | morning, noon, night, during the tutorial |
| [Waiting](wait.jpg) | concept | at noon, too late to wait |
| [Help](help.jpg) | concept | at home, somewhere else |
| [Day 1](day1.jpg) | concept | before and after dressing |
| [Popups](popups.jpg) | concept | new quest, new routes, plushie found |
| [A secret was found](popup-found.jpg) | concept | a picture frame |
| [PC: the desktop](pc-desktop.jpg) | **your layout 1** | the three wallpapers, during the tutorial |
| [PC: the windows](pc-windows.jpg) | concept | several windows, and each of the five apps |

## Your decisions, as built

| Decision | In the game |
|---|---|
| Desktop layout | Layout 1 of your [four designs](desktop-layouts.jpg): icons on the left, cream taskbar. Wallpaper is only in the taskbar, as in your design |
| 18, PC windows | Cream instead of dark purple. Dragging, minimising, the three wallpapers and what a player has chosen stay |
| 16, languages | [118 new texts](TRANSLATIONS_TO_REVIEW.md) in five languages. Quests, names of places, conversations and the entries of the PC's journal stay as you wrote them |

## What works differently now

| Where | Difference | Why |
|---|---|---|
| Town map | A place is chosen first, then a button travels there. Before, one click travelled at once | As in the concept: the place, its hours and the time it takes can be read first. A second click on the chosen place travels too |
| Town map | It is called "Town map" instead of "Midgard" | As in the concept. The map in the Player Hub still says "Midgard". **Tell me if both should say the same** |
| Town map | The hours are written at each place instead of together at the bottom | As in the concept |
| Rooms | Closed and locked places say why | Before, the button was only grey |
| Rooms | "Talk to ..." says that a new conversation takes 10 minutes | The time was only in the help |
| Waiting | After 23:00 it says that it is too late to wait, and that the player can sleep in the bedroom | Before, all three buttons were grey without a reason |
| Day 1, bedroom | A Menu button at the top instead of the quick menu | As in the concept, and the same as on Day 2 |
| PC | "Personalise" is called "Wallpaper" | That is what it does |
| PC, Daily routines | One person at a time instead of one long list | As in the concept |
| PC | Arrow keys and the controller stay in the window that is in front. Ctrl + Tab and the taskbar change it | Otherwise the focus went to buttons hidden behind it. The mouse reaches every window |
| PC | At large text the windows are larger | The words fit without much scrolling |

## Good to know

- **Places without a picture.** The five places at school, the town centre and the park still have no background of their own; the town picture stands in, as before. That is content,
  so I left it.
- **The bedroom is as bright at night as by day**, also as before: there is one picture of it.
- **Key labels** such as "M" on the buttons disappear while a controller is used, because they have no controller button.
- **The names on the town picture** keep one size at large text; bigger ones would cover each other in some languages. The list beside the picture has the same
  places, with their hours, and does grow.
- **Bug #83** (half a second without Esc while menus fade) stays open for the final navigation and accessibility review.
- The old screens are still in the project with `_legacy` in their names. Nobody can open them. Stage 5 proposes what to remove.

## Tests

Every suite was run in full on the finished stage. After every run the real player files, 91 of them, were the same byte for byte; they are also the same as in the
backup made before the stage.

| What | Result |
|---|---|
| **New: this stage** (`test_ui_c3.py`): every state, every button by mouse, keyboard and controller, 43 views in five languages at normal and largest text | 347 of 347 |
| Player data protection (`test_isolation.py`) | 40 of 40 |
| Player Hub (`test_ui_c2.py`), with the 15 per set and bug #85 | 256 of 256 |
| News and Extras (`test_ui_c1.py`) | 251 of 251 |
| Serious bugs (`test_serious_bugs.py`) | 315 of 315 |
| Settings (`test_ui_b2.py`) | 401 of 401 |
| Dialogue, choices, quick menus (`test_ui_b3.py`) | 310 of 310 |
| History, character selection, credits, saves, five languages (`test_ui_b3b.py`) | 363 of 363 |
| Saves and players of earlier versions (`test_ui_compat.py`) | 355 of 355 |
| Day 2 from start to end on both routes | 39 of 39 on each |
| PC, also after a restart | 80 of 80 |
| Memory, fishing, image borders, main menu, prompts, typed name, the kit | all passed; lint has no new warning |
| Contrast ([CONTRAST.md](CONTRAST.md)) | 176 of 176; lowest for text on these screens 4.92:1, needed 4.5:1 |

Found by these tests in the new screens and fixed before you see them:

- During the tutorial, the H key hid the interface.
- On the PC, the arrow keys reached buttons hidden behind the front window.
- After using the mouse, Enter and the controller's A button did not close a popup.
- Clicking right after using a controller could press the button beside the one meant, because the buttons became wider.
- In the list of people, the ring around the chosen person was cut off.

## Open

- A person still has to try these screens with a real controller and on their own display. This joins the open manual tests M1 to M3.
- The new texts join the open translation review (M4).
- All release blockers stay open. Starlit Paws was not touched.
- For Stage 4, decision 17: fishing with keyboard and controller.
