# Every screen of the game, 23 December 2026

Found by reading all screen definitions in `game/` and where each is opened. "Large text" is what the pictures at 150 % text and 150 % line
spacing show. None of the screens under "To redesign" follows the high-contrast setting.

## Redesigned (A to B3.2.1)

Main menu, "now playing" note, confirmation, notifications, pause menu, Settings (six pages, button remapping), dialogue in three styles, choices,
text entry, quick menu, auto and skip signs, history, player name, credits, save, load.

## To redesign

| Step | Screen | In the code | Opened from | Large text today |
|---|---|---|---|---|
| C1 | News | `news_updates` | main menu | tiles move out of line |
| C1 | News article | `news_updates_detail` | News | fits; placeholder text |
| C1 | Roadmap | `roadmap_updates_detail` | News | text overlaps and leaves the panel |
| C2 | Extras | `extra_menu` | main menu | tight |
| C3 | Gallery | `extra_image_gallery`, `gallery_menu` | Extras | names cover the pictures |
| C3 | Characters | `extra_character_gallery` | Gallery | Back covers the page number |
| C3 | Gameplay, Secret, Extra | `extra_image_gallery_grid` | Gallery | Back covers the page number; invented pictures (#9) |
| C3 | Picture view | `extra_gallery_lightbox` | Gallery, News | fits |
| C4 | Achievements | `achievement_gallery` | Extras | fits; Close goes the wrong way (#5) |
| C4 | Achievement earned | `achievement_popup` | during play | no panel, hard to read over a scene |
| C5 | Music room | `music_room3` | Extras | cut off, covered (#75) |
| C6 | Bonus stories | `extra_dlc_menu` | Extras | entries overlap |
| C7 | Secret codes | `secret_codes` | Extras | instructions run under the field |
| C8 | Player Hub: Quests | `inventory_menu` | room, dialogue portrait, pause menu | filters overlap the first quest |
| C8 | Player Hub: Achievements | `inventory_menu` | Player Hub | entries overlap |
| C8 | Player Hub: Inventory | `inventory_menu` | Player Hub | names overlap |
| C8 | Player Hub: Collectibles | `inventory_menu` | Player Hub | overlaps |
| C8 | Player Hub: Characters | `inventory_menu` | Player Hub | overlaps; portraits are empty |
| C8 | Character details | `inventory_character_detail` | Characters | leaves the panel; another game's logo |
| C9 | Room, with people and actions | `ell_world_room` | Day 2 | place name leaves its box |
| C9 | Tutorial | `ell_world_tutorial`, `ell_world_outline` | Day 2 | covers the actions |
| C9 | Town map | `ell_world_map` | room | travel times are covered |
| C9 | Wait | `ell_world_wait` | room | labels leave the buttons |
| C9 | Help | `ell_world_help` | room | fills the whole height |
| C10 | Bedroom, Day 1 | `bedroom_day1_screen` | Day 1 | labels leave the buttons |
| C10 | Quest, route and plushie popup | `day1_game_ui_popup` | story | unreadable |
| C10 | Secret found | `day1_secret_discovered_popup` | story | fits; no panel |
| C11 | PC desktop and taskbar | `ell_world_pc` | bedroom | labels overlap the icons |
| C11 | Bulletin, Routines, Journal, Minigames, Personalise | `ell_pc_content`, `ell_pc_personalise` | PC | some leave the window |
| C12 | Game list | `ell_minigames_menu` | PC | buttons on the edge of the panel |
| C12 | Memory: setup, board, instructions, restart | `ell_memory_setup`, `ellrijord_memory_screen`, `ell_memory_instructions`, `ell_memory_restart_confirm` | game list | buttons leave the panel |
| C13 | Fishing: setup, lesson | `ell_fishing_setup`, `ell_fishing_tutorial`, `ell_fishing_rules` | lake, game list | buttons cover text |
| C13 | Fishing: play, pause, help, exit | `ell_fishing_play` | setup | tight; mouse only |
| C13 | Fishing: result, Lakekeeper's Journal | `ell_fishing_results`, `ell_fishing_journal_screen` | fishing, lake | text leaves the panel |
| C14 | Controller disconnected, reconnected | `controller_disconnected_prompt`, `controller_reconnected_prompt` | any time | fits; unstyled, in the corner |
| C14 | On-screen keyboard, calibration, "press any button" | `onscreen_keyboard`, `_gamepad_select`, `_gamepad_control`, `intro_press_any_to_continue` | name entry, Settings, new game | keyboard labels are cut |

Shared parts these screens use change with them: `news_tile`, `roadmap_phase_*`, `gallery_card`, `ui_png_button`, `ui_news_tile_button`, `ell_pc_button`,
`ell_minigame_*`, `ell_memory_card*`, `ell_memory_stat`, `ell_memory_companion`, `key_footer`.

Only in developer builds: music room layouts 1, 2, 4 and 5 (`music_room`, `music_room2`, `music_room4`, `music_room5`, `select_music_room_layout`).

## No way in was found for players

They keep their look. Each is checked again in C15 before its removal is proposed.

- Replaced in this redesign: every `*_legacy` screen, `extra_credits_detail`, `credits_entry_card`, the old Settings pages (`preferences_tab_*`, `pref_*`),
  parts of the old main menu and save screens (`main_menu_icon_tile`, `main_menu_mode_button`, `main_menu_now_playing`, `custom_file_slots`)
- Templates and leftovers: `main_menu_old`, `navigation`, `game_menu`, `about`, `file_slots`, `save_stock`, `load_stock`, `extra_music_gallery`,
  `extra_achievements`, `custom_notification`, `name_input_screen`, `press_any_button`, `ui_rect_icon_button`, `ui_rect_text_button`, `ui_tooltip_from_rect`
- From the controller add-on: `naming_screen`, `onscreen_numpad`, `controller_remap`, `listen_remap`

Not designed here: the second `quick_menu`, for touch devices.
