# The music room's developer panel (#12, blocker R7)

**Investigated on 23 December 2026. The game has not been changed; the fix below waits for the owner's approval.**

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

## Proposed fix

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

- At the largest text, "CATEGORY" and the player bar of Layout 1 don't fit. That was so before, and belongs to the new music room (C5).
- In a developer build at the largest text, the panel still hides *Return*. Only the developer sees that.
- Whether the four unused layouts are deleted: your choice, best made with C5.
