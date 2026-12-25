## Ellrijord UI kit (UI Pass 2): design tokens.
##
## Every screen built on the kit takes its colours, fonts, sizes and timings from here, so a change made
## here reaches every screen, DLC page and future feature that uses the kit.
## Colours come from the original component palette (ui_src/Ellrijord_UI_Kit/Style_Guide/palette.json and
## Original_Source/styles.css) plus the Pass 2 board chrome (plum and gold). Sizes are virtual pixels on
## the 1920x1080 canvas; the boards were drawn on a 1440x810 grid, so board values are multiplied by 4/3.
##
## The kit layer uses the prefix eui_ (Ellrijord UI) so it never collides with the game's own ell_ names.

init -30 python:

    # ------------------------------------------------------------------ palette (exact kit values)
    EUI_CREAM = "#fbf4ec"
    EUI_PAPER = "#fffaf4"
    EUI_PAPER_2 = "#fdf1ea"
    EUI_LINE = "#ecd3cb"
    EUI_LINE_STRONG = "#dfb9ae"
    EUI_PINK = "#f2b8c6"
    EUI_PINK_2 = "#f7d3dc"
    EUI_ROSE = "#c4567a"
    EUI_ROSE_DEEP = "#a33f62"
    EUI_TAG_ROSE = "#8f3354"        # words on a pale pink tag: 5.5:1 (EUI_ROSE_DEEP has 4.4:1 there)
    EUI_COCOA = "#4a3631"
    EUI_MUTED = "#7a625a"
    EUI_LAVENDER = "#c8b6e2"
    EUI_LAVENDER_2 = "#ece4f6"
    EUI_GOLD = "#e8c27a"
    EUI_MINT = "#bfe3d0"
    EUI_SKY = "#cfe3f4"
    EUI_WHITE = "#ffffff"

    # Atmospheric chrome from the Pass 2 boards.
    EUI_PLUM = "#21192f"
    EUI_PLUM_2 = "#40304e"
    EUI_GOLD_LINE = "#e8c27a80"     # 50 % gold hairline under screen titles
    EUI_ON_DARK = "#fffaf4"         # text on plum
    EUI_ON_DARK_MUTED = "#f8e9e0"
    EUI_BACKDROP_TINT = "#21192fbf" # plum at 75 % over the blurred menu art
    EUI_OBSERVATORY_TINT = "#1e152bd2" # the same over the observatory, which is a dark picture already (Phase C)
    EUI_CHROME_BADGE = "#633b50"    # the round badge behind a screen title's icon
    EUI_BADGE_ROSE = "#fae0e8"      # badges on prompts and menus: rose, and mint for "done"
    EUI_BADGE_MINT = "#dcefe5"
    EUI_GREEN_TEXT = "#2c6a4c"      # text beside the mint badge
    EUI_SCENE_DIM = "#2a1f3280"     # in-game journal over the live scene

    # Text colours on paper. Disabled text follows the kit CSS (opacity .5).
    EUI_TEXT = EUI_COCOA
    EUI_TEXT_MUTED = EUI_MUTED
    EUI_TEXT_DISABLED = "#4a363180"
    EUI_ACCENT_TEXT = EUI_ROSE_DEEP

    # The edge of a control the player can use (buttons, fields, tracks, switches): 3.4:1 on paper. Hairlines and
    # card edges, which only decorate, keep EUI_LINE and EUI_LINE_STRONG (UI Pass 2 B2.1).
    EUI_CONTROL_LINE = "#a98075"

    # High contrast (Settings > Accessibility). The art is in gui/ellrijord/high_contrast; these are the same
    # values as HC in tools/build_ui_kit_assets.py. Measured pairs: docs/ui_pass2/phase-B2.1/CONTRAST.md.
    EUI_HC_INK = "#2a1a17"          # text and edges on light surfaces
    EUI_HC_ACCENT = "#7a2446"       # chosen, filled, group labels
    EUI_HC_TINT = "#f7d3dc"         # chosen or hovered row
    EUI_HC_SOFT = "#6e4b44"         # hairlines and the edge of idle rows
    EUI_HC_OFF_TEXT = "#5f504b"     # unavailable controls
    EUI_HC_GOLD = "#ffd76a"         # on plum
    EUI_HC_BACKDROP = "#120c1cf2"
    # A colour used directly in a screen -> its high-contrast colour (eui_color).
    EUI_HC_COLORS = {
        EUI_COCOA: EUI_HC_INK, EUI_MUTED: EUI_HC_INK, EUI_ROSE_DEEP: EUI_HC_ACCENT, EUI_ROSE: EUI_HC_ACCENT,
        EUI_LINE: EUI_HC_SOFT, EUI_LINE_STRONG: EUI_HC_SOFT, EUI_ON_DARK_MUTED: EUI_WHITE,
        EUI_GOLD_LINE: EUI_HC_GOLD, EUI_MINT: "#1f7a4d", EUI_GREEN_TEXT: "#14492f", EUI_CHROME_BADGE: "#54142e",
    }

    # Speakers (Style_Guide/Typography_and_Usage.md).
    EUI_SPEAKER_COLORS = {
        "tsuki": "#d0587a",
        "hana": "#8a5aa8",
        "sibling": "#3f7fb0",
        "narration": "#7a6a62",
    }

    # Achievement medal tints used by the Pass 2 boards (fill, text).
    EUI_TIER_COLORS = {
        "bronze": ("#f2d4bd", "#8c583f"),
        "silver": ("#dbe4ee", "#536a82"),
        "gold": ("#f6e5bc", "#876223"),
        "platinum": ("#e8ddf6", "#74648b"),
    }

    # The full palette, for the developer showcase and for tools.
    EUI_PALETTE = [
        ("cream", EUI_CREAM), ("paper", EUI_PAPER), ("paper-2", EUI_PAPER_2), ("line", EUI_LINE),
        ("line-strong", EUI_LINE_STRONG), ("control-line", EUI_CONTROL_LINE), ("pink", EUI_PINK), ("pink-2", EUI_PINK_2), ("rose", EUI_ROSE),
        ("rose-deep", EUI_ROSE_DEEP), ("cocoa", EUI_COCOA), ("muted", EUI_MUTED), ("lavender", EUI_LAVENDER),
        ("lavender-2", EUI_LAVENDER_2), ("gold", EUI_GOLD), ("mint", EUI_MINT), ("sky", EUI_SKY),
        ("plum", EUI_PLUM), ("plum-2", EUI_PLUM_2),
    ]

    # ------------------------------------------------------------------ fonts (SIL OFL 1.1, see game/fonts)
    EUI_FONT_SERIF = "fonts/lora/Lora-VariableFont_wght.ttf"
    EUI_FONT_SERIF_ITALIC = "fonts/lora/Lora-Italic-VariableFont_wght.ttf"
    EUI_FONT_SANS = "fonts/nunito/Nunito-VariableFont_wght.ttf"
    EUI_FONT_SANS_ITALIC = "fonts/nunito/Nunito-Italic-VariableFont_wght.ttf"

    # Italic text uses the real italic files instead of a synthetic slant. Bold stays a weight instance.
    for _eui_upright, _eui_italic in ((EUI_FONT_SERIF, EUI_FONT_SERIF_ITALIC), (EUI_FONT_SANS, EUI_FONT_SANS_ITALIC)):
        config.font_replacement_map[_eui_upright, False, True] = (_eui_italic, False, False)
        config.font_replacement_map[_eui_upright, True, True] = (_eui_italic, True, False)
    del _eui_upright, _eui_italic

    # ------------------------------------------------------------------ type scale (px at 1080p)
    # Titles use Lora (regular); everything else Nunito. Text never goes below 20 px (13 px in a 1280x720
    # window), and the smallest sizes use a heavier weight so they stay readable (UI Pass 2 B1 polish).
    EUI_SIZE_DISPLAY = 64     # large feature titles
    EUI_SIZE_TITLE = 56       # page titles on paper (board 42)
    EUI_SIZE_CHROME = 50      # screen title in the plum header (board 37)
    EUI_SIZE_HEADING = 44     # journal page and section headings (board 34)
    EUI_SIZE_SUBHEADING = 36  # panel headings (board 26-28)
    EUI_SIZE_LEAD = 30        # card titles (board 22-24)
    EUI_SIZE_DIALOGUE = 34    # story text in the kit dialogue box
    EUI_SIZE_NAME = 30        # speaker name in the nameplate
    EUI_SIZE_STORY = 40       # the words of the Ellrijord dialogue style (Phase C)
    EUI_SIZE_PROMPT = 28      # what a prompt says
    EUI_SIZE_BODY = 24        # rows and paragraphs (board 17)
    EUI_SIZE_LABEL = 22       # control labels (board 15-16)
    EUI_SIZE_SMALL = 21       # secondary text (board 14)
    EUI_SIZE_GROUP = 20       # rose group labels such as "VOLUME MIXER" (board 14, weight 800)
    EUI_SIZE_CAPTION = 20     # captions and hints, the minimum

    # ------------------------------------------------------------------ spacing (px)
    EUI_SPACE_XXS = 4
    EUI_SPACE_XS = 8
    EUI_SPACE_SM = 12
    EUI_SPACE_MD = 16
    EUI_SPACE_LG = 24
    EUI_SPACE_XL = 32
    EUI_SPACE_XXL = 48
    EUI_PAGE_MARGIN = 64      # screen edge to content (board 48)
    EUI_FOCUS_PAD = 8         # room kept inside scrolling areas so focus rings (6 px outset) are not clipped

    # Capsule button heights (the kit capsule is 50 px; other sizes scale it uniformly).
    # Board sizes: xs = kit .btn.small (40), sm = pill tabs and key caps (board 34-36), md = kit capsule
    # (board 38), lg = secondary main-menu buttons (board 48), xl = Continue (board 56).
    EUI_BUTTON_SIZES = {
        # name: (height, text size, icon size, horizontal padding)
        "xs": (40, 19, 24, 18),
        "sm": (46, 20, 26, 22),
        "md": (50, 21, 28, 26),
        "lg": (64, 22, 32, 32),
        "xl": (75, 24, 36, 38),
        # Prompts and the pause menu (Phase C, the owner's designs).
        "menu": (60, 25, 32, 24),
        "prompt": (70, 27, 32, 34),
        "hero": (77, 31, 32, 34),
    }

    # ------------------------------------------------------------------ motion (seconds)
    EUI_MOTION_FAST = 0.12    # hover lift (kit CSS transform .12s)
    EUI_MOTION_BASE = 0.18    # fades and slides
    EUI_MOTION_SLOW = 0.25    # modal pop-in (kit CSS popIn .28s)
