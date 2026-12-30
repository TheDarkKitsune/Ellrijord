# Test runs and your real player data: what happened, and what stops it now

**In short.** Some of my automated runs in Phases A to B3 read and rewrote your real settings-and-progress file
(`persistent`). I found no sign of lost progress, achievements, unlocks or saves. I can't prove what the file held between
every one of those runs. Since B3.2.1 no tool can start the game with your real data in reach.

## What happened

Ren'Py keeps a player's data in two places at once: `%APPDATA%\RenPy\Ellrijord-1768855811` and `game\saves`. When it starts, even
only to compile or check the scripts, it merges the two and may write the result back.

### Confirmed

| When (2026) | What ran | What it did |
|---|---|---|
| 20 Dec 23:15 to 21 Dec 23:01, about 14 runs | `lint` and `compile`, started by me directly on your project without a separate save folder | Read, merged and may have rewritten the real `persistent`, in both places |
| 22 Dec about 14:20 to 18:44 | The compile step of `test_ui_b3.py` and `test_ui_b3b.py` (since commit `1b90dc2`). The game runs after it were separate; this step wasn't | Rewrote `%APPDATA%\...\persistent`, the last time at 18:44:53. Fixed at 19:21 in `17e7c56` |
| All test runs before B3.2.1 | Every tool | Used your real signing key (`%APPDATA%\RenPy\tokens`) and left script backups in `%APPDATA%\RenPy\backups`. Harmless clutter. I have not deleted any of it |

`test_image_borders.py` and five small probe runs on 21 December had no separate save folder either. They used tiny projects of
their own, and their data stayed with them.

### What the comparison shows

- **Settings and progress.** The backup of 20 December has 96 stored values; the file on 22 December has 97. Six differ, and
  all six are what playing or using Settings changes: the time of the last change, the engine's own preferences, sounds
  heard, the dialogue style (Classic to KOMIC), and the last open Controls page and Settings tab. **Achievements, unlocks,
  collectibles and progress are identical.**
- **The two places.** The `persistent` in AppData and the one in `game\saves` (22 December, 14:36) held the same 97 values.
- **Saves.** Every save of the backup is still there byte for byte, or was moved on by the normal autosave rotation. The four
  oldest autosaves went out through the limit of ten.

### Not certain

- What `persistent` held between those runs. Only the first and last state can be compared, so I can't rule out that a
  value changed and changed back.
- Whether new autosaves in that time are all from you playing. Their times fit, but that is a conclusion, not a record.

## Backups

Both are outside the repository, and every file was compared with its original by SHA-256. **Nothing restores them
automatically.**

- `Desktop\Ellrijord_backups\ui-pass2-baseline-2026-12-20\`
- `Desktop\Ellrijord_backups\b3.2.1-start-2026-12-22-1951\` (91 files; `MANIFEST.json`). It contains the key that signs your
  saves, so keep it private.

## What stops it now

All tools start the game through one file, `tools/engine.py`. A test checks that no tool does it any other way.

| You asked for | How it is done |
|---|---|
| One shared utility | `tools/engine.py`; every tool that starts the game now uses it |
| Compile, lint and every other step included | They are the same `launch()` call as playing |
| Disposable folders, one per run | Each run is a copy in the temp folder with its own saves, keys, backups and home folder |
| Check the real folders before starting | `engine_guard.py` asks the engine's own rule where data would go, before the engine starts |
| Stop if one is real data | The run is refused (`Unsafe`), or the process ends at once with code 97 |
| AppData, `game\saves`, overrides, fallbacks, shared places | `APPDATA`, `USERPROFILE`, `HOME`, `RENPY_PATH_TO_SAVES` and `RENPY_MULTIPERSISTENT` all point into the copy. "Ren'Py Data" folders above the engine and links to real folders are recognised |
| Child processes | They inherit the same settings |
| No interference between runs | One game at a time on this computer, held by a lock |
| Crashes and stopped tools | Windows ends the game when its tool ends. There is nothing to fall back to, because the paths belong to the process |
| Proof | Before and after each tool: SHA-256, size and date of every real file, written to `player-data.json`. A change makes the tool fail |
| Your game is open | The tool doesn't start |

**Limits.** The guard watches file access that goes through Python, which is how Ren'Py reads and writes saves. It is a safety
net for mistakes, not a wall against hostile code. The tests also need Windows.

## Verification

**Your real files are byte for byte the same before and after every test session since the protection was in place.**

| What was checked | Result |
|---|---|
| Isolation test (`test_isolation.py`, report in `reports/isolation.json`) | 40 of 40 |
| Test sessions from 20:24 on 22 December, the final run included | Every one found 91 files before and the same 91 after: same SHA-256, size and date |
| The state before the first of those sessions, against the state after the last | Identical |
| The backup of 19:51 | All 91 files still match their checksums |

The isolation test asks for forbidden places on purpose: your real save folder, the saves beside the game, the same path in other
spellings, a link to it, and settings that point there. Each time the run was refused before the engine started. It also crashes a game,
hangs one, stops a tool by force, takes the save folder away while the game runs, and starts two runs at once. None of them reached
protected data. For these trials the "real" data was a stand-in folder, apart from checking that your real paths are refused.

**The backup of 19:51 and your files today are not the same, and that is expected.** Your game was open when I made it. Your files
were last changed between 19:55 and 20:22: five new autosaves, the older ones moved along, and `persistent` saved. No test ran in that
time, because the tools refuse to start while the game is open. So today's files are the newer ones: **don't copy the backup
over them.**

One session record from 19:54, before you played on, also shows no change.
