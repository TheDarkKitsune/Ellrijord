# B2.1 Settings: checks that need a person

The automated run (`tools/test_ui_b2.py`) drives the real game with keyboard, mouse and **synthetic** controller
events. It can't hold a controller, hear sound or speech, or judge a translation. **Every item here is MANUAL PENDING
until someone does it.** Write PASS or FAIL next to it, with the controller model or the computer you used.

Use a copy of your saves if you want to try Reset.

## 1. With a physical controller, and no keyboard or mouse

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

## 2. With self-voicing (V, or Shift+A)

Computer and voice used: ______

| # | Do this | Pass when | Result |
|---|---|---|---|
| 2.1 | Go through every page with the arrow keys. | Each control says its name, and its value or On/Off. Nothing is read twice or skipped. | PENDING |
| 2.2 | Open a list, the Reset prompt and the *Change button* prompt. | The question is read when the prompt opens. Focus stays in the prompt. | PENDING |
| 2.3 | Set *Other audio while reading aloud* to 0 %, 50 % and 100 % with music playing. | Music is silent, quieter and unchanged while text is read. It returns to its level afterwards. | PENDING |
| 2.4 | Move *Voice* on the Audio page to 100 %, 50 % and 0 %. | The reading voice follows. Say which computer: it isn't confirmed on any yet, and Android and iPhone builds use the phone's own speech volume. | PENDING |
| 2.5 | Turn on *Mute all audio* while self-voicing is on. | The game is silent and reading aloud can still be heard. | PENDING |

## 3. By ear

| # | Do this | Pass when | Result |
|---|---|---|---|
| 3.1 | *Play test sound* at a few Master and Effects levels. Press it several times quickly. | It follows both sliders. It starts over instead of piling up. | PENDING |
| 3.2 | Play a scene with ambience. Move *Ambience*, then *Effects*. | Both change the ambience. *Music* doesn't. | PENDING |
| 3.3 | *Mute all audio* on, then off. | Everything goes silent, then sounds as before. | PENDING |
| 3.4 | *Pause audio in the background* on: switch to another window, then minimise. | Sound stops in both cases and carries on from the same place. | PENDING |
| 3.5 | That off, *Pause audio when minimised* on: switch windows, then minimise. | Sound keeps playing behind another window and stops only when minimised. | PENDING |

The story has no recorded voice lines yet, so *Voice* can only be heard through reading aloud.

## 4. By eye, on a real screen

| # | Do this | Pass when | Result |
|---|---|---|---|
| 4.1 | Look at Settings at 1920×1080 and at a real 1280×720 window or display, at 100 % and 150 % text. | Everything is readable and can be clicked comfortably. | PENDING |
| 4.2 | Turn on *High-contrast interface* and look at Settings, a dialogue line and a choice, over a bright and a dark scene. | Chosen, focused and unavailable controls are easy to tell apart. | PENDING |
| 4.3 | Compare the live preview with the next story line at your own text size and window style. | Same font, size, spacing and line breaks. | PENDING |
| 4.4 | Turn on *Reduce motion*; open lists and prompts, get a notification. | Nothing slides or grows, and nothing is missed because of it. | PENDING |

## 5. Your own settings

| # | Do this | Pass when | Result |
|---|---|---|---|
| 5.1 | Open Settings once with your usual game. | Every value is what you had. A Light Glass, Fantasy or Minimal window is still chosen until you pick another. | PENDING |
| 5.2 | *Reset to defaults* from a game in progress (use a copy of your saves). | Saves, unlocks, achievements, collectibles, DLC progress and language stay. Focus starts on *Cancel*. | PENDING |

## 6. Translations

German, French, Spanish and Brazilian Portuguese need a native speaker. The list of new texts is in
`TRANSLATIONS_TO_REVIEW.md`. PENDING for all four.
