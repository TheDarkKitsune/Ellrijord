# Starlit Paws: what remains

**Unfinished on purpose.** It launches together with the first public test of Ellrijord (owner's decision, 23 December 2026). Until then it says
"Coming soon", and its story, art, sound and mechanics are not touched. This list is separate from the bug register and the release blockers.

## Today

- Players can't start it, also not those who once opened it with the old developer panel.
- Saves made inside it still load. This is tested with saves of six older versions.
- In a developer build it can be started for work on it: Extras, DLC, *Dev*, *Grant*, then choose the story.
- To open it to everybody later: `"finished": True` for `starlit_paws_dlc` in `game/custom_menus/custom_dlc_menu.rpy`.

## Remaining

| | What | Needs |
|---|---|---|
| S1 | **Ten backgrounds**, used 14 times: `aria_apartment_evening`, `bakery_day`, `city_street_day`, `dream_meadow`, `morning_city`, `park_afternoon`, `rooftop_night`, `rooftop_twilight`, `secret_meadow`, `toyshop_day` | art |
| S2 | **Nine character pictures** (found while making this list): Aria in seven moods (`laugh`, `neutral`, `sad`, `smile`, `soft`, `surprised`, `tear`), Poppy and Gizmo as children. One full picture of each of the three is in `game/Ellrijord Characters/`, but the story doesn't use it | art |
| S3 | **Two sounds:** `audio/Ambience/Wind Soft.wav`, `audio/Ambience/Dream_Meadow_Ambience.wav` | sound |
| S4 | **Three pieces of music** (`two_candles`, `watching_the_sky`, `still_walking_with_you`) borrow another track. The script calls this a fallback | your choice: new tracks, or keep |
| S5 | **Paw prints:** a counter and a flag exist, nothing in the story sets them, so the secret epilogue never starts | how many and where, or another condition |
| S6 | **Achievements** "The Brat Cats" and "Starlit Guardians" are announced in the text but don't exist | add them, or change the two lines |
| S7 | **Before launch:** play it once to each end, in every language and at the largest text; saves in the middle of it; then open it | after S1 to S6 |

Nothing here starts without you. Places of the paw prints and changes to the text are agreed first.
