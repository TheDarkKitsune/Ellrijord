# Plan for the four serious bugs: #2, #3, #4, #6

> The detailed plan is now `../serious-bugs/PLAN.md`. This first version is kept as it was reviewed with B3.2.1.

**Nothing here has been changed.** These need your approval, because they touch gameplay, content or players' progress. All
four should be settled before a public release.

## Suggested order

| Order | Bug | Why there | Size of the fix |
|---|---|---|---|
| 1 | **#4** Developer panel for DLC | Every player can open it, and it is also the only way to play the two bonus stories | Small, after one decision |
| 2 | **#3** Codes that erase unlocks | Real loss of progress, one typed word away | Small |
| 3 | **#6** Secret epilogue | Content nobody can reach; needs your content first | Small in code, needs art and sound |
| 4 | **#2** Inventory item loss | Can't happen with today's story; must be fixed before any chapter gives extra slots | Very small |

## #4. Players can open the DLC developer panel

- **To see it:** Main menu, Extras, DLC, then the "Dev" button at the top right. "Grant" and "Revoke" change what the player
  owns, for paid and supporter DLC as well.
- **Cause:** the button in `custom_dlc_menu.rpy` has no check for a developer build.
- **The catch:** free DLC starts as "Not Owned", and nothing else in the game grants it. Hiding the panel alone would make
  Summer Festival and Starlit Paws unplayable.
- **Proposed fix:** show the panel only in developer builds, and treat free DLC as owned by everyone. What is stored in
  `persistent.dlc_owned_ids` is not touched.
- **Risks:** a player who used the panel to "own" paid DLC keeps it; there is no paid content to play yet. Ownership of real
  paid DLC needs a store check, which is a separate piece of work.
- **Your decision:** should free DLC be available to everyone at once, or be unlocked by something in the story?

## #3. Secret codes erase unlocks without asking

- **To see it:** Extras, Secrets, type `FOGRESET`, press Enter. All gallery unlocks, found picture frames and found plushies are
  gone. `MUTEVAULT` does the same to the music room. There is no question and no way back, and it isn't undone by loading a
  save, because these are kept for all saves together.
- **Players are shown these codes.** The Secrets screen lists all five under "Known Codes", so this isn't a hidden risk.
- **Confirmed** in a throwaway copy: both codes erased the unlocks at once, with no question.
- **Cause:** `redeem_secret_code()` in `custom_secrets_codes.rpy` runs the reset directly.
- **Proposed fix:** the game's own warning prompt first, with Cancel as the safe choice, naming what will be locked again. It
  must ask even when a player turned prompts off, as deleting a save now does.
- **Risks:** low. Both codes keep working.
- **Found while reading the same code:**
  - `STARFALL` ("unlock all secret images") **crashes the game.** It passes a whole gallery entry where a file name is expected.
    Confirmed in the same copy; #67 in the bug register. One changed line fixes it.
  - `VOIDMODE` switches on "cheats", but nothing in the game reads that switch.
- **Your decision:** should the two reset codes exist in the public version at all, or only in developer builds? And should the
  screen go on listing the codes?

## #6. The secret epilogue of Starlit Paws can't be reached

- **To see it:** play Starlit Paws to the end, any way you like. The epilogue never starts.
- **Cause:** it needs `persistent.starlit_paws_all_pawprints`. The story reads that flag once and never sets it. There is also
  a counter, `starlit_paws_pawprints`, which nothing raises, so there are no paw prints to find.
- **More that is missing, in the whole story and not only in the epilogue:**
  - **None of its ten backgrounds is in the project:** `aria_apartment_evening`, `bakery_day`, `city_street_day`,
    `dream_meadow`, `morning_city`, `park_afternoon`, `rooftop_night`, `rooftop_twilight`, `secret_meadow`, `toyshop_day`. They
    are used 14 times. Where one is missing, Ren'Py writes an "image not found" text on the screen, in a release too.
  - Two sounds: `Wind Soft.wav` and `Dream_Meadow_Ambience.wav`. In a developer build a missing sound stops the game with an
    error; in a release it is silent.

  The story announces two
  achievements ("The Brat Cats", "Starlit Guardians") that aren't in the achievement list, so nothing is awarded.
- **Proposed fix, once you have decided:** count the paw prints at the places you choose, set the flag when all are found, and
  add the art and sound you supply. A simpler alternative: open the epilogue on the second play-through.
- **Risks:** players in the middle of the DLC must not miss a paw print that they have already passed. The count should
  therefore be kept for all play-throughs together.
- **Your decisions:** where are the paw prints and how many; or should finishing the story once be enough? Who supplies the two
  sounds and ten backgrounds? You have several background packs; I can suggest matches.

## #2. Opening the inventory can lose items

- **Cause:** each time the inventory opens, `custom_inventory_menu.rpy` calls `inventory.ensure_shape(28, 7, False)`. That sets
  the bag back to 28 slots with 7 usable. Everything in slot 29 and later is thrown away, and extra usable slots are locked
  again.
- **How serious today:** I searched the whole game. Nothing gives extra slots yet: `increase_slot_count()` and `unlock_slots()`
  are never called. So **no player can lose items this way with the current story.** The first chapter that rewards a bigger bag
  would trigger it.
- **To see it:** in the developer console, `inventory.increase_slot_count(4)`, `inventory.unlock_slots(25)`, fill the bag, open
  the inventory.
- **Proposed fix:** only repair a bag that is smaller than 28 slots; never shrink one, and never lock slots that were opened.
  One changed line in the call, or a "never smaller" rule inside `ensure_shape()`.
- **Related, and possible today:** when the bag has no room, items given by the story are discarded. The toast now says so
  (fixed in B1). Fish are kept in storage instead. The same storage could catch every item that doesn't fit.
- **Risks:** low. Saves keep their inventory as it is.

## How each would be tested

One test per bug that fails on today's build, then the fix, then the save-compatibility test of this phase, which compares
achievements, unlocks, collectibles, relationships and DLC state before and after.
