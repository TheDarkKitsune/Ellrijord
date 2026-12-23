# The music room's developer panel (#12, blocker R7)

**Fixed in `76de749`, approved by the owner and closed on 23 December 2026.** Players no longer see the panel. All five layouts stay in developer
builds, to be considered for the new music room (C5).

## Result

| | |
|---|---|
| Built game | 27 of 27: no panel and no way to the other layouts. *Return* is whole on the screen, can be clicked and focused, and leads to Extras, at normal text, 125 %, 150 %, and 150 % with 150 % line spacing |
| Developer build | 11 of 11: the panel is there and opens all five layouts |
| Before the fix | 15 of the 27 checks failed. *Return* was almost gone at 150 % text alone already: a strip of 10 pixels |
| Every other suite | all pass on the same build: serious bugs 308 of 308 with the two above, old saves 319, dialogue 308, history and saves 363, settings 400, isolation 40, and the rest |
| Player data | the 91 real files were the same byte for byte before and after every run; opening the music room changes no unlock and no setting |

Raw report: [music-room.json](serious-bugs/reports/music-room.json). The tests are the parts `music:developer` and `music:release` of `tools/test_serious_bugs.py`.
What follows is the investigation from before the fix.

## What it is

"LAYOUT SELECT" with *Layout 1* to *Layout 5* comes from the music-room template the game uses. The template's own comment says it is "only for
development" and should be removed once a layout is chosen. The game opens Layout 1 (`music_room3`). The panel is the only way to the other four.
Nothing hides it in a built game.

## What players can do with it

Checked with the real buttons from the main menu, in a simulated built game and in a developer build, at normal and at the largest text.

| | Found |
|---|---|
| **Return disappears** | At the largest text (150 %, with 150 % line spacing), the panel fills the sidebar of Layout 1. *Layout 5* and **RETURN** are pushed off the screen, so the button can't be clicked |
| Unfinished layouts | In 2, 3 and 5 the panel overlaps other parts or is cut off. Layout 4 has buttons drawn over each other and a menu button that does nothing. Layout 5 shows rows of broken characters |
| Lost on the way back | *Return* in Layouts 2 to 5 goes to the main menu, not to Extras |
| Player data | **Not affected.** Nothing is stored, the choice isn't remembered, and names of locked tracks stay hidden in all five |

It is a fault of the screen and no danger to unlocks. Because of the lost button, it should be fixed before C5 and not wait for it.

## The fix, as proposed and made

One file, `game/music_room.rpy`:

1. The panel exists only when `config.developer` is on, as with the DLC panel. That covers all five layouts.
2. In Layout 1 its spacing and second line go with it, so that no gap or double line is left.
3. The other four layouts stay in the project for you. Players have no way to them.

I tried exactly this in a throwaway copy. In a built game the panel is gone, the other layouts can't be reached, and *Return* is on the screen at both
sizes and leads to Extras. In a developer build everything is as before. **One visible change:** *Return* moves up, to just below the categories.

![Left today, right with the fix. Above normal text, below the largest](music-room-panel.jpg)

**Tests to add with it:** a part `music` in `tools/test_serious_bugs.py`, for a built game and a developer build: the panel, the way back at both text sizes,
the ways to the other layouts, and unchanged player data. Then every suite again.

## Not part of this fix

- At the largest text, "CATEGORY" and the player bar of Layout 1 don't fit. That was so before, and belongs to the new music room (C5, bug #75).
- In a developer build at the largest text, the panel still hides *Return*. Only the developer sees that.
- Whether the four unused layouts are deleted: your choice, best made with C5.
