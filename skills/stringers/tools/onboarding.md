# `/onboarding` — audit and rebuild everything before the paywall against real earning apps

The user suspects their app's first run loses people before they see what it does. They want a step-by-step map of what *their* first run does today, how real earning apps doing the same job order theirs, and a rebuilt sequence concrete enough to implement.

**Scope.** Everything from cold start to the screen in front of the paywall: how many screens, the questionnaire, permission and rating prompts, sign-up, and where the user first gets something of their own. The paywall screen itself (plans, prices, trial terms, exit offer) belongs to [paywall.md](paywall.md): record where the wall sits and leave its content alone.

The library, `backlash_pct` and the build rules live in [../references/flows.md](../references/flows.md). Read it now; this file adds only what the command needs.

## 1. Map the project's first run

Read the app entry point and root navigator, then every screen a new user passes before the main app (`*Onboarding*`, `*Welcome*`, `*Quiz*`, `*SignUp*`, `*Login*`, `*Permission*`, `*Paywall*`) and the config listing questions or slides. Search the whole project for permission and rating calls (`request…Permission`, `requestReview`): they often fire from the entry point, outside any screen.

Walk it as a new user would and number every step: three carousel slides are three steps, and a system dialog with no screen of its own is a step. Label each with the library's stage words: `Hook`, `Onboarding` (a question or input), `Proof & Value`, `Plan Ritual` ("building your plan"), `Permission`, `Account`, `Early Rating`, `Paywall`, `Home`. Note, with file and line:

- each system permission: at which step, whether anything explains it first, and whether the feature needing it is in use then;
- the account step: whether it can be skipped, and what in the code really requires an account;
- each question: where its answer is read after it is stored. An answer nothing reads personalizes nothing;
- every claim the first run makes (features, statistics, experts) and whether the project backs it;
- the first step where the user sees a result of their own or uses the core feature, and whether it is before the wall;
- any "building your plan" screen: what it computes, and what merely animates.

Flaws will cite `file:line`, so take line numbers from numbered output (Read, `grep -n`), never by counting. No first-run code yet? Work from the product the user describes and say so in one line.

## 2. Pull the evidence (zero login)

```bash
curl -s https://stringers.io/flows/index.tsv          # slug, name, category_en, mrr_usd, screens, main_paywall, backlash_pct, flags, …
curl -s https://stringers.io/flows/cards/<slug>.md    # per chosen app: a row per screen (stage, copy, screenshot URL)
```

Choose three apps that do the same job for the user; the job matters more than the category label.

- **Two structure benchmarks**: the highest `mrr_usd` among comparable apps whose capture reaches the paywall (`main_paywall` filled). Between close candidates prefer `backlash_pct <= 25`.
- **One contrast**: a comparable app with `backlash_pct >= 45`; if none, the one whose sequence differs most from the first two. Say which kind it is.

From each card's rows take: the screens before the first `Paywall` row, the stage sequence, the screen number of the first `Permission`, `Account`, `Early Rating`, and of the first screen showing the user a result of their own. No `Paywall` row means the capture ended before a wall: write "not captured", do not call the app free.

Look at the one or two screens per app you will cite before describing them:

```bash
curl -s https://stringers.io/flows/img/<slug>/<NN>.jpg -o /tmp/stringers-flow-<slug>-<NN>.jpg   # then Read it
```

Three apps are anecdotes, so add library-wide figures from the four playbooks computed across all 166 flows. Read the ones matching what step 1 found; the default output is enough. `<skill-dir>` is the directory that holds `SKILL.md`.

```bash
python3 <skill-dir>/scripts/research.py read onboarding-first-60-seconds        # always
python3 <skill-dir>/scripts/research.py read quiz-onboarding-length-guide       # it has a questionnaire
python3 <skill-dir>/scripts/research.py read permission-rating-prompt-timing    # it fires permission or rating prompts
python3 <skill-dir>/scripts/research.py read guest-first-vs-login-onboarding    # it has a sign-up or login step
```

If a `read` fails or prints a web page, `grep "onboarding 引导"` once for a renamed slug; still nothing, go on and say the library-wide figures were unavailable.

Keeping the report honest:

- Quote revenue, `backlash_pct` and screen numbers exactly as the index and cards give them, and playbook figures with the sample the playbook states. Revenue is an estimate; say so.
- Say what `backlash_pct` measures the first time it appears. It counts complaints about paywalls and charges; it is not a score for onboarding quality.
- The library holds no retention, completion or per-screen drop-off data. What earning apps do is an observation: do not promise a conversion lift or invent a rate.
- Use only screenshot URLs that appear in a card's table. Skip the live API.

## 3. Report

Reply in the language of the request, in this order:

1. **Your first run today** — one line per step: number · stage · what the user sees · `file:line`. Close with the steps before the wall and the step that first gives the user something of their own.
2. **Benchmarks** — one table, three rows: role, app, est. monthly revenue, `backlash_pct`, screens before the wall, screen number of the first permission / account / own result, a screenshot link. Under it, one line per app: its stage sequence and what to take from it.
3. **Flaws in this project** — the three to six the code shows, ranked by damage. Each: what the code does today (`file:line`) → what it costs → what a benchmark or playbook figure shows instead, with its screenshot URL or playbook link.
4. **Rebuilt sequence** — one table, a row per screen from cold start to the wall: number · stage · what it does and says · kept / changed / new / removed, and the file. Under it: which questions stay and what each visibly changes; where each permission and the account step move; which claims are dropped or need a source from the user; which screen delivers the first result. The last row is the wall, unchanged. Close with one line: what is on the wall is `/paywall`'s job.

## 4. Ask before touching code

End the turn by asking whether to implement the sequence, and which parts. Then wait, even when the request says "rebuild": dropping a question, moving sign-up or delaying a permission changes what their analytics, CRM and ad attribution receive.

Once they answer, build only what they approved:

- **They disagree with an item** → keep their version. Say once what the evidence showed, then fit the rest of the sequence around their choice.
- **Permissions** → request each from the screen or action that needs it, through the real API, after a line saying what it is for. Take the prompt out of the entry point, not just reorder it.
- **Questions** → a removed question takes its state, type field and storage with it. A kept question feeds something the user can see.
- **Claims** → no invented statistic, expert or feature. With no source in the project, remove the claim and name it as something only the user can supply.
- **Loading screen** → show what the code really computed, or cut it.
- **The wall** → change only how the flow reaches it and where a purchase leads next, never its plans, prices, copy or purchase calls.

Every import must resolve and the project's design tokens carry over (`flows.md` Step 4). End with the new first run as the same numbered list, what you left untouched, and what only they can do. The wall itself: [paywall.md](paywall.md). Before submission: [preflight.md](preflight.md).
