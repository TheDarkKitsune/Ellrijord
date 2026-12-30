# Font licences

Checked on 22 December 2026, from the font files themselves and the pages linked below. This is a reading of what the
sources say, not legal advice.

| Font | Where it is used | Licence | Text in the game | Can it ship? |
|---|---|---|---|---|
| Lora | dialogue, history, body text | SIL Open Font License 1.1 | `game/fonts/lora/OFL.txt`, `FONTLOG.txt` | Yes |
| Nunito | labels, buttons, numbers | SIL Open Font License 1.1 | `game/fonts/nunito/OFL.txt` | Yes |
| Cinzel | headings; optional reading font | SIL Open Font License 1.1 | **added now:** `game/fonts/cinzel/OFL.txt` | Yes |
| Cinzel Decorative | titles, older screens | SIL Open Font License 1.1 | **added now:** `game/fonts/cinzel_decorative/OFL.txt` | Yes |
| DejaVu Sans, OpenDyslexic | optional reading fonts, part of Ren'Py | Bitstream Vera licence and public domain; SIL OFL | beside the fonts in `renpy/common`, shipped with the engine | Yes |
| **Water Lemon** | optional reading font (Settings) | **not established** | none | **No: release blocker** |

## Water Lemon: release blocker

I could not verify permission to ship this font file inside a game.

- **The font file** says "Copyright (c) 2025 by Khurasan. All rights reserved." and points to the studio's licence page.
- **The [licence page](https://khurasanstudio.com/license/)** lists several licences. One is an *App / Game License* (1 app,
  1 game). Another is a *Free License* that allows commercial projects but says nothing about games. The page doesn't say
  which of them applies to Water Lemon.
- **The [general terms](https://khurasanstudio.com/terms-conditions)** forbid redistributing or extracting the studio's
  products without its written permission. A game folder contains the font file itself.
- **The [FontSpace listing](https://www.fontspace.com/water-lemon-font-f141137)** carries a note from the designer that the
  font is free for personal and commercial use. It says nothing about games or about passing the file on.
- The studio's own site has no page for Water Lemon. The Cufon listing could not be opened.

So "free for commercial use" is likely true for pictures and prints made with the font. Whether the file may be handed to
every player is not answered anywhere I looked.

**Three ways to clear it. The choice is yours:**

1. **Ask Khurasan for written permission** to include the file in this game, and keep the answer with the project. The terms
   page gives a contact address. I have not written to anyone.
2. **Replace it** with one of the fonts below.
3. **Remove it.** The Settings list then has four fonts instead of five.

Do you still have a receipt or a licence file from when you downloaded it? That could settle it at once.

## Alternatives with verified permission

All four are under the SIL Open Font License 1.1, which allows a font to be bundled with software, sold software included, as
long as its licence text goes along. I read each licence file in Google's official font repository. None of them has been
downloaded or added.

| Font | Look | Copyright line | Accented letters |
|---|---|---|---|
| **[Fredoka](https://github.com/google/fonts/tree/main/ofl/fredoka)** (my suggestion) | round, soft and bold; the closest in mood, and easy to read in long text | Copyright 2016 The Fredoka Project Authors | all five game languages |
| [Baloo 2](https://github.com/google/fonts/tree/main/ofl/baloo2) | rounded, a little heavier and more playful | Copyright 2019 The Baloo 2 Project Authors | all five game languages |
| [Sniglet](https://github.com/google/fonts/tree/main/ofl/sniglet) | very bubbly; better for short text | Copyright (c) 2008 Haley Fiege and others | all five game languages |
| [Mali](https://github.com/google/fonts/tree/main/ofl/mali) | neat handwriting | Copyright 2018 The Mali Project Authors | all five game languages |

The descriptions of the looks are my judgement. "All five game languages" comes from each font's listed character sets; if you
pick one, I test every letter before it goes in.

## What happens to players who use Water Lemon now

If the files are removed or replaced, a player who had chosen Water Lemon sees the game's normal fonts. Nothing breaks, and
their other settings stay. Settings offers Water Lemon only while its file is there. This is tested
(see the review document).

## Notes

- **Cinzel's two files** each carry the complete licence inside them. The new `OFL.txt` files are that text, compared word for
  word with the licence text that came with Lora: no differences. Inside plain Cinzel, the embedded licence names "Cinzel
  Decorative" as the reserved name; the copyright line of the same file says "Cinzel", so that line is used.
- Both Cinzel files have an older "editable embedding" flag. The licence text is what grants the right to bundle them.
- The Open Font License doesn't allow selling a font on its own, or using a reserved name for a changed version. The game does
  neither: no font file has been altered.
