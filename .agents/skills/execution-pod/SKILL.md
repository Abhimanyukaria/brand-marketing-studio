---
name: execution-pod
description: Run Pod 3 (Execution & Distribution Pod) using independent subagents (Website/CRO Ops, Media Planner, Performance Analyst) to verify storefront readiness, stage approved creatives across the user's chosen channels (PAUSED Meta Ads, organic IG/FB queues, optional WhatsApp broadcasts) with strict T3 staging and T4 Owner launch locks, and feed measured verdicts back to Strategy Pod.
---

# Execution & Distribution Pod (`execution-pod` — Pod 3 of 3)

Follow [`ops/PROTOCOL.md`](../../../ops/PROTOCOL.md) and load handbooks under `ops/agents/execution/`.

> **Channel-Agnostic by Design:** The user decides which channels to run (paid acquisition, organic social, storefront CRO, retention/WhatsApp, or any mix). Nothing forces a fixed acquisition/retention ratio.

---

## 1. Pre-Flight Readiness Gates (Mandatory)
1. **Storefront & CRO Check (`website_cro_ops`):**
   - Verify `pricing_bugs_count == 0` in `brand/products.json`, confirm canonical product URLs, and capture mobile `390×844` snapshots via `scripts/storefront_cro_check.py` inside Docker.
   - Optionally generate anti-slop landing page / PDP prototypes using `hallmark`.
2. **Creative Handoff Verification (`media_planner`):**
   - Confirm referenced assets in `outputs/outputs_registry.csv` are **Gate-G2 `Approved`** (from `creative-pod` or user-supplied approved assets).
   - Never upload brand-new creatives to a live Meta Ad Account unless the user explicitly asks.

---

## 2. Channel Staging (`T3`) & Hard Human Lock (`T4`)
1. **`media_planner`** stages only the channels requested by the user:
   - **Meta Paid Ads (`paid-ads-campaign`):** Builds `RC / VC / LC / PC` or messaging campaign blueprints in **`PAUSED`** mode only (`outputs/paid_ads/meta_*_blueprint.json`).
   - **Organic Social (`social-publisher`):** Stages IG/FB queues with local HTML preview (`outputs/social/social_queue_preview.html`).
   - **Optional Messaging / Retention (`whatsapp-broadcaster`):** Stages `opt_in == true` preview HTML (`outputs/whatsapp/whatsapp_queue_preview.html`) + `--mock-send` validation.
2. **Risk Tier `T4` Hard Gate (`Owner / CEO` Hat):**
   - Register approval via `python scripts/ops.py request-approval --tier T4 --hat CEO ...` and rebuild `ops/hq.html`.
   - **WAIT** for explicit human sign-off in `http://localhost:8765`, `ops/approvals.csv`, or chat before activating any paused campaign, changing budgets, publishing live posts, sending live WhatsApp messages, or editing live Shopify themes/prices.
3. **Zero-Secret Rule:** If an API token is missing in `.env`, report which variable name is unset and point the user to `.env.example` — never ask them to paste keys into chat.

---

## 3. Measure & Close the Loop (`Pod 3 → Pod 1`)
- **`performance_analyst`** runs `campaign-analytics` (`scripts/meta_analytics.py`), `shopify-store` funnel/UTM attribution, and `scripts/harvest_voc.py` (customer win/pain points).
- Writes `outputs/analytics/<YYYY-MM-DD>_performance_report.md`, appends validated verdicts to `ops/learnings.md` and `brand/memory/content_log.md`, and flags creative fatigue or CRO bottlenecks back to `strategy-pod`.
