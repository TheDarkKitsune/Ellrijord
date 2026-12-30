# UI Pass 2 — pre-existing bug register

These bugs were already in the game before UI Pass 2 started (baseline `ui-pass2-baseline`, `a547cde`, plus
the owner's work-in-progress commit `195537c`). **None of them was fixed in Phase A**, which changed nothing a
player sees. Fixes made since then are marked in the Status column. Each row names the phase whose screen work touches the code involved. A fix that changes game
logic, saved data or content is proposed at that phase and made only with the owner's approval.

## Open on 30 December 2026

| | What | Waits for |
|---|---|---|
| #17 | A path in the settings of your editor (VS Code) that doesn't exist | owner; not part of the game |
| #22 | A leftover call to a test that doesn't exist; harmless | the list of [old screens](phase-C/stage5/OLD_SCREENS.md) |
| #29 | Window opacity does nothing in the Classic style; Settings says so | a decision about Classic's look |
| #76 | Seven places have no picture of their own | the owner's pictures |
| #101 | Letters with accents can't be typed with a controller | [backlog](FEATURE_BACKLOG.md#controller-and-touch) |
| #102 | The quick menu for touch screens has the old look | [backlog](FEATURE_BACKLOG.md#controller-and-touch) |
| #103 | Messages about new bag slots are English only; nothing calls them yet | [backlog](FEATURE_BACKLOG.md#inventory) |
| #11, #18, #19 | Old texts with wrong spelling. Players no longer see them | the list of [old screens](phase-C/stage5/OLD_SCREENS.md) |

Starlit Paws (#6) has [its own list](STARLIT_PAWS.md). Settings that never did anything (#33, #34, #41) are hidden, their values kept. What has to be settled before a release is in
[RELEASE_BLOCKERS.md](RELEASE_BLOCKERS.md).

**Severity:**
- **High:** loses player data, blocks progress or may crash.
- **Medium:** visibly wrong, or a developer tool exposed to players.
- **Low:** cosmetic, or a code-health issue.

**Found:**
- *audit*: the Phase 0 audit (2026-12-20).
- *A-lint*: the baseline lint report.
- *A-text*: the Phase A check of the language tables.
- *A-shots*: the Phase A "before" screenshots.

| # | Where | Issue | Sev. | Found | Planned | Status |
|---|---|---|---|---|---|---|
| 1 | `scripts/script.rpy:52,64-73` | `finalize_mc_profile()` calls `set_mc_gender()`, which overwrites the first name the player typed with Akari or Kaito. | High | audit | B1, approved as a separate fix. | **fixed in B1**: the typed name (trimmed) is restored after the pronouns are set. An empty or blank name still becomes Akari or Kaito. The dead "Feniks" fallback, which `set_mc_gender()` always overwrote, is gone. Switching route on the profile screen still resets the name field to that route's default; the code comment there says this is intended. Test: `tools/test_mc_profile.py` drives the real screen's route button, input value and Confirm button for 5 cases and checks the stored name, `[mc_first_name]` in dialogue, the speaker name, the pronouns and `mc_profile_done`. On the unfixed code, 3 of the 5 cases fail. |
| 2 | `custom_inventory_menu.rpy:1157-1158` | Opening the hub runs `inventory.ensure_shape(28, 7, False)`. This re-locks slots and drops any extra slots, including their items. | High | audit | D4 (Inventory). Ask before changing the call. | **fixed** in `380d373`: a bag only ever grows |
| 3 | `custom_secrets_codes.rpy` | FOGRESET and MUTEVAULT wipe the collectibles, gallery and music unlocks without confirmation. VOIDMODE sets a flag that nothing reads. | High | audit | C7. Route both codes through the new confirm modal. Report VOIDMODE to the owner. | **fixed** in `4a4b88f` and `96313e7`: asks first, clears what it names, can be undone, developer builds only; VOIDMODE is not offered |
| 4 | `custom_dlc_menu.rpy:217-368` | **Developer tool exposed to players.** The DLC "Dev" ownership panel is visible to everyone. Free DLC starts unowned, so neither story can be played without that panel. `academy_window_pack` is never granted. | High | audit, A-shots | C6, after decision D-C4. Gate the panel behind `config.developer` and decide the real ownership rules. Gating it before D-C4 would lock players out of both stories. | **fixed** in `7fc7a3c`: finished free stories for everybody, the panel only in developer builds |
| 5 | `achievements.rpy:627` | Achievements Close uses `Return()`, while every other Extras page uses `ShowMenu("extra_menu")`. | Low | audit | C4 | **fixed in Phase C, C4**: every way out of Achievements leads to Extras |
| 6 | Starlit Paws DLC | `audio/Ambience/Wind Soft.wav` and `Dream_Meadow_Ambience.wav` don't exist (lint, 4 warnings). The paw-print counter is never set, so the secret epilogue can't be reached. **Found in B3.2.1:** none of the ten backgrounds that the story shows is in the project either, so an "image not found" text appears in their place. | High | audit, A-lint | Outside the UI scope (DLC content). The owner supplies the audio and decides the counter. | **moved** to `STARLIT_PAWS.md`: unfinished on purpose, says "Coming soon" since `7fc7a3c` |
| 7 | `custom_save_files.rpy` | Autosaves and quick saves can't be seen on the load screen. Playtime is written before the confirm prompt, so a cancelled save still changes it. | Medium | audit | B3 (save/load) | **first half fixed in B3**: quick saves and autosaves have their own pages. The play time players see now comes from the save itself. **Second half (#7b) fixed in B3.2.1:** the table changes only after the save or the deletion has worked. Cancelling or failing changes nothing. Play times already lost can't be brought back. |
| 8 | several | `credits_entries`, the gallery lists and `save_ui_selected_slot` are `default` (stored in every save) rather than `define`. Old saves carry stale copies. | Low | audit | B3 and C3. Ask first, because changing `default` to `define` affects how old saves load. | **fixed in B3.2.1**: the lists are `define`d under new names (`CREDITS_ENTRIES`, `GALLERY_…`), after checking that nothing changes them during play. `save_ui_selected_slot` stays as it is: it is the state of a screen, not content. |
| 9 | Gallery | Empty categories are filled with 12 fake "unlocked" tiles that show the main-menu art. | Medium | audit | C3. Replace them with an honest empty state. | **fixed in Phase C, C3**: an empty category says that the game has no pictures there yet |
| 10 | `options.rpy:70-71` | `config.thumbnail_width` and `config.thumbnail_height` are defined twice (also in `gui.rpy:236-237`). Two lint warnings. | Low | audit, A-lint | E | **fixed in Stage 5** (`f3ec73c`): the size is set in one place |
| 11 | `lang/de_de`, `fr_fr`, `pt_br` | Six values contain a literal `\n` that shows on screen as "\n": `news_summary`, the five news bodies and `extra_image_gallery_body`. es_es is correct. | Medium | audit, A-text | C1 (News) and C3 | no longer seen by players: the pages that show these texts were replaced in Stage 1. The texts go with the [old screens](phase-C/stage5/OLD_SCREENS.md), once the owner approves the list |
| 12 | Music room | **Developer tool exposed to players.** The "LAYOUT SELECT" panel (Layout 1–5) appears in the shipping screen. | Medium | audit, A-shots | C5. Limit it to `config.developer`. | **fixed** in `76de749`: only in developer builds; see `MUSIC_ROOM_PANEL.md` |
| 13 | `custom_preferences.rpy:1404-1518` | Reset to defaults sets `text_cps` and `afm_time` to `None`, so a crash on the next slow text is likely (untested). There is no confirmation. | High | audit | B2 | **fixed in B2**: reset now runs the engine's own reset (text speed 0, auto-forward 15) and asks first, with the warning prompt. Checked by `test_ui_b2.py`. |
| 14 | `custom_preferences.rpy:1387` | Mute All writes the `"sound"` mixer instead of `"sfx"`, so sound effects and ambience are not muted. | Medium | audit | B2 | **fixed in B2**: Mute all mutes every mixer, sound effects and ambience included, and the old helper does the same. |
| 15 | Audio and Access tabs | The self-voicing ducking value is inverted and appears twice. Reset sets it to 0.0, which is full silence. | Medium | audit | B2 | **fixed in B2**: one slider, on Accessibility, worded as "other audio while reading" so 100 % means unchanged. Reset gives the engine default, 50 %. |
| 16 | `controls_tab.rpy:35-59` | The keyboard shortcut list is hard-coded and partly wrong. | Low | audit | B2 (decision D-B7: read it from `config.keymap`) | **fixed in B2**: the shortcut lists are read from `config.keymap`; the roaming and Settings keys come from the screens that handle them. |
| 17 | `.vscode/settings.json` | The warp setting points at a missing `d:/WorkSpaces/RenPy/renpy-8.5.3-sdk`. The working SDK is `C:\Users\Galax\Desktop\renpy-8.5.1-sdk`, which is really 8.5.3. | Low | audit | Owner's editor setting; not game code. | open |
| 18 | `lang/de_de`, `fr_fr`, `es_es`, `pt_br` | **No diacritics at all.** 0 of 179 values per language contain a non-ASCII letter, for example "MUSIKLAUTSTARKE" (Musiklautstärke), "Uberspringen" (Überspringen), "Francais (FR)", "Espanol (ES)", "Portugues (BR)", "Parametres", "Galeria de imagenes". Lora and Nunito contain every accented letter these languages need (checked in Phase A), so correct spelling now displays properly. | Medium | A-text | Per screen in B–D, as each screen's strings are moved to the new layout. Corrected spellings go to the owner or a translator for review. Full language QA in E. | no longer seen by players: every text of the new screens is spelled with its accents, and none of the old values is shown (checked in Stage 5 on every screen in German). The old values go with the [old screens](phase-C/stage5/OLD_SCREENS.md). The review by a native speaker stays open (M4) |
| 19 | all five language tables | About 81 values per language, English included, are stored in capitals (for example "MUSIC VOLUME", "SKIP UNSEEN TEXT"). The redesign uses sentence case and the brief says not to force uppercase; only rose group labels are capitalised, at display time. | Low | A-text | Per screen in B–D. The new screens use sentence-case values, and the old screens are retired with them. | no longer seen by players, as #18 |
| 20 | `lang/de_de`, `fr_fr`, `es_es`, `pt_br` | `mm_twilight_mode` and `mm_tip_twilight_mode` are missing, so the twilight toggle falls back to English. The Phase A showcase shows "[en] TwilightMode" there. | Low | A-text | B1 (main menu) | **fixed in B1**: all five tables now have both keys ("Dämmerungsmodus", "Mode crépuscule", "Modo crepúsculo"). Every table now has the same 224 keys. |
| 21 | `backend/controller_support/controller_input.rpy:112` | `"<>,.?/\|"` is an invalid escape sequence. Python 3.12 prints a SyntaxWarning at every start, and a future Python will reject it. | Low | A-lint | E (one-character fix: a raw string) | **fixed in Stage 5**: the character list of the on-screen keyboard is spelled correctly, and Python no longer warns |
| 22 | `scripts/script.rpy:4,387` | `default run_ui_test_demo = True`, but the label `ui_test_demo` doesn't exist. The call is guarded by `renpy.has_label`, so it's harmless, but lint reports it. | Low | A-lint | E (remove or set False, with approval) | open; harmless. On the [list for removal](phase-C/stage5/OLD_SCREENS.md) that waits for the owner |

### Found during B1

| # | Where | Issue | Sev. | Found | Planned | Status |
|---|---|---|---|---|---|---|
| 23 | `custom_menus/custom_preferences.rpy:509-512` | The dialogue HUD hides the side portrait of any speaker whose name matches the player's typed name. Until bug #1 was fixed, the typed name never survived, so this couldn't happen. Now a player who names themselves after a cast member (for example "Aria") would lose that character's portrait whenever she speaks. | Low | B1 | D (dialogue HUD), by comparing the speaker object instead of the name. **Approved by the owner after the B1 review.** | **fixed in Stage 5** (approved by the owner after the B1 review): the game asks who speaks, not what the name is. Tested in `test_ui_c5.py`, `work:namesake` |

### Found in the B1 review

| # | Where | Issue | Sev. | Found | Planned | Status |
|---|---|---|---|---|---|---|
| 24 | `gui/inventory_system/inventory_core.rpy:65` | When an add only partly fits, the toast said "Inventory full. Added Notebook x2." It never said how many items didn't fit, and those are discarded. | Medium | B1 review | B1 correction | **fixed in B1 review**: "Added Notebook x1. 1 more didn't fit." The discard itself is unchanged (no gameplay change). Partial removals say how many weren't there. |
| 25 | `inventory_core.rpy` | Every inventory toast was English only. | Low | B1 review | B1 correction | **fixed in B1 review**: eight `inv_*` keys in all five tables. Item names stay as the item data gives them. |
| 26 | `scripts/day1_intro.rpy:537-543` | The day 1 toast always said "Added School Uniform." whatever the three adds returned. Harmless today, because the inventory always has room at that point. | Low | B1 review | B1 correction | **fixed in B1 review**: the same three adds in the same order; the toast reports a full, partial or failed add. |
| 27 | `minigames/fishing_ui.rpy:69` | "Collect stored fish" shows no message when the inventory is full, so nothing seems to happen. The fish stay safely in storage. | Low | B1 review | C13 | **fixed in Stage 4**: a message says how many were collected and how many stay at the lake. Tested in `test_ui_c4.py`, `work:rules` |
| 28 | `minigames/fishing.rpy` | The fishing result count includes fish carried over from earlier sessions, so it can overstate a session's catch. | Low | B1 review | C13 | **fixed in Stage 4**: fish kept from earlier sessions have a line of their own. What goes into the inventory is the same. Tested in `test_ui_c4.py`, `work:rules` |
| 29 | `custom_preferences.rpy` (`pref_dialogue_window_background`) | The Classic dialogue window uses `max(0.96, opacity)`, so the text box opacity slider does nothing in Classic. KOMIC honours it down to 58 %. | Low | B2 | B2: the Settings slider says so when Classic is chosen, instead of looking broken. Changing Classic's look needs approval. | open (explained in Settings: Classic shows "Solid" and a note instead of a slider that does nothing) |

### Found during B2 (Settings)

Controller fixes need a physical controller to confirm; see `docs/ui_pass2/phase-B2/HUMAN_TESTS.md`.

| # | Where | Issue | Sev. | Found | Planned | Status |
|---|---|---|---|---|---|---|
| 30 | `preferences_tabs/controls_tab.rpy` (RESTORE DEFAULT) | Restoring one action's default buttons looked the action up in `DEFAULT_BINDINGS`, which is keyed by button, so it restored nothing. | Medium | B2 audit | B2 | **fixed in B2**: `eui_remap_restore` inverts the table and adds the defaults before removing the extras, so a required action is never left without a button. |
| 31 | `controls_tab.rpy` (edited count) | The "edited" count used the same wrong lookup, so it was wrong whenever anything had been changed. | Low | B2 audit | B2 | **fixed in B2**: each action is compared with its real defaults and marked "Changed". |
| 32 | `controls_tab.rpy` (input probe) | The input probe only ever saw keyboard and mouse input; it never showed a controller button. | Low | B2 audit | B2 | **fixed in B2**: the one input test reads controller buttons through `renpy.map_event` and names the actions the saved bindings give them. Needs a physical check. |
| 33 | `controls_tab.rpy` (stick sensitivity) | The sensitivity number was shown as `5 - value`, so it ran backwards. | Low | B2 audit | B2 | hidden with #34; value kept |
| 34 | `controls_tab.rpy` (stick inversion, sensitivity, dead zone) | Nothing in the game reads these three settings: there are no stick events. The sliders changed saved values with no effect. | Medium | B2 audit | B2 (D-B6) | **hidden in B2**; the saved values are kept and Reset still resets them. |
| 35 | `controls_tab.rpy` (Hold to skip) | Hold to skip only took effect after the keymap was rebuilt for some other reason. | Low | B2 audit | B2 | **fixed in B2**: the toggle rebuilds the controller keymap at once. |
| 36 | `custom_preferences.rpy` (`reset_preferences`) | The Settings footer reset never reset controller buttons (wrong `reset_to_default` lookup). | Medium | B2 audit | B2 | **fixed in B2**: the reset calls `pad_remap.reset_to_default` with the screen's remapper. |
| 37 | `controller_remap.rpy` (`listen_remap`) | The listening prompt had no way to cancel, and showed the old remap screen behind it. | Medium | B2 audit | B2 | **fixed in B2** for Settings: the kit prompt has Cancel, and Esc cancels. B2.1 added a way out with only a controller: the prompt closes by itself after 10 seconds, and a pressed button is shown first, so B (Circle) can cancel. |
| 38 | `controls_tab.rpy` (search field) | The action search field took focus by default and swallowed the arrow keys, so keyboard navigation stopped on it. | Low | B2 audit | B2 | **fixed in B2**: the search is gone; the 12 actions are grouped instead. |
| 39 | `controls_tab.rpy` (Calibrate) | Calibrate was enabled with no controller connected. | Low | B2 audit | B2 | **fixed in B2**: enabled only with a controller. |
| 40 | `custom_preferences.rpy` (`reset_preferences`) | The old reset called `renpy.reset_preferences`, which doesn't exist, so most engine preferences (volumes, mutes, transitions, text size, ducking) were never reset. | High | B2 audit | B2 | **fixed in B2**: the reset now does what the engine's own `Preference("reset")` does, then the game's own settings. |
| 41 | `controls_tab.rpy` (vibration, trigger effects) | `controller_vibration` and `trigger_effects` are saved but nothing uses them. | Low | B2 audit | B2 (D-B6) | hidden in B2; values kept. A real feature needs approval. |
| 42 | `screens.rpy` (`screen quick_menu` with KOMIC) | With the KOMIC window, the quick menu's buttons are drawn on top of KOMIC's own icon row at the bottom right, so the two sets overlap. Seen in the B2 preview check (`probe-say-komic.png`). | Low | B2 | B3 (quick menu and dialogue) | **fixed in B3**. Cause, confirmed in the story itself: two screens drew a quick menu at once, KOMIC's own six icons inside `screen say` and the shared seven in `screen quick_menu`. Now `quick_menu` draws one, in the chosen style. KOMIC's has every function either row had. |
| 43 | `ui_kit/screens/eui_main_menu.rpy` (`eui_announce_track`) | The main menu's "Now playing" note could appear over Settings. The likely cause is Ren'Py evaluating the menu screen while Settings predicts its "Main menu" button (not confirmed). Introduced in B1. | Low | B2 | B2 | **fixed in B2**: the note is shown only while the main menu is on screen, and Settings hides it when it opens. **Completed in B3**: it stayed for up to 4 seconds when Settings, Load or Credits took the menu's place directly. |
| 44 | `ui_kit` widgets, `eui_settings.rpy` | At 150 % text and spacing: titles crossed their hairline, the select chevron stretched, Done and the chosen-action column left the panel, and several labels passed their buttons' edges. | Medium | B2 | B2 | **fixed in B2**; the list is in the status file under "Large text review". |
| 45 | `lang/{fr_fr,es_es,pt_br}.rpy` (`lang_name`) | The language names had no accents (Francais, Espanol, Portugues). | Low | B2 | B2 | **fixed in B2**. Display text only; the saved language codes are unchanged. |
| 46 | `eui_settings_logic.rpy` (`EuiInputTest`) | After a language change, the input test still showed its last result in the old language. | Low | B2 | B2 | **fixed in B2** |
| 47 | `eui_settings.rpy` (scrolling pages) | Keyboard and controller focus could not reach a control below the visible part of a scrolling page: Ren'Py only moves focus to controls that are in view, and a scrolling area never follows the focus. Controller buttons was affected at normal text size, every page at large text. Introduced in B2. | High | B2.1 | B2.1 | **fixed in B2.1** (`eui_scroll.rpy`): focus moves through the whole page and scrolls it. The `reach` test walks every page. |
| 48 | `eui_settings.rpy` (window opacity) | The retired window styles showed an opacity slider that changed nothing you could see, because they are drawn as Classic. | Low | B2.1 | B2.1 | **fixed in B2.1**: only KOMIC has the slider; the others say their opacity is built in. |
| 49 | `eui_settings_logic.rpy`, `controller_remap.rpy` | Changing Button 1 moved the new button to the end of the list. While a layout lacked a required button, new conflicts were not noticed. | Medium | B2.1 | B2.1 | **fixed in B2.1** |
| 50 | `controller_remap.rpy` (`extra_menu`) | An event that only the old remap screen uses was "required" and bound only to Y. Giving Y to a menu action such as Confirm left a layout that could never be saved, with no way to see why. | Medium | B2.1 | B2.1 | **fixed in B2.1**: the event is no longer required. |
| 51 | `controller_remap.rpy` (missing actions) | The message about actions without a button used internal English titles in every language. | Low | B2.1 | B2.1 | **fixed in B2.1** |
| 52 | `eui_settings.rpy` (Ambience) | The slider moved in smaller steps than the 10 % steps the game plays, so its number could differ from what was heard. | Low | B2.1 | B2.1 | **fixed in B2.1** |
| 53 | `screens.rpy` (`screen say`, KOMIC) | At large text, KOMIC dialogue runs off the bottom of the screen, so the end of a line can't be read (`probe-say-komic-text-150.png`). The window has a fixed height. Classic grows and is fine. | High | B2.1 | B3 (dialogue) | **fixed in B3** (`eui_dialogue.rpy`): the window grows upwards; a line too long even for that turns its pages. Checked by `test_ui_b3.py`, parts `stress` and `paging`. |
| 54 | `screens.rpy` (`screen choice`, KOMIC) | KOMIC's choice text is dark mauve on a dark pill and very hard to read. Its pill is also narrower than the button, so long choices sit off centre. High contrast now replaces both. | High | B2.1 | B3 (choices) | **fixed in B3**: light text on dark shapes that grow with their words (14.4:1 over a white scene), with a coral and cream edge on the one in focus. High contrast was fixed in B2.1. |
| 55 | `screens.rpy` (`screen choice`, both styles) | From about five choices, or with long ones at large text, choices left the top or bottom of the screen and could not be read or reached. The story has two or three short ones, so players have not met this. | Medium | B3 | B3 | **fixed in B3**: choices grow with their words, and a list that is too tall scrolls and follows the keyboard and controller. |
| 56 | `screens.rpy` (`screen say`, Classic) | Lines of about 300 letters or more at 150 % size and spacing ran off the top of the screen, and a very long name pushed its line off. The longest line in the story has 165 letters and was fine. | Low | B3 | B3 | **fixed in B3**: such a line turns its pages, as in KOMIC. |
| 57 | `screens.rpy` (quick menu, both styles) | Most quick-menu buttons had no name for reading aloud, and the hints over Classic's were English in every language. | Medium | B3 | B3 | **fixed in B3** in five languages. |
| 58 | `screens.rpy` (quick menu, Classic) | Left and Right skipped every other button: neighbours overlap by a pixel of rounding, and Ren'Py passes over controls that overlap. Skip and Save could not be reached. | Medium | B3 | B3 | **fixed in B3** (`keyboard_focus_insets`). Nothing moved. |
| 59 | `screens.rpy` (Auto-Forward and Skipping signs) | The sign lay over the end of long Classic lines, more so at large text. | Low | B3 | B3 | **fixed in B3**: it moves above the window when words would run under it. |
| 60 | Classic's artwork (`choice_hover_background.png`, the dialogue window) | Over very bright scenes, white words on the choice in focus reach 3.1 to 4.3:1, and the end of long dialogue lines about 2.3:1 beside its dark outline. The aim is 4.5:1. Older than Pass 2; high contrast fixes both. | Low | B3 | B3 | **fixed in B3** at the owner's request: copies of the two pieces, darker only behind the words, measured at 4.5:1 or more over white. The originals are unchanged. A choice not in focus, whose outermost ends reached 3.8:1, was **fixed in B3, second part**: 5.2:1 or more. |
| 61 | `screens.rpy` (`screen history`) | The history screen only said "History is disabled.", although the game keeps the last 250 lines. | Medium | B3 | B3 | **fixed in B3**: a real history screen, reached from the pause menu and the Ellrijord quick menu. |
| 62 | `controller_remap.rpy` (`history`) | "Open History" is a controller action (left trigger), but nothing listened to it. | Low | B3 | B3 | **fixed in B3**: it opens history from the story, and closes it. |
| 63 | `scripts/script.rpy` (`mc_profile_setup`) | A name could be anything, also signs only, or letters the story's fonts can't draw. Changing the character threw away a typed name. | Medium | B3 | B3 | **fixed in B3**: such names are refused with the reason; a typed name is kept. |
| 64 | `custom_credits_menu.rpy` | Credits opened from the main menu went back to Extras. | Low | B1 | B3 | **fixed in B3**: back to where it was opened. |
| 65 | `lang/{de_de,fr_fr,pt_br,es_es}.rpy` | "Save Time" was translated as "save yourself some time" in German, French and Portuguese, and German called an empty slot a socket. Accents were missing in Spanish and Portuguese. | Low | B3 | B3 | **fixed in B3**; a native speaker should still check them. |
| 66 | `controller_input.rpy` (on-screen keyboard) | Its font draws small letters as capitals, so a name typed with a controller couldn't be read as it was. | Low | B3 | B3 | **fixed in B3** with the kit's fonts. |

### Found during B3.2.1

| # | Where | Issue | Sev. | Found | Planned | Status |
|---|---|---|---|---|---|---|
| 67 | `custom_secrets_codes.rpy` (STARFALL) | The code hands whole gallery entries to a function that expects a file name. Using it stops the game with an error instead of unlocking the secret pictures. Confirmed in a throwaway copy. The screen itself lists this code for players. **By the code, also:** the Secret Images card stays locked afterwards, because it has its own switch (`persistent.secret_unlocked`). | High | B3.2.1 | With #3 | **fixed** in `96313e7`: the pictures and the card that leads to them |
| 68 | `ui_kit/screens/eui_saves.rpy` | Ren'Py's own save action replaces a damaged save without asking. | Medium | B3.2.1 | B3.2.1 | **fixed in B3.2.1**: everything in a slot is asked about |
| 69 | `ui_kit/screens/eui_credits.rpy` | Credits opened from Extras during a story said "Back to extras" but went to the story. Introduced in B3. No button opens Extras during a story today, so players could not meet it. | Low | B3.2.1 | B3.2.1 | **fixed in B3.2.1** |
| 70 | `ui_kit/screens/eui_saves.rpy` | With all 12 manual slots used, no further save could be made without overwriting one. | High | B3.2.1 | B3.2.1 | **fixed in B3.2.1**: one more page appears when every slot is used |
| 71 | `custom_preferences.rpy` (`pref_confirm_prompts`) | A player who had turned confirmation prompts off was never asked before overwriting, deleting or loading, and no screen offers that setting any more. | Medium | B3.2.1 | B3.2.1 | **fixed in B3.2.1** for those three. Whether the setting should come back is a question for the owner |
| 72 | `game/screens.rpy`, `ui_kit/screens/eui_overlays.rpy` | With confirmation prompts turned off, Ren'Py's safety question about a save from another computer was answered "yes" without the player seeing it. | Medium | B3.2.1 | B3.2.1 | **fixed in B3.2.1**: always asked. Its text is Ren'Py's own, in English |
| 73 | `custom_dlc_menu.rpy`, `custom_extra_menu.rpy`, `custom_secrets_codes.rpy` (2), `music_room.rpy` | Unlock data that can't be read is replaced with an empty list, and that is stored. Found by reading the code; not seen in play. | Medium | plan after B3.2.1 | `serious-bugs/PLAN.md`, step 1 | **fixed** in `4a4b88f`, together with a damaged file of unlocks, which the engine wrote over |
| 74 | `custom_dlc_menu.rpy` | Spring Festival Story and Halloween Event are listed as free DLC but have no story: once owned they say "Owned" and do nothing when chosen. | Medium | plan after B3.2.1 | `serious-bugs/PLAN.md`, step 2 | **fixed** in `7fc7a3c`: they say "Coming soon" |
| 75 | `music_room.rpy`, `music_room3` | **Large text doesn't fit in the music room.** At 150 %: "CATEGORY" is cut off by the edge of the sidebar, the two lines in the sidebar stick out to the right, and the time covers the start of the progress bar. With 150 % line spacing as well: the artist in the player bar is cut off, the cover and the title stick out of the bar over the track list, and the category names sit too high in their buttons. | Medium | #12, 2026-12-23 | C5 | **fixed in Phase C, C5**: the new page fits at every size; the old layouts stay as they are, for developers only |
| 76 | `scripts/exploration.rpy` | Seven of the twelve places have no background picture (school gates, corridor, classroom, courtyard, library, town centre, riverside park); the town map is shown instead. | Medium | Phase C plan | Owner content | open |
| 77 | `custom_inventory_menu.rpy` (character details) | Tsuki's picture shows the "Koikatsu" logo. Release blocker R9. | High | Phase C plan | C8 | **fixed in Stage 2**; the picture file is still in the game, so R9 stays open |
| 78 | `custom_inventory_menu.rpy` (Characters) | The portraits in the list of characters are empty. | Medium | Phase C plan | C8 | **fixed in Stage 2** |
| 79 | All screens in [phase-C/SCREENS.md](phase-C/SCREENS.md) | The high-contrast setting changes nothing on the screens that are not redesigned yet. | Medium | Phase C plan | C1 to C14 | **closed in Stage 5**: every screen players can reach follows the setting |
| 80 | The same screens | Large text overlaps or leaves its box; the list says where. | Medium | Phase C plan | C1 to C14 | **closed in Stage 5**: every screen players can reach fits at 150 % text and 150 % line spacing |
| 81 | `minigames/fishing_displayable.rpy` | The hook follows only the mouse; it can't be played with keyboard or controller. | Medium | Phase C plan | C13 | **fixed in Stage 4** (decision 17): Up and Down, the directional buttons and both sticks move the hook by the same rules. Tested in `test_ui_c4.py`, `work:fishing` and `work:rules` |
| 82 | Free roam, PC, minigames, Player Hub, music room, popups | The interface is only in English, whatever language is chosen. | Medium | Phase C plan | C5 to C13 | **closed in Stage 5**: every screen players can reach is in the chosen language. Names, places, quests, fish, characters, credits and the story stay in English, as decided (decision 16) |
| 83 | `options.rpy:45`, all menus | While one menu page fades into the next (half a second, `config.intra_transition`), Esc and the controller's back button do nothing. A second press works. It was so before Pass 2. | Low | C1 test, 2026-12-23 | C15, or earlier if the owner wants it | **fixed in Stage 5** (`582df39`): Esc and the back button work from the first moment of a page. A double click still presses nothing on the next page. Tested in `test_ui_c5.py`, `work:back` |
| 84 | `custom_inventory_menu.rpy` (`ell_collectible_preview_slots`) | Once a picture frame has been found, opening Paw Prints, Dreams or Relics in the old Player Hub stops the game with an error. | High | Stage 2 pictures, 2026-12-25 | C8 | **fixed in Stage 2**, tested in `test_ui_c2.py` |
| 85 | `day1_intro.rpy:70` | "Picture Frame Collection" starts only when a new frame is found. Frames are remembered for all playthroughs, so a player who has it already never gets the quest in a new game. | Low | Collectibles investigation, 2026-12-25 | with decision 12 | **fixed** on 2026-12-29: frames found before count at once, and the quest starts with them. Tested in `test_ui_c2.py`, `work:totals` |
| 86 | `minigames/ellrijord_memory.rpy`, `ellrijord_memory_ui.rpy` | Memory: a personal best was only kept when the player pressed Finish. Restarting after a finished board lost it. | Medium | Stage 4, 2026-12-29 | C12 | **fixed in Stage 4**: "Play again" keeps the result first. Tested in `test_ui_c4.py`, `work:memory` |
| 87 | `ellrijord_memory_ui.rpy` | Memory: the clock closed and opened the screen each second. A key or button pressed at that moment (about 1 in 40) did nothing. | Low | Stage 4 test, 2026-12-29 | C12 | **fixed in Stage 4**: the clock is drawn again without closing the screen |
| 88 | `pause menu` | B on a controller didn't close the pause menu, while Esc did. | Medium | Stage 5, 2026-12-30 | C15 | **fixed in Stage 5** (`582df39`) |
| 89 | Controller calibration (Ren'Py) | The screen said "Cancel (X)", but X did nothing. | Medium | Stage 5, 2026-12-30 | C14 | **fixed in Stage 5**: X cancels, B goes one step back, A skips |
| 90 | Controller calibration (Ren'Py) | If the file with the setup can't be written (a folder that is read-only), the game stopped with an error. | High | Stage 5, 2026-12-30 | C14 | **fixed in Stage 5**: the game says so and goes on |
| 91 | Choosing a controller (Ren'Py) | When a controller had to be chosen, the game stopped with "Couldn't find file gui/frame.png". | High | Stage 5, 2026-12-30 | C14 | **fixed in Stage 5** by the new screen |
| 92 | Memory, fishing | While a controller was unplugged, the clock of Memory and the lake went on. | Medium | Stage 5, 2026-12-30 | C14 | **fixed in Stage 5**: the game waits |
| 93 | `intro_press_any_to_continue` | "Press any key" reacted to a few keys only. | Low | Stage 5, 2026-12-30 | C14 | **fixed in Stage 5**: any key, any button or a click. Esc, full screen and the like keep their own meaning |
| 94 | `skip_indicator`, `quick_menu` | The sign "Skipping" was drawn twice, one over the other. Both signs had the old look and were English only. | Low | Stage 5, 2026-12-30 | C15 | **fixed in Stage 5** (`13c567c`) |
| 95 | Ren'Py's own messages | The notice after a screenshot, the words self-voicing adds and the menus behind Shift+A and Shift+G were English in every language. | Low | Stage 5, 2026-12-30 | C15 | **fixed in Stage 5**: `game/lang/engine_text.rpy` |
| 96 | Memory, fishing: questions | The safe answer stood on the left there, on the right everywhere else. | Low | Stage 5, 2026-12-30 | C15 | **fixed in Stage 5**: on the right everywhere |
| 97 | Lakekeeper's Journal | A date had another format than the rest of the game. | Low | Stage 5, 2026-12-30 | C15 | **fixed in Stage 5** |
| 98 | Character selection, fishing rods | Self-voicing said "chosen" twice. | Low | Stage 5, 2026-12-30 | C15 | **fixed in Stage 5** |
| 99 | DLC library | The message about a DLC that isn't owned was English in every language. | Low | Stage 5, 2026-12-30 | C15 | **fixed in Stage 5** (`d1bfb40`) |
| 100 | Questions: the safe answer in focus | Contrast 4.44:1; 4.5:1 is needed. Found by measuring. | Low | Stage 5, 2026-12-30 | C15 | **fixed in Stage 5** (`82754c4`): 5.53:1 |
| 101 | On-screen keyboard | Letters with accents (ä, é, ñ) can't be typed with a controller. With a keyboard they can. | Low | Stage 5, 2026-12-30 | later | open, in the [backlog](FEATURE_BACKLOG.md) |
| 102 | `quick_menu` for touch screens | The quick menu for phones and tablets still has the old look. Computers never show it. | Low | Stage 5, 2026-12-30 | later | open, in the [backlog](FEATURE_BACKLOG.md): the redesign covers computers |
| 103 | `inventory_core.rpy:136-153` | Messages about new slots are English only. Nothing in the game calls them yet. | Low | Stage 5, 2026-12-30 | later | open, in the [backlog](FEATURE_BACKLOG.md), with the storage for a full bag |

## Developer tools and release builds

Requirement 9 is that developer-only tools are inaccessible to players in release builds.

- **New in Phase A.** The component showcase (`game/ui_kit/dev/`) opens only when `config.developer` is
  True. That is the case when the game is run from the Ren'Py SDK, and never in a built game, which
  contains `game/script_version.txt`.
  - Its shortcut (Shift+U) is registered only in developer mode.
  - The build rules also leave the whole `game/ui_kit/dev/` folder out of distributions.
  - `tools/test_ui_pass2.py` checks all three: it simulates a release and lints the game without the
    folder.
- **Developer tools that players could see:** #4 (DLC Dev panel) until `7fc7a3c`, #12 (music-room layout selector) until `76de749`.
- **Checked and fine.** There is no `config.console` or forced `config.developer` anywhere in the game, so
  the Ren'Py console and developer menu stay off in built games.

## Pre-existing lint (for reference)

`docs/ui_pass2/baseline_lint.txt`: 320 warnings, 0 script errors, 155 screens.

| Count | Kind | Notes |
|---|---|---|
| 207 | "Could not evaluate … in the who part of a say statement" | Characters created at runtime by `day1_ensure_characters()`. Expected, not a bug. |
| 103 | "… is not an image" | `scene expression` paths and images declared at runtime. |
| 4 | "… is not loadable" | #6 |
| 2 | `config.thumbnail_*` defined twice | #10 |
| 1 each | `_day1_music` filename not evaluable; `hide tsuki` without a declared image; call to the missing `ui_test_demo`; the escape-sequence warning | #22, #21 |

Every Pass 2 checkpoint must add 0 warnings to this list.
