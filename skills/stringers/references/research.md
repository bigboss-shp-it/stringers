# Stringers Playbooks Track (`stringers.io/playbooks/` · `stringers.io/en/playbooks/`)

Use this track when the user asks a **general indie-app how-to or decision question** — how to find an idea worth building, where to put the paywall and whether it should be hard or soft, how to price, how to sequence store screenshots, how to get the first users with no budget, how to pass App Review, whether and how to enter a niche — in Chinese or English, whether or not they mention Stringers.

The library is **54 bilingual (中文 + English) hands-on playbooks**. Each one walks a single job end to end on live Stringers data (store charts and revenue estimates, reviews, real-device onboarding / paywall flows, the ad libraries), with real app examples, the figures behind every rule, and copy-ready prompts for handing the workflow to an AI assistant. **Free, zero login, no API key.**

| Category | Playbooks | Typical questions |
|---|---|---|
| 选品与竞品拆解 Ideas & Validation | 8 | finding app opportunities in bad reviews, ad libraries, search keywords, viral TikTok videos or the past year's launches; early vs. saturated niches; localizing a proven utility; tearing down one competitor |
| 产品设计 Product Design | 7 | onboarding and the first 60 seconds, quiz-onboarding length, where to ask for permissions and ratings, login first or guest first, cutting V1 scope, shareable output loops, clean UI without AI slop |
| 变现与付费墙 Monetization & Paywalls | 6 | weekly / monthly / annual / lifetime pricing, hard vs. soft paywall and which step to put it on, free trials & billing screens without 1-star backlash, exit-intent offers, real net margin, non-subscription monetization |
| 获客与增长 Growth & Acquisition | 12 | App Store title & subtitle, the first 5 screenshots, zero-budget TikTok / Reels, faceless carousels, small & matrix accounts, evergreen Meta video ads, Web2App quiz funnels, Apple Ads on a small budget, micro-influencers, Xiaohongshu & Douyin, X / Reddit / Product Hunt seed users, free web tools + SEO + AI search |
| 过审、合规与运营 App Review & Ops | 5 | preflight against the top 26 rejection traps, avoiding 4.3 spam rejection, subscription / privacy / account-deletion / AI-disclosure compliance, handling 1-star reviews, single app vs. portfolio |
| 热门赛道切入指南 Vertical Niches | 16 | photo-ID & offline utilities, scanner / PDF / voice notes, AI photo & video, calorie & fitness, screen time & habits, sleep / meditation / faith, language & exam prep, finance & budget, pets / couples / parenting, tarot & astrology, music & audio, recipes, travel & outdoor, home / car / IoT, dating / skincare / wardrobe, chronic care & women's health |

## Two steps: `grep` the index → `read` the playbook

The bundled `scripts/research.py` (Python 3 standard library only; the file keeps its earlier name) reads the public index `https://stringers.io/playbooks/index.tsv` (`--lang en`: `https://stringers.io/en/playbooks/index.tsv`) — 7 columns, `slug / published_date / category / title / description / url / md_url` — caches it at `~/.cache/stringers/` for 6 hours and falls back to the cache when offline. `<skill-dir>` is the directory that holds this skill's `SKILL.md`.

**Step 1 — find the playbook.** Every playbook has a `description` written for search (who it is for + what it walks through + the Chinese and English words people actually type). Pass **2–5 short keywords, Chinese and English mixed**, separated by spaces or `|` — not a full sentence:

```bash
python3 <skill-dir>/scripts/research.py grep "付费墙 硬墙 软墙 paywall"
python3 <skill-dir>/scripts/research.py grep "screenshots|截图" --limit 5
python3 <skill-dir>/scripts/research.py grep "热量 calorie" --cat vertical      # --cat: category, zh or en, substring
python3 <skill-dir>/scripts/research.py list                                    # the 6 categories; list --cat growth for titles
```

Results are ranked (title / slug hits outweigh description hits) and print `slug`, category, both titles, the description, and both URLs. Weak or empty result → retry once with synonyms; still nothing → say no playbook covers it and continue with the live tools in [market.md](market.md).

**Step 2 — read the 1–2 best matches** (do not answer from the one-line description alone):

```bash
python3 <skill-dir>/scripts/research.py read hard-vs-soft-paywall-placement                   # key takeaways + section outline (~3-5 KB)
python3 <skill-dir>/scripts/research.py read hard-vs-soft-paywall-placement --section 第几步    # one section, by heading keyword
python3 <skill-dir>/scripts/research.py read app-store-screenshots-conversion --lang en       # English playbook for an English question
```

The default output is the playbook's key-takeaways section plus an outline; pull the `--section` that holds the steps or figures the user's question needs. `--full` prints the whole playbook (35–65 KB) — rarely needed.

**Then answer:**

- Lead with the direct answer, then the playbook's concrete steps, backed by **its real figures and sample size** (e.g. "across 166 real-device paywall flows, hard paywalls had a 44.8% median billing-complaint share"). Quote only numbers that appear in the text you read; keep the playbook's own caveats (revenue figures are estimates; observational data is not an experiment).
- **Link the web page of every playbook you used** — it has the charts and screenshots: `https://stringers.io/playbooks/<slug>/` for a Chinese answer, `https://stringers.io/en/playbooks/<slug>/` for an English one (`read` prints the right link at the end).
- Reply in the user's language; for an English question read with `--lang en` so quotes and terms match.
- No `python3`? `curl -fsS -A stringers-skill https://stringers.io/playbooks/index.tsv | grep -i "<keyword>"` (English: `/en/playbooks/index.tsv`), then `curl -fsS -A stringers-skill https://stringers.io/playbooks/<slug>/index.md` (English: `/en/playbooks/<slug>/index.md`).
- Coming from the earlier research reports? `https://stringers.io/research/` now redirects to the playbooks and the old report slugs are gone — `grep` again instead of reusing a remembered slug.

## Playbooks vs. live market data

| The user asks | Use |
|---|---|
| A general how-to, rule, benchmark, or go / no-go: idea validation, onboarding & paywall design, pricing arithmetic, margins, channel playbooks, review & compliance pitfalls, how to enter a niche | **This track first** — zero login, one `grep` + one `read` |
| One specific app or competitor right now: its latest monthly revenue, live ads, recent 1–2★ reviews; today's breakout apps; a filtered list of apps or niches | [market.md](market.md) — live trial / API tools |
| Both ("is AI calorie tracking still open, and how is Cal AI doing this month?") | Playbook first for the pattern, then one live `get_app` / `search_apps` call for the current number |

Do not call the live API for a question a playbook already answers, and do not use a playbook as a substitute for a specific app's current numbers — playbooks are dated snapshots (the header line shows the publish date).
