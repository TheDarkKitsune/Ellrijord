# Original UI style reference

The source CSS uses local system fonts only. Body fallback order: Nunito, Quicksand, Segoe UI Rounded, Segoe UI, Hiragino Maru Gothic ProN, Yu Gothic UI, system-ui, sans-serif. Headings: Nunito, Segoe UI Rounded, Segoe UI, system-ui, sans-serif. Exact appearance depends on installed fonts. No font files are supplied. For a VN, select a locally available font you have permission to distribute; Nunito is the first preference in the source.

- Base UI: clamp(16px, 1.78vh, 21px) × text scale; 19.224px at 1080p and scale 1.
- Body line height 1.4; normal UI buttons 700 weight, objectives 800, title and clock 900.
- Rounded panels: 18px radius, 2px border (#ecd3cb). Stitched decoration inset 7px, 1.5px dashed #dfb9ae at 70% opacity.
- Main shadow: 0 10px 30px rgba(74,54,49,.18), 0 2px 6px rgba(74,54,49,.12).
- Buttons: capsule radius, cream fill #fffaf4, #dfb9ae border; hover white with #c4567a border. Primary gradient #f6a9bd to #e9849f. Disabled opacity .5.
- Tsuki speaker: #d0587a, fox emblem. Hana: #8a5aa8, blossom emblem. Sibling: #3f7fb0, star emblem. Narration: #7a6a62, no emblem.
- Use `palette.json` for the exact CSS color tokens and `Original_Source/styles.css` for additional colors and layout rules.
