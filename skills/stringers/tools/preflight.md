# `/preflight` — App Store rejection sweep

The user is about to submit an iOS / Expo / React Native / Flutter app and wants to know what App Review would reject, with the smallest fix for each item. They decide what gets fixed. This command ends at a report: nothing in the project changes in this turn.

Everything after the report — fix patterns, `REVIEW_NOTES.md`, rejection appeals, the submit hook — lives in [../references/preflight.md](../references/preflight.md). You do not need it to write the report; open it once the user approves fixes (its Step 2) or asks for a submission pack or an appeal (Step 3).

## 1. Scan (read-only)

`<skill-dir>` is the directory that holds `SKILL.md`; this file is `<skill-dir>/tools/preflight.md`.

First look at where the project keeps its store metadata (the name / subtitle / keywords / description files that go to App Store Connect). `fastlane/metadata/` is audited automatically; anything else (`metadata/`, `store/`, a store-config JSON) has to be passed with `--metadata`, or its findings are silently missing from the verdict. Then run the scanner once, from the app's root:

```bash
python3 <skill-dir>/scripts/stringer-preflight .                              # no metadata, or fastlane/metadata
python3 <skill-dir>/scripts/stringer-preflight . --metadata store/metadata    # metadata anywhere else
```

- **Exit codes.** `2` means `BLOCKED`: that is a result, not a failure. `1` is a real scanner error: show its message and stop.
- **Monorepo.** Scan the directory that holds the app's `app.json` / `Info.plist` / `pubspec.yaml`, not the workspace root.
- The scanner is bundled, offline, and never edits files. If it is missing, say so and point to `npx skills add komako-workshop/stringers`; never download it.

The scanner is the authority on what is wrong. Open a flagged file only to make its fix concrete (which existing screen gets the missing button, which key goes in which config); do not go hunting for more problems.

## 2. Report

Reply in the language the user wrote the request in: a request in Chinese gets the whole report in Chinese (headings, the why and fix lines, the 5 manual checks, the closing question). The skeleton below is in English only because this file is. Rule ids, guideline numbers, file paths, code, and the two scanner lines stay exactly as printed.

```text
Verdict: BLOCKED - 2 critical, 3 high, 1 warn
Scanned 14 files in 12ms

CRITICAL (2)
1. IOS-AUTH-002 · Apple 5.1.1(v) · src/auth/signup.ts:12
   Why:         the scanner's `why` line, in the user's language
   Minimal fix: the scanner's `fix` line, made concrete for this project
                (one control, one key, or one guard, in an existing file)
2. …

HIGH (3)
…

WARN (1)
…

Possible false positives      (only when one really looks wrong for this app)
5 manual checks               (the scanner's closing list, all five, in its order)
Which ones should I fix?
```

What makes the report trustworthy:

- **Complete.** Every finding the scanner printed appears once, under its own severity, in scanner order. The count in each group equals the number in the verdict line. A finding without a line number is reported with the file alone.
- **Nothing added.** The numbered list holds scanner findings only. Do not add rules the scanner did not report, cite guidelines it did not cite, or raise or lower a severity. If the user asks about something the scanner cannot see, answer it outside the list and say it did not come from the scan.
- **Minimal fixes.** Each fix is the smallest change that satisfies the rule: add the one missing control in the existing screen, add or correct one config key, move one dev-only line behind `__DEV__` / `#if DEBUG`. A redesign, a new navigation structure, or a payment-provider migration plan is not a minimal fix; when a rule really needs a product decision (what account deletion does to the user's data, whether the goods sold are digital), name the decision instead of making it.
- **False positives are the user's call.** If a finding looks wrong for this app (for example `IOS-IAP-003` when Stripe sells physical goods), say why and offer the silencing comment `// preflight-ignore: <RULE-ID>` or `.stringers-preflight.json`. Never suggest deleting code to make a finding disappear.
- **The 5 manual checks, always.** The scanner prints them at the end of every run, on `CLEAR` too. Carry over all five. A clean static scan does not mean the build passes review; these five are where a clean scan still gets rejected.
- **Secrets stay masked.** If a finding quotes a live key (`IOS-BUILD-002`), show only its prefix and tell the user to revoke it first.

## 3. Stop and ask

End the turn by asking which findings to fix, for example "all CRITICAL", "1, 3 and 4", or "none, just the report". Then wait.

Do not edit, create, or delete any file before the answer, and do not start on the "obvious" ones. The user may know a finding is a false positive, may be mid-refactor in that file, or may want a teammate to take it; a compliance tool that rewrites a paywall uninvited is how trust in it ends.

## After the user answers

- **Fixes approved** → read [../references/preflight.md](../references/preflight.md) Step 2 and apply only the approved findings with minimal diffs. Re-run the scanner and show the new verdict next to the old one.
- **A finding they call a false positive** → silence it as they asked, with the comment on that line or `.stringers-preflight.json`; it is their product and their call. If the code seems to contradict the reason they gave, silence it anyway and say what you saw, with file and line, and that the comment quiets the scanner, not the reviewer.
- **"Prepare the submission" or a pasted rejection** → the same file, Step 3.
- **The paywall converts badly, not just fails review** → that is a different job: [paywall.md](paywall.md).
