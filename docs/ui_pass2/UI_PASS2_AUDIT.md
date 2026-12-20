# Ellrijord UI Redesign — Pass 2 · Audit (Phase 0)

Date: 2026-12-20. This audit only read the game. Nothing under `game/` was modified.
Plan: [UI_PASS2_PLAN.md](UI_PASS2_PLAN.md) · Status: [../UI_PASS2_STATUS.md](../UI_PASS2_STATUS.md)

"Real" below means I found code that reads or writes the value. "Placeholder" means
sample, template or empty content that already exists in the game.

## 1. Environment

| Item | Finding |
|---|---|
| Project | `C:\Users\Galax\Desktop\Ellrijord` (git, branch `main` @ `a547cde`, 121 commits). It is the VN project, not Tsuki's Day Off. |
| Ren'Py SDK | `C:\Users\Galax\Desktop\renpy-8.5.1-sdk`. The folder name says 8.5.1, but `renpy/vc_version.py` reports **8.5.3.26051504** ("We Can Go to the Moon"). The VS Code Warp setting points at a missing `d:/WorkSpaces/RenPy/renpy-8.5.3-sdk`. |
| Base resolution | 1920×1080 (`options.rpy`, `gui.init(1920,1080)`). It starts fullscreen by default. Window and fullscreen are the only display preferences; there is no resolution list. |
| Variants | PC first. There is a `touch` quick-menu variant (`screens.rpy:1242`) and a `small` textbox variant. Mobile is not otherwise targeted or verified. |
| Input | Mouse and keyboard. Controller support is the Feniks Controller Support Expansion (`backend/controller_support/`), with real gamepad remapping. There is a managed-focus hook in `before_main_menu`. Self-voicing comes from the engine. |
| Languages | A custom UI dictionary (`lang/ui_text.rpy`, `L()`): en_gb, es_es, fr_fr, de_de, pt_br, about 180 keys each. Story text is not translated, and `tl/` holds only the engine's stock file. |
| Fonts in project | Cinzel Bold, Cinzel Decorative Bold and Water Lemon. Lora is installed on the PC but not in the project. Nunito is absent. |
| Saves | `config.save_directory = "Ellrijord-1768855811"`. Saves exist in `%APPDATA%\RenPy\…` and in `game\saves` (manual `1-1`…`1-3`, 10 auto, 10 quick). Thumbnails are 960×540. |
| Baseline lint | [baseline_lint.txt](baseline_lint.txt). No script errors. 207 "could not evaluate speaker" (characters are defined at runtime), 103 "not an image", 4 missing Starlit Paws ambience files, 1 call to missing `ui_test_demo`, and duplicate `config.thumbnail_*`. Identical to your 28 Nov lint. |
| Existing test harnesses | `tools/test_day2_exploration.py`, `test_memory_minigame.py`, `test_fishing_renpy.py`, `test_pc_desktop.py` and `test_image_borders.py`. They run hidden, isolated sessions with screenshots. |

## 2. The redesign kit

### 2.1 Contents checked
- `START_HERE.txt` and `Ellrijord_UI_Redesign_Claude_Brief.md`, read in full.
- `design_pass2/screen_manifest.json`: 32 screens with navigation hotspots on a
  1440×810 grid.
- All 32 boards in `design_pass2/screens/` (each 1920×1080), reviewed through the four
  contact sheets. These eight were also reviewed at full size: main, hub, story,
  extras, settings_audio, load/save and credits (via sheet).
- The renderer source `build.cjs`, read for component names and composition.
- The UI kit: README, Typography_and_Usage.md, palette.json, asset_manifest.json (225
  entries), Preview.png, the Ren'Py demo, PNG_1x/PNG_2x, Editable_SVG and
  Original_Source.
- The source art: `logo.png`, `mainmenu_bg2.png`, `mainmenu_bg3.png` and a CharaStudio
  house render.

### 2.2 The 32 boards
- **Front menu:** main, news.
- **Settings:** display, audio, text, gameplay, controls, access.
- **Extras:** extras, gallery, awards, collections, profiles, codex, games, music, bonus.
- **Player hub:** hub, hub_quests, hub_inventory, hub_collectibles, hub_set_1…4,
  hub_characters, hub_achievements, hub_map.
- **Utility:** load, save, credits, story.

### 2.3 Artwork provenance
| Kit file | In game? | Result |
|---|---|---|
| `source/logo.png` (839×681) | `game/gui/menu/logo.png` | **Byte-identical.** You already swapped it in (uncommitted; HEAD has the older 2172×724 logo). |
| `source/mainmenu_bg2.png`, `bg3.png` | `game/gui/menu/mainmenu_bg2/3.png` | **Pixel-identical** (different PNG encoding only). Use the game copies; nothing to import. The art is 1672×941 and is upscaled to 1920×1080 by the menu. |
| `mainmenu_bg.png` (light) | in game only | The mockups only show the dark mood. All three moods (light, dark, twilight) must work. |
| CharaStudio render | not in game | A house reference only. It will not be baked in. The journal uses the live current scene. |
| Kit PNG components | none in game | A hash check of 484 game PNGs found 0 identical files, so importing the curated subset duplicates nothing. |
| Kit `Map/house_*` | — | A reference only. The game's canonical maps are `gui/maps/main_map_{day,twilight,night}.png` and `forest_map*.png`. |

### 2.4 Fidelity notes from the renderer
The mockups stretch three things. In Ren'Py they will be nine-sliced instead (plan §3.3).
- Capsule buttons are stretched non-uniformly: `Buttons/normal` 240×50 drawn at, for
  example, 440×56 on the grid.
- Tabs are stretched: 150×44 drawn at 175×44.
- The journal panel is stretched: `Panels/journal` 836×516 (with 48 px shadow padding)
  drawn at 1404×673 on the grid, which is 1872×897 at 1080p.
- Panels, by contrast, already use `Nine_Slice/*` at about a 20 px corner.
- Blur is pre-rendered (sharp blur 10–12) on the menu art and on the house render.
- Fonts are Lora (titles, and dialogue text in story.png) and Nunito (everything else).

## 3. Mapping: board → current screen/code → data → what Pass 2 does

| Board | Current screen (file:line) | Data source and scope | Pass 2 treatment |
|---|---|---|---|
| main | `main_menu` (custom_main_menu.rpy:309) | `persistent.mm_mode` (light/dark/twilight art and track), `unlock_music_track` | See the breakdown after this table. |
| settings_* (6) | `preferences` (custom_preferences.rpy:2095), tabs in `preferences_tabs/*.rpy` | Ren'Py prefs and many `persistent.pref_*`; full detail in §4 | Dark rail and ivory sheet with 6 tabs. Every real setting is kept and remapped (§4). |
| news | `news_updates` (custom_news_updates.rpy:130), `news_updates_detail`, `roadmap_updates_detail` | `NEWS_ITEMS` (5 entries, placeholder text), `L()` keys, `ROADMAP_PHASES` (3 chapters) | Editorial layout from the real items and roadmap. No category, date, author or unread data exists (D-C1). |
| extras | `extra_menu` (custom_extra_menu.rpy:490) | — | Asymmetric hub over the real destinations: Image Gallery, Music, Achievements, DLC, Credits, Secret codes. |
| gallery | `extra_image_gallery`/`gallery_menu` (:785,874), `extra_character_gallery` (:879), `extra_image_gallery_grid` (:1040), `extra_gallery_lightbox(image_path,image_list,image_index)` (:1228) | `persistent.gallery_unlocked_images` (lower-cased paths). Category lists are `default` (0/0/0 entries; Secret has 2). The Secret category needs `persistent.secret_unlocked`. | Large selected art, thumbnails, filters, paging, an honest empty state. Lightbox signature and arrow keys kept. |
| awards | `achievement_gallery` (achievements.rpy:531), `achievement_popup` | Feniks Achievement backend → `achievement.register` (Steam-ready). 30 defined: 4 real, 1 platinum, 7 samples, 18 placeholders. No tiers. | Real list and totals; hidden achievements stay hidden. Medal tiers depend on D-C3. |
| collections | — (not in Extras). In-game only: `inventory_menu` collectibles tab | `persistent.plushies_found`, `persistent.picture_frames_found` (1 + 1 real items). Paw prints and dream fragments are read but never written; relics are hard-coded. | Read-only Extras view only if approved (D-C2), over the same persistent sets. |
| profiles | — (not in Extras). In-game `inventory_character_detail` (custom_inventory_menu.rpy:763) | 4 hard-coded entries (akari, kaito, tsuki, rika) with static hearts. Art for 26 cast members plus 16 HUD portraits. | Extras view only if approved (D-C2/D-D2). The real Tsuki art replaces the species icon. |
| codex | — (**does not exist**). The pause menu shows "Codex" only if a `codex` screen exists. | No lore data anywhere. | Not faked. Recommend leaving it out (D-C2). |
| games | — (not in Extras). `ell_minigames_menu` (minigame_core.rpy:56) is reached from the in-game PC and Forest Lake | `ELL_MINIGAMES`: 2 real games (Memory, Fishing), `unlock_day` 2. They depend on story state. | Cooking with Hana and quizzes do not exist and will not appear as playable. Extras launcher only if approved. |
| music | `music_room3(mr)` (music_room.rpy:852) | `ExtendedMusicRoom` auto-registers 24 tracks from `audio/`. `persistent.music_room_unlocked_keys`. Shares the `music` channel. | Album and record layout with the real tracks and unlocks. The dev layout selector is limited to developer mode. |
| bonus | `extra_dlc_menu` (custom_dlc_menu.rpy:182) | `persistent.dlc_owned_ids` (set only by the Dev panel). 9 catalogue entries, 2 playable: `dlc_summer_festival_router` and `dlc_starlit_paws_router`. | Only real stories can launch, and only when owned. Real cover art `gui/menu/starlit_paws.png`. Ownership logic unchanged (D-C4). |
| hub + 11 journal boards | `inventory_menu` (custom_inventory_menu.rpy:1143), `tag menu`. Tabs: quests, achievements, inventory, collectibles, characters. | See §5. Entry points: say-screen portrait (Day 2+), pause menu, free-roam I key / `world_inventory` via `call screen` | Two-page journal (Phase D) that keeps the screen name, `Return` contract and on-show quest sync. |
| load / save | `save`/`load` → `custom_file_slots(mode)` (custom_save_files.rpy:112-122). They override `screens.rpy` only by init order. | 11 manual slots on one file page; autosaves and quick saves are not shown. `persistent.save_slot_playtime`. Engine confirms via `confirm`. | See the breakdown after this table. |
| credits | `extra_credits_board` (custom_credits_menu.rpy:94), reached from Extras | `default credits_entries` (20 entries, template-like roles, placeholder details, no licences) | Restyle. Content to be confirmed or supplied by you (D-B5). Also linked from the main menu. |
| story | `say` (screens.rpy:98) with KOMIC or Clean styles and speaker portraits; `choice` (:459); `input` (:380); `quick_menu` (:544); `notify` (:793); `confirm` (:1193); `history` (:1033, **"History is disabled"**); `showmenu` pause menu (showmenu.rpy) | Ren'Py prefs, `persistent.pref_dialogue_window_style`, `pref_textbox_opacity`, high contrast | Kit dialogue box and nameplate with speaker colour, kit choice, capsule quick menu with every real action, a restyled confirm and pause menu, and History per D-B2. |

**Main menu, current entries:**
- New Game → `Start()`
- "Continue" → actually `ShowMenu("load")`
- Extra → `extra_menu`
- Exit → `Quit(confirm)`
- NEWS → `news_updates`
- itch.io, Website and Discord → `OpenURL`
- the mood toggle
- Settings
- a hard-coded "Ver. 1.0.0"

**Main menu in Pass 2:**
- Continue loads the newest eligible save (D-B1). New Game and Load Game are separate.
- Settings, News, Extras and Quit sit in the strip.
- The Credits link is new.
- The social links and the mood toggle stay.
- The version comes from `config.version`.

**Save/load in Pass 2:**
- Manual saves in virtual pages of 6 over the same slot names, so `1-1…1-11` stay
  reachable.
- Quick and Auto categories show the engine's existing saves.
- Real metadata.
- The detail column shows empty and broken slots.

Routes: there is no separate route variable. `mc_gender` selects `male_route_start` or
`female_route_start`, and both call `day1_opening` (script.rpy:390-393, route files are 3
lines each). Kaito and Akari portraits are `gui/characters/{Kaito,Akari}.png`,
`gui/hud/portraits/` and `gui/hud/Player_{male,female}_btn*.png`. The journal header and
portraits will follow `mc_gender` and the `mc_*` names.

## 4. Settings inventory, mapped to the six Pass 2 tabs

Current tabs are DISPLAY, AUDIO, CONTROLS, ACCESS and INTERFACE (`PREF_TABS`). They are
opened with `ShowMenu("preferences")` from four places. Back goes to the main menu or
returns. DEFAULT runs `reset_preferences()` with no confirmation.

| Pass 2 tab | Real settings that move there (current source) | Mockup items that do NOT exist (left out or shown as disabled) |
|---|---|---|
| **Display** | Window/Fullscreen (`Preference("display")`), Dialogue window style (Classic/KOMIC/Light Glass/Fantasy/Minimal, `persistent.pref_dialogue_window_style`), Text box opacity, Cursor style (`persistent.pref_cursor_style`; only Arrow and Feather actually differ). Optional: main-menu mood (`persistent.mm_mode`, real). | Resolution list, UI scale, character animations. "Scene transitions" (`pref_scene_transitions`) only affects the dialogue window's show/hide transition. The engine's real `Preference("transitions")` is not exposed yet and could be. |
| **Audio** | Music, SFX and Voice volume (`config.has_*`), Ambience volume (`persistent.pref_ambient_volume`, on the sfx mixer), Mute all (**buggy**), Mute in background, Pause on minimise. | Master: the engine has `Preference("main volume")`, but it isn't exposed (could be). "Keep voice playing" = engine `voice sustain`, not exposed, and the game has no voice-acted lines. Test sound: use an existing project sound (`gui/clean_ui/audio/notify.ogg`). **Loop Music is decorative** (nothing reads it). |
| **Story & text** | Text speed (0–200, default 0 = instant), Auto-forward delay (0–30, default 15), Skip unseen text, Skip after choices, Text size (0.5–1.5), Line spacing (0.5–1.5), Font (Default/DejaVu Sans/Cinzel/OpenDyslexic/Water Lemon via `font transform`). | "Auto-forward by default" (auto-forward is the quick-menu toggle). |
| **Gameplay** | Interface language (`set_ui_lang`, `persistent.ui_lang`). The skip preferences could live here instead. | Voice language, quick-save toggle, collection notifications, mouse-wheel rollback. `pref_confirm_prompts` exists with no UI; exposing it would let players turn off overwrite and delete confirmations, so I recommend not exposing it. |
| **Controls** | **Real controller remapping:** Feniks `pad_remap`, `persistent.pad_bindings`, conflict auto-resolution, required events, CConfirm-guarded restores. Also controller layout and glyphs, calibration, dead zone, hold-to-skip. Sub-tabs: bindings, gamepad, keyboard, restore. | **Keyboard rebinding does not exist.** The keyboard and mouse lists are hard-coded and partly wrong ("M", "F5/F9", "Backspace" and "WASD" are not bound; Tab, F11, S, V and Shift+A are missing). Pass 2 shows read-only keycaps generated from the real `config.keymap`. Stick invert and sensitivity have no effect in menus. |
| **Accessibility** | High contrast (`persistent.pref_custom_high_contrast`, real in say, choice and sliders), Screen reader (`self voicing`), Narration volume (voice mixer), Lower game audio during narration (`self_voicing_volume_drop`; **mislabelled, inverted and duplicated in Audio**). Text size is shared with Story & text. | Reduce motion (no setting; could map to the engine `transitions` preference plus Pass 2 animations), reduce flashing, larger pointer, subtitles. |
| (Interface tab, retired) | UI opacity, Menu background dim, Highlight intensity, Accent colour, Button glow, Panel border, Selected highlight style. They only restyle the old Settings screen, which Pass 2 replaces. | Recommend hiding them. Their persistent values are left untouched (decision D3). |

**Settings bugs found** (verified against the 8.5.3 engine source):
1. **Reset to defaults sets `text_cps` and `afm_time` to `None`.** The engine defines
   `config.default_text_cps = None`, and `_cfg()` only falls back when the attribute is
   missing. This is likely to raise a TypeError on the next slow text. Untested.
2. **Mute All writes a `"sound"` key, but the engine's mixer is `"sfx"`.** Sound effects
   and ambience are not muted, and the `sfx` and `main` keys are removed from
   `preferences.mute`. The game also calls `renpy.music.set_mute`, which doesn't exist;
   the error is swallowed.
3. **Ducking is inverted.** "OFF" (0.0) silences music and SFX completely during
   self-voicing, and reset also sets it to 0.0 (the engine default is 0.5).
4. The cached slider adjustments are not refreshed after a reset.
5. The DLC dev panel, Loop Music and four cursor styles look like working options but do
   nothing.

Recommendation (D-B6): fix 1–4 inside the settings rebuild, because they are
settings-layer logic, not story. Do it only with your OK.

## 5. Data systems and their scope (must be preserved exactly)

| System | Variables / API | Scope |
|---|---|---|
| Protagonist | `mc_first_name`, `mc_last_name`, `mc_gender`, `mc_pronoun_*`, `mc_profile_done` | per save |
| Day and clock | `ell_day`, `ell_time_of_day`, `ell_world_minutes` (07:00–23:00), phases morning/midday/afternoon/evening/night | per save |
| Map | `ell_world_location`, `ell_world_unlocked`, `ell_world_visited`, `ELL_WORLD_LOCATIONS` (12), `ELL_WORLD_MAP_DESTINATIONS` (6), opening hours, 15-minute travel, library and park gated by the bulletin | per save |
| Quests | `ELL_QUESTS` (7 defined, 4 used), `ell_active_quests`, `ell_completed_quests`, `ell_quest_progress`, `ell_sync_collectible_quests()` | per save; collectible progress is synced from persistent |
| Inventory | `default inventory = Inventory(28, 7)`, slots `{item_id: qty}`, max 99, icons `gui/inventory_system/icons/<id>.png`; items are the uniform pieces and 8 fish. Fishing replaces the object. | per save |
| Collectibles | `persistent.plushies_found` and `persistent.picture_frames_found` (1 + 1 real), gallery unlocks, Frame Hunter progress | **global** |
| Achievements | `Achievement.all_achievements`, `persistent.achievement_timestamp` and `persistent.achievement_sets`, `achievement.register` | **global** |
| Characters | `ell_inventory_character_items()` (4 static entries), `ELL_WORLD_NPCS` (8 with portraits), `ELL_WORLD_SCHEDULES`, `ell_world_conversations` (nearest thing to "met") | static / per save |
| Gallery and music | `persistent.gallery_unlocked_images`, `persistent.music_room_unlocked_keys` (unlock keys are lower-cased paths and basenames) | **global** |
| DLC | `persistent.dlc_owned_ids`, `persistent.starlit_paws_*`, `persistent.last_played_dlc` | **global** |
| Minigames | `persistent.ell_memory_bests`, `persistent.ell_fishing_best`; boards, journal and rods per save | mixed |
| Settings | Ren'Py preferences, `persistent.pref_*`, `persistent.ui_lang`, `persistent.pad_bindings`, `default remapper = pad_remap.ControllerRemap()` (pickled into saves) | global / per save |

## 6. Mockup features that do not exist in the game
- **Main menu:** a true Continue action (today it is a Load shortcut). A news unread
  marker.
- **Settings:** resolution list, UI scale, character animations, master volume
  (supported by the engine, not exposed), voice sustain, voice language, quick-save
  toggle, collection notifications, wheel-rollback option, keyboard rebinding, reduce
  motion or flashing, larger pointer, subtitles.
- **News:** categories, dates, authors, unread, pinned and mark-all-read state. All body
  text is placeholder.
- **Extras:** World Codex (no lore data at all). Extras versions of Collections,
  Characters and Minigames. Achievement tiers. Cooking with Hana and classroom quizzes.
  Track durations as data. DLC cover art other than Starlit Paws. Real DLC ownership.
- **Journal:**
  - Quest objectives/steps, timelines, optional/locked/failed states, pins and tracking.
  - Inventory categories, descriptions (except fish), use/equip/drop, quantity display.
  - Relationship and affection values (the hub hearts are static).
  - Paw Prints, Dream Fragments and Mystic Relics content.
  - Travel from the journal.
  - Playtime or chapter progress.
  - The Mini Tsuki hint, except the free-roam tutorial state.
- **Dialogue:** a History screen (disabled today, although history is recorded).

## 7. Constraints a reskin must respect
- Saves resume inside `call screen inventory_menu` (day2_intro.rpy:56), so the screen
  name must stay. `tools/test_day2_exploration.py` checks `inventory_menu` and
  `world_inventory`.
- The hub has two context models: ShowMenu (say button, pause menu) and call screen
  (free roam). The free-roam tutorial step advances when the hub returns. Esc from free
  roam currently nests the pause menu.
- Strings and screen names other code depends on:
  - Back targets use `ShowMenu("extra_menu")` and `ShowMenu("main_menu")` as strings.
  - `If(renpy.has_screen("extra_credits_board"), …)`.
  - `Hide("<own name>")` in modals.
  - The confirm background is chosen by searching the message for "starlit paws".
  - The `CConfirm` single-button mode.
- Shared styles and helpers:
  - `news_*` styles and the `NEWS_*` constants are used by DLC, Secrets, Credits and
    Extras.
  - `inv_*` styles are parents of the free-roam and minigame styles.
  - `ui_png_button` has about 59 call sites.
  - `pref_*` helpers are called by `say` and `choice` and by exploration.
  - `inventory_bg.png` is also the Settings background.
- `image_borders.rpy` monkey-patches the global `Frame` and `Image`. Any image with a
  `.meta` file is nine-sliced automatically.
- `extra_menu`'s layout reads `NEWS_*` constants from the news file. Restyling one
  screen shifts the others.
- Persistent keys and per-save variables listed in §5 must not be renamed. Unlock keys
  depend on file paths, so moving art re-locks it.
- The custom save screen overriding `screens.rpy` depends on init order.
