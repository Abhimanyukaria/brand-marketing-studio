---
name: campaign-analytics
description: Dissect Meta Ads (CTWA WhatsApp, LC Website Traffic, PC Purchases, VC/RC) and organic IG/FB performance with a post-cutoff default (--cohort current), separated Website vs. WhatsApp placement tables, funnel drop-offs, creative fatigue alerts, and budget-leak recommendations.
---

# Campaign Analytics (`campaign-analytics`)

Use this skill when the user asks how ads or posts are performing, wants a placement/funnel/ROAS/chat-cost audit, or asks what to pause/scale.

> **Default Post-Cutoff Rule (`--cohort current`):**
> By default, `meta_analytics.py` prioritizes active/recent campaigns launched on or after your configured cutoff date (or registered in `outputs/meta_campaigns_registry.csv`), unless the user asks for `--cohort all` or `--cohort legacy`.

---

## 1. Load Context
Read:
- `brand/AUDIENCE.md` (locked audience, placement & creative learnings)
- `brand/questionnaire/QUESTION_BANK.md`
- [references/metrics_glossary.md](references/metrics_glossary.md) (for plain-language metric definitions)

---

## 2. Intake (From `QUESTION_BANK.md`)
Ask in one `ask_question` call (skipping any already answered):
`AN-SCOPE`, `AN-COHORT`, `AN-RANGE`, `AN-DEPTH`
*(If `AN-SCOPE == One specific Campaign ID`, ask for the Campaign ID.)*

---

## 3. Execute (100% Inside Docker)
Run `scripts/meta_analytics.py` inside Docker (never read or print `.env`):
```bash
docker run --rm -v "$PWD:/workspace" -w /workspace brand-studio-devcontainer:latest \
  python scripts/meta_analytics.py \
  --scope <account|campaign|organic> \
  --cohort <current|all|legacy> \
  --date-preset <last_7d|last_30d|maximum> \
  --depth <quick|full> \
  --out outputs/analytics/<YYYY-MM-DD>_<scope>_<cohort>.md
```
*(For offline inspection of a saved JSON snapshot, pass `--offline-json <path>`.)*

If the Meta API returns an expired-token error, stop and direct the user to `docs/META_SETUP_GUIDE.md`.

---

## 4. Review Gate
Present a concise, actionable breakdown of the generated report:
1. **Cohort Filter Confirmation:** State clearly whether the report is showing **`current` campaigns only** (default) or includes `legacy` historical campaigns.
2. **Separated Website vs. WhatsApp Placement Cut (`--depth full`):**
   - **Website Campaigns (`LC` / `PC`):** `Ad Views (Impr) -> Website Link Clicks -> LPV -> CTR -> LPV/Click (%) -> Cost/LPV -> Purchases` across FB/IG Feed, Reels, and Stories.
   - **WhatsApp Campaigns (`CTWA`):** `Ad Views (Impr) -> WA Link Clicks -> Chats Started -> CTR -> Chats/Click (%) -> Cost/Chat` across FB/IG Feed, Reels, and Stories.
3. **Audience Efficiency & Creative Fatigue Alerts:** Highlight any ad approaching `Frequency > 2.4–2.5` or high link-click-to-chat drop-off.
4. **Top Wins vs. Budget Leaks:** Recommend which ad or placement to scale or pause, and cross-check website checkout drop-offs with **`shopify-store`** (`--action compare-dropoff`) if `LPV -> Purchase` is low.

---

## 5. Hand-Off
Ask the user: **"Should I save these audience and placement learnings into `brand/AUDIENCE.md` and `ops/learnings.md`?"**
Only update those files after they say yes.
