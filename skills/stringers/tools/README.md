# Stringers tool commands

One file per command. Nothing here is loaded until the user calls the command, so adding a tool costs no always-on context: only the short routing block in `../SKILL.md` grows, by one table row.

| Command | File | What it does | Reuses |
|---|---|---|---|
| `/preflight` | [preflight.md](preflight.md) | Runs the bundled read-only scanner, reports every rejection risk by severity with a minimal fix, lists the 5 manual checks, then waits for the user to pick what to fix. | [../references/preflight.md](../references/preflight.md), `../scripts/stringer-preflight` |
| `/paywall` | [paywall.md](paywall.md) | Reads the project's onboarding and paywall, pulls 3 real benchmarks (2 low-backlash earners, 1 high-backlash warning), names 3–5 concrete flaws and a rebuild plan with real screenshot URLs, then asks before coding. | [../references/flows.md](../references/flows.md) |
| `/review-notes` | [review-notes.md](review-notes.md) | Reads the sign-in, permission and purchase code and writes `REVIEW_NOTES.md` for App Review in the first turn: only that file, every statement traceable to the code, demo credentials as placeholders, what only the user knows left as `TODO(you)` and listed in the reply. | [../references/preflight.md](../references/preflight.md) Step 3, `../scripts/stringer-preflight` |

## Adding a tool

1. Write `tools/<name>.md`, 60–110 lines: who is asking and what they want, the steps that have only one safe order, the shape of the reply, and where the turn stops.
2. Point to the `references/` track and `scripts/` it builds on instead of restating them. A tool file holds only what the command adds.
3. Add one row to the table above and one row to the **Tool Commands** table in `../SKILL.md`.
4. `python3 -m unittest discover -s tests` — `tests/test_tools_suite.py` checks the routing, links, and size of every tool file.
