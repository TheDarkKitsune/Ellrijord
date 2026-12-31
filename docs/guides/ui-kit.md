# Ellrijord UI kit — developer guide

The UI kit is the reusable layer built in Phase A of UI Pass 2. It draws the original Tsuki's Day Off
components at their real proportions, and every redesigned screen is meant to be built from it: Phases B–D,
DLC pages and future features. Nothing in it is player-visible until a screen uses it.

## Files and load order

| File | Init | What it holds |
|---|---|---|
| `game/ui_kit/eui_tokens.rpy` | -30 | Palette `EUI_*` constants, font files, type scale, spacing, capsule sizes, motion durations |
| `game/ui_kit/eui_assets.rpy` | -28 | `eui_image`, `eui_frame`, `eui_icon`, the frame registry `EUI_FRAMES`, state skins, meters, backdrops |
| `game/ui_kit/eui_motion.rpy` | -26 | `eui_motion()` (honours reduced motion), `eui_lift`, transforms `eui_fade_in`, `eui_slide_in`, `eui_pop_in`, `eui_toast_motion`, `eui_backdrop_fade` |
| `game/ui_kit/eui_styles.rpy` | offset -20, then 1 | `eui_*` styles: text roles, capsule buttons of every size, tabs, rows, choice, cards, toggles, sliders, frames |
| `game/ui_kit/eui_widgets.rpy` | -15 | Screens to `use`: chrome, panels, controls, display pieces |
| `game/ui_kit/eui_dialogue.rpy` | -15, then 1 | Dialogue and choices (B3): how tall a line needs its window, lines and choice lists that scroll, `eui_choice_look()` |
| `game/ui_kit/eui_dark_styles.rpy` | -15 | Classic and KOMIC (Phase C): their windows, words, names and the round quick menu |
| `game/ui_kit/eui_build.rpy` | 0 | Build rules: `game/ui_kit/dev/**` and the asset notes are left out of distributions |
| `game/ui_kit/screens/eui_main_menu.rpy` | -15 | The main menu: independent layers, themes and buttons (see below) |
| `game/ui_kit/screens/eui_overlays.rpy` | -15 | `confirm`, `notify` and the pause menu `showmenu` (B1) |
| `game/ui_kit/dev/eui_showcase.rpy` | -10 | The developer-only component showcase (never in a build) |
| `game/gui/ellrijord/` | — | Kit PNGs (2x) and `derived/`, all written by `tools/build_ui_kit_assets.py` |
| `game/gui/main_menu/` | — | The main menu's own art (2x), one folder per theme, written by `tools/build_main_menu_assets.py` |
| `game/fonts/lora/`, `game/fonts/nunito/` | — | Lora and Nunito variable fonts with their OFL licences |

The `eui_` prefix keeps the kit apart from the game's existing `ell_*` styles and screens. It doesn't
restyle any shared style (`news_*`, `inv_*`, `pref_*`, `ui_png_button`).

## Assets

- **Never edit `game/gui/ellrijord/` by hand.**
  - Run `python -B tools/build_ui_kit_assets.py`. `--check` reports whether the folder is up to date.
  - The tool copies the kit's `PNG_2x` files unmodified.
  - It rebuilds the dashed frames so their dashes tile at their own period.
  - It splits the journal at the spine.
  - It draws the states the kit lacks (card hover and selected, focus rings, slider and toggle pieces,
    icon variants) and checks the drawing against kit PNGs.
  - It writes `PROVENANCE.md` and `assets.json`.
- **All PNGs are 2x.** `eui_image(path)` loads them with `oversample=2`, so the logical size is half the
  pixel size and edges stay crisp at 1080p.
- **No `.meta` files are produced.** `image_borders.rpy`, which auto-slices any image with a `.meta`, never
  touches kit art, so nothing is sliced twice.
- **`eui_frame(name, scale=1.0, alpha=None, tint=None)`** returns a cached nine-slice from `EUI_FRAMES`.
  - The border sizes were measured from the kit, in 1x px.
  - Shadows and focus rings are drawn outside the layout box (`EuiOutset`), so a 50 px capsule is still
    50 px.
  - `scale` draws the frame uniformly larger or smaller. Use it for capsule heights other than 50 and for
    the 4/3 tabs, so corners stay circles.
- **Frame names:**
  - Panels: `plain`, `card`, `card_hover`, `card_selected`, `choice`, `stitched`, `hint`, `shadow`,
    `stitched_shadow`, `history`, `stat`, `quest_pinned`
  - Journal: `journal_left`, `journal_right`
  - Dialogue: `dialogue_box`, `nameplate`, `choice_normal`, `choice_hover`, `choice_selected`
  - Capsules: `cap_normal`, `cap_hover`, `cap_pressed`, `cap_disabled`, `cap_primary`,
    `cap_primary_hover`, `cap_primary_disabled`, `cap_listening`
  - Focus rings: `cap_focus`, `cap_ring`, `focus_round`
  - Tabs and fields: `tab`, `tab_selected`, `select`, `select_hover`, `keycap`
  - Bars: `quest_*`, `loading_*`, `slider_*`, `vslider_*`, `vscroll_*`
  - Toasts: `toast_default`, `toast_collect`, `toast_memory`, `toast_task`, `toast_warn`
  - Masks: `pill`, `round12`, `round4`
- **`eui_icon(name, size=32, variant=None)`** draws one of the 36 kit icons. `check`, `close`, `gear`,
  `lock` and `pin` also come as `variant="rose"` or `"white"`.

## Tokens

- **Colours.** Always use the constants, never hex literals:
  - Surfaces and lines: `EUI_CREAM`, `EUI_PAPER`, `EUI_PAPER_2`, `EUI_LINE`, `EUI_LINE_STRONG`
  - Accents: `EUI_ROSE`, `EUI_ROSE_DEEP`, `EUI_PINK`, `EUI_PINK_2`, `EUI_LAVENDER`, `EUI_LAVENDER_2`,
    `EUI_GOLD`, `EUI_MINT`, `EUI_SKY`
  - Text: `EUI_COCOA`, `EUI_MUTED`
  - Dark surfaces: `EUI_PLUM`, `EUI_PLUM_2`, `EUI_GOLD_LINE`
  - Speaker colours: `EUI_SPEAKER_COLORS`
- **Type.**
  - Lora is for titles and dialogue: `EUI_SIZE_DISPLAY` 64, `TITLE` 56, `HEADING` 44, `SUBHEADING` 36,
    `LEAD` 30, `DIALOGUE` 34.
  - Nunito is for everything else: `BODY` 24, `LABEL` 22, `SMALL` 21, `GROUP` 20, `CAPTION` 20. 20 px is
    the minimum: 13 px in a 1280x720 window. Small, muted and caption text use a heavier weight (medium or
    semibold) so they stay readable there. (Raised in B1 from 23/21/19/19/18 after the 720p check.)
- **Capsule sizes.** `EUI_BUTTON_SIZES` maps `xs`/`sm`/`md`/`lg`/`xl` to a height (40/46/50/64/75), plus a
  text size, icon size and padding. The height is a minimum (`yminimum`), so a capsule grows when the player
  raises the text size or line spacing instead of letting the label spill out.
- **Spacing** runs from `EUI_SPACE_XXS` (4) to `EUI_SPACE_XXL` (48). `EUI_PAGE_MARGIN` is 64.
  `EUI_FOCUS_PAD` (8) is the room kept inside scrolling areas so focus rings aren't clipped.
- **Motion durations** are `EUI_MOTION_FAST`/`BASE`/`SLOW` (0.12/0.18/0.25 s). Wrap them in `eui_motion()`,
  which returns 0 when the player has reduced motion.

## Styles and states

- **Text roles.**
  - Lora: `eui_display_text`, `eui_title_text`, `eui_heading_text`, `eui_subheading_text`, `eui_lead_text`,
    `eui_dialogue_text`
  - Nunito: `eui_body_text`, `eui_row_text`, `eui_label_text`, `eui_value_text`, `eui_accent_text`,
    `eui_muted_text`, `eui_small_text`, `eui_caption_text`, `eui_group_text`
  - On dark surfaces: `eui_on_dark_text`, `eui_on_dark_muted_text`
  - **High contrast.** When the game's high-contrast setting (Settings > Access) is on, `eui_value_text`,
    `eui_muted_text`, `eui_caption_text` and idle tab labels turn cocoa, and `eui_on_dark_muted_text`
    cream (`EUI_CONTRAST_STYLES`, checked at every interaction).
- **Buttons:**
  - Capsules: `eui_button_<size>`, `eui_button_primary_<size>`, `eui_button_ghost_<size>`. Use
    `eui_button_style(kind, size)` to get the name.
  - Others: `eui_icon_button`, `eui_tab`, `eui_choice_button`, `eui_row_button`, `eui_nav_button`,
    `eui_card_button`, `eui_toggle`, `eui_checkbox`, `eui_select`, `eui_keycap`
- **Six states.** Each button style draws them with the kit art:
  - **Normal and disabled** are ordinary Ren'Py idle and insensitive.
  - **Hover** comes from `EuiHoverSkin`, which also shows **pressed** (the kit's pressed surface, shaded
    7 % darker by `eui_press_shade`, while the mouse button is down) and **focused**. Focused shows the kit's focus ring, only when focus came
    from the keyboard or a controller, as CSS `:focus-visible` does.
  - **Selected** is Ren'Py selected. For capsules it is the primary surface, as the boards' pill groups
    show it.
  - The `eui_lift` transform lifts hover 1 px and sinks pressed 2 px (3 px of travel, raised in B1 so a
    click is clearly felt). `eui_button` already applies it.
- **No forced uppercase.** Text keeps the case it is written in. Only rose group labels are capitalised,
  at display time, via `eui_group_text()` or the `eui_group_label` widget.

## Widgets

Every widget takes its text from the caller, so labels come from `L("...")` in all five languages.
Widgets with content take it by `transclude`.

| Widget | Use |
|---|---|
| `eui_backdrop(mode=None)` | Front-menu background: pre-blurred main-menu art (light/dark/twilight follows `persistent.mm_mode`) under the plum tint |
| `eui_chrome(title, icon, back_label, back_action)` | Screen title, back button and hairline at the board positions |
| `eui_panel(kind, xsize, ysize, padding)` | Any frame from the list above, with content |
| `eui_scroll(xsize, ysize, pad)` | Scrolling viewport with the kit scrollbar (mouse wheel, keyboard and controller). Content is inset by `pad` (`EUI_FOCUS_PAD`) so focus rings at the edges aren't clipped; usable width is `xsize - 10 - 2 * pad` |
| `eui_modal(title, close_action, close_label, xsize, ysize, icon)` | Modal panel over a dimmed backdrop; Esc closes it |
| `eui_journal(xsize, ysize)` + `eui_journal_pages()` | The two-page journal, with page rectangles for content |
| `eui_empty_state(icon, title, message)` | An honest "nothing here yet" panel |
| `eui_button(label, action, kind, size, icon, ..., default_focus)` | Capsule button; `kind` is `normal`, `primary` or `ghost`. `default_focus=True` focuses it when the screen opens (keyboard and controller) |
| `eui_icon_button(icon, action, tooltip)` | 46 px round button; the tooltip is its accessible name |
| `eui_tabs(tabs, xsize)` | Panel tabs; `tabs` are `(label, action, icon)` |
| `eui_segmented(options)` | Pill group; `options` are `(label, action)` |
| `eui_nav_rail(items, dark=False)` | Vertical navigation; `items` are `(label, icon, action)`. `dark=True` gives cream idle labels for a rail on the plum backdrop (Settings); hover and selected rows stay paper with rose text |
| `eui_row(label, value, description)` | Settings row, with a control by transclude and a hairline |
| `eui_toggle`, `eui_toggle_row`, `eui_checkbox` | Switches; the whole row is one button |
| `eui_slider(value)`, `eui_slider_row(label, value, value_text)` | Kit slider; `value` is any Ren'Py BarValue, for example `Preference("music volume")` |
| `eui_select(value_label, action, alt)` + `eui_select_popup(options, pos)` | Select field and its option list. `alt` is what self-voicing reads, for example "Screen mode: Window" |
| `eui_dropdown(value_label, options, name, xsize, alt)` | Select field whose list opens just below it (above it near the bottom of the screen), wherever it sits, including in a scrolling page. `options` are `(label, action, selected)`; `name` is a unique focus name. Focus starts on the chosen option; Esc, the controller's B button or a click outside closes it |
| `eui_choice_button(caption, action, number)` | Story choice |
| `eui_card_button(action)` | Selectable card with content |
| `eui_progress(value, maximum, xsize, kind)` | Quest or loading bar |
| `eui_tag`, `eui_ribbon`, `eui_keycap`, `eui_key_hint`, `eui_badge`, `eui_stat_card` | Small display pieces |
| `eui_nameplate(who, color)`, `eui_dialogue_box(who, what)` | Dialogue pieces |
| `eui_objective(label, done, locked)` | Quest objective: the kit quest-state dot, with a tick when done so the state never relies on colour alone |
| `eui_toast(message, kind, icon)` | Toast in the five kit variants |

A new screen built from the kit looks like this:

```renpy
screen my_feature():
    tag menu
    use eui_backdrop()
    use eui_chrome(L("my_title"), icon="star", back_label=L("pref_button_back"), back_action=Return())
    fixed:
        pos (EUI_PAGE_MARGIN, 160)
        use eui_panel("shadow", xsize=900, ysize=600):
            vbox:
                spacing EUI_SPACE_MD
                use eui_group_label(L("my_group"))
                use eui_slider_row(L("pref_label_music_volume"), Preference("music volume"), xsize=780)
                use eui_button(L("my_action"), Return(), kind="primary", size="lg")
```

## Languages and text

- **All player text goes through `L(key)`.** New keys go into all five tables in `game/lang/`; English is
  the fallback.
- **Lora and Nunito cover every character** the five languages use (checked by the test tool).
- **Don't use the arrow glyphs** ← and → (U+2190/2192): neither font has them. Use `eui_icon` or plain
  text.
- **Escape square brackets.** `[` starts interpolation in Ren'Py text; write `[[` for a literal bracket.
- **Plan for longer translations.** Widgets size to their text, so leave room: German labels are often 30 %
  longer.
- **Rows never overlap.** `eui_toggle_row` keeps its switch at the right and wraps the label, and
  `eui_slider_row` does the same for values of up to 6 characters. In `eui_row`, and for longer slider
  values, whatever doesn't fit moves to the next line.
- **Titles over a hairline.** Use `size eui_title_size(size)` with `yoffset eui_title_lift(size)`. Titles then
  grow to 125 % at most and stay clear of the line below.
- **One-line labels centred in a control:** `yoffset eui_label_nudge(size)`. For the gap after a text, subtract
  `eui_line_extra(size)` from the spacing.
- **Fixed widths.** `eui_button(xsize=...)` shrinks a label that can't fit. To let a pill grow instead, pass
  `xsize=eui_pill_width(label, size, minimum)`; to cap a free one, `xsize=eui_button_width(...)`. For other
  text, use `eui_fit_size`.
- **Two columns become one at large text.** `eui_settings_large()` is True above 120 % (sooner in OpenDyslexic, which
  is wider). Use the full width then; don't shrink text to fit.
- **Numbers.** `eui_percent(0.8)` and `eui_decimal(5.1)` write them as the chosen language does (80 %, 5,1).
- **Prompts over the screen that asked.** Add the message to `EUI_CONFIRM_IN_PLACE` to dim the page behind the prompt
  instead of showing the exit art.
- **Test at 150 % text and 150 % line spacing, in German and French,** and scroll to the end of the page.

## Keyboard, controller and motion

- **Focus.** All controls are ordinary Ren'Py buttons and bars, so arrow keys, the d-pad and the game's
  controller remapping move focus as before. The focus ring shows only for keyboard or controller focus.
- **Reduced motion.** `eui_reduced_motion()` is True when the game's own "menu animations" setting is off
  (Settings → Accessibility → Reduce motion). Every kit transform then uses a duration of 0. Since B2 it no
  longer follows the engine's transitions preference: Scene transitions (Display) and Reduce motion are two
  separate settings, so turning one off doesn't silently turn off the other.
- **Controller cancel.** The controller's B (Circle) button is the game's own custom event, not
  `game_menu`. A screen that closes on Esc should also have
  `key pad_config.get_event("cancel") action ...`, as Settings and `eui_dropdown_menu` do.

- **Scrolling pages need `EuiScrollKeys`** (`eui_scroll.rpy`). Without it, the keyboard and controller can't reach
  a control that is scrolled out of view. Give each viewport an `id`, define one
  `EuiScrollKeys("my_screen", ["my_view"])` and `add` it last in the screen. It also puts focus back after a prompt
  or list closes. `eui_focus_on("widget_id")` moves focus to a control and scrolls to it.

## High contrast

- **It follows the setting at once.** `eui_high_contrast()` is the switch. Frames from `eui_frame`, sliders,
  toggles, icons and the kit's styles change by themselves; the art is in `gui/ellrijord/high_contrast/`.
- **Colours written in a screen don't.** Wrap them: `color eui_color(EUI_ROSE_DEEP)`. Use `eui_line()` for a hairline
  and `EuiContrast(normal, high)` for any other pair.
- **Never show a state by colour alone.** Chosen pills and options get a tick, chosen rows a bar, and switches say On
  or Off.
- **Edges a player needs** to see where a control is use `EUI_CONTROL_LINE` (3:1 on paper). `EUI_LINE` is for
  decoration. Run `python -B tools/check_ui_contrast.py` after changing a colour.

## The component showcase (developer only)

- **Opening it.** Run the game from the Ren'Py SDK, then press **Shift+U** anywhere, or run
  `call eui_showcase` from the console.
- **Pages:** Buttons, Controls (every state of every control), Type (fonts and palette), Panels, Journal,
  Story, Icons, Live (working controls, with keyboard focus) and Languages (real `L()` strings in all five
  languages, missing keys and a glyph check).
- **In built games it cannot open.** `config.developer` is False there, the shortcut isn't registered, and
  `game/ui_kit/dev/` isn't packaged.

## Tests and tools

```
python -B tools/build_ui_kit_assets.py [--check]
python -B tools/test_ui_pass2.py --sdk ../renpy-8.5.1-sdk --output output/phase-A
python -B tools/test_ui_b1.py --sdk ../renpy-8.5.1-sdk --output output/b1
python -B tools/test_ui_b2.py --sdk ../renpy-8.5.1-sdk --output output/b2.1 [--part NAME ...]
python -B tools/test_ui_b3.py --sdk ../renpy-8.5.1-sdk --output output/b3 [--part NAME ...]
python -B tools/test_ui_c1.py --sdk ../renpy-8.5.1-sdk --output output/c1 [--part NAME ...]
python -B tools/test_ui_c4.py --sdk ../renpy-8.5.1-sdk --output output/c4 [--part NAME ...]
python -B tools/check_ui_contrast.py --shots output/b2.1/screenshots
python -B tools/test_mc_profile.py --sdk ../renpy-8.5.1-sdk
```

Every tool starts the game through `tools/engine.py`, on a temporary copy with its own saves, and refuses to run while the real game is
open. Never start `renpy.py` on the project from a script. `test_ui_pass2.py` checks the kit. It checks:
- lint, with no added warnings
- 43 engine renders against the kit PNGs (mean difference limit 1.5/255)
- 17 showcase screenshots at 1080p and 720p, all five languages, and keyboard focus
- font coverage
- a release simulation, and lint with the dev folder removed

`test_ui_b2.py` does the same for Settings, in short parts that can be run alone (`--list` names them).
`test_ui_b3.py` plays the story's dialogue, choices and quick menu in both styles; `--game` runs it against an older checkout.
`test_ui_c1.py` uses every page of News and Extras as a player does, in five languages.
`test_ui_b1.py` checks the main menu, prompts and pause menu, and captures them.
`test_main_menu.py` presses every button of the main menu with the keyboard, the mouse and a controller, and takes its pictures.
Pictures of the redesign, before and after, are in `UI_Review_Archive/` (open `index.html`); it is not in git.

## The main menu

`eui_main_menu.rpy` is a stack of screens, each with one task. From the back: `mm_scene_layer` (the background), `mm_character_layer`
(empty), `mm_effects_layer` (petals), then the interface: `mm_logo`, `mm_navigation`, `mm_shortcuts` (Credits,
Extras and News, top right), `mm_links`, `mm_version`. The first three get
`mode` ("light", "dark", "twilight") and `still` (Reduce motion is on) and nothing else, so a scene from the game, characters that
move, particles or a parallax can go into them without touching the interface. Anything that moves there must stand still when
`still` is true. The backgrounds of today have the characters painted in; new ones need a picture without them.

The falling petals (`MenuPetals` in `game/core/main_menu.rpy`) are six pictures from the same tool; "painted" is the owner's own `gui/menu/petal.png`, made small.
The art is drawn by `tools/build_main_menu_assets.py` (`--check` compares) after `art_source/main_menu/reference.png`: the title's
letters are traced from it, the rest is drawn in code. A theme's colours are in `THEMES` there and, for words and icons, in
`EUI_MENU_LOOKS`. The panel and the capsules are nine-slices: the panel is as tall as its entries need.

The mark on News shows while `eui_news_unread()` finds a post in `NEWS_POSTS` the player hasn't opened. The first press of an arrow key
or the d-pad goes to the main button (`EuiMenuFirstFocus`), because the engine would take the highest button on the screen.

## Dialogue and choices

`screen say`, `screen choice` and `screen quick_menu` are in `game/screens.rpy`; the parts they share with the Settings
preview are in `eui_dialogue.rpy`.

- **Room for the words.** `eui_say_layout(who, what, adjustment)` measures the line at the player's size, spacing and font.
  The window grows upwards to at most `EUI_SAY_TALLEST` (`EUI_SAY_TALLEST_ASKING` while choices show).
- **A line that needs more turns its pages.** Continue shows the next page and moves the story on only from the last
  one, whichever way it is pressed. Up and down, or the wheel, move by a line. Auto-forward gives each page its reading time.
- **Choices** come from `eui_choice_layout`: one width for all, heights from their words, and a list that scrolls when it is
  too tall. They stop above the question.
- **Each style draws its own window** around the same words: `eui_story_window`, `eui_classic_box` and `eui_komic_box` transclude
  `eui_say_words`. The Settings preview uses the same screens, so change a style there and both follow. `eui_words_look()` is the
  one place that decides font, size and colour of the words; `EuiSayLayout` measures with it.
- **KOMIC's gradient** is at full strength behind every word. `EUI_KOMIC_STRENGTH` sets it for 40, 80 and 100 % window opacity.
- **Names keep the characters' own colours.** `eui_speaker()` makes one lighter, or darker on paper, only as far as it needs to read
  (4.6:1 on `EUI_NAME_BEHIND`). Characters without a colour, and the player, get the style's own.
- **Capitals** (Classic's and KOMIC's names, Classic's choices) are made by `eui_caps()` when they are drawn. The script, the history and
  what is read aloud keep the words as they are written.
- **Choices** look as `eui_choice_look()` says, in every style. The last one ends at `EUI_CHOICE_BOTTOM`.
- **One quick menu.** `quick_menu` draws the one of the chosen style: `eui_story_quick_menu` or `eui_round_quick_menu`. All have the same ten
  buttons (`EUI_STORY_QUICK`). Never add buttons to `screen say`.
- **A scrolling area needs a new key for each line or menu** (`for ... index id(...)`), or Ren'Py opens the next one where
  the last was left.

## The Ellrijord dialogue style

`eui_story_style.rpy` has everything of this style: `eui_story_window` (paper, portrait, a cream name plate, lavender for the
player's own name, a small divider when nobody speaks), `eui_story_text`,
`eui_story_choice`, `eui_story_continue` and `eui_story_quick_menu`. The story and the Settings preview both use them, so change
them there only. Art: `game/gui/ellrijord/story/`, made by `story_assets()` in the asset tool. The paper never gets fainter than
`eui_story_alpha()` allows, which keeps the ink at 4.5:1 over black. New players start with it and Reset gives it: the default is in
`core/preferences.rpy`. `eui_known_player()` in `eui_story_style.rpy` runs before anything else and lets everybody else keep what they had.

### The speaker's portrait

`eui_story_portrait(who)` gives it: a head-and-shoulders cutout, faded out at the bottom, or None. The window, the measuring of the words
and the Settings preview all ask it. Its place is a setting, `pref_dialogue_portrait`: "left" (default and after Reset), "right" or "hidden".

- **To add one**, put a picture with a transparent background into `game/gui/dialogue_portraits/`, named after the speaker: `rika.webp`,
  `lady_ender.png`. With the same camera as `tsuki.webp` nothing else is needed. Otherwise add where its head is to `EUI_STORY_HEADS`.
- **Every head has the same size and height** (`EUI_STORY_PORTRAIT_HEAD`), whatever the size of the picture. The pictures are never changed:
  scaling and fading happen when they are drawn. The two masks are drawn by the asset tool.
- **Without a new picture** a speaker keeps the older round one from `gui/hud/portraits/`, without its white ring. Classic and the other
  pages always use those.
- `test_ui_b3.py --part portrait:left` (`right`, `hidden`, `pictures`, `settings`) checks it.

## History, name, credits, save and load

- **History** (`eui_history.rpy`) only reads `_history_list`. Rows take focus only while the game reads aloud.
- **Name** (`eui_profile.rpy`). The scene and the chosen character move a little against the pointer (`EuiDepth`), and the characters
  change places with `eui_name_swoop`; with Reduce motion they only fade. `EUI_NAME_ART` places the original art. `eui_name_problem()` decides what a name may be; `EUI_NAME_SHOWN` lists the letters every story font
  has. After changing a story font, run `test_ui_b3b.py --part name`, which checks that list. To move the focus from code,
  use `eui_name_focus()`: `renpy.set_focus()` alone leaves the engine thinking that the mouse is in use.
- **Credits** (`eui_credits.rpy`) reads people from `CREDITS_ENTRIES` in `custom_credits_menu.rpy`. Details show once they are no longer the
  placeholder text. `EUI_CR_SECTIONS` says which roles go under which heading; a role that isn't in it is shown under
  "More contributors". Music, tools and fonts are lists at the top of the file.
- **Save and load** (`eui_saves.rpy`). `eui_save_info(slot)` is all a card knows. `eui_save_note()` adds `ell` (day, time, place, name,
  route, DLC) to the JSON of new saves; it never raises. Everything must keep working without it, because older saves have none.
  `eui_save_write()` and `eui_save_delete()` do the work and then change the play-time table, never the other way round.
- **Lists that never change during play** are `define`d in capitals, never `default`. A `default` list is stored in every save, and an old
  save then brings the old list back (bug #8).

## News and Extras

One file per page in `game/ui_kit/screens/`, all on the shared parts of `eui_page.rpy`.

- **Shared parts** (`eui_page.rpy`): `eui_page()` is the backdrop, the title, the way back, Esc and the controller's back button. `eui_list()` is a list that
  scrolls, `eui_details()` text that scrolls only when it has to, `eui_filters()` a row of pills, `eui_picture_card()` a picture with round corners.
  Give every page an `EuiScrollKeys` with the ids of its lists; it must be `define`d and stand last in the screen.
- **News** (`eui_news.rpy`): write posts into `NEWS_POSTS`; the file says how. `persistent.news_read` holds the ids of the posts that were read.
- **Gallery** (`eui_gallery.rpy`) shows only what `game/Gallery/gallery_*.rpy` lists. `extra_gallery_lightbox` is the picture view for the whole game.
- **Achievements** (`eui_achievements.rpy`): players see `EUI_ACHIEVEMENTS`. `EUI_ACHIEVEMENTS_LATER` (Platinum) is shown as coming later and isn't counted, until
  its id is moved to the first list. The other 25 definitions are samples; only a developer build lists them.
- **Music room** (`eui_music.rpy`): tracks register themselves from `game/audio`. The five old layouts are behind a button in developer builds.
- **DLC library** (`eui_dlc.rpy`): an entry can be played once `DLC_PLAY_CONFIG` says `"finished": True`. Pictures go into `EUI_DLC_ART`.
- **Secrets Vault** (`eui_vault.rpy`): a code needs a line in `SECRET_CODE_DATA` and, for its sign and reward, in `EUI_VAULT_CODES`.
- A list that is `define`d counts as a constant inside a screen. If code may replace it (as tests do with `NEWS_POSTS`), read it through a function.

## Player Hub

`inventory_menu(tab="overview")` in `game/ui_kit/screens/eui_hub.rpy`. The name is old, because free roam, the pause menu and the portrait button open it by that name.

- **One screen, seven pages.** `EUI_HUB_TABS` lists them. A page is a left and a right half (`eui_hub_<page>_left`, `_right`) that the frame puts into the journal.
- **Shared with Extras:** `eui_collection_button`, `eui_collection_view`, `eui_character_button`, `eui_character_title`, `eui_character_traits`, `eui_achievement_row` and
  `eui_achievement_details`. Change them once and both places change.
- **Data** comes from the game: `eui_hub_now()` (day, time, place, DLC), `eui_hub_quests()`, `eui_hub_items()`, `eui_hub_places()`, `eui_collections()`, `ell_inventory_character_items()`.
  Nothing is stored by looking.
- **Collectible totals** come from `game/scripts/quests.rpy`: `ELL_COLLECTIBLES_PLANNED` (15 per set) for every counter, both quests and Frame Hunter, and `ELL_COLLECTIBLES_AVAILABLE` for what can be found today.
  A new piece is added there; "Available in this version" and "Coming later" follow from it.
- **A new room in the house:** its area on the plan goes into `EUI_HUB_HOUSE`. **A new place in town:** its spot goes into `EUI_HUB_TOWN`.
- **Hearts** are not shown. The numbers are still in `ell_inventory_character_items()`.

## The world: free roam, map, Day 1, popups and PC

`eui_world.rpy`, `eui_day1.rpy` and `eui_pc.rpy` in `game/ui_kit/screens/`. The screens keep their old names and return what they always did, so the story scripts are unchanged.

- **Parts** (`eui_world.rpy`): `eui_world_top()` is the card with the time and the place and the buttons at the right; `eui_world_dock()` the bar at the bottom; `eui_world_button()` a
  button with a sign, a label and a key; `eui_world_name()` the name of something in the picture; `eui_world_hint()` a small card with a reason. The top, the bar and the buttons take their content
  from the caller.
- **Something to use in a room's picture** is a button with `hover_background eui_frame("hotspot")`. The bedroom's are in `EUI_WORLD_SPOTS`, small finds in `EUI_WORLD_FINDS`, Day 1's in `EUI_DAY1_SPOTS`.
  Everything that can be used in the picture is in the bar too.
- **A new action of a room** needs a line in `EUI_WORLD_ACTIONS` (sign and language key); without one it shows the game's own words.
- **A new place on the map** needs its spot in `EUI_WORLD_PINS`. Opening hours and reasons are read from the game's rules (`eui_world_hours`, `eui_world_reason`), never written twice.
- **Popups** (`eui_day1.rpy`): call `day1_game_ui_popup(title, subtitle, body)` as before. `EUI_POPUP_KINDS` gives a title its sign, colour and translation. Texts that explain the game go into
  `EUI_POPUP_TEXT`; what isn't listed there is shown as it is written.
- **PC** (`eui_pc.rpy`): see [pc-desktop.md](pc-desktop.md). The signs of the apps are `derived/app_<name>.png`, drawn by `build_ui_kit_assets.py`.
- **Whole numbers for sizes.** Ren'Py reads a fraction as a share of the room there is: `xmaximum 900.0` is not 900 pixels. `eui_text_size()` returns fractions; write `int(...)`.

## The minigames

`eui_games.rpy`, `eui_memory.rpy` and `eui_fishing.rpy` in `game/ui_kit/screens/`. The screens keep their old names and return what they always did. The rules stay in `game/minigames/`.

- **A new minigame** is registered in `ELL_MINIGAMES` as before. Its card on the list needs a line in `EUI_GAMES` (picture and language keys).
- **Shared parts** (`eui_games.rpy`): `eui_games_page()` is a page with Save, Menu and a way back; `eui_game_prompt()` a question or a pause: the `soft` answer is the safe one, it has the focus and stands on the right; `eui_lesson()` the
  rules of a game on cards.
- **Focus names.** A screen that is called again and again, like the Memory board, gives its buttons a `focus` name (`focus_name` of `eui_button`). Without it the engine counts the buttons, and
  the focus jumps when their number changes. Don't end such a screen with a timer only to draw a clock: a key pressed at that moment gets lost.
- **Moving the hook** (`fishing_displayable.rpy`): keys and buttons only set the target the mouse would set (`steer`). Speed, weeds, branches and void magic stay in `fishing_model.rpy`, which has no input.
- **What the lake says** is written in English in the model and shown through `EUI_FISH_NOTICES` and `EUI_FISH_NAMED`. A new message needs a line there; `test_ui_c4.py` finds a missing one.

## Controller, keyboard and start

`eui_controller.rpy` in `game/ui_kit/screens/`. The screens keep the names by which the engine and the controller add-on open them.

- **Unplugged:** `eui_pad_lost()` and `eui_pad_go_on()`. The story waits behind the prompt by itself. A new minigame with a clock of its own has to be told there, as Memory and the lake are.
- **Calibration** draws the engine's routine; `EUI_PAD_STEPS` has the order in which the engine asks. The engine keeps the results, the kit stores nothing.
- **A page of the menus that fades in** listens to Esc and B at once (`eui_menu_fade` in `eui_motion.rpy`), but not yet to clicks and Enter, so that a double click presses nothing on the next page.
- **The signs "Auto-forward" and "Skipping"** are one screen, `eui_reading_sign`.
- **Ren'Py's own messages** are translated in `game/lang/engine_text.rpy`. The English on the left has to stay exactly as Ren'Py has it: after an update of Ren'Py, a message whose English changed shows in English again.
- **Who speaks:** `eui_is_player(who)` asks for the character object of the line, not only for the name, because a player may choose a name that somebody in the story has.
- **All screens at once:** `python -B tools/audit_ui.py --sdk ... --output ...` opens every view and lists untranslated texts and anything from outside the kit.

## Known limits

- **One background object per style.** Ren'Py has one hover state, and a style's background object is
  shared by all its buttons. Live, that is fine, because only one widget is focused at a time. The
  showcase therefore draws its fixed-state previews from `EUI_SKINS` instead.
- **Thin bars differ slightly from the kit.** The 4–8 px progress-bar tracks differ from the kit's 1x PNGs
  by a mean of up to 1.3/255, because the 2x art is downsampled. They look identical at 100 %.
- **Cocoa text on primary buttons.** Primary capsules use cocoa text, as on the boards, rather than the
  kit CSS's white. White on pink has a contrast of 2.5:1; cocoa reaches about 4.5:1.
