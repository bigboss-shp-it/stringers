# `/paywall` — audit and rebuild onboarding + paywall against real earning apps

The user has a subscription app, or is planning one, and suspects its onboarding and paywall either leave money on the table or will anger users. They want three things: what is wrong in *their* project, what real apps that earn without getting review-bombed do instead, and a rebuild plan concrete enough to implement. Code changes come only after they agree to the plan.

Benchmark discipline, the spec checklist, the anti-backlash and App Store compliance floor, and the StoreKit 2 / RevenueCat build rules live in [../references/flows.md](../references/flows.md). Read it now; it is short, and this file only adds what the command needs on top.

## 1. Read the project first

Find and read what the user ships today: files matching `*Paywall*`, `*Onboarding*`, `*Subscription*`, `*Purchase*`, `*Pricing*`, `*Trial*`; the app entry point or root navigator; product ids and StoreKit / RevenueCat / Superwall config. Note, with file and line:

- what a cold start shows first, and how many screens come before the wall;
- whether the wall can be dismissed and what a non-payer can still do;
- every price and billing period shown, which plan is preselected, and how visible the price is next to the CTA;
- trial wording and whether eligibility is checked; renewal disclosure; Restore Purchases; Terms / Privacy links;
- any urgency or proof device (countdown, "only today", user counts, statistics) and whether real logic or a source backs it.

Every flaw in the report will cite `file:line`, so take line numbers from numbered output (the Read tool, `grep -n`, `cat -n`), never by counting.

No onboarding or paywall code yet? Work from the product the user describes, say so in one line, and treat the audit as "what the first version must not get wrong".

## 2. Pull three real benchmarks (zero login)

```bash
curl -s https://stringers.io/flows/index.tsv          # slug, name, category_en, mrr_usd, …, main_paywall, backlash_pct, flags, pricing
curl -s https://stringers.io/flows/cards/<slug>.md    # one per chosen app: screen-by-screen table + screenshot URLs
```

Choose three apps from the user's category or the nearest one. "Nearest" means the same job for the user, which matters more than the category label: a pet-food ingredient scanner is closer to other point-the-camera-and-identify apps and to pet apps than to a random Lifestyle app.

- **Two positive benchmarks**: the highest `mrr_usd` among comparable apps with `backlash_pct <= 25`.
- **One negative lesson**: a comparable app with `backlash_pct >= 45`.

A row with an empty `backlash_pct` cannot fill either slot. Prefer rows where `main_paywall` is filled, since their paywall screen was actually captured. If the nearest category has no qualifying row, widen to the adjacent one and say in a line why it is still comparable.

Then look at each benchmark's paywall screen (one image per app; the card's `Paywall` row gives the URL) before you describe it, so layout claims come from the screen and not from a guess:

```bash
curl -s https://stringers.io/flows/img/<slug>/<NN>.jpg -o /tmp/stringers-flow-<slug>-<NN>.jpg   # then Read the file
```

Keeping the report honest:

- Quote revenue, `backlash_pct`, pricing, step counts and screen numbers exactly as the index and cards give them. Revenue is an estimate; say so.
- The first time `backlash_pct` appears, say what it measures: the share of the app's 1–2★ App Store reviews that complain about the paywall, forced trials, or surprise charges. It is not the app's overall bad-review rate or a refund rate.
- Use only screenshot URLs that appear in a card's table. A guessed screen number is a dead link in front of the user.
- The index, the cards and the screenshots are enough. Skip the live API for this command; it spends the user's trial quota on detail the report does not need.

## 3. Report

Reply in the language the user wrote the request in (a request in Chinese gets a Chinese report; app names, prices, file paths and URLs stay as they are), in this order:

1. **Benchmarks** — one table, three rows: role (positive / negative), app, category, est. monthly revenue, `backlash_pct`, visible pricing, number of screens and which one is the paywall, link to the paywall screenshot. Under it, one line per app: what it does that earns, or what it does that gets it review-bombed.
2. **3–5 flaws in this project** — each tied to a file (and line or component) or to a named missing piece of structure. For each: what the code does today → what it costs (conversion, refunds, 1★ reviews, or a specific guideline in the compliance floor) → what a benchmark does instead, with its screenshot URL. Rank by damage. A flaw you cannot point to in the project does not belong in the list.
3. **Rebuild plan** — concrete values, not principles, for each of:
   - **Onboarding steps**: how many screens, what each one does, where the first real value moment sits relative to the wall.
   - **Value anchor**: what the user has seen or received before the price appears.
   - **Price ladder**: tiers, periods, example price points, which tier is preselected and what the others anchor. Derive the range from the benchmarks' visible pricing and say which app each number leans on.
   - **Trial terms**: the wording next to the CTA (full price, period, auto-renewal, cancel anytime), and whether a trial is offered at all.
   - **Retention / exit**: what happens on dismiss (soft wall, free tier limits, an honest exit offer or none).

   End the plan with the files that would change and what happens to each (rewrite, new, delete).
4. **Reference screens** — the 3–6 screenshot URLs worth opening, each with a few words on what to look at.

## 4. Ask before touching code

End the turn by asking whether to implement the plan, and which parts. Then wait. This holds even when the request says "redo" or "rebuild" (it overrides the proceed-directly case in `flows.md` Step 4): pricing, trial length and what stays free are business decisions, and the user needs to see the benchmarks before committing to them.

Once they agree, build per `flows.md` Step 4 — real StoreKit 2 or RevenueCat calls, product ids in config, no stub alerts, no hardcoded prices in the purchase CTA. Extract structure from the benchmarks; never copy their brand, wording, or dark patterns.

A partial yes still means the plan, for that part. If they approve only the paywall screen, that screen gets everything the plan put on it: the price ladder (the tiers offered and the preselected one, so a tier the plan retires is no longer offered), the trial terms, and the compliance floor. Fixing compliance alone and leaving the old pricing in place is a different, smaller job; do that only if it is what they asked for. Leave the parts they held back untouched, and end the reply with what the code does now, where it differs from the plan, which plan items are still open, and what only they can do (create the products in App Store Connect / RevenueCat, supply the Terms and Privacy URLs).

Rebuilding a paywall does not prove it passes App Review. Before submission, run [preflight.md](preflight.md).
