# `/review-notes` — write the App Review notes from the code

The user is about to submit an iOS / Expo / React Native / Flutter app and wants the text that goes into App Store Connect → App Review Information → Notes: how to sign in, how to reach each feature, why each permission is asked, how to test the subscription, and anything a reviewer could misread as a bug. What they want is one file, so this command writes `REVIEW_NOTES.md` in the first turn instead of reporting and waiting. It writes that file and nothing else: no source, config, or metadata file changes in any turn of this command.

The file's seven sections and the demo-credential rule are defined in [../references/preflight.md](../references/preflight.md), Step 3 ("Preparing to submit"). Read that part now and use its headings as they are; this file adds only how to fill them so that every sentence is true.

## 1. Read what a reviewer will touch

`<skill-dir>` is the directory that holds `SKILL.md`. In a monorepo, work in the directory that holds the app's `app.json` / `Info.plist` / `pubspec.yaml`.

Read the code itself, not just file names, and note file and line for each fact:

- **Sign-in**: the root navigator or entry point (what a cold start shows, whether anything works signed out), every sign-in method offered, account creation, account deletion.
- **Screens**: every route and the taps that lead to it, using the button labels exactly as the code renders them.
- **Permissions**: each one the app requests, the usage string declared in `Info.plist` / `app.json`, the screen and action that triggers the system prompt, and what the feature does if it is refused.
- **Purchases**: the payment SDK, product ids, entitlement, what is free and where the limit sits, every place the paywall opens, Restore Purchases, Terms and Privacy links. Take prices and trial terms from the code or the store metadata files; they often exist only in App Store Connect.
- **AI and third parties**: which service receives which user data, and where the user is told or asked.
- **What a reviewer could mistake for a bug**: content that needs existing data or history, features behind a server flag or region, background modes, extra hardware, time-based behaviour. These cause most "we could not find the feature" rejections, so look for them on purpose: conditional routes, feature flags, empty states, thresholds, `UIBackgroundModes`.

Then run the bundled scanner once. It is read-only and offline; exit code `2` means it found blockers, which is a result and not an error:

```bash
python3 <skill-dir>/scripts/stringer-preflight .                              # add --metadata <dir> if store metadata is not in fastlane/metadata
```

The scan is not this command's report. It is here because a note must not describe what the build cannot do: if the scanner says a usage string is missing, there is no Restore Purchases, or a dev host ships in release, the notes cannot say otherwise.

## 2. Write `REVIEW_NOTES.md`

Write it at the project root, in English (App Review reads English), whatever language the user writes in. If the file already exists, read it first and update it; keep what the user filled in.

- **Only what the code shows.** Every sentence must trace to a line you read. A reviewer who finds one statement that does not match the build stops trusting the rest. Describe the app as it is, including the parts that are awkward: card payment through Stripe is written as that, not as "in-app purchase".
- **What only the user knows stays visibly open.** Write `TODO(you): <the exact question>` on its own line in the section where the answer belongs. Typical ones: whether the demo account already has the paid entitlement or seeded data, whether a server flag will be on during review, prices and trial length when no file states them, region limits, hardware. Do not settle them with a plausible guess, and do not write that something "works", "was tested", or "is enabled" when all you saw was the code path.
- **Demo credentials are placeholders, always**, as the reference requires, including when a demo login sits in a seed script or `.env` in the repo. Do not copy it into the file or the reply.
- **Missing things are not papered over.** If the app has no account deletion or no Restore Purchases, the notes do not invent one and do not apologise for it; the section simply describes what exists. The gap goes in your reply, not in the file.
- **Short.** A reviewer gives this about a minute, and the Notes field in App Store Connect holds 4,000 characters, so the whole file stays under that (`wc -c REVIEW_NOTES.md`) and pastes in one piece: numbered taps, one line per permission, no marketing, no file paths or line numbers (those are for the user, in the reply).

Then check your own footprint:

```bash
git status --porcelain
```

The only line should be `REVIEW_NOTES.md`. If anything else shows up from this turn, restore it before replying.

## 3. Reply

Reply in the language the user wrote in; the file stays in English. Keep it short, in this order:

1. **Written**: `REVIEW_NOTES.md`, and that nothing else changed.
2. **Where each fact came from**: one line per section with the `file:line` behind it, so the user can spot-check in a minute.
3. **Only you can fill these in**: the numbered `TODO(you)` items, in the user's language, each as a question they can answer in one line. Credentials are not on this list: say once that the real demo username and password are typed straight into App Store Connect and never pasted here.
4. **What the notes cannot fix**: scanner blockers and anything you saw that a reviewer will hit regardless of the notes (a feature that depends on a localhost server, a perk the paywall promises that the code does not gate). Name each with its file, do not fix it, and point to `/preflight` ([preflight.md](preflight.md)) for the full sweep. Give the scanner's verdict line and the few items a reviewer hits first, ranked; the complete findings list with fixes is that command's job, so do not reproduce it here.

## After the user answers

- **They supply facts** (the demo account has Pro, the flag will be on, the trial is 7 days) → replace the matching `TODO(you)` with what they said, in their meaning and their numbers, and leave the remaining TODOs in place. If they paste a demo email or password, the placeholders stay and the pasted values are not written or repeated; say they go into App Store Connect directly.
- **They ask for a rewrite** (shorter, add a section, a different order) → edit the file. Shortening removes words, not facts a reviewer needs or open TODOs. Anything added still has to come from the code or from them.
- **They disagree with something the code shows** ("subscriptions are sold on the web, not in the app") → it is their product: write it their way, then say exactly what you saw, with file and line, and that the reviewer judges the build, so either the code or the note has to change before submitting.
- **They ask to fix a blocker** → that is `/preflight`: [preflight.md](preflight.md), then the reference's Step 2. A pasted rejection is the reference's "Already rejected" part.

Each of these turns still changes `REVIEW_NOTES.md` only; run `git status --porcelain` again before replying.
