# Old screens that nobody can reach: for your approval

**Nothing has been removed.** All 138 screens below are still in the game's files, about 7,700 lines. A player can't open any of them.

## How this list was made and checked

1. A script followed every way from the start of the game: labels, buttons, `ShowMenu`, `Show`, `call screen`, `use` and the engine's own
   screens. It found 391 screens, 157 of them without a way in.
2. I checked those 157 by hand. Some are opened through names put together while the game runs, so they stay (see the last section).
3. I took the 138 screens out of a **throwaway copy** of the game. That copy compiles. All 209 views of the finished interface open in it, and
   163 of 163 Stage 5 checks pass. Ren'Py's own error check names only three new things, all inside the unused pages of the
   controller add-on (group 4): they call each other, so those lines would go with them.

## 1. Replaced by a redesigned screen (57 screens, 4858 lines)

Each one kept its old code under a name with `_legacy` at the end while the new screen was built and approved.

| File | Old screens | Lines | Why it is no longer needed |
|---|---|---|---|
| `achievements.rpy` | `achievement_popup_legacy` | 29 | Stage 0: `achievement_popup` in `eui_overlays.rpy` shows a reached achievement. |
| `custom_main_menu.rpy` | `main_menu_legacy` | 137 | B1: `main_menu` in `eui_main_menu.rpy`. |
| `showmenu.rpy` | `showmenu_legacy` | 70 | B1: `showmenu` (pause menu) in `eui_overlays.rpy`. |
| `screens.rpy` | `confirm_legacy`, `notify_legacy`, `history_legacy` | 66 | B1 and B3: `confirm`, `notify` in `eui_overlays.rpy`, `history` in `eui_history.rpy`. |
| `custom_preferences.rpy` | `preferences_legacy` | 179 | B2: `preferences` in `eui_settings.rpy`. |
| `custom_save_files.rpy` | `save_legacy`, `load_legacy` | 6 | B3.2: `save` and `load` in `eui_saves.rpy`. |
| `custom_credits_menu.rpy` | `extra_credits_board_legacy` | 73 | B3.2: `extra_credits_board` in `eui_credits.rpy`. |
| `script.rpy` | `mc_profile_setup_legacy`, `intro_press_any_to_continue_legacy` | 266 | B3.2 and Stage 5: `mc_profile_setup` in `eui_profile.rpy`, `intro_press_any_to_continue` in `eui_controller.rpy`. |
| `custom_news_updates.rpy` | `news_updates_legacy`, `news_updates_detail_legacy` | 127 | Stage 1: `news_updates` in `eui_news.rpy` shows the list and the post on one page. |
| `custom_roadmap_updates.rpy` | `roadmap_updates_detail_legacy` | 53 | Stage 1: `roadmap_updates_detail` in `eui_news.rpy`. |
| `custom_extra_menu.rpy` | `extra_menu_legacy`, `gallery_menu_legacy`, `extra_image_gallery_legacy`, `extra_character_gallery_legacy`, `extra_image_gallery_grid_legacy`, `extra_gallery_lightbox_legacy`, `extra_credits_legacy` | 679 | Stage 1: `extra_menu` in `eui_extras.rpy`, the gallery with its full view in `eui_gallery.rpy`, `extra_characters` in place of the character gallery, credits as above. |
| `custom_dlc_menu.rpy` | `extra_dlc_menu_legacy` | 198 | Stage 1: `extra_dlc_menu` in `eui_dlc.rpy`. |
| `custom_secrets_codes.rpy` | `secret_codes_legacy` | 102 | Stage 1: `secret_codes` in `eui_vault.rpy`. |
| `custom_inventory_menu.rpy` | `inventory_menu_legacy`, `inventory_character_detail_legacy` | 1314 | Stage 2: the Player Hub, `inventory_menu` in `eui_hub.rpy`, with the characters as one of its pages. |
| `exploration.rpy` | `ell_world_room_legacy`, `ell_world_tutorial_legacy`, `ell_world_map_legacy`, `ell_world_wait_legacy`, `ell_world_help_legacy` | 280 | Stage 3: the same names without `_legacy` in `eui_world.rpy`. |
| `day1_intro.rpy` | `bedroom_day1_screen_legacy`, `day1_secret_discovered_popup_legacy`, `day1_game_ui_popup_legacy` | 267 | Stage 3: the same names in `eui_day1.rpy`. |
| `pc_desktop.rpy` | `ell_world_pc_legacy`, `ell_pc_content_legacy`, `ell_pc_personalise_legacy`, `ell_pc_button_legacy` | 283 | Stage 3: the desktop in `eui_pc.rpy`. |
| `ellrijord_memory_ui.rpy` | `ell_memory_setup_legacy`, `ellrijord_memory_screen_legacy`, `ell_memory_card_legacy`, `ell_memory_card_button_legacy`, `ell_memory_companion_legacy`, `ell_memory_instructions_legacy`, `ell_memory_restart_confirm_legacy` | 198 | Stage 4: Memory in `eui_memory.rpy`. |
| `fishing_ui.rpy` | `ell_fishing_setup_legacy`, `ell_fishing_tutorial_legacy`, `ell_fishing_rules_legacy`, `ell_fishing_play_legacy`, `ell_fishing_results_legacy`, `ell_fishing_journal_screen_legacy` | 193 | Stage 4: fishing in `eui_fishing.rpy`. |
| `minigame_core.rpy` | `ell_minigames_menu_legacy` | 15 | Stage 4: `ell_minigames_menu` in `eui_games.rpy`. |
| `controller_callbacks.rpy` | `controller_disconnected_prompt_legacy`, `controller_reconnected_prompt_legacy` | 28 | Stage 5: the same names in `eui_controller.rpy`. |
| `controller_input.rpy` | `onscreen_keyboard_legacy` | 171 | Stage 5: `onscreen_keyboard` in `eui_controller.rpy`. |
| `controller_remap_screens.rpy` | `_gamepad_select_legacy`, `_gamepad_control_legacy` | 124 | Stage 5: the same names in `eui_controller.rpy`. |

## 2. Parts only those old screens used (63 screens, 2268 lines)

| File | Old screens | Lines | Why it is no longer needed |
|---|---|---|---|
| `buttons.rpy` | `ui_rect_icon_button`, `ui_rect_text_button`, `ui_news_tile_button`, `ui_png_button` | 181 | Buttons with painted backgrounds; the kit has `eui_button`. |
| `scrollbars.rpy` | `ui_vscrollbar_for` | 3 | The kit styles the bars itself (`eui_scroll.rpy`). |
| `sliders.rpy` | `ui_slider` | 96 | The kit has `eui_slider`. |
| `tooltips.rpy` | `ui_tooltip_from_rect` | 22 | Tips are words on the page now. |
| `exploration.rpy` | `ell_world_outline` | 10 | The yellow frame around things to click in the old rooms. |
| `custom_credits_menu.rpy` | `credits_entry_card`, `extra_credits_detail` | 68 | Cards and the detail page of the old credits. |
| `custom_extra_menu.rpy` | `gallery_card` | 143 | Card of the old gallery. |
| `custom_main_menu.rpy` | `main_menu_now_playing`, `main_menu_icon_tile`, `main_menu_mode_button` | 62 | Parts of the old main menu. |
| `custom_news_updates.rpy` | `news_tile` | 30 | Card of the old news page. |
| `custom_roadmap_updates.rpy` | `roadmap_phase_items`, `roadmap_phase_card` | 47 | Parts of the old roadmap. |
| `custom_save_files.rpy` | `custom_file_slots` | 119 | The page behind the old save and load. |
| `custom_preferences.rpy` | `pref_small_button`, `pref_tiny_button`, `pref_icon_button`, `pref_add_binding_button`, `pref_hub_panel`, `pref_hub_slider_row`, `pref_particles_overlay` | 143 | Parts of the old settings. |
| `access_tab.rpy` | `preferences_tab_access` | 68 | Page of the old settings. |
| `audio_tab.rpy` | `preferences_tab_audio` | 105 | Page of the old settings. |
| `display_tab.rpy` | `preferences_tab_display` | 92 | Page of the old settings. |
| `visuals_tab.rpy` | `preferences_tab_visuals`, `pref_interface_panel`, `pref_interface_option_button`, `pref_interface_cursor_tile`, `pref_interface_window_tile`, `pref_interface_slider_row` | 319 | Page of the old settings and its parts. |
| `controls_tab.rpy` | `preferences_tab_controls`, `pref_controls_button`, `pref_controls_tab_button`, `pref_controls_text_chip`, `pref_controls_toggle_row`, `pref_controls_dual_toggle_row`, `pref_controls_status_row`, `pref_controls_restore_overview_row`, `pref_controls_status_chip_row`, `pref_controls_axis_row`, `pref_controls_slider_row`, `pref_controls_reference_rows`, `pref_controls_binding_filter_button`, `pref_controls_binding_slot_cell`, `pref_controls_remaps_panel`, `pref_controls_binding_details_panel`, `pref_controls_quick_help_panel`, `pref_controls_tuning_panel`, `pref_controls_stick_meter`, `pref_controls_input_icon`, `pref_controls_input_test_panel`, `pref_controls_gamepad_setup_panel`, `pref_controls_keyboard_panel`, `pref_controls_restore_panel` | 701 | Page of the old settings and its parts. Only the screens would go: the functions in this file are used by the new Controls page. |
| `ellrijord_memory_ui.rpy` | `ell_memory_stat` | 12 | Counter on the old Memory board. |
| `minigame_core.rpy` | `ell_minigame_shell`, `ell_minigame_controls` | 19 | Frame and buttons of the old minigames. |
| `minigame_ui.rpy` | `ell_minigame_button`, `ell_minigame_icon_button` | 28 | Buttons of the old minigames. |

## 3. Drafts and leftovers that never had a way in (13 screens, 337 lines)

| File | Old screens | Lines | Why it is no longer needed |
|---|---|---|---|
| `screens.rpy` | `main_menu_old`, `navigation`, `game_menu`, `about`, `file_slots`, `save_stock`, `load_stock` | 198 | The screens every new Ren'Py project starts with. Nothing opens them: menus here open one another directly. |
| `custom_extra_menu.rpy` | `extra_music_gallery`, `extra_achievements` | 58 | Earlier drafts. The Music Room and the achievements page took their place before this redesign. |
| `custom_notification.rpy` | `custom_notification` | 46 | The painted notification. `pm_notify` shows the compact one since Stage 0 and only still asks for this one to be closed; that line would go too. |
| `mobile_input.rpy` | `name_input_screen` | 25 | A name box for phones from an earlier version. The name is typed on the character page. |
| `special_labels.rpy` | `press_any_button` | 6 | An earlier "press any button" screen that no label shows. |
| `eui_news.rpy` | `news_updates_detail` | 4 | Mine: a second name for the new page, in case something still opened the old detail page. Nothing does. |

## 4. Pages of the controller add-on the game doesn't use (5 screens, 250 lines)

These came with "Controller Support Expansion for Ren'Py". The add-on stays, and so does its credit. If you would rather keep the add-on complete,
leave this group out; it does no harm.

| File | Old screens | Lines | Why it is no longer needed |
|---|---|---|---|
| `controller_input.rpy` | `onscreen_numpad`, `naming_screen`, `key_footer` | 139 | The add-on's number pad, its example page for names, and their row of button signs. The game never asks for a number only. |
| `controller_remap_screens.rpy` | `controller_remap`, `listen_remap` | 111 | The add-on's own page for changing buttons. The new Controls page does this and asks before it changes anything (B2.1). |

## Would go with them

- `default run_ui_test_demo` and the two lines at the start of the story that look for a label `ui_test_demo` (bug #22). The label doesn't exist.
- Helper functions, styles and transforms that only these screens use. I would list them once you have approved the screens, and check each the
  same way.
- **Pictures stay.** Old backgrounds and buttons in `game/gui/` may be your source art. I would only list them, never delete them, without
  a separate yes from you.

## Not on the list, although they look unused

| Screens | Why they stay |
|---|---|
| `music_room`, `music_room2`, `music_room3_legacy`, `music_room4`, `music_room5`, `select_music_room_layout` | You asked for the five old layouts to stay in developer builds. |
| `achievement_gallery_legacy` | Opened by a developer button on the achievements page, for testing. |
| `eui_showcase` and its pages | The kit's sample pages for developers. They are left out of public builds. |
| `eui_panel`, `eui_tabs`, `eui_scroll` and nine other kit parts | Parts of the approved kit, ready for later screens. Most are shown on its sample pages. |
| `ell_world_wait`, `ell_world_help`, `ell_minigames_menu` and their parts | In use. They are opened through built-up names, which the script can't follow. |
| `quick_menu` for touch screens | Ren'Py uses it on phones and tablets by itself. It has the old look (see the review, "Left as it is"). |

## If you approve

I would remove one group at a time, each in its own commit, run every automated test after each, and compare all screens with the pictures from
before. The old code stays in the git history, and the tag of this stage keeps a complete copy.
