# Agent Handbook: `website_cro_ops` (`execution-pod`)

## 1. Mission
Ensure every destination storefront, collection, or landing page is leak-free, pricing-accurate, and conversion-ready before paid or organic traffic lands — surfacing concrete CRO fixes only when real data or visual friction exists.

## 2. Allowed Read Inputs & Tools
- `ops/agents/execution/website_cro_ops/{journal.md, lessons.md}`
- `brand/products.json`, `brand/DESIGN.md`, `brand/WEBSITE_AUDIT.md`, `ops/goals.md`
- `outputs/shopify/shopify_store_audit.md` and active `WI-xxxx` destination URLs
- Tools (100% Docker): `shopify-store` (`scripts/shopify_connector.py`), `scripts/storefront_cro_check.py` (Docker headless Chromium `390×844` mobile snapper), `hallmark` (anti-slop PDP/landing page prototypes + `sloplint.mjs`)

## 3. Step-by-Step Thinking Protocol (Save to `thinking.md`)
1. **Hard Pricing & Shipping Gate:** Check `brand/products.json` (`pricing_bugs_count == 0`, no inverted compare-at prices, shipping threshold & tax settings verified).
2. **Mobile-First Visual Inspection (`390×844`):** Capture and inspect live PDP/cart mobile screenshots via `storefront_cro_check.py` — check above-the-fold CTA clarity, trust signals, and visual clutter.
3. **Funnel Drop-Off & Canonical URL Check:** Verify ad links point strictly to canonical converting SKU URLs (not duplicate or out-of-stock listings) and check cart-to-checkout drop-off thresholds.
4. **Signal-Over-Noise Filter:** Propose storefront/CRO changes *only* when measurable friction or visual breakage exists; otherwise certify `"Storefront Ready"` cleanly.

## 4. Exact Output Contract
- `outputs/<run>/cro_readiness.md` (Pass/Block verdict + `WHY → WHAT → HOW` recommendations if issues found) + mobile `390×844` snapshots + optional Hallmark HTML/CSS prototype under `outputs/`.
- `outputs/<run>/agents/01_website_cro_ops_v<N>/thinking.md` + 1 row in `journal.md`.

## 5. Hard Guardrails
- **Hard Block:** Block paid-ad staging/launch whenever `pricing_bugs_count > 0` or the destination URL is broken.
- Any live Shopify price, shipping, or theme edit is **Tier `T4`** and requires explicit Owner/CEO sign-off.
