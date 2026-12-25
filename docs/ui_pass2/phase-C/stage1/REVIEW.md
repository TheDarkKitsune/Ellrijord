# Stage 1: News and Extras

23 December 2026. Branch `ui/pass2`, local. Nothing pushed, nothing merged, no tag moved. **Approved as a development milestone on 2026-12-25** (tag `ui-pass2-phase-C-stage1`).

All ten pages of News and Extras, the picture view and the achievement popup are redesigned. They follow your designs; the roadmap, the picture view and
the popup had none and follow my concepts.

![The designs beside the game](overview.jpg)

## Pictures

Each sheet has the design and the page now at the top. Below, every state before and now, in four looks: normal text, maximum text (150 % size and 150 %
line spacing), high contrast, and both together.

| Page | States on the sheet |
|---|---|
| [News](news.jpg) | empty, with example posts, all read |
| [Roadmap](roadmap.jpg) | your texts |
| [Extras](extras.jpg) | the hub |
| [Collections](collections.jpg) | nothing, one, everything found; a collection that comes later |
| [Characters](characters.jpg) | read-only |
| [Gallery](gallery.jpg) and [its secrets](gallery-secrets.jpg) | locked, partly and fully unlocked; three empty categories |
| [Picture in full screen](gallery-picture.jpg) | |
| [Achievements](achievements.jpg) | locked, partly and fully unlocked; developer build |
| [Achievement popup](achievement-popup.jpg) | |
| [Music room](music.jpg) | locked, partly and fully unlocked, playing; developer build |
| [DLC library](dlc.jpg) | free, Starlit Paws, paid, supporter; developer build |
| [Secrets Vault](vault.jpg) | nothing, one, both found; wrong and right code; developer build |

Collections and Characters are new in Extras. Their "before" pictures show the same content in the old Player Hub, which stays as it is until Stage 2.
The example posts and the dates of the achievements come from the tool that takes the pictures. In the game, News says "No news yet".
Four states have no picture from before, because the old pages didn't have them or showed the same: all posts read, no treasure found, a collection
that comes later, Starlit Paws chosen.

## Your decisions, as built

| Decision | In the game |
|---|---|
| 3, Secrets Vault | A code's name and reward appear once it is redeemed; before that, "Not discovered yet". Reset codes work and show only in developer builds. `VOIDMODE` is left out |
| 4, DLC library | Summer Festival: "Available" and Play. The other eight: "Coming soon", no button. Starlit Paws has its own picture; the others a plain frame |
| 8, News | "No news yet" and the roadmap, until you send posts. Date, category and picture appear only when filled in |
| 9, Extras | No World Codex (it stays on the [backlog](../../FEATURE_BACKLOG.md)); the Secrets Vault has its place, and Credits the place of Minigames |
| 10, Achievements | The five real ones: four that can be earned, and Platinum. The other 25 definitions, all ids and all stored values stay; developers can still open the full list |
| 10, Platinum | "Coming later", with the note that its requirements aren't decided. It isn't counted. Anyone who already has it keeps it |
| 11, medals | None invented. Overall progress and the chosen achievement's details are in their place |
| 16, languages | [New texts](TRANSLATIONS_TO_REVIEW.md) in five languages. No story, quest, place, fish or character text was changed |
| 19, Music room | Players get your design. All five old layouts are behind a button in developer builds |

## Where the game differs from a design

| Where | Difference | Why |
|---|---|---|
| Everywhere | Lora instead of the finer serif | Your decision |
| Extras, Music room | Other pictures | The artwork in the designs is a mock-up. The game shows art that it has; the music room shows a plain cover |
| DLC library | "Available" or "Coming soon" instead of "Not owned"; no "View details" | Real availability; there are no further details to show |
| DLC library | Summer Festival comes first, not Starlit Paws | The page opens with the story that can be played |
| Secrets Vault | Two unknown codes instead of three named ones | Names would give the codes away; `VOIDMODE` does nothing |
| Secrets Vault | The cards get taller when there is a message, large text or a controller | Room for the message and the on-screen keyboard's button |
| Gallery | Two pictures, and empty categories that say so | Those are all the pictures the game has. The old page filled the gaps with twelve made-up tiles (bug #9) |
| Achievements | No medals, no points | Not decided; nothing invented |
| Music room | Categories, shuffle, repeat, volume and hints are added | The old page had them; the design leaves them out |
| Collections | Three collections say "Coming later" | The game has nothing to find in them yet |
| Characters | The portraits from free roam | The old large picture of Tsuki shows the "Koikatsu" logo (R9) |

## Good to know

- **Earlier codes** (corrected on 2026-12-25). `STARFALL` and `MELODYKEY` were not noted as redeemed between 22 February 2026 (`df4472b`) and this stage; before and
  since, they are. Who used one only in that time keeps everything it unlocked, but the vault shows it as not discovered until it is entered once more. In the
  owner's own data both are noted.
- **Requirements unchanged.** Collections counts to 15, Frame Hunter asks for 25 frames, as before. This is decision 12, on hold until Stage 2.
- **Your words stay English:** the roadmap, DLC names and descriptions, achievement names and descriptions, character texts.
- **Half a second without Esc.** While one menu fades into the next, Esc and the controller's back button do nothing. It was so before; recorded as #83.

## Tests

Every suite was run in full on the finished stage. After every run the real player files, 91 of them, were the same byte for byte.

| What | Result |
|---|---|
| **New: News and Extras** (`test_ui_c1.py`): every way in and back, every state, every control by mouse, keyboard and controller, 26 views at the largest text in five languages | 251 of 251 |
| Player data protection (`test_isolation.py`) | 40 of 40 |
| Serious bugs: codes, DLC, unlock data, music room, on the new pages (`test_serious_bugs.py`) | 315 of 315 |
| Settings (`test_ui_b2.py`) | 401 of 401 |
| Dialogue, choices, quick menus (`test_ui_b3.py`) | 310 of 310 |
| History, character selection, credits, saves, five languages (`test_ui_b3b.py`) | 363 of 363 |
| Saves and players of six earlier versions (`test_ui_compat.py`) | 319 of 319 |
| Main menu, prompts, pause menu; the kit and lint; typed name | all passed, no new lint warning |
| Day 2 on both routes, PC, Memory, fishing, image borders | all passed |
| Contrast ([CONTRAST.md](CONTRAST.md)), 22 places on the new pages among them | 112 of 112; lowest for text 4.90:1, needed 4.5:1 |

Found by these tests and by looking at the pictures, and fixed:

- "Playing" in the music room was a little too pale (4.44:1).
- In French, "Salle de musique" ran into "Ouvrir" at the largest text.
- The names of the arrow keys were in English in every language.
- "1 non lues" was wrong for a single post in French, and the same in Portuguese.

`test_serious_bugs.py` was changed where the new pages show the same thing differently, such as "Available" instead of "Owned".

## Open

- A person still has to try these pages with a real controller and on their own display. This joins the open manual tests M1 to M3.
- The new texts join the open translation review (M4).
- All release blockers stay open.
