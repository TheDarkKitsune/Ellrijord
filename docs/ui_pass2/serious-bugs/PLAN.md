# Plan: fixing the serious bugs

**Status:** steps 0 to 4 and the recommendations for A to D were approved on 23 December 2026, and are done: [RESULTS.md](RESULTS.md). Below is the plan
as approved, with two changes by the owner:

- **Starlit Paws** is not opened in step 2. It says "Coming soon", nothing in it is touched, and step 5 is now [its own list](../STARLIT_PAWS.md).
- **Unreadable unlock data** must be preserved, never overwritten or silently reset. That widened step 1 to a damaged file as a whole.

## Order of work

| Step | What | Bugs | Needs from you | Size |
|---|---|---|---|---|
| 0 | Tests that show each bug on today's build | all | approval of this plan | small |
| 1 | Player-data protection: nothing erases unlocks without a question and a way back | #3, #73 | decision A | small |
| 2 | Bonus stories open to everybody, developer panel hidden | #4, #74 | decision B | small |
| 3 | Secret codes that do what they say | #67, #3 | decision C | small |
| 4 | The bag never shrinks | #2 | nothing | very small |
| 5 | Starlit Paws: epilogue, art, sound, achievements | #6 | your content; nothing starts before we agree on it | depends on the content |

Each step is one commit that starts and passes its tests by itself, so each can be undone by itself.

## Rules for every step

- **Your data.** Nothing reads your saves to change them, and nothing migrates, restores or rewrites them. You play this same
  folder, so a change reaches your game at its next start. That is why every step below says what it does to stored data.
- **Before the first change** I make a new backup of your player data. It is only a copy. The older backup is kept, and neither is ever
  restored automatically.
- **I don't edit game files while your game is open.** Ren'Py can reload changed scripts in a running game.
- **Tests** start the game only through `tools/engine.py`. A throwaway copy, its own saves and keys, a refusal while your game is
  open, and a check of your real files before and after are mandatory for every run, also for small experiments.
- **Not touched without your agreement:** story text, where collectibles are, contributor names and roles.

## Step 0. Tests first

A new tool, `tools/test_serious_bugs.py`, shows each bug on today's build and must fail there. After each fix its part must pass.
`tools/test_ui_compat.py` gets three more comparisons before and after: DLC ownership, redeemed codes, and the whole contents of the bag.

## Step 1. Player-data protection

**Today.** `FOGRESET` and `MUTEVAULT` erase at once, for all saves together. Reading the code again showed more than the first plan said:

- `FOGRESET` says it resets "hidden images and plushies", but it clears **every** gallery unlock. Today those are the same. The first
  character or gameplay picture that the story unlocks would be erased as well.
- The reset is only half done. The achievement progress, the "first plushie" mark and Tsuki's reaction stay. A quest
  that was finished stays finished, but its counter falls to 0.
- What was erased can only be found again by playing Day 1 or Day 2 again. A save from later in the story can't get it back.

**Change.**
1. Both codes ask first, in the game's warning prompt. It names what will be locked, Cancel is chosen first, and it asks even when a player has
   turned prompts off.
2. `FOGRESET` clears only what its description says.
3. Just before a reset, the game keeps a copy of what it is about to clear. *Undo last reset* on the Secrets screen puts it back, together with
   anything found since.
4. **#73, new.** Five places replace unlock data they can't read with an empty list, and store that. They will treat it as empty for
   display, and leave the stored data alone.

**Stored data.** One new entry, written only when somebody uses a reset code. Nothing is changed by starting the game.

**Tests.** Cancel changes nothing. Yes clears exactly what was named. Undo restores exactly that and keeps later finds. Prompts turned off:
still asks. Unreadable data is still there afterwards.

## Step 2. Bonus stories and the developer panel

**Today.** Free stories start as "Not Owned" and only the "Dev" panel can change that. Every player can open the panel, and it also grants
paid and supporter entries.

**Change.**
1. A free entry that has a story to play belongs to everybody. This is worked out each time and **not stored**.
2. **#74, new.** Four entries are listed as free, but only Summer Festival and Starlit Paws exist. With a simple "free means
   owned" rule, *Spring Festival Story* and *Halloween Event* would say "Owned" and do nothing when chosen. They will say "Coming soon".
3. The panel and its button exist only in developer builds. Both changes go in together, so there is no version in which nobody can play the stories.

**Stored data.** `persistent.dlc_owned_ids` is neither changed nor cleaned. Somebody who gave themselves a paid entry with the panel keeps
it; no paid entry has any content yet. **Selling DLC needs a real check with the store.** That is a separate piece of work.

**Worth knowing.** Bonus stories use the same list of autosaves as the main story, so playing them can push older autosaves out. Manual saves
are safe. No button opens Extras during a story, so a bonus story can't interrupt one.

**Tests.** New player and old player can start both stories; the panel can't be opened in a release build; paid entries stay closed; saves
made inside a bonus story by an older version still load; stored ownership is identical afterwards.

## Step 3. Secret codes

| Code | Today | Proposed |
|---|---|---|
| `STARFALL` | stops the game with an error | works |
| `MELODYKEY` | works | unchanged |
| `VOIDMODE` | says "Cheats Unlocked", but nothing reads it | not offered until it does something; a stored flag stays |
| `FOGRESET`, `MUTEVAULT` | erase without asking | step 1, and only in developer builds (decision A) |

**Correction to the first plan:** it said one changed line repairs `STARFALL`. By the code it needs two changes. The first gives the function
the right name for each picture. Then the pictures are unlocked, but the *Secret Images* card in the gallery still says "Unlock in
Story", because it has a switch of its own that only finding something in the story turns on. `STARFALL` has to turn it on too.

`STARFALL` will not mark the picture frame or the plushie as *found*. They can still be found in the story, and count for the quest and the achievement.

**Tests.** Every code, on a fresh and on a used profile, twice in a row; the gallery card opens; collectibles, quests and achievements are the same
before and after `STARFALL`.

## Step 4. The bag

**Today.** Each time the inventory opens, the bag is set to 28 slots with 7 usable. I tried the bag's own code by itself, without the game:

| Bag | After opening the inventory today | With the new rule |
|---|---|---|
| 32 slots, all usable, 32 items | 28 slots, 7 usable, **4 items gone** | 32 slots, 32 usable, 32 items |
| 28 slots, 12 usable, 12 items | 12 items kept, 7 usable; a new gift no longer fits | not changed |
| 28 slots, 7 usable (every player today) | the same | not changed |
| 12 slots, from a damaged or very old save | 28 slots, items kept | 28 slots, items kept |

**Change.** A bag that already has at least 28 slots is left completely alone. A smaller one grows to 28. Nothing is ever shrunk or locked.
The numbers above for the new rule come from a trial of a slightly different version; the final one is tested in step 0's tool.

**Nobody has lost items this way so far:** no part of the story gives extra slots yet.

**Separate, and only if you want it (decision D).** Something the story gives when the bag is full is lost; the game says so. Fish already go to
storage. The same could be done for every item. Today it affects only the uniform on Day 1.

## Step 5. Starlit Paws

**Blocked on content.** I won't choose places for paw prints, draw or pick backgrounds, or change the text without you. To agree on:

1. How many paw prints, and where. Or: the epilogue opens on the second play-through, or after the first.
2. Ten backgrounds. I can suggest matches from the packs you own, as pictures for you to choose from.
3. Two sounds: soft wind, and the dream meadow.
4. The story announces "The Brat Cats" and "Starlit Guardians", but neither achievement exists. Add them, or drop the two lines?

After step 2 every player can start this story, with "image not found" texts where the backgrounds should be. So **#6 stays a release
blocker**, or Starlit Paws says "Coming soon" in the public version until it is ready.

## Decisions

| | Question | My recommendation |
|---|---|---|
| A | Should the two reset codes exist in the public version? | **No**, only in developer builds. They keep the question and *Undo* there. If you want them public, those two make them safe enough. |
| B | Are the two free stories that exist open to everybody from the start? | **Yes** |
| C | Should the Secrets screen go on listing the codes? | **Not in the public version.** They aren't secret while the screen shows them. |
| D | Should items that don't fit in the bag be kept in storage? | **Yes, as a later step.** It touches how the story gives items. |

Still open from the B3.2.1 review, and not part of these steps: Water Lemon, the contributor roles, and the setting for confirmation prompts.

## Checked, and still to check

- **Confirmed in the running game (B3.2.1):** `STARFALL`'s error, and both codes erasing without a question.
- **Confirmed with the bag's own code, outside the game:** the table in step 4.
- **From reading the code only:** the second lock behind `STARFALL`, what `FOGRESET` leaves behind, #73 and #74. The run that would have
  confirmed them was refused, because your game was open. They are the first thing step 0 checks.

## Afterwards

All suites once more from the final build, the save-compatibility report, this file and the bug register brought up to date, a new local
tag, and a stop for your review. No push, no merge, no earlier tag moved.
