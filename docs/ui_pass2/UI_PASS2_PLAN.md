# Ellrijord UI Redesign — Pass 2 · Implementation plan

Status: **approved 2026-12-20 (decisions D1–D3 as recommended).** Phase A is complete and approved
(2026-12-21). Phase B decisions D-B1 to D-B7 were approved on 2026-12-21. B1 is complete and waits for
review. See
[../UI_PASS2_STATUS.md](../UI_PASS2_STATUS.md) for the current phase, and [UI_KIT_GUIDE.md](UI_KIT_GUIDE.md)
for the kit as built. Phase A renamed the planned `ell_*` / `game/ui_pass2` names to `eui_*` /
`game/ui_kit` (see §3.1).
Companion documents: [UI_PASS2_AUDIT.md](UI_PASS2_AUDIT.md) (facts about the current
game and the kit) and [../UI_PASS2_STATUS.md](../UI_PASS2_STATUS.md) (live progress).

The design pack is visual direction; the current VN is the authority on what exists.
Anything a mockup shows that the game does not have is listed in the audit (§6) and
in "Decisions" below. It will not be faked.

---

## 1. Ground rules for every phase

1. **Keep the original kit's look.** Use the extracted Tsuki's Day Off PNGs (capsule
   buttons, nine-slices, journal paper, tabs, icons, dialogue box and nameplate). Use them
   as nine-slices at their real margins. The mockups stretch several of them
   non-uniformly (see audit §2.4); the game will not.
2. **Build real screens.** Each screen is made from imagebuttons, frames, live text,
   real actions and live game data. Mockup PNGs are never used as backgrounds or
   hotspot maps.
3. **Keep every screen name, signature and hand-off that other code relies on:**
   - Screen names: `main_menu`, `preferences`, `save`, `load`, `confirm`, `say`,
     `choice`, `input`, `quick_menu`, `notify`, `showmenu`, `history`, `news_updates`,
     `extra_menu`, `extra_image_gallery`, `music_room3(mr)`, `achievement_gallery`,
     `extra_dlc_menu`, `extra_credits_board`, `secret_codes`, `inventory_menu`.
   - The signature `extra_gallery_lightbox(image_path, image_list, image_index)`.
   - The `Return(("inventory", None))` contract.
   - The `world_inventory` button id.
   - The `on show` call to `ell_sync_collectible_quests`.
4. **No renamed variables and no story changes.** Per-save `default`s and
   `persistent.*` keys stay as they are, along with achievement IDs, quest IDs, item
   IDs, unlock keys, labels, dialogue and route logic. If new data is needed, it gets
   a new `default` and is added only with approval.
5. **Restyle through new `eui_*` styles** (the UI kit), not by editing shared ones. Free roam, the
   minigames, the PC desktop and credits inherit `news_*`, `inv_*` and `ui_png_button`,
   so those stay untouched.
6. **Keep all five languages working** (en_gb, de_de, fr_fr, es_es, pt_br). New strings go through the existing `L()`
   dictionaries, with an English fallback. Layouts wrap instead of clipping.
7. **Small, reviewable commits on a branch.** Each phase ends at a checkpoint (§5) and
   I stop for your review.

## 2. Branch and checkpoint workflow

Already done (Phase 0):

| Item | Value |
|---|---|
| Baseline tag | `ui-pass2-baseline` → `a547cde` (committed `main`) |
| WIP snapshot (not on any branch) | `refs/backup/ui-pass2-wip-2026-12-20` → `2acc1f2`. It holds `a547cde` plus your uncommitted work (PC desktop, exploration and Day 2 edits, the new logo, docs, tools). |
| Saves and persistent copy | `C:\Users\Galax\Desktop\Ellrijord_backups\ui-pass2-baseline-2026-12-20\`. It contains copies of `%APPDATA%\RenPy\Ellrijord-1768855811`, the global persistent file and `game\saves`, all verified byte-for-byte. |
| Baseline lint | [baseline_lint.txt](baseline_lint.txt). Ren'Py 8.5.3. It is identical to your 28 Nov lint, with 0 script errors. |

Not in git: the `game/scenes` background packs (1.5 GB, untracked), `output/` and the kit
folder. The redesign does not touch any of them.

Before Phase A starts (needs decision D2): commit your current WIP as its own commit,
then create the branch `ui/pass2` from it. The redesign then never mixes with your PC
desktop and exploration work.

At every checkpoint:
1. Lint, normalised and compared with the baseline. The bar is no added warnings.
2. The relevant existing harnesses in `tools/`.
3. The new `tools/test_ui_pass2.py` for the screens in that phase.
4. Screenshots at 1920×1080 and 1280×720 into `output/ui-pass2/<phase>/`, viewed at full
   size next to the reference board.
5. Update `docs/UI_PASS2_STATUS.md`.
6. Tag `ui-pass2-phase-<X>`, then stop for review.

## 3. Architecture

### 3.1 New files (isolated; nothing existing is overwritten in Phase A)

```
As built in Phase A (names changed from the proposal: `eui_` instead of `ell_`, because the game already
has 18 `ell_*` styles and 30 `ell_*` screens):

game/gui/ellrijord/            107 unmodified kit PNG_2x files, original folder names
game/gui/ellrijord/derived/    tool-generated: tiled dashed frames, journal halves and spine, drawn
                               states (card hover/selected, focus rings, slider, toggle, icon variants),
                               masks, pre-blurred menu art (light/dark/twilight)
game/gui/ellrijord/PROVENANCE.md, assets.json   source of every file, drawing check, margins
game/fonts/lora/, game/fonts/nunito/   (decision D1) + OFL licence files
game/ui_kit/eui_tokens.rpy     palette, font names, type scale, spacing, capsule sizes, motion durations
game/ui_kit/eui_assets.rpy     eui_image(), eui_frame(), eui_icon(), EUI_FRAMES, state skins, meters
game/ui_kit/eui_styles.rpy     eui_* styles (text roles, capsules, tabs, rows, frames, bars, toggles)
game/ui_kit/eui_widgets.rpy    reusable screens (chrome, rail, rows, cards, modal, journal, empty state)
game/ui_kit/eui_motion.rpy     120–250 ms fades/slides/pops; reduced-motion bypass
game/ui_kit/eui_build.rpy      build rules: game/ui_kit/dev/** is never packaged
game/ui_kit/dev/eui_showcase.rpy   developer-only component showcase (config.developer only)
game/ui_kit/screens/*.rpy      (Phases B–D) one file per area, added phase by phase
tools/build_ui_kit_assets.py   reproducible asset build with --check
tools/test_ui_pass2.py         lint, pixel comparison, showcase screenshots, fonts, release simulation
tools/capture_ui_before.py     "before" screenshots of every current screen in both routes
```

### 3.2 Replacing screens safely

- The new screen takes the canonical name. The old definition is renamed in place to
  `<name>_legacy` and is not deleted. Legacy copies come out in Phase E, and only with
  your OK. Git tags are the rollback path.
- The save and load override currently wins only because of init order
  (`screens.rpy` runs at `init offset = -1`). The new screens will be the only
  definitions with those names, so the result no longer depends on load order.
- Some screens are not in the 32 boards. They keep their current look in Pass 2:
  - the free-roam HUD and map (`ell_world_room`, `ell_world_map`)
  - the PC desktop
  - the fishing and memory UIs
  - `mc_profile_setup` (name and gender)
  - the intro and splash screens
  - the controller remap screens

  They will still pick up the new `say`, `choice`, `confirm` and `notify`. Restyling any
  of them would be a separate, approved step.

### 3.3 Component fidelity (the part you care about most)

- **Canvas.** The base canvas is 1920×1080 (`gui.init(1920,1080)`). The mockups use a
  1440×810 grid, so positions scale by 4/3.
- **Asset resolution.** PNG_2x, drawn at zoom ≈0.5–0.75, keeps edges crisp in 1080p
  fullscreen and in 1280×720 windowed.
- **Capsule buttons.** `Buttons/*` 2× is used at margins (50,48,50,48) (25/24 at 1×) and
  built at its native 100 px height, then zoomed to the target height (for example
  75 px for the main Continue button). Corners stay perfect circles.
  - The hover, pressed, disabled and focus states are the kit's own PNGs.
  - Pressed is the hover surface moved 1 px down, as the kit README says.
- **Panels.** `Nine_Slice/plain|stitched|card|choice|hint` are drawn at their manifest
  margins (24/22/20/16 px at 1×).
- **Two-page journal.** `Panels/journal` is split at its spine into left and right
  halves, and each half is nine-sliced. The centre fold and the page corners never
  stretch.
- **Tabs.** `Tabs/normal|selected` are nine-sliced and sit 1–2 px over the page's top
  edge, so they read as section dividers.
- **Bars.** Progress uses `Journal/quest_progress` and `_fill`. Sliders use
  `Menus/slider`, a kit thumb and a vertical variant for the audio mixer.
- **Interaction with `image_borders.rpy`.** That file auto-nine-slices any image with a
  `.meta` file. New assets get no `.meta`, and their borders are passed explicitly. A
  Phase A check confirms nothing gets sliced twice.
- **Verification.** Before any real screen changes, a developer-only component sheet
  (`config.developer` only) draws every component at its real sizes. I compare it at
  100 % against the kit's `Style_Guide/Preview.png` and against crops of the boards.

### 3.4 Typography (decision D1)

| Role | Mockup font | Planned use |
|---|---|---|
| Titles and headings | Lora | Lora Regular. Screen titles 52–64 px; section headings 36–44 px. |
| Body and buttons | Nunito | Nunito 700/800. Body 22–24 px, labels 18–20 px minimum, capsule text 22–26 px. |
| Group labels | Nunito 800 | Small caps-style rose labels (for example "VOLUME MIXER"). This is the only uppercase in the design. |
| Dialogue | Lora (story.png) | Depends on D1 and D3: Lora for dialogue, or keep the current reading font. |

Lora and Nunito are both SIL OFL 1.1, so they can be bundled with their licence.
Lora is installed on this PC but not in the project. Nunito is not present.

### 3.5 Backdrops and motion

- **Front menus** (Settings, News, Extras, Save, Load, Credits) sit over a pre-blurred
  copy of the current main-menu mood art, with the plum overlay `#21192f` at about 75 %.
  - There are three copies: light, dark and twilight.
  - The blur is pre-rendered, so it costs nothing at runtime.
- **In-game menus and the journal** sit over the live current scene with a dim overlay.
  There is no live blur.
- **Transitions** are 150–250 ms fades or slides. The logo bob and petals stop, and
  transitions are skipped, when the reduced-motion setting is on.

### 3.6 Data adapters (read-only)

New screens read live data through small read-only helper functions:

| Helper | Reads from |
|---|---|
| `ell_ui_quests()` | `ELL_QUESTS`, `ell_active_quests`, `ell_completed_quests`, `ell_quest_progress` |
| `ell_ui_collections()` | `persistent.plushies_found`, `persistent.picture_frames_found` and the five set definitions |
| `ell_ui_achievements()` | `Achievement.all_achievements` |
| `ell_ui_location()` | `ell_world_*`, `ell_day`, `ell_time_of_day` |
| `ell_ui_saves()` | `renpy.slot_json` and `FileTime` |

They never write state and always read `store.inventory` at render time, because
fishing replaces that object. The journal and Extras share them, so collection progress
is never copied or split.

## 4. Phases

> From 23 December 2026, phases C, D and E follow [phase-C/PLAN.md](phase-C/PLAN.md), which adds the screens this plan left out.

### Phase A — Foundations (no player-visible change)
- A1. Resolve D1–D3 and create the branch.
- A2. Import the curated PNG_2x subset, write PROVENANCE.md, and add the fonts and their
  licences.
- A3. Write the style layer: tokens, assets, styles, widgets and motion.
- A4. Build the developer-only component sheet and complete the fidelity check (§3.3).
- A5. Write `tools/test_ui_pass2.py` and capture "before" screenshots of every current
  screen in both routes (`tools/capture_ui_before.py`).
- Done 2026-12-21; see the status file for results and the checkpoint tag.

**Checkpoint A:** component-sheet screenshots next to the kit preview, lint equal to the
baseline, status doc.

### Phase B — Front menu, utility and dialogue (three review stops)
- **B1. Main menu, confirm, toasts and pause menu**
  - Main menu (`main.png`):
    - Continue appears only when an eligible save exists (newest of manual, quick and
      auto; never `_reload` or `_tracesave`).
    - New Game keeps the existing `Start()` and profile flow. Load Game opens the real
      load screen.
    - Settings, News, Extras and Quit sit in the strip.
    - Credits is a link; Credits also stays in Extras.
    - The itch.io, Website and Discord links and the light/dark/twilight toggle (art plus
      music) stay.
    - The version text comes from `config.version`.
    - The logo is placed clear of the characters' faces in all three art modes.
  - The confirm modal uses the kit's confirm panel. It keeps single-button mode for
    `CConfirm`, the `pref_confirm_prompts` behaviour and Esc = No.
  - `notify` uses kit toast variants.
  - `showmenu` (pause menu) gets the new look with all its entries kept.
- **B2. Settings shell and six tabs**
  - The tabs are Display, Audio, Story & text, Gameplay, Controls and Accessibility.
  - Every existing preference is kept and mapped to a tab (audit §4).
  - Previews use real text and scale.
  - Reset to defaults is confirmed and only touches preferences.
  - Unsupported settings are left out or clearly disabled.
- **B3. Save/load, dialogue and credits**
  - Save/load (`load.png`, `save.png`):
    - Manual saves keep their existing slot names. Pages of 6 are views over the same
      file page, so every existing slot `1-1`…`1-11` stays reachable.
    - New Quick and Auto categories expose the engine's existing quick saves and
      autosaves.
    - The detail column shows real metadata.
    - Delete and overwrite go through the confirm modal.
    - Serialization is not reimplemented.
  - Dialogue (`story.png`):
    - The kit dialogue box and nameplate, with speaker colours.
    - Choice uses the kit choice nine-slice.
    - Input is reskinned.
    - The quick menu becomes capsule buttons for every real action: Back, Skip, Auto,
      Save, Quick Save, Quick Load, Settings, Journal, plus History per D-B2.
    - The quick menu keeps its show/hide rules and does not cover choices.
    - Speaker portraits stay.
  - Credits (`credits.png`) is restyled, with content per D-B5.

### Phase C — News and Extras
- **C1. News.** Editorial layout from the real `NEWS_ITEMS` and their art: a featured
  story, a secondary list and the roadmap entry.
  - Category filters and unread markers depend on D-C1.
  - Long text scrolls. Back goes to the title screen.
- **C2. Extras hub.** An asymmetric layout: a large Gallery feature, a Bonus stories
  panel and shortcuts. It keeps every real destination: Gallery, Music room,
  Achievements, Bonus stories (DLC), Credits and Secret codes. Additional tiles depend
  on D-C2.
- **C3. Gallery and lightbox.**
  - The layout is a large selected artwork with thumbnails, All/Unlocked/Locked filters
    and paging.
  - The real categories stay.
  - Locked tiles reveal nothing.
  - The fake "Gameplay N / Extra N" tiles are replaced by an honest empty state.
- **C4. Achievements.** Real definitions and totals. Hidden achievements stay hidden.
  The medal summary depends on D-C3.
- **C5. Music room.**
  - An album and record layout.
  - It shows the real 24 tracks, their unlocks and categories.
  - Duration appears where the engine can report it.
  - It keeps the existing channel behaviour.
  - The dev layout selector is limited to `config.developer`. **Done early** in `76de749` (#12). All five layouts stay in
    developer builds, to be considered here; what happens to the others is decided then.
  - Everything fits at 150 % text with 150 % line spacing (#75).
- **C6. Bonus stories.**
  - Only the two real stories launch: Summer Festival and Starlit Paws. Each launches
    only when the existing ownership check passes.
  - Starlit Paws uses its real cover art (`gui/menu/starlit_paws.png`).
  - The ownership logic is unchanged. Handling of the Dev panel depends on D-C4.
- **C7. Secret codes restyle.** Collections, Characters, Minigames and Codex in Extras
  are built only as D-C2 decides.

### Phase D — Player journal (in-game, `inventory_menu`)
- **D1. Shell.**
  - The dimmed live scene sits behind the journal.
  - The header shows the title, day and phase (`ell_day`, `ell_time_of_day`), the
    current protagonist from `mc_*`, and Return to story.
  - The tabs sit on the page edge.
  - It works the same from all three entry points: the say-screen portrait button, the
    pause menu and free-roam `call screen` (including the I key).
  - It closes with `Return()` and never advances dialogue.
  - Esc returns from the journal instead of nesting the pause menu.
- **D2. Overview:**
  - the location card with the current room's own background
  - a link to the map tab
  - progress summaries for collectibles, achievements and items
  - active quest summaries
  - the Mini Tsuki hint, only if the existing tutorial state gives one (D-D4)
- **D3. Quests:**
  - Active and Completed lists.
  - A detail page with description, giver, progress and bar.
  - There are no objectives, timeline or pins, because they do not exist (D-D3).
- **D4. Inventory:**
  - The real slots, with quantities finally shown and locked slots.
  - Fish metadata from `ELL_FISHING_SPECIES` is used where it exists.
  - There are no invented categories, descriptions or use/equip actions.
- **D5. Collectibles.** One shared component drives five themed displays: plush slots,
  photo mats, stamp trail, dream star-field and relic mounts. Each display handles zero,
  partial and complete progress. Totals depend on D-D1.
- **D6. Characters.** Real portraits and the existing four profile entries, with their
  detail tabs (Overview, Lore, Relationships, Routine). The roster and the fake hearts
  depend on D-D2.
- **D7. Achievements.** The same data as Extras, in a journal layout.
- **D8. Map.** For information only: the current location, unlocked and locked places,
  and today's opening hours, using the game's own `gui/maps/main_map_*` art. There is
  no travel from the journal, so no teleport exploits.

**Verification for Phase D:**
- Both routes.
- Day 1 (pause-menu path).
- Day 2 free roam, including the tutorial step that advances once.
- Old saves loaded while inside the hub.
- `tools/test_day2_exploration.py`, which checks `inventory_menu` and `world_inventory`.

### Phase E — Integration and QA
- A screenshot pass against all 32 boards at 1920×1080 and 1280×720.
- Long-label and language checks in de, fr, es and pt-BR, plus maximum text size.
- Reduced motion and high contrast.
- Keyboard and controller walk-throughs of every page.
- Old saves loaded in both routes.
- A performance check.
- Final lint, plus every existing harness.
- A QA report with evidence.
- Legacy screens are removed only with your approval.
- Then I stop.

## 5. Evidence and test plan
- **Lint.** The same normalised comparison your harnesses use: zero added warnings
  compared with `baseline_lint.txt`.
- **Existing harnesses**, run at the phases that touch their screens:
  - `test_day2_exploration.py` (male and female), `test_memory_minigame.py`,
    `test_fishing_renpy.py` and `test_pc_desktop.py`: they use confirm, save and the
    hub.
  - `test_image_borders.py`: it covers the Frame monkey-patch.
- **New `test_ui_pass2.py`.** It runs an isolated temporary copy of the project with a
  `zz_` harness file, the way your existing tools do. It opens every screen, asserts
  that the real actions are wired, round-trips Return and Back, and captures screenshots.
- **Manual playtest list** for what automation can't judge: controller feel, audio
  hand-offs, self-voicing. Anything unverified is reported as unverified.

## 6. Decisions needed

Only the **Phase A** group blocks starting work. The rest can be answered at their
phase. My recommendation is in bold.

### Before Phase A
- **D1 Fonts.** The mockups need Lora (titles) and Nunito (body).
  - **(a) You place Lora and Nunito from Google Fonts in the project, and I bundle them
    with their OFL licences.**
  - (b) You allow me to download them from the official google/fonts repository.
  - (c) Use only what exists: Cinzel (all-caps style, which conflicts with "don't force
    uppercase") plus DejaVu Sans.
- **D2 Your uncommitted WIP.**
  - **(a) Commit it on `main` as one "WIP: PC desktop + exploration" commit (you or me),
    then branch `ui/pass2`.**
  - (b) You commit it your own way first.
  - (c) Branch now and leave it uncommitted. Not recommended: redesign commits could
    sweep it up.
- **D3 Existing appearance options** (see audit §4).
  - The current options are:
    - Dialogue Window Style: Classic, KOMIC, Light Glass, Fantasy or Minimal. This one
      is real; KOMIC swaps the whole dialogue, choice and slot asset pack.
    - Text box opacity, high contrast and cursor style.
    - Seven "Interface" options that only restyle the old Settings screen.
  - **(a) The Pass 2 kit dialogue box becomes the default, named "Ellrijord", in the
    existing Dialogue Window Style list. Classic and KOMIC stay selectable, and text box
    opacity and high contrast keep working. The seven old-Settings-only options are
    retired from the UI; their saved values are left untouched.**
  - (b) Pass 2 replaces all dialogue styles.
  - (c) Keep everything and add Pass 2 as one more option.

### Before Phase B
*Answered 2026-12-21: all seven were approved as recommended. D-B5 leaves unverified contributor details
pending the owner's review. D-B6 hides decorative settings that do nothing, keeping their saved values.*

- **D-B1 Continue.** At the moment it just opens Load.
  - **Make it load the newest eligible save directly. Load Game stays separate.**
- **D-B2 History.** `config.history_length = 250` already records history, but the
  History screen shows "History is disabled."
  - **Enable a real styled History screen and add it to the quick menu,** or keep it
    disabled.
- **D-B3 Version string.**
  - The main menu shows a hard-coded "Ver. 1.0.0" while `config.version` is "1.0".
  - **Pick one; I'll display `config.version`.**
- **D-B4 Save metadata.**
  - **Add a `config.save_json_callbacks` entry so new saves record day, phase,
    location, route and playtime.** Old saves still load and fall back to what they
    have.
  - Playtime is currently kept per slot number in persistent data and is written before
    the confirm prompt; I'd keep that only as the fallback for old saves.
- **D-B5 Credits content.**
  - The 20 entries look like a streaming-overlay credit template: roles such as
    ALERTS, CHAT CSS, STINGER, MAMA and PAPA, placeholder details and no licences.
  - Please supply or confirm the real list: contributors, music artists (the music room
    names "Alex Coldfire Music"), background-pack and font licences.
  - The Ren'Py licence text stays.
- **D-B6 Settings logic bugs** (audit §4).
  - The bugs:
    - Reset sets text speed and auto-forward to `None`.
    - Mute All misses the `sfx` mixer.
    - The ducking value is inverted.
    - Sliders go stale after a reset.
  - **Fix them inside the settings rebuild, and add a confirmation to Reset to
    defaults.**
  - **Hide the decorative options (Loop Music, the 4 identical cursor styles) rather
    than reskinning them as if they work.**
  - **Expose engine-backed options the mockups ask for:**
    - `Preference("main volume")` → Master.
    - `Preference("transitions")` → Reduce motion, together with the Pass 2 animations.
  - Leave out everything else that doesn't exist.
- **D-B7 Keyboard shortcuts.**
  - **Show them read-only from the real `config.keymap`.** Today's list is hard-coded
    and partly wrong.
  - No fake keyboard rebinding.
  - Controller remapping stays fully working.

### Before Phase C
- **D-C1 News.** The entries have no category, date, author or read state, and all the
  body text is placeholder.
  - **Add optional `category`/`date`/`author` fields to `NEWS_ITEMS` and
    `persistent.news_read` for unread markers and "mark all read".** Or keep it without
    filters and unread state.
  - You'll need to write the real news text either way.
- **D-C2 Extras tiles that don't exist in Extras today.** They are World Codex (no lore
  data anywhere), Collections, Characters and Minigames (each exists only in-game).
  - **Codex: leave it out, and use the panel for Secret codes and Credits.**
  - **Collections and Characters: read-only views over the same persistent data.**
  - **Minigames: only if you want a safe replay launcher.** The two real games depend
    on story state.
- **D-C3 Achievements.**
  - 25 of the 30 definitions are Feniks samples or `extra_achievement_01–18`
    placeholders, and Platinum requires all of them.
  - There are no tiers.
  - Options: remove or keep the placeholders (check Steam IDs first), and add a small
    `tier` map for the medal display, or show no tiers.
- **D-C4 DLC.**
  - The "Dev" ownership panel is visible to every player.
  - Free DLC is unowned by default, so neither story can be played without the panel.
  - **Gate the panel behind `config.developer`. Separately, tell me what ownership
    should be for the two real stories.**

### Before Phase D
- **D-D1 Collectible totals.**
  - The hub says /15, while the quests and the Frame Hunter achievement say 25.
  - Paw Prints, Dream Fragments and Mystic Relics have no content or storage.
  - Choose the real totals, and choose whether empty sets show as "coming later" or are
    hidden.
- **D-D2 Characters.**
  - The four profiles are hard-coded and their hearts are static.
  - **Hide the hearts until a real relationship system exists.**
  - Add other cast members from the 26 art files only if you provide bios.
- **D-D3 Quest pins and objectives** don't exist.
  - **Leave them out.** Alternatively, approve a small per-save `ell_pinned_quest`.
- **D-D4 Mini Tsuki tip.**
  - **Show it only when the free-roam tutorial has a current step.**

## 7. Pre-existing issues found (reported, not fixed without approval)

| # | Where | Issue |
|---|---|---|
| 1 | `scripts/script.rpy:52,64-69` | `finalize_mc_profile()` calls `set_mc_gender()`, which overwrites the typed first name with Akari or Kaito. |
| 2 | `custom_inventory_menu.rpy:1157-1158` | Opening the hub runs `inventory.ensure_shape(28, 7, False)`, which re-locks slots and drops any extra slots. |
| 3 | `custom_secrets_codes.rpy` | The FOGRESET and MUTEVAULT codes wipe collectibles, gallery and music unlocks with no confirmation. VOIDMODE sets a flag nothing reads. |
| 4 | `custom_dlc_menu.rpy:217-368` | The DLC "Dev" ownership toggle is visible to players. `academy_window_pack` is never granted. |
| 5 | `achievements.rpy:627` | Achievements Close uses `Return()`, while every other Extras page uses `ShowMenu("extra_menu")`. |
| 6 | Starlit Paws | `Wind Soft.wav` and `Dream_Meadow_Ambience.wav` don't exist. The paw-print counter is never set, so the secret epilogue can't be reached. |
| 7 | `custom_save_files.rpy` | Autosaves and quick saves can't be seen in the load screen. Playtime is written before the confirm prompt. |
| 8 | Several | `credits_entries`, gallery lists and `save_ui_selected_slot` are `default` (saved into every save) rather than `define`. |
| 9 | Gallery | Empty categories fill up with 12 fake "unlocked" tiles showing the main-menu art. |
| 10 | `options.rpy:70-71` | `config.thumbnail_*` is defined twice (also in `gui.rpy`). |
| 11 | lang de/fr/pt | `\\n` shows as a literal "\n" in the news summary. |
| 12 | Music room | The dev "LAYOUT SELECT" panel is visible in the shipping screen. |
| 13 | `custom_preferences.rpy:1404-1518` | Reset to defaults sets `text_cps` and `afm_time` to `None` (engine default is `None`), so a crash on the next slow text is likely (untested). It also has no confirmation. |
| 14 | `custom_preferences.rpy:1387` | Mute All writes `"sound"` instead of the engine's `"sfx"` mixer key, so SFX and ambience are not muted. |
| 15 | Audio/Access tabs | The self-voicing ducking value is inverted and duplicated. Reset sets it to 0.0, which means full silence. |
| 16 | `controls_tab.rpy:35-59` | The keyboard shortcut list is hard-coded and partly wrong. |
| 17 | `.vscode/settings.json` | Warp points at a missing `d:/WorkSpaces/RenPy/renpy-8.5.3-sdk`. The working SDK is `C:\Users\Galax\Desktop\renpy-8.5.1-sdk`, which is actually 8.5.3. |

Where the new UI must touch one of these (2, 5, 7, 9, 12–16), I'll ask first and
explain the change.

The live register, with severity and planned phase for each of these and the issues found in Phase A, is
[BUG_REGISTER.md](BUG_REGISTER.md).
