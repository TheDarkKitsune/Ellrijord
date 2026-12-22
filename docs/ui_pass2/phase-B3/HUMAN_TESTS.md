# B3 dialogue: checks that need a person

The automated run (`tools/test_ui_b3.py`) plays the real game with keyboard, mouse and **synthetic** controller events.
It can't hold a controller, hear sound or speech, or judge a translation. **Every item here is MANUAL PENDING until
someone does it.** Write PASS or FAIL next to it, with the controller model or the computer you used.

Everything in `../phase-B2.1/HUMAN_TESTS.md` is still pending too. In its items 2.5 and 3.3, *Mute all audio* is now
called *Mute game audio*.

## 1. With a physical controller, and no keyboard or mouse

Controllers tried (model, wired or wireless): ______

| # | Do this | Pass when | Result |
|---|---|---|---|
| 1.1 | In KOMIC, press down during a line, then move left and right through the quick menu. Do the same in Classic. | Every button can be reached and shows its name. Up or a new line leaves the row. | PENDING |
| 1.2 | Use each quick-menu button with A (Cross): Back, Auto, Skip, Save, Load, Quick save, Quick load, Menu, Settings. | Each does what its name says, and B (Circle) brings you back to the same line. | PENDING |
| 1.3 | At a story choice, move with the d-pad and the left stick, and choose with A. | One choice is clearly in focus at a time. | PENDING |
| 1.4 | Hide the interface with its button and bring it back. | Words, choices and quick menu all go and come back. | PENDING |
| 1.5 | In the middle of a line open Settings, change *Dialogue window* and *Text size*, and go back. | The same line shows in the new style and size. | PENDING |

## 2. With self-voicing (V, or Shift+A)

| # | Do this | Pass when | Result |
|---|---|---|---|
| 2.1 | Read a few lines and a choice in KOMIC and in Classic. | The name and every word are read once. | PENDING |
| 2.2 | Go through the quick menu in both styles. | Each button says its name in the game's language. | PENDING |
| 2.3 | Audio → *Mute game audio* on, with self-voicing on. | The game is silent and reading aloud can still be heard. | PENDING |

## 3. By ear

| # | Do this | Pass when | Result |
|---|---|---|---|
| 3.1 | *Mute game audio* on, then off. | Everything goes silent, then sounds as before at the same levels. | PENDING |

## 4. By eye, on a real screen

| # | Do this | Pass when | Result |
|---|---|---|---|
| 4.1 | Play part of the story in KOMIC at your usual text size. | It still looks and feels like KOMIC. | PENDING |
| 4.2 | The same at 150 % size and 150 % spacing, in both styles. | Comfortable to read; the window doesn't cover more of the scene than you accept. | PENDING |
| 4.3 | Lower KOMIC's *Window opacity* to 40 % over a bright scene. | Still easy to read. | PENDING |
| 4.4 | Turn on Auto-forward and read a few long lines at 150 %. | The Auto-Forward sign never covers words. | PENDING |
| 4.5 | A real 1280×720 window or display. | Text and quick-menu buttons are readable and easy to click. | PENDING |
| 4.6 | In Classic, read long lines and move over the choices in a bright scene. | Every word is easy to read, the choice in focus is obvious, and it still looks like Classic. | PENDING |

## 5. Your own game

| # | Do this | Pass when | Result |
|---|---|---|---|
| 5.1 | Load one of your saves (use a copy) and read on in your usual style. | Same place, same style, nothing lost. | PENDING |

## 6. Translations

German, French, Spanish and Brazilian Portuguese need a native speaker: `TRANSLATIONS_TO_REVIEW.md`. PENDING for all four.
