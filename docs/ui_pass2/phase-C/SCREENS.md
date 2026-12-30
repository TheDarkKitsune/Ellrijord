# Every screen of the game, 23 December 2026

Found by reading all screen definitions in `game/` and where each is opened. "Large text" is what the pictures at 150 % text and 150 % line
spacing show. At that time none of the screens left to redesign followed the high-contrast setting; now all do.

"Design": **yes** = the owner's design covers it, **part** = it fits in part, **none** = only my concept. Details: [DESIGN_COMPARISON.md](DESIGN_COMPARISON.md).

## Redesigned (A to B3.2.1)

Main menu, "now playing" note, confirmation, notifications, pause menu, Settings (six pages, button remapping), dialogue in three styles, choices,
text entry, quick menu, auto and skip signs, history, player name, credits, save, load.

Brought in line with the owner's newer designs in Stage 0 (steps B4.1 to B4.4, [stage0/REVIEW.md](stage0/REVIEW.md)): pause menu, confirmation, reset,
notifications, Settings from the story, changing a button, large text with high contrast, history, Classic and KOMIC dialogue and choices, Ellrijord
choices, protagonist, narration, character selection.

Redesigned in Stage 1 (steps C1 to C7, [stage1/REVIEW.md](stage1/REVIEW.md)): News, roadmap, Extras, Gallery, picture view, achievements and their
popup, music room, DLC library, Secrets Vault. New there: Collections and Characters. How they were before:

| Step | Screen | Design | In the code | Opened from | Large text before |
|---|---|---|---|---|---|
| C1 | News | yes | `news_updates` | main menu | tiles move out of line |
| C1 | News article | yes | `news_updates_detail` | News | fits; placeholder text |
| C1 | Roadmap | none | `roadmap_updates_detail` | News | text overlaps and leaves the panel |
| C2 | Extras | yes | `extra_menu` | main menu | tight |
| C3 | Gallery | yes | `extra_image_gallery`, `gallery_menu` | Extras | names cover the pictures |
| C3 | Characters | part | `extra_character_gallery` | Gallery | Back covers the page number |
| C3 | Gameplay, Secret, Extra | part | `extra_image_gallery_grid` | Gallery | Back covers the page number; invented pictures (#9) |
| C3 | Picture view | part | `extra_gallery_lightbox` | Gallery, News | fits |
| C4 | Achievements | yes | `achievement_gallery` | Extras | fits; Close goes the wrong way (#5) |
| C4 | Achievement earned | part | `achievement_popup` | during play | no panel, hard to read over a scene |
| C5 | Music room | yes | `music_room3` | Extras | cut off, covered (#75) |
| C6 | DLC library | yes | `extra_dlc_menu` | Extras | entries overlap |
| C7 | Secrets Vault | yes | `secret_codes` | Extras | instructions run under the field |

## Redesigned in Stages 2 to 5

Every row is done. "Design" as above.

| Step | Screen | Design | In the code | Opened from | Large text today |
|---|---|---|---|---|---|
| C8 | Player Hub: Overview (new) | yes | `inventory_menu` | room, dialogue portrait, pause menu | **done in Stage 2** |
| C8 | Player Hub: Quests | yes | `inventory_menu(tab="quests")` | Player Hub | **done in Stage 2** |
| C8 | Player Hub: Inventory | yes | `inventory_menu(tab="inventory")` | Player Hub | **done in Stage 2** |
| C8 | Player Hub: Collectibles | yes | `inventory_menu(tab="collectibles")` | Player Hub | **done in Stage 2**; 15 per set (decision 12, 2026-12-29) |
| C8 | Player Hub: Characters, with the details of each | yes | `inventory_menu(tab="characters")` | Player Hub | **done in Stage 2** |
| C8 | Player Hub: Achievements | yes | `inventory_menu(tab="achievements")` | Player Hub | **done in Stage 2** |
| C8 | Player Hub: Map (new) | yes | `inventory_menu(tab="map")` | Player Hub | **done in Stage 2** |
| C9 | Room, with people and actions | none | `ell_world_room` | Day 2 | **done in Stage 3** |
| C9 | Tutorial | none | `eui_world_guide` | Day 2 | **done in Stage 3** |
| C9 | Town map | part | `ell_world_map` | room | **done in Stage 3** |
| C9 | Wait | part | `ell_world_wait` | room | **done in Stage 3** |
| C9 | Help | part | `ell_world_help` | room | **done in Stage 3** |
| C10 | Bedroom, Day 1 | none | `bedroom_day1_screen` | Day 1 | **done in Stage 3** |
| C10 | Quest, route and plushie popup | part | `day1_game_ui_popup` | story | **done in Stage 3** |
| C10 | Secret found | part | `day1_secret_discovered_popup` | story | **done in Stage 3** |
| C11 | PC desktop and taskbar | yes (layout 1) | `ell_world_pc` | bedroom | **done in Stage 3** |
| C11 | Bulletin, Routines, Journal, Minigames, Wallpaper | none | `eui_pc_window` | PC | **done in Stage 3** |
| C12 | Game list | yes | `ell_minigames_menu` | PC | **done in Stage 4** |
| C12 | Memory: setup, board, instructions, restart | none | `ell_memory_setup`, `ellrijord_memory_screen`, `ell_memory_instructions`, `ell_memory_restart_confirm` | game list | **done in Stage 4** |
| C13 | Fishing: setup, lesson | none | `ell_fishing_setup`, `ell_fishing_tutorial`, `ell_fishing_rules` | lake, game list | **done in Stage 4** |
| C13 | Fishing: play, pause, help, exit | none | `ell_fishing_play` | setup | **done in Stage 4** |
| C13 | Fishing: result | none | `ell_fishing_results` | fishing | **done in Stage 4** |
| C13 | Lakekeeper's Journal | part | `ell_fishing_journal_screen` | fishing, lake | **done in Stage 4** |
| C14 | Controller disconnected, reconnected | part | `controller_disconnected_prompt`, `controller_reconnected_prompt` | any time | **done in Stage 5** |
| C14 | On-screen keyboard | none | `onscreen_keyboard` | name entry | **done in Stage 5** |
| C14 | Calibration | part | `_gamepad_select`, `_gamepad_control` | Settings | **done in Stage 5** |
| C14 | "Press any button" | none | `intro_press_any_to_continue` | new game | **done in Stage 5** |

Shared parts these screens use change with them: `news_tile`, `roadmap_phase_*`, `gallery_card`, `ui_png_button`, `ui_news_tile_button`, `ell_pc_button`,
`ell_minigame_*`, `ell_memory_card*`, `ell_memory_stat`, `ell_memory_companion`, `key_footer`.

Only in developer builds: music room layouts 1, 2, 4 and 5 (`music_room`, `music_room2`, `music_room4`, `music_room5`, `select_music_room_layout`).

## No way in was found for players

Checked again in Stage 5. The complete list, with the reason for each and a plan for the removal, waits for the owner's approval: **[stage5/OLD_SCREENS.md](stage5/OLD_SCREENS.md)**.
Nothing has been removed.

- Replaced in this redesign: every `*_legacy` screen, `extra_credits_detail`, `credits_entry_card`, the old Settings pages (`preferences_tab_*`, `pref_*`),
  parts of the old main menu and save screens (`main_menu_icon_tile`, `main_menu_mode_button`, `main_menu_now_playing`, `custom_file_slots`)
- Templates and leftovers: `main_menu_old`, `navigation`, `game_menu`, `about`, `file_slots`, `save_stock`, `load_stock`, `extra_music_gallery`,
  `extra_achievements`, `custom_notification`, `name_input_screen`, `press_any_button`, `ui_rect_icon_button`, `ui_rect_text_button`, `ui_tooltip_from_rect`
- From the controller add-on: `naming_screen`, `onscreen_numpad`, `controller_remap`, `listen_remap`

Not designed here: the second `quick_menu`, for touch devices ([backlog](../FEATURE_BACKLOG.md#controller-and-touch)).
