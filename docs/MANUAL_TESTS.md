# Manual tests: what a person still has to try

**Nothing here has been done yet.** The automated runs use synthetic controller events and no sound, and nobody has read the translations. Write PASS or FAIL next to an item, with the controller or computer you used.

Use a copy of your saves if you want to try *Reset*. The four lists are M1, M2, M3 and M5 in [RELEASE_BLOCKERS.md](RELEASE_BLOCKERS.md); M4 is [TRANSLATIONS_TO_REVIEW.md](TRANSLATIONS_TO_REVIEW.md).

*Mute all audio* in the first list is now called *Mute game audio*.

# M1: Settings

## M1, 1. With a physical controller, and no keyboard or mouse

Controllers tried (model, wired or wireless): ______  Not tried: Xbox / PlayStation / Switch Pro

| # | Do this | Pass when | Result |
|---|---|---|---|
| 1.1 | Open Settings from the main menu, then from the story. Go through all six pages and the three Controls subpages with the d-pad and the left stick. | Every control can be focused, the page scrolls to it, and it is never cut off. LB/RB (L1/R1) change page. | PENDING |
| 1.2 | On a slider press A (Cross), move left and right, press A again. | The value changes and focus stays on the slider. | PENDING |
| 1.3 | Story & text → Font: open the list, move, press B (Circle). | The list closes, nothing changed, focus is back on Font, Settings is still open. | PENDING |
| 1.4 | Controls → Controller buttons → *Take a screenshot* → *Change button*. Keep holding A after the prompt opens. | The prompt waits; the held A is not taken. | PENDING |
| 1.5 | In the prompt, press nothing for 10 seconds. | It closes by itself and a message says nothing changed. | PENDING |
| 1.6 | Open it again and press a free button, such as the right stick. Check the picture and name, then *Use this button*. | The button is in the chosen slot. It takes a screenshot in the story. | PENDING |
| 1.7 | Open it again, press any button, then press B (Circle). | The prompt closes and nothing changed. | PENDING |
| 1.8 | Open it for *Hide the interface* and press the button for *Auto-forward* (Y, Triangle). | Before you confirm, the prompt says which action loses the button. | PENDING |
| 1.9 | Open it for *Take a screenshot* and press B (Circle). | The prompt says *Cancel or back* would have no button. After confirming, B still goes back until you set another one. Leaving Settings drops the change and says so. | PENDING |
| 1.10 | Open it and unplug the controller, or turn it off. | The prompt closes and says nothing changed. *Change button* is unavailable and the page says why. | PENDING |
| 1.11 | Plug it in again and look at Controller setup. | It says a controller is connected; the input test shows no old press. | PENDING |
| 1.12 | *Restore default* on a changed action, then *Restore all default buttons*. | *Changed* disappears. The other settings stay as they were. | PENDING |
| 1.13 | Turn on *Hold to skip*. In the story, hold the skip button, then let go. Turn it off and press once. | Holding skips and letting go stops. With it off, one press starts and another stops. No restart needed. | PENDING |
| 1.14 | Controller setup → input test: press every button and the d-pad. | Each is named with its picture and its real action. No screenshot is taken and the interface isn't hidden. | PENDING |
| 1.15 | Switch *Button icon style* through all four. | The pictures change in Controller buttons, the input test and the story. No button changes what it does. | PENDING |
| 1.16 | *Calibrate* with a controller connected. | The engine's calibration opens, and you come back to Settings afterwards. | PENDING |

## M1, 2. With self-voicing (V, or Shift+A)

Computer and voice used: ______

| # | Do this | Pass when | Result |
|---|---|---|---|
| 2.1 | Go through every page with the arrow keys. | Each control says its name, and its value or On/Off. Nothing is read twice or skipped. | PENDING |
| 2.2 | Open a list, the Reset prompt and the *Change button* prompt. | The question is read when the prompt opens. Focus stays in the prompt. | PENDING |
| 2.3 | Set *Other audio while reading aloud* to 0 %, 50 % and 100 % with music playing. | Music is silent, quieter and unchanged while text is read. It returns to its level afterwards. | PENDING |
| 2.4 | Move *Voice* on the Audio page to 100 %, 50 % and 0 %. | The reading voice follows. Say which computer: it isn't confirmed on any yet, and Android and iPhone builds use the phone's own speech volume. | PENDING |
| 2.5 | Turn on *Mute all audio* while self-voicing is on. | The game is silent and reading aloud can still be heard. | PENDING |

## M1, 3. By ear

| # | Do this | Pass when | Result |
|---|---|---|---|
| 3.1 | *Play test sound* at a few Master and Effects levels. Press it several times quickly. | It follows both sliders. It starts over instead of piling up. | PENDING |
| 3.2 | Play a scene with ambience. Move *Ambience*, then *Effects*. | Both change the ambience. *Music* doesn't. | PENDING |
| 3.3 | *Mute all audio* on, then off. | Everything goes silent, then sounds as before. | PENDING |
| 3.4 | *Pause audio in the background* on: switch to another window, then minimise. | Sound stops in both cases and carries on from the same place. | PENDING |
| 3.5 | That off, *Pause audio when minimised* on: switch windows, then minimise. | Sound keeps playing behind another window and stops only when minimised. | PENDING |

The story has no recorded voice lines yet, so *Voice* can only be heard through reading aloud.

## M1, 4. By eye, on a real screen

| # | Do this | Pass when | Result |
|---|---|---|---|
| 4.1 | Look at Settings at 1920×1080 and at a real 1280×720 window or display, at 100 % and 150 % text. | Everything is readable and can be clicked comfortably. | PENDING |
| 4.2 | Turn on *High-contrast interface* and look at Settings, a dialogue line and a choice, over a bright and a dark scene. | Chosen, focused and unavailable controls are easy to tell apart. | PENDING |
| 4.3 | Compare the live preview with the next story line at your own text size and window style. | Same font, size, spacing and line breaks. | PENDING |
| 4.4 | Turn on *Reduce motion*; open lists and prompts, get a notification. | Nothing slides or grows, and nothing is missed because of it. | PENDING |

## M1, 5. Your own settings

| # | Do this | Pass when | Result |
|---|---|---|---|
| 5.1 | Open Settings once with your usual game. | Every value is what you had. A Light Glass, Fantasy or Minimal window is still chosen until you pick another. | PENDING |
| 5.2 | *Reset to defaults* from a game in progress (use a copy of your saves). | Saves, unlocks, achievements, collectibles, DLC progress and language stay. Focus starts on *Cancel*. | PENDING |

## M1, 6. Translations

German, French, Spanish and Brazilian Portuguese need a native speaker. The list of new texts is in
`TRANSLATIONS_TO_REVIEW.md`. PENDING for all four.

# M2: Dialogue and choices

## M2, 1. With a physical controller, and no keyboard or mouse

Controllers tried (model, wired or wireless): ______

| # | Do this | Pass when | Result |
|---|---|---|---|
| 1.1 | In KOMIC, press down during a line, then move left and right through the quick menu. Do the same in Classic. | Every button can be reached and shows its name. Up or a new line leaves the row. | PENDING |
| 1.2 | Use each quick-menu button with A (Cross): Back, Auto, Skip, Save, Load, Quick save, Quick load, Menu, Settings. | Each does what its name says, and B (Circle) brings you back to the same line. | PENDING |
| 1.3 | At a story choice, move with the d-pad and the left stick, and choose with A. | One choice is clearly in focus at a time. | PENDING |
| 1.4 | Hide the interface with its button and bring it back. | Words, choices and quick menu all go and come back. | PENDING |
| 1.5 | In the middle of a line open Settings, change *Dialogue window* and *Text size*, and go back. | The same line shows in the new style and size. | PENDING |

## M2, 2. With self-voicing (V, or Shift+A)

| # | Do this | Pass when | Result |
|---|---|---|---|
| 2.1 | Read a few lines and a choice in KOMIC and in Classic. | The name and every word are read once. | PENDING |
| 2.2 | Go through the quick menu in both styles. | Each button says its name in the game's language. | PENDING |
| 2.3 | Audio → *Mute game audio* on, with self-voicing on. | The game is silent and reading aloud can still be heard. | PENDING |

## M2, 3. By ear

| # | Do this | Pass when | Result |
|---|---|---|---|
| 3.1 | *Mute game audio* on, then off. | Everything goes silent, then sounds as before at the same levels. | PENDING |

## M2, 4. By eye, on a real screen

| # | Do this | Pass when | Result |
|---|---|---|---|
| 4.1 | Play part of the story in KOMIC at your usual text size. | It still looks and feels like KOMIC. | PENDING |
| 4.2 | The same at 150 % size and 150 % spacing, in both styles. | Comfortable to read; the window doesn't cover more of the scene than you accept. | PENDING |
| 4.3 | Lower KOMIC's *Window opacity* to 40 % over a bright scene. | Still easy to read. | PENDING |
| 4.4 | Turn on Auto-forward and read a few long lines at 150 %. | The Auto-Forward sign never covers words. | PENDING |
| 4.5 | A real 1280×720 window or display. | Text and quick-menu buttons are readable and easy to click. | PENDING |
| 4.6 | In Classic, read long lines and move over the choices in a bright scene. | Every word is easy to read, the choice in focus is obvious, and it still looks like Classic. | PENDING |

## M2, 5. Your own game

| # | Do this | Pass when | Result |
|---|---|---|---|
| 5.1 | Load one of your saves (use a copy) and read on in your usual style. | Same place, same style, nothing lost. | PENDING |

## M2, 6. Translations

German, French, Spanish and Brazilian Portuguese need a native speaker: `TRANSLATIONS_TO_REVIEW.md`. PENDING for all four.

# M3: History, name, credits, saves

## M3, 1. With a physical controller, and no keyboard or mouse

Controllers tried (model, wired or wireless): ______

| # | Do this | Pass when | Result |
|---|---|---|---|
| 1.1 | Start a new game. Choose a character, open *On-screen keyboard*, type a name, Done, Confirm. | You never need another device, and the story uses your name. | PENDING |
| 1.2 | During a line, press the left trigger. Scroll up, choose *Back to latest*, press B. | It goes to the newest line, and B returns to the same line of the story. | PENDING |
| 1.3 | Save in an empty slot, overwrite it, cancel an overwrite, delete it. | It is always clear which slot is chosen. Cancel is the first choice, and changes nothing. | PENDING |
| 1.4 | In Load, go through all three kinds of saves and turn pages with the shoulder buttons. | Everything can be reached. | PENDING |
| 1.5 | At 150 % text, open Load and scroll the details on the left. | You can read all of them, and the buttons stay in sight. | PENDING |
| 1.6 | In the Ellrijord style, use every quick-menu button. | Each does what its name says. | PENDING |

## M3, 2. With self-voicing (V, or Shift+A)

| # | Do this | Pass when | Result |
|---|---|---|---|
| 2.1 | Open History and press Up several times. | One line is read at a time, with its speaker. | PENDING |
| 2.2 | Move over the slots in Load. | Each says its number, state, day and date. | PENDING |
| 2.3 | Type a name with only signs, then go to Confirm. | You hear why it can't be used. | PENDING |
| 2.4 | Read a few lines and a choice in the Ellrijord style. | The name and every word are read once. | PENDING |

## M3, 3. By eye, on a real screen

| # | Do this | Pass when | Result |
|---|---|---|---|
| 3.1 | On the name screen, choose one character, then the other. | Both look solid, and it is clear at once who is chosen. | PENDING |
| 3.2 | Read the credits to the end. | Every name, role and licence is right, and the crystal landscape isn't distracting. | PENDING |
| 3.3 | Play part of the story in the Ellrijord style at 150 %. | Comfortable to read, and enough of the scene shows. | PENDING |

## M3, 4. Your own game

| # | Do this | Pass when | Result |
|---|---|---|---|
| 4.1 | Start the game as usual. | Your dialogue style is still the one you had (KOMIC, when I last looked). | PENDING |
| 4.2 | Open Load and load one of your older saves. | Picture and date are there, the story continues where it was, and Gallery and Achievements are as you left them. | PENDING |

## M3, 5. Translations

German, French, Spanish and Brazilian Portuguese need a native speaker: `TRANSLATIONS_TO_REVIEW.md`. PENDING for all four.

# M5: Unlocks, DLC, controller

| # | Do this | Pass when | Result |
|---|---|---|---|
| 1 | Start your own game. Look at Gallery, Music, Achievements and the inventory. | Everything you had unlocked is still there. | PENDING |
| 2 | Extras, DLC. Choose Summer Festival and play one route. | It starts without *Dev*, and plays to its end. | PENDING |
| 3 | With a controller: Extras, DLC, and Extras, Secrets. | You can reach everything, and get back. | PENDING |
| 4 | The new texts, by a native speaker of each language ([list](TRANSLATIONS_TO_REVIEW.md)). | They read naturally. | PENDING |

# Added by Phase C (part of M1 to M3)

| # | Do this | Pass when | Result |
|---|---|---|---|
| C1 | With a real controller: News, Extras and every page behind it | You can reach everything, see where you are, and get back | PENDING |
| C2 | With a real controller: every page of the Player Hub | The same | PENDING |
| C3 | With a real controller: free roam, the town map, waiting, help, the PC | The same | PENDING |
| C4 | With a real controller: Memory and fishing, one whole game each | Both can be played and finished | PENDING |
| C5 | Unplug the controller in the story, in a menu and at the lake, then plug it in again | The game waits and says so, and goes on where it stopped | PENDING |
| C6 | Calibrate a real controller; type a name with the on-screen keyboard | Both work to the end | PENDING |
| C7 | Look at all these pages on your own display | Nothing is cut off or too small | PENDING |
