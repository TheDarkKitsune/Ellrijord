# Saves from older versions: results

**In short.** Saves made by five older versions load in this one at the same line, with the same story, inventory and
relationships. They are not changed by being looked at or loaded. Your genuine saves were never used, migrated or rewritten.

## How it was tested

`tools/test_ui_compat.py` takes the scripts of an older version from git and really plays it, on a throwaway copy, with its own saves. It
makes manual, quick and automatic saves, a save with a high number, and gives the player unlocks, achievements, collectibles and DLC. Then the copy
is updated to today's scripts, as on a player's computer, and today's version opens every one of those saves.

To prove that new content shows, the test adds one contributor and one secret picture to the updated copy only.

## Results, final build

| Saves made by | Checks |
|---|---|
| before the redesign (`ui-pass2-baseline`) | 39 of 39 |
| Phase B1 | 39 of 39 |
| Phase B2.1 | 39 of 39 |
| Phase B3, first part | 39 of 39 |
| Phase B3, second part (the version before this one) | 42 of 42 |

Checked for each save: found in the list; picture, date and play time shown; loads at its own line; the same story values,
inventory and relationships; the new contributor and the new picture are there; what was unlocked still is, and nothing else is.
Then, for each version:

- Loading changes no save file, byte for byte.
- The story goes on from an old save, can be saved again, and that save loads the same.
- Achievements, unlocks, collectibles, DLC ownership and settings stay as they were.
- **Missing details.** The versions before the second part of B3 stored no day, place or name. These show as *Not recorded*, never a guess.
- **Going back.** The version before this one also loads a save made by this one, with its own credits and gallery.

Through the screen itself, as a player does it, `test_ui_b3b.py` also loads manual, second-page, quick and automatic saves of an older version, and
covers damaged saves, saves without a stored play time, and saves from another computer.

## What was moved out of the saves (#8)

| Before, stored in every save | Now, part of the game |
|---|---|
| `credits_entries` | `CREDITS_ENTRIES` |
| the five gallery lists (`gallery_…`) | the same names in capitals, `GALLERY_…` |

- I searched every use first: nothing changes these lists during play.
- The new names matter. Loading an old save puts its old lists back under the old names, and nothing reads those any more.
- Every old save really has its own old list inside; the test looks into the files. Those copies stay there, harmlessly.
- `save_ui_selected_slot` was **not** moved. It is the state of a screen, not content.
- What players have unlocked was never in these lists, and wasn't touched.

## Save size

**About 5 % smaller, which nobody will notice.** The same scene was played twice from its start and saved at the same line, without a
picture: 11,185 bytes without the lists, 11,764 bytes with them. That is 579 bytes less. The picture in a save is many times larger. The gain of this
change is correct content, not smaller files.

## Not covered

- Saves from before `ui-pass2-baseline`, the last commit before the redesign.
- Your own saves. Please try one: check 4.2 in [HUMAN_TESTS.md](MANUAL_TESTS.md).
