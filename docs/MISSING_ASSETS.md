# Files the scripts name that don't exist

Checked on 30 December 2026: 673 paths in the scripts, 48 of them without a file at exactly that place. **All 48 were already so before the
clean-up.** It moved and removed none of them. None stops the game: all 209 views of the interface open without them.

Of the 48, 44 are really missing, one is only in a comment, and three are not missing at all.

## Story and exploration: 28 pictures and one piece of music

The game shows the picture in the right column until these exist. Putting a file with the same name in `game/scenes/` is enough; no script
has to change.

| Missing | Used in | Shown until then |
|---|---|---|
| `audio/bgm/morning_theme.ogg` | Day 1, waking up | `audio/converted/Cherry Blossom.wav` |
| `scenes/dresser.png`, `dresser2.png`, `pickup.png`, `pickedup.png`, `dressed.png`, `uniformdoor.png`, `desk.png` | Day 1, bedroom | the picture of the same name in `gui/maps/` |
| `scenes/onsiedoor.png` | Day 1, bedroom | `gui/maps/onesiedoor.png`. The name in the script is misspelt, so a new picture would have to be called that too, or the script corrected |
| `scenes/school_walk.png`, `walk_to_school.png`, `morning_street.png` | Day 1, the way to school and home | the main menu's background |
| `scenes/school_gate.png`, `school_gate_morning.png`, `school_gate_afternoon.png` | Day 1 school; exploration (the first) | the same |
| `scenes/school_courtyard.png`, `school_hallway.png`, `school_corridor.png` | the same (the first two) | the same |
| `scenes/classroom.png`, `classroom_morning.png`, `classroom_afternoon.png` | the same (the first) | the same |
| `scenes/school_lunch.png`, `school_cafeteria.png` | Day 1, lunch | the same |
| `scenes/walk_home.png` | Day 1, the way home | the main menu's background |
| `scenes/living_room_evening.png` | Day 1, evening | `scenes/Kitchen_open.png` |
| `scenes/bedroom_night.png`, `gui/maps/bedroom_night.png` | Day 1, night | `gui/maps/bedroom2.png` |
| `scenes/school_library.png`, `town_centre.png`, `park.png` | exploration | the picture of the town map; bug #76 |

In exploration the school, too, shows the town map's picture. From 21:00 the game also looks for `scenes/<place>_night.png`, which exists for no
place; without it, the day picture is shown.

Where several names stand together, the script takes the first one that exists. One picture per place is enough.

## Sounds: 8

| Missing | Used in | Until then |
|---|---|---|
| `audio/fishing/hook.ogg`, `catch.ogg`, `hurt.ogg`, `rare.ogg`, `bait.ogg`, `omen.ogg` | fishing | silence; the game checks first |
| `audio/Ambience/Wind Soft.wav`, `Dream_Meadow_Ambience.wav` | Starlit Paws | **nothing stands in for them.** They are S3 in [STARLIT_PAWS.md](STARLIT_PAWS.md); players can't open that story yet |

## Interface: 6

| Missing | Used in | Until then |
|---|---|---|
| `gui/main_menu.png` | `game/gui.rpy`, a value from Ren'Py's template | nothing uses the value |
| `gui/frame.png` | the template's `frame` style and the style for controller icons as buttons | **nothing stands in for it**, but none of the 209 views uses these styles as they are |
| `gui/KOMIC/window_icon.png`, `Overlays/game_menu.png`, `textbox_transparent.png`, `frame.png` | the KOMIC style's list of pictures | Classic's picture, or none |

## Not missing

- `audio/sfx/achievement.ogg` stands only in a comment, as an example (`game/core/achievements.rpy`).
- `derived/backdrop_observatory.jpg`, `derived/backdrop_crystal.jpg` and `komic/window.png` exist in `game/gui/ellrijord/`. The interface
  kit names its pictures from that folder.

Starlit Paws also misses pictures that it calls by name, not by path: S1 and S2 in [its list](STARLIT_PAWS.md).
