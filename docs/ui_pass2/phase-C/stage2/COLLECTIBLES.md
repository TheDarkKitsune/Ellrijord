# Collectibles: what the game really has

Investigation for decision 12. **Nothing has been changed**: no total, no quest, no achievement, no stored value. The owner decides.

## The short version

The game asks for 25, counts to 15, and has 1.

| Set | Can be found today | The hub and Extras count to | A quest asks for | An achievement asks for |
|---|---|---|---|---|
| Tsuki's plushies | **1** (`cat_plush_1`, bedroom) | 15 | 25 (`tsuki_lost_plushies`) | none |
| Picture frames | **1** (`picture1`, bedroom) | 15 | 25 (`picture_frames_25`) | 25 (Frame Hunter, `picture_frame_hunter_25`) |
| Foxfire paw prints | 0 | 15 | none | none |
| Dream fragments | 0 | 15 | none | none |
| Mystic relics | 0 | 15 | none | none |

- No code hands out a paw print, a dream fragment or a relic. The new pages say "Coming later" for them, instead of 0 / 15.
- Both quests and Frame Hunter are shown as goals, but nobody can finish them at the moment, with 25 or with 15.
- The 25 came with commit `69bfaae` (17 March 2026). All the design boards say 15.
- **Pictures that exist:** 15 plushie illustrations, in the Memory game (named there "Tsuki's 15 Plushies", with temporary names; only the first is linked to a
  collectible), and 1 picture for a frame.

## Progress that exists

Read from a backup copy of the owner's data; the real files were not touched.

| | |
|---|---|
| Plushies found | 1 |
| Frames found | 1 |
| Frame Hunter | 1 of 25, not earned |
| Quests | "Tsuki's Lost Plushies" is active in the saves of Days 1 and 2. "Picture Frame Collection" is in no save. Neither is completed anywhere |

Because only one plushie and one frame can be found, **no player can have finished a set**. What was found is stored by name, not as a number out of a total.
So a new total takes nothing from anybody, whichever number is chosen.

## The choices

| | What changes | For | Against |
|---|---|---|---|
| **A: 15 everywhere (recommended)** | The two quests and Frame Hunter ask for 15, and their descriptions say 15. The ids keep their old names, so progress carries over | Agrees with every design, the hub, Extras and the 15 plushie pictures | 14 more plushies and frames still need a place in the story |
| **B: 25 everywhere** | The hub and Extras count to 25 for plushies and frames | Quest and achievement texts stay | 10 plushie pictures and 24 frame pictures don't exist; the designs show 15 |
| **C: leave it for now** | Nothing | No decision needed until the hiding places are planned | Players see "1 of 25" in the quest and "1 / 15" beside it |

Hiding places are story content and are not part of any of these choices; they stay with the owner.

## Also found, not changed

- **The frame quest can be missed.** The game only starts "Picture Frame Collection" at the moment a new frame is found. The frames are remembered for all
  playthroughs, so somebody who found the frame before never gets the quest in a new game. This is why it is in no save of the owner's.
- The old hub stopped the game when Paw Prints, Dreams or Relics was opened after a frame had been found (bug #84). The new hub doesn't.
