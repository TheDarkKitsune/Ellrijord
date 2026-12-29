# Ellrijord — current game status inventory

## Snapshot

This is a source-and-assets inventory of the current working tree, intended to
be copied into Trello. It is not a full playthrough or a release-readiness
test. “Present” means a script or asset exists; it does not by itself mean the
feature has been manually verified in-game.

**Overall:** There is a substantial playable opening, a Day 2 exploration loop,
two implemented minigames, a PC interface, and several custom menus. The main
story is still at its opening stage. A number of scenes use temporary/fallback
backgrounds, galleries and achievements have placeholder content, and DLC
artwork is incomplete or unwired.

## Working / implemented

- **Game start and protagonist setup:** title intro, name entry, male/female
  selection, pronouns, and portrait artwork are wired. Both route entry labels
  currently lead into the same Day 1 script.
- **Day 1 story:** wake-up; clickable bedroom interactions; school uniform;
  breakfast and family dialogue; introductions to both school-year groups;
  classroom, lunch choice, afternoon, and evening scenes; female-protagonist
  memory/dream beats; and a handoff to Day 2.
- **Day 1 interactive systems:** bedroom hotspots, uniform inventory items,
  picture-frame discovery, and the start of Tsuki’s plushie quest.
- **Day 2 exploration:** room/map navigation, clock and day cycle, NPC
  schedules/conversations, school attendance, breakfast/rest, bulletin unlocks,
  inventory, quests, PC access, and forest/lake access are implemented.
- **Bedroom PC:** desktop, movable/minimisable app windows, bulletin, routines,
  journal, minigame library, and wallpaper selection are implemented.
- **Fishing:** Forest Lake game, journal, fish/hazards/rods/progression, and
  inventory rewards are implemented. The project docs record automated
  validation.
- **Tsuki’s Memory Challenge:** classic matching is implemented with Easy,
  Normal, and Hard playable. Instructions, save/load behavior, replay, and
  personal bests are documented and tested.
- **Core UI:** custom main menu, dialogue and choice skins, preferences,
  save/load, inventory, credits, news, roadmap, DLC catalogue, gallery pages,
  music room, and achievement gallery screens exist.
- **Starlit Paws story:** a substantial Aria side-story script exists, with
  dialogue choices, multiple scene beats, and music cues.
- **Summer Festival story:** route selection and dialogue-choice branches exist.
- **Art on disk:** 1,479 files are in `game/scenes/` (including large supplied
  background packs), 26 character artwork files are in `game/Ellrijord
  Characters/`, and UI portraits/menus/minigame art are present.

## Scene and artwork coverage

| Area | Current state |
| --- | --- |
| Main menu | Backgrounds for light/dark/twilight, logo, petals, social icons, and settings/mode icons exist and are referenced. The four large New Game / Continue / Extra / Exit buttons still use generic shared button art. |
| Protagonist selection | Background and separate Akari/Kaito portraits exist. |
| Day 1 bedroom opening | Wake-up and Tsuki pose images exist. Bedroom maps and object images exist; some missing scene-specific details fall back to `gui/maps/` art. |
| Day 1 breakfast / home | Hallway, kitchen, Hana, table, food, eating, talking, and leaving images exist. The breakfast sequence has substantial image coverage. |
| Day 1 school | The script names school-walk, gate, courtyard, hallway, classroom, lunch, and afternoon renders that are not present at those paths. The script falls back to the main-menu background or a generic image where no named image is available. Stock background packs exist, but these story scenes are not mapped to them. |
| Day 1 evening / night | Evening has a fallback to kitchen/hallway art. A dedicated bedroom-night render is missing; the bedroom map is used as fallback. |
| Day 2 locations | Bedroom, hallway, kitchen, maps, forest map, and fishing lake paintings are available. Configured school, town, park, and library scene paths are mostly absent, so those locations rely on generic map/background fallbacks. |
| Starlit Paws | The script calls ten `bg ...` scene names and several Aria expressions, but corresponding image declarations/files were not found in the editable source/assets. The story is written, but its intended scene visuals are not wired. `Wind Soft.wav` is also referenced while the supplied file is `wind_soft.mp3`; dream-meadow ambience is absent. |
| Summer Festival | All route scenes use a black background. No festival/location CGs, character sprites, or scene-specific artwork are connected. |
| Character sprites | Character portraits/full-body artwork exists, but source declarations matching story IDs such as `aria soft`, `poko grin`, and `mimi smile` were not found. Several story `show` calls are conditional on those IDs, so confirm in-game whether sprites appear; otherwise add expression aliases/sprites. |

**Counted Day 1 paths:** 60 of 85 distinct literal `scenes/...` paths referenced
by the script exist at those exact paths; 25 do not. Many absent paths are the
school renders listed above. Some absent bedroom-object paths have valid
`gui/maps/` fallbacks, so they are not all missing visible scenes.

## Incomplete / Trello-ready work

### Story and scene art

- [ ] **Create or map Day 1 school backgrounds** — school walk, gate, courtyard,
  corridor, classroom, lunch, afternoon gate, and walk home. Reuse/map suitable
  supplied backgrounds if they fit; otherwise create the intended renders.
- [ ] **Finish Day 2 location backgrounds** — map the supplied art to the
  classroom, courtyard, library, town centre, and park; add night variants
  where intended. Avoid the generic map-art fallback for normal room scenes.
- [ ] **Wire the cast’s in-story sprites** — define the exact character image
  names/expressions used by the story, or update the `show` calls to match the
  available artwork.
- [ ] **Build Starlit Paws scene art** — supply and wire the rooftop, street,
  bakery, toyshop, park, apartment, dream meadow, morning, and secret-meadow
  backgrounds plus Aria expressions. Fix/check the wind ambience filename and
  provide the optional dream ambience if it is wanted.
- [ ] **Add Summer Festival visuals** — replace the black-only route scenes with
  festival, shrine, stalls, fireworks, yukata, and route-specific character art.
- [ ] **Continue the main story beyond the opening** — add substantive Day 2+
  story content, route branching, romance progression, and endings. The current
  `male_route_start` and `female_route_start` both call the same Day 1 opening;
  the later exploration loop is not a completed route/story arc.

### Collectibles, galleries, and achievements

- [ ] **Complete the collectible hunt** — the quest/achievement targets are 15
  plushies and 15 picture frames (decided 2026-12-29), but only one plushie and one picture frame
  asset/location are currently supplied and implemented. Add the remaining
  assets, placements, unlocks, and quest progression.
- [ ] **Populate the character/gameplay/extra galleries** — their configured
  image lists are empty. The secret gallery currently has two images. Empty
  gallery categories fall back to generated placeholder cards/main-menu art.
- [ ] **Replace sample achievement content** — the achievement file still
  contains sample/example entries and 18 extra placeholder achievements. Keep
  the real fishing achievements and picture-frame tracker, and define the
  intended release achievements, conditions, names, and artwork.
- [ ] **Finish Memory Challenge content** — the deck has 15 temporary plushie
  illustrations; Expert (18 pairs) and Tsuki’s Challenge (24 pairs) are
  disabled until enough unique cards exist. Other modes such as Time Attack,
  Limited Moves, Against Tsuki, and Chaos are not implemented.

### UI, menus, and content polish

- [ ] **Replace the four main-menu primary button assets** — make idle, hover,
  and disabled states. They currently use `gui/button/btn_idle.png`,
  `btn_hover.png`, and `btn_disabled.png` through the shared `ui_png_button`
  helper. Prefer main-menu-specific assets/overrides if other screens should
  keep the current shared style.
- [ ] **Write real News/Updates copy and art** — current entries contain
  generic “add more detail” text and placeholder hero behavior. Some optional
  per-entry update-image paths are also absent.
- [ ] **Turn the roadmap into an accurate status plan** — the screen is built,
  but its phases are descriptive future-content text, not a feature-by-feature
  completion tracker.
- [ ] **Review the DLC catalogue** — only Starlit Paws and Summer Festival have
  playable routers in source. Other catalogue entries are promotional/listing
  entries without playable content or routes yet.
- [ ] **Replace temporary PC wallpapers** — current wallpapers reuse fishing
  lake art. The desktop works; bespoke wallpaper art is optional polish.
- [ ] **Check the intro movie filename on every target OS** — the script
  defaults to `Story.webm`, while the supplied file is `movies/story.webm`.
  This may work on Windows but should be made case-consistent for other
  platforms/build packaging.

## Evidence / files to start from

- Story flow and Day 1 scenes: `game/scripts/script.rpy`,
  `game/scripts/day1_intro.rpy`, `game/scripts/day2_intro.rpy`,
  `game/scripts/exploration.rpy`, `game/scripts/quests.rpy`.
- Routes and side stories: `game/scripts/male_route.rpy`,
  `game/scripts/female_route.rpy`, and `game/scripts/dlc_scripts/`.
- Main menu/buttons: `game/custom_menus/custom_main_menu.rpy`,
  `game/components/buttons.rpy`, and `game/gui/button/`.
- Exploration/PC/minigames: `game/components/`, `game/minigames/`, and
  `docs/minigames.md`, `docs/FISHING_MINIGAME.md`, `docs/pc-desktop.md`.
- Gallery and achievement content: `game/Gallery/` and
  `game/achievements.rpy`.
