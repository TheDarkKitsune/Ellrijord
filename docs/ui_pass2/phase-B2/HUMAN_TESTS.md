# B2 Settings: checks that need a person

The automated run (`tools/test_ui_b2.py`) drives the real game with keyboard and mouse events and with
synthetic controller events. It can't hold a controller or hear speech. These checks need a person.

## With a physical controller (Xbox, PlayStation or Switch Pro)

1. **Navigation.** Open Settings from the main menu and from the story. Move through the rail and every
   page with the d-pad. Check that LB/RB (or L1/R1) change page and that B (Circle) leaves Settings.
2. **Dropdowns.** On Display, open Screen mode with A (Cross). Check that focus starts on the current
   choice, that the d-pad moves through the list, and that B closes the list without changing anything.
3. **Changing a button.** Go to Controls → Controller buttons. Pick *Go back a line*, then Button 1,
   then *Change button*.
   - The listening prompt should appear.
   - Press a button that isn't used, such as the right stick click. It should become Button 1, and
     *Changed* should appear on the row.
   - Press the new button in the story to check it goes back a line.
4. **Conflict.** Change *Hide the interface* to a button that another action already uses. A toast should
   name the action that lost the button.
5. **Cancelling.** Start a change, then press Esc on the keyboard. Nothing should change.
   On a controller, every button can be assigned, so the prompt takes the next button you press. This is
   how the game worked before, too.
6. **Restore.** Use *Restore default* on one changed action, then *Restore all default buttons*, and
   confirm. Every *Changed* tag should disappear.
7. **Required actions.** Clear both buttons of *Confirm*. The page should say it needs a button. Leave
   Settings and check that the controller still confirms with the last working setup.
8. **Hold to skip.** Turn it on under Controller setup. In the story, holding the skip button should skip
   and letting go should stop. Turn it off: one press should start skipping and another should stop it.
   It should work at once, without restarting.
9. **Input test.** Under Controller setup, press buttons and move the d-pad. The card should name each
   button (with its icon) and what it does in the story.
10. **Button icons.** Switch the icon style between Generic, Xbox, PlayStation and Nintendo. The icons in
    Controller buttons and the input test should change.
11. **Calibrate.** It should be greyed out with no controller connected. With one connected, it should open
    the engine's calibration screen.
12. **Disconnecting.** Unplug the controller while on Controller buttons. *Change button* should grey out
    and the page should say why.

## With self-voicing (V, or Shift+A then *Self-voicing*)

1. Walk through every page with the keyboard. Every control should be read with its name and value, for
   example "Master, 80 %". The rail tabs and dropdown options should be read too.
2. Change *Other audio while reading*:
   - At 100 %, music should keep its volume while text is read.
   - At 0 %, music should go silent while text is read.
3. Change the *Voice* slider on Audio. The spoken voice should get louder and softer (on Windows, Ren'Py
   sets the speech volume from the voice mixer).

## By ear

1. **Sound check.** Play the test sound at a few master and effects volumes. It should follow both.
2. **Mute all.** Music, ambience, effects and voice should all go silent, then come back.
3. **Pausing in the background.**
   - Turn on *Pause audio in the background* and switch to another window: the music should stop and
     resume when you return.
   - *Pause audio when minimised* should do the same when you minimise.

## At your own settings

1. Open Settings once with your usual saved preferences.
   - Every slider and choice should show what you had before: volumes, text speed, font, text size,
     window style.
   - A player who used the retired Light Glass, Fantasy or Minimal style should still see it selected,
     and can switch to Classic or KOMIC.
2. Use Reset to defaults from a save in progress. Your saves, unlocks, achievements and language should
   stay as they are.
