# Promo Videos & Ads — Cross-Platform Library (`stringers.io/en/ads/` · `stringers.io/ads/`)

Use this track when the user wants to **research how mobile apps advertise or grow via short-form video and photo carousels**, **study Meta or global TikTok / Reels ads and viral hooks**, **write TikTok / Reels / UGC scripts**, **plan faceless screen-recording or small-account launch content**, or **benchmark winning paid & boosted creatives**.

This library has **1,957 items across three platforms — 100% free, zero login**, every item paired with a deep **frame-by-frame / slide-by-slide Markdown teardown** and raw media:

1. **Global TikTok (`platform="tiktok"`, 1,041 items · 292 new earning apps worldwide incl. US)** — videos & photo carousels with **100K+ views** from non-game apps launched within the last 12 months earning **≥ $20K/mo**. Covers official accounts, matrix accounts, founder accounts, ambassadors, **disclosed paid creators (`paid_creator`)**, and **433 suspected paid-boost / Spark-Ad posts (`boost: true`)** alongside organic viral hits (`boost: false`).
2. **Global Instagram Reels (`platform="instagram"`, 99 items)** — 100K+ view Reels & carousels from new earning apps (51 boost-suspected / paid-creator).
3. **Evergreen Meta Ad Library (`platform="meta"`, 817 items · 225 earning apps)** — Meta Ad Library video ads that ran continuously for **60–865 days** (245 super-evergreen running ≥ 180 days) from non-game apps earning **≥ $10K/mo**.

Note on coverage: the same cross-platform video coverage is also surfaced inside **`get_app`** under the app's advertising section when that app appears in this library.

---

## Step 1 — Inspect the user's actual app & goal first

Before pulling benchmarks, lock down:
1. **The 2-second visual payoff**: what concrete before/after, output, score, relief, or delight is visible on screen immediately?
2. **Platform & spend slice (orthogonal filters)**:
   - Studying **paid & boosted app advertising across platforms** → start with **`track="ads"`** (returns Meta evergreen ads **plus** global TikTok/Reels suspected-boost & `paid_creator` posts), or slice directly by **`platform="tiktok"` + `boost_only=true`** vs **`platform="meta"` + `min_days=120`**.
   - Studying **global TikTok / Reels growth** (organic + matrix + creator + boosted) → **`platform="tiktok"`** (or `platform="instagram"`), optionally adding `worth_only=true`, `small_acct_only=true`, `faceless_only=true`, or `kind="photo"`.
   - Full cross-platform view → **`search_ad_plays(q=..., category=...)`** with `platform="all", track="all"`.
3. **Production constraint**: `faceless` (screen recording / carousel / B-roll / AI visuals), `light_pov` (hands / over-the-shoulder), or `talking` (on-camera founder/creator).

---

## Step 2 — Pull real teardowns (zero login, low token)

**Language:** use `https://stringers.io/ads/` (Chinese) when the user works in Chinese and `https://stringers.io/en/ads/` (English) otherwise.

**No workspace clutter:** never create `.dl/`, `tmp/`, or download folders inside the user's repo. Stream `.md` files straight from `curl -s` stdout; if caching the JSON index or inspecting a raw `.mp4`, write only to `/tmp/stringers-ads/`.

### Option A — Via Stringers MCP or zero-login Trial API (fastest, cleanest)

If Stringers MCP is connected (or via `POST https://stringers.io/mcp/trial/call` with zero login):
1. Call **`search_ad_plays`** with orthogonal filters:
   - `platform`: `"all"` | `"meta"` | `"tiktok"` | `"instagram"`
   - `track`: `"all"` | `"ads"` | `"social"` (`"ads"` covers Meta evergreen ads + global TikTok/Reels boosted & `paid_creator` posts unless narrowed by `platform="meta"` or `min_days`)
   - `boost_only`: `true` (global TikTok/Reels suspected paid-boost / `paid_creator` posts)
   - `q`, `category`: keyword / category (matches both EN & ZH)
   - `kind`: `"video"` | `"photo"` (TikTok/Reels photo carousels)
   - `source`: `"official"` | `"matrix"` | `"founder"` | `"ambassador"` | `"paid_creator"` | `"undisclosed_creator_or_user"`
   - `faceless_only`: `true` · `small_acct_only`: `true` (<10K fans viral hits) · `worth_only`: `true` · `clean_ip_only`: `true` (Meta)
   - `min_plays` / `min_days` (Meta) / `min_rev` · `sort`: `"smart"` | `"plays"` | `"like_rate"` | `"days"` | `"rev"`
2. Fetch **2–4 full teardowns** using **`get_ad_teardown(ad_id="...")`** (`o_...` social video, `c_...` social carousel, `p_...` Meta ad).

### Option B — Direct static JSON + Markdown fetch (zero API calls, works anywhere)

Download the compact dual-track index to `/tmp/stringers-ads/` once and filter locally (never dump the whole JSON to stdout):

```bash
mkdir -p /tmp/stringers-ads && curl -s https://stringers.io/en/ads/ads_v2_index.json -o /tmp/stringers-ads/index_v2.json
```

Filter **Social Viral (`organic`)** — e.g., faceless top picks or photo carousels:
```bash
python3 -c "import json; O=json.load(open('/tmp/stringers-ads/index_v2.json'))['organic']; [print(x['rid'], x['kind'], x['plays'], f\"{x['lr']}%\", x['cat'], x['app'], x['label'], x['vr'], sep=' | ') for x in O if x['tier']=='faceless' and x['verdict']=='worth'][:15]"
```

Filter **Evergreen Paid (`paid`)** — e.g., faceless, clean IP, running 120+ days:
```bash
python3 -c "import json; P=json.load(open('/tmp/stringers-ads/index_v2.json'))['paid']; [print(a['rid'], f\"{a['days']}d\", a['cat'], a['app'], a['vr'], sep=' | ') for a in P if a['tier']=='faceless' and not a['ip'] and a['days']>=120][:15]"
```

Then read **2–4 matching full teardowns** directly via `curl -s`:
```bash
curl -s https://stringers.io/en/ads/reports/<rid>.md
```

**Raw media (only if visual pacing/framing needs inspection — save to `/tmp/stringers-ads/`):**
- Social video: `https://stringers.io/ads-media/om/<id>.mp4`
- Social carousel slides: `https://stringers.io/ads-media/oc/<id>/slide_01.jpg` ...
- Paid Meta video: `https://stringers.io/media/mv/<id>.mp4`

**Mandatory Step 2 rule:** Always read **at least 2–4 actual `reports/<rid>.md` teardowns** before writing scripts or growth recommendations. Never fabricate benchmark metrics, hooks, or frame timings from memory.

---

## Step 3 — Deliver candid, shootable growth outputs

Never output generic brochure copy ("Tired of X? Meet App Y! Download now!"). Structure your deliverable for real execution:

1. **Cited real benchmarks**: list the 2–4 teardowns you actually read (`rid`, App name, views & like rate or days live, est. revenue, source type, and the exact micro-craft detail adapted).
2. **Honest trap warnings**: if a high-view social benchmark has `boost: true` or suspiciously low engagement (<0.5% like rate), explicitly call out **what to borrow (e.g., screen-recording skeleton)** vs **what NOT to trust (the inflated view count)**.
3. **Concrete shootable deliverable**:
   - **For Video**: **1 Shared Core Demo (seconds 3–18)** showing the real app UI + **3–5 Swappable First-3-Second Hooks (seconds 0–3)** with exact visual frame, verbatim on-screen text, spoken line / audio cue, and closing CTA.
   - **For Photo Carousels (`c_...`)**: exact **Slide-by-Slide Outline (Slides 1–6+)** specifying visual composition, exact text overlay per slide, where the app first enters (often slide 3–5, not slide 1), and save/share trigger.
   - **Distribution & Execution Note**: specify whether the pattern fits a single founder account, low-follower test/matrix account, creator seeding, or Meta paid testing.
4. **Compliance & craft floor**: never copy a reference's brand, celebrity/IP likeness, copyrighted audio, or fake features the user's app cannot actually deliver.
