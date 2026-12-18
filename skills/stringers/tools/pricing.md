# `/pricing` — a price ladder built from what comparable apps really charge

The user is deciding what to charge: weekly, monthly, annual or lifetime, at which prices, which plan is preselected, trial or not, hard wall or freemium. They may have a shipped app or only an idea, they want a ladder they can enter into App Store Connect, every number traceable to a real app or a published sample, and a plain statement of what the evidence cannot tell them. Nothing changes in the project until they say so.

The paywall library is described in [../references/flows.md](../references/flows.md), the playbooks in [../references/research.md](../references/research.md). The report needs neither; this file names the exact calls.

## 1. What they sell today

With a project: read the IAP setup (product ids, StoreKit / RevenueCat / Superwall config, files matching `*Paywall*`, `*Purchase*`, `*Subscription*`, `*.storekit`) and the app entry point. Note with `file:line`, from numbered output and never by counting: every plan and price offered, trial wording, the preselected plan, and whether a non-payer can use anything.

No project: work from the product as described and say so in one line. Either way, settle two facts first, because they decide the skeleton: how long one user keeps needing the product (once, a few weeks, many months), and whether each use costs money to serve (AI inference, storage, licensed content).

## 2. Pull the evidence (zero login)

```bash
curl -s https://stringers.io/flows/index.tsv         # slug, name, category_en, mrr_usd, …, backlash_pct, flags, pricing
curl -s https://stringers.io/flows/cards/<slug>.md   # paywall screen + screenshot URL
python3 <skill-dir>/scripts/research.py read subscription-app-pricing-tiers --section "02 ·"    # tier skeleton per category
#   same playbook: --section "04 ·" multiples, lifetime, default plan, Apple's lines; --section "05 ·" numbers to watch after launch
python3 <skill-dir>/scripts/research.py read hard-vs-soft-paywall-placement                     # wall type: digest + outline
python3 <skill-dir>/scripts/research.py read subscription-app-real-net-margin --section "03 ·"  # revenue per download by category
```

`<skill-dir>` is the directory that holds `SKILL.md`. Run each call as its own command; add `--lang en` for an English request. The wall digest ends with an outline: also pull the one or two sections that compare the three wall types and help choose.

- **Peers.** From the index, take every row with a non-empty `pricing` that does the same job for its user as this product; the job matters more than the category label. Aim for 5–8; if fewer than 4 qualify, widen to the nearest job and say why it is still comparable.
- **Anchors.** Among the peers pick the 2–3 the ladder will lean on, plus one warning (`backlash_pct >= 45`, or the peers' highest). Pull their cards and look at each paywall screenshot (URL in the card's `Paywall` row; `curl -s <url> -o /tmp/<slug>.jpg`, then Read it): the preselected plan and how the trial is disclosed are visible only on the screen.
- **Skip the live API.** These sources are enough; the trial quota is the user's.

Keeping the numbers honest:

- Quote prices, revenue, `backlash_pct` and playbook figures exactly as printed, with the playbook's sample size. Revenue is a third-party estimate: say so once.
- The first time `backlash_pct` appears, say what it is: the share of an app's 1–2★ App Store reviews that complain about the paywall, forced trials or surprise charges; not a refund rate.
- The library has no conversion rate, retention curve or LTV per plan for any app. Do not produce one, a revenue projection or an "expected uplift"; only the user's own data after launch can answer that. The one per-user money figure it has is revenue per download: quote the playbook's quartiles only if the user's category is one of the 15 listed, as a ceiling on what a download is worth and not as a forecast for this app.
- A number you computed (annual = N weekly prices) is shown with its arithmetic.

## 3. Report

Reply in the language the user wrote the request in; app names, prices, paths and URLs stay as they are. Order:

1. **Verdict** — two or three lines: the plans to offer, the wall type, and (with a project) the biggest thing wrong with today's pricing.
2. **What comparable apps charge** — one table, a row per peer: app, est. monthly revenue, `pricing` verbatim, `backlash_pct` ("no data" when empty), and for the anchors the preselected plan and the paywall screenshot link. Under it, the playbook's category skeleton with its sample size.
3. **Recommended ladder** — one table, a row per plan: period, price, role (entry / main / anchor), preselected or not, trial or intro offer, and the peer or playbook figure the price leans on. Start each price at the point most peers charge (or the playbook's category median) and move off it only for a reason you state. Then check the multiples against the playbook's range.
4. **Weekly, annual, lifetime: one verdict each** — offer it or not and what follows from that in this category, with the evidence, rejected plans included.
5. **Hard wall or freemium** — the verdict and what stays free, from the wall playbook and the anchors.
6. **What a download is worth** — the category's revenue-per-download quartiles and what they are good for, or one line saying the category is not covered.
7. **What this does not tell you** — conversion and LTV until launch; the three numbers to watch and the structure to test first.
8. **Today vs. recommended** (project only) — each difference with `file:line`.

Link each playbook used. Paywall problems outside pricing (fake urgency, no Restore Purchases) get one line pointing to [paywall.md](paywall.md) and [preflight.md](preflight.md), not an audit here.

## 4. Stop and ask

End by asking whether to go with this ladder, and say what a yes will do: with a project, change the products and the plan picker and nothing else; without one, turn it into a launch checklist. Then wait. Prices are a business decision and the user has to see the peers first, so no file is edited, created or deleted in this turn.

## After the user answers

**They want something different** (keep the $9.99 weekly, drop lifetime, another price point): it is their product. Take their number, re-check the rest of the ladder against it (multiples, which plan is now the anchor), say once, in one line, what the evidence says about it, and carry on.

**A partial yes** covers only the plans they named. Leave the rest as it is today and list what is open.

**With a project**, change only what makes the agreed ladder purchasable:

- product ids and plan config in one place; a retired plan is no longer offered, while its id stays recognised for existing subscribers;
- the smallest plan picker the existing paywall needs, with the agreed plan preselected;
- prices read from the store (`product.displayPrice`, RevenueCat `priceString`), never typed into the UI; trial wording shown only when the store reports eligibility; the selected plan's full price, period and auto-renewal line next to the button.

Read `flows.md` Step 4 for real purchase calls and imports that resolve. Leave layout, copy, onboarding and the wall type alone: a wall-type change reshapes the flow before the wall, so state the decision and hand it to [paywall.md](paywall.md). End with what changed per file, where the code still differs from the ladder, and what only they can do: the App Store Connect product table (reference name, product id, period, price, intro offer), the RevenueCat offering, a sandbox purchase of each plan.

**Without a project**, reply with the launch checklist and write no file unless asked: the same App Store Connect product table, the plan-picker rules (preselected plan, what sits next to the button, Apple's lines), the wall rule in one sentence, the three numbers to watch. Use only figures already in the report.
