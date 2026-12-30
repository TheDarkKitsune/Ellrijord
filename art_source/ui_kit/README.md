# Ellrijord UI Kit
Tsuki’s Day Off · Enderfall · source-derived asset export

## Start here
1. Extract the entire ZIP, retaining its folder structure.
2. Open `Asset_Catalogue.html` in a browser. Search or filter the catalogue to browse the 225 asset designs and open each PNG or available SVG.
3. For Ren'Py, copy `PNG_1x` into `game/gui/ellrijord/` (rename the folder to `ellrijord`). The supplied example expects that path. If your game uses a higher design resolution, use the 2× files instead and adjust the layout and frame margins accordingly.
4. The optional `RenPy_Examples/ellrijord_ui_demo.rpy` provides an isolated example screen. It does not overwrite existing screens or styles. Copy it into `game/` and invoke `call screen ellrijord_ui_demo` from your own test label.

## What's included
- PNG_1x and PNG_2x: 225 asset designs each, RGBA with transparency where appropriate.
- Editable_SVG: 118 source-derived vector illustrations/maps and 10 simple editable shape masters. Shape masters omit browser shadows; the PNGs are the authoritative appearance for complex CSS visuals.
- Nine_Slice: plain, stitched, choice, card, hint and fixed-height capsule button variants, without baked shadows. Margins are in the JSON manifest. The stitched dash pattern may stretch along edges when scaled significantly; repeat/tile or regenerate if you require constant dash spacing.
- Original_Source: the uploaded UI CSS and TypeScript definitions, plus layout and dialogue speaker data. These are reference source, not a standalone executable game.
- Style_Guide: palette, manifest, preview, typography and sizing notes.

## Fidelity and limitations
The original game ZIP was not modified. The CSS component art was rendered in Chromium with transparent backgrounds, retaining the original paint rules; UI text is omitted except intentional artwork labels, the matched-card tick and the explicitly labelled map. Blank surfaces use chosen representative dimensions, not measurements of every possible in-game layout. The renderer uses the original CSS's 1080p sizing basis (19.224 px default font size at scale 1); PNG_2x preserves twice the pixels. CSS state movement, live blur, dynamic progress, typewriter effects, responsive layout, and gameplay logic remain engine responsibilities. The backdrop PNG contains the original tint only, not a live scene blur. Native browser controls reflect the export browser/platform; the game uses native controls as well. Ghost button backgrounds are transparent by design and need no image. The pressed button reuses the hover surface; animate its 1-pixel downward motion separately. Map is a static all-visited/closed-door snapshot from original geometry, with a separate marker and optional labels. Cooking plates include the combinations produced by the source generator; some combinations may not be available in normal gameplay. No fonts are included. Fonts in a browser resolve to installed local fallbacks, and Ren'Py must use your separately licensed local font. The examples are illustrative and have not been run inside Ren'Py in this environment.

## Padding and scaling
`Style_Guide/asset_manifest.json` records the core dimensions and symmetric transparent padding in logical 1× pixels for each PNG. Most shadowed panels have 48 px per side, so put text relative to the core, not the outer image edges. The PNG canvas is (core width + 2 × padding) by (core height + 2 × padding), doubled for PNG_2x. Prefer the nine-slice folder for arbitrary panel dimensions. Capsule button nine-slices are intended only for horizontal stretching at the original fixed height. Full-screen overlay PNGs are 1920 × 1080 (or 3840 × 2160). Icons are 64 × 64 or 128 × 128, with original 24-unit SVG viewBoxes.
