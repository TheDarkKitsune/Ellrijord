# UI Redesign Pass 2 — status

**Last finished:** Phase 0, audit and plan (2026-12-20).
**Current state:** stopped for owner review. **No file under `game/` has been modified.**
**Next exact task:** once decisions D1–D3 are answered (see the plan, §6), start Phase A1:
commit the WIP, create branch `ui/pass2`, then import the curated PNG_2x subset.

## Documents
- Audit: [ui_pass2/UI_PASS2_AUDIT.md](ui_pass2/UI_PASS2_AUDIT.md)
- Plan, phases and decisions: [ui_pass2/UI_PASS2_PLAN.md](ui_pass2/UI_PASS2_PLAN.md)
- Baseline lint: [ui_pass2/baseline_lint.txt](ui_pass2/baseline_lint.txt)

## Checkpoints
| Phase | State | Git | Notes |
|---|---|---|---|
| 0 Audit and backup | done | tag `ui-pass2-baseline` (`a547cde`); ref `refs/backup/ui-pass2-wip-2026-12-20` (`2acc1f2`, baseline plus uncommitted WIP) | Saves and persistent copied to `C:\Users\Galax\Desktop\Ellrijord_backups\ui-pass2-baseline-2026-12-20\` (verified) |
| A Foundations | not started | — | blocked on D1 (fonts), D2 (WIP commit/branch), D3 (appearance options) |
| B Front menu, settings, save/load, dialogue | not started | — | |
| C News and Extras | not started | — | |
| D Player journal | not started | — | |
| E QA | not started | — | |

## Files changed so far
- Added: `docs/UI_PASS2_STATUS.md`, `docs/ui_pass2/UI_PASS2_AUDIT.md`,
  `docs/ui_pass2/UI_PASS2_PLAN.md`, `docs/ui_pass2/baseline_lint.txt`.
- Git: one annotated tag and one backup ref. `main`, the index and the working tree were
  not changed.

## Commands and tests
- Baseline lint:
  `C:\Users\Galax\Desktop\renpy-8.5.1-sdk\lib\py3-windows-x86_64\python.exe C:\Users\Galax\Desktop\renpy-8.5.1-sdk\renpy.py C:\Users\Galax\Desktop\Ellrijord lint <out.txt>`
  - Exit code 0, 658 lines, identical in every category to the 28 Nov lint.
- The existing harnesses were not run in Phase 0, because no code changed.

## Open issues
- 17 pre-existing issues are recorded in the plan, §7. None are fixed.
- Running lint rewrites the project-root `log.txt`. The originals of `log.txt`,
  `errors.txt` and `traceback.txt` are in the backup folder.
