# Save bugs #7 and #8: what they are, and how I would fix them

**Status: the fixes wait for your approval.** Nothing below has been changed, except where it says so ("Now"). Both bugs were
reproduced in the real game (build `5852efc`) with `tools/repro_save_bugs.py`, in a temporary copy with its own saves.

## #7a. Autosaves and quick saves can't be seen

- **What happens.** The save and load screens list only the manual slots 1 to 11. The game also keeps up to 10 quick
  saves and 10 autosaves, but no screen shows them. Quick load reaches the newest quick save only.
- **To see it.** Play a few lines, press Quick save, open Load. The quick save isn't there.
- **Measured.** Saves on disk: `1-1`, `auto-1`, `quick-1`. The load screen offers `1-1` and ten empty slots.
- **Correction.** Pages for quick saves and autosaves. **This part is in the new save and load screens**, because you asked
  for manual, automatic and quick saves to be told apart. It only reads what is already on disk.
- **Risk to saves.** None.

## #7b. Cancelling "Overwrite" or "Delete" still changes the play time shown for that save

- **What happens.** The play time of each slot is kept in the player's persistent data, not in the save. The buttons write
  it (or erase it) *before* the prompt asks, so "Cancel" comes too late.
- **To see it.** Save to slot 1, play on, choose slot 1 again, press Overwrite, then Cancel. Slot 1 now shows the time of
  the game you are playing now. With Delete, then Cancel, it shows `--:--:--`.
- **Measured.** Saved play time 3600 s. After cancelling Overwrite: 1 s. After cancelling Delete: gone. The save file
  itself was not touched either time.
- **Proposed correction.** Write or erase the play time only after the save or the deletion has really happened
  (`FileSave(..., action=...)`, and a check that the file is gone).
- **Risk to saves.** None. No save file is read or written differently. Play times that were already lost this way can't be
  brought back.
- **Now.** The new screens still write that table in the old order, but players no longer see the mistake: Ren'Py has
  always stored the play time inside each save, old saves included, and the new screens show that one. The table is only
  used for a save that lacks it. So this is a clean-up of the stored data rather than something players notice.

## #8. Old saves bring back old lists

- **What happens.** `credits_entries`, the five gallery lists (`gallery_character_images`, `gallery_character_thumbs`,
  `gallery_gameplay_images`, `gallery_secret_images`, `gallery_extra_images`) and `save_ui_selected_slot` are declared with `default`. Ren'Py stores such variables in every save. Loading a save puts back the list as it was then.
- **To see it.** Save. Update the game with one more name in the credits. Load the save. Credits shows the old list until the
  game is restarted. The same goes for pictures added to the gallery.
- **Measured.** The save was made with 20 names, the updated game has 21. After loading: 20.
- **The obvious fix doesn't work.** Changing `default` to `define` was tried: after loading the old save it is still 20,
  because the old save puts its own copy over the new one.
- **Proposed correction.** `define` under a new name (for example `CREDITS_ENTRIES`), and use that name everywhere. Tried: after
  loading the old save it is 21. The old name stays declared, unused, so old saves load without complaint.
- **Risk to saves.** Low. Old saves load as before and keep their unused copy. New saves are a little smaller. Only lists
  that never change during play may be moved, so each one has to be checked for code that adds to it. Unlocked
  pictures are kept elsewhere (`persistent.gallery_unlocked_images`) and are not affected.
- **Going back to an older version of the game** with a newer save also works: the old game declares its own list.
- **Now.** Nothing is changed. The new credits screen reads `credits_entries` as before.

## What I need from you

1. **#7b:** may I write the play time only after the save or deletion has happened?
2. **#8:** may I move the fixed lists to new names, one by one, after checking each?
