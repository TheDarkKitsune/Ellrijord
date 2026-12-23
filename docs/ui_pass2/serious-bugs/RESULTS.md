# Serious bugs: results of steps 0 to 4

Local on `ui/pass2`; nothing pushed or merged. The plan is [PLAN.md](PLAN.md). **Approved by the owner on 23 December 2026 as a development milestone**, not for public release.
The checks for a person and the reviews of the translations stay open.

## What changed

| Step | Commit | For players |
|---|---|---|
| 0. Tests | `f73b933` | nothing. 115 of 196 checks failed on the build before the fixes ([report](reports/before-the-fixes.json)) |
| 1. Player data (#3, #73) | `4a4b88f`, `013079e` | Unlocks are never lost in silence. The reset codes ask first, clear only what they name, and can be undone |
| 2. Bonus stories (#4, #74) | `7fc7a3c` | Summer Festival is open to everybody. Starlit Paws, Spring Festival Story and Halloween Event say "Coming soon". The *Dev* panel is gone from built games |
| 3. Secret codes (#67, #3) | `96313e7` | `STARFALL` works. `VOIDMODE` is not offered. The reset codes and the list of codes exist only in developer builds |
| 4. The bag (#2) | `380d373` | Opening the inventory never takes away slots or items, never locks a slot and never moves an item |

## Unlock data that can't be read

You asked for this to be preserved and never silently reset. There are two cases, and the second was not in my plan:

1. **One entry can't be read.** It stays exactly as it is while the game only looks at it. When something new is unlocked, the old value is
   first put aside in the same file (`unlock_data_kept`). The player is told once.
2. **The whole file can't be read,** for example after a power cut. **This was the bigger danger:** Ren'Py starts with empty data and writes that over
   the damaged file, so everything was gone with no message and no copy. Now the game copies the file at the moment reading fails, next to the saves,
   as `persistent-unreadable-<date>`. The player is told, with the name of the copy.
   - If no copy can be made, for example on a full disk, the game writes nothing over the damaged file for as long as it runs.
   - If Ren'Py's second copy of the file is good, everything is there and no message appears.

**Limit:** a copy preserves the data; it does not repair it. Whether something can be recovered depends on the damage. The copies are never deleted
or put back automatically.

## What is stored

- Starting the game stores nothing new. New entries appear only after a reset code (`unlock_reset_backup`), an unreadable entry
  (`unlock_data_kept`, `unlock_notice_shown`), or a damaged file (the copy).
- Free stories are worked out each time and not stored. What the *Dev* panel once granted is neither changed nor removed.
- A stored "cheats" flag from `VOIDMODE` stays.

## Tests, all from the final build

The game files are those of commit `013079e`. Raw reports: [serious bugs](reports/after-the-fixes.json), [old saves](reports/old-saves.json).

| Suite | Result |
|---|---|
| Serious bugs | 270 of 270: unreadable entries 49, damaged file 15, new messages 65, codes 36 in a developer build and 20 in a built game, DLC 35 and 39, bag 11 |
| Old saves | Saves of six older versions, each with one made inside Starlit Paws: 48, 48, 48, 48, 51 and 50 checks. Players 22, font 4. All pass |
| Test isolation | 40 of 40 |
| Settings; dialogue and choices; History, name and credits | 400 of 400; 308 of 308; 363 of 363 |
| UI kit, main menu, artwork, contrast (78 pairs), image borders | all pass, no new lint warnings |
| Day 2, both routes | 39 of 39, twice |
| Desktop navigation and restart; profile; memory game | 76 and 4; all pass; 242 checks in each of three setups |
| Fishing | 53 of 53, **after a correction of the test**, see below |

**Two failures on the way, both looked into:**

- The first full run reported one new lint warning: my new file used a load order that Ren'Py keeps for itself. Fixed in `013079e`, and every suite was
  run again.
- In that second run the **fishing test failed once**. It had passed in the first run. It checked the catch without making sure that the game had
  calculated a frame since the fish was placed. Checking with no frame in between gives the same failure every time. The test now waits for a
  frame; the check itself is the same. It then passed six times in a row. No game file was changed for it.

**Your player data:** a new backup was made before the first change (91 files, each compared with its original). Every run used a throwaway copy, and
the 91 real files were byte for byte the same before and after each one. The backup is only a copy and is never restored automatically.

**Found by the tests while I worked, and fixed before this run:** my first copy of a damaged file came too late, as Ren'Py had already written over it;
and the message about an unreadable entry would have come back at every start.

## Still open

- The checks for a person and the new texts: [HUMAN_TESTS.md](HUMAN_TESTS.md).
- **Decision D, approved as a later step:** items that don't fit in the bag go to storage instead of being lost. Not started.
- Starlit Paws has its own list: [STARLIT_PAWS.md](../STARLIT_PAWS.md).
- Paid DLC needs a real check with the store before anything is sold.
- Release blockers: [RELEASE_BLOCKERS.md](../RELEASE_BLOCKERS.md).
