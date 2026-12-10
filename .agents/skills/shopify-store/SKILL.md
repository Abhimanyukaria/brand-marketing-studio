---
name: shopify-store
description: Audit Shopify website faults (inverted compare-at pricing, duplicate listings, shipping/tax checkout friction), dissect order and checkout funnel drop-offs around your free-shipping threshold, inspect non-PII UTM/ad-ID order attribution, sync live catalog to brand/products.json, and stage files to Shopify CDN.
---

# Shopify Store & Funnel Auditor (`shopify-store`)

Use this skill when the user wants to:
1. Diagnose **website faults** preventing conversions (inverted `compare_at_price` bugs where `selling_price > compare_at_price`, duplicate standalone variants, out-of-stock SKUs, unexpected shipping charges, or tax additions at checkout).
2. Dissect the **Shopify order & checkout funnel** (`Sessions -> Added to Cart -> Reached Checkout -> Completed Orders`), payment mix (`Prepaid` vs `COD` / Pending vs `Cancelled`), and **cart-value abandonment thresholds** (comparing orders below vs. at/above your free-shipping threshold).
3. Check **non-PII order attribution** (`utm_content={{ad.id}}` and `fbclid` on completed orders and checkouts).
4. **Sync live Shopify products** into `brand/products.json` and `brand/whatsapp_repurchase_rules.json`, or stage media files to the Shopify Files CDN.

---

## 1. Load Context & Guardrails
Read:
- `brand/products.json` (current synced catalog & `pricing_bugs_count`)
- `brand/brand_tokens.json` (`free_shipping_threshold`, currency)
- `brand/questionnaire/QUESTION_BANK.md`
- `docs/SHOPIFY_GUIDE.md` (full capability matrix: what we can track vs. cannot track)
- `brand/NEXT_SESSION_REMINDERS.md` (active store blockers)

> **Strict Security & Privacy Rules:**
> - **Zero `.env` Visibility:** Never read or print `.env` or any API secret. `scripts/shopify_connector.py` exchanges credentials silently inside Docker.
> - **Zero Individual Customer PII:** Never request, print, or store individual customer names, phone numbers, email addresses, or street addresses in reports. Always inspect aggregate financial/funnel fields only.

---

## 2. Intake (From `QUESTION_BANK.md`)
Ask in one `ask_question` call (skipping if already specified by the user):
- `SH-TASK`
- *(If `SH-TASK` is `Compare Checkout Drop-Off by Cart Value Threshold`, also ask `SH-THRESHOLD`.)*

---

## 3. Execute (100% Inside Docker)

Run `scripts/shopify_connector.py` inside Docker based on the selected task:

### Option A: Full Website Faults, Order & Funnel Diagnostic Audit (`--action audit-store`)
```bash
docker run --rm -v "$PWD:/workspace" -w /workspace brand-studio-devcontainer:latest \
  python scripts/shopify_connector.py --action audit-store
```
This generates `outputs/shopify_store_audit.md` covering:
1. **Store & Checkout Configuration:** Currency, `taxes_included` status (whether tax is added on top at checkout), active Delivery Profiles & shipping fees, active discount codes, Web Pixel ID, and `layout/theme.liquid` tracking tags (`fbq`, Google tags).
2. **Catalog & Pricing Faults:** Active vs. draft products, **inverted `compare_at_price` bugs (`selling_price > compare_at_price`)**, duplicate standalone pack listings, missing images, and out-of-stock variants.
3. **Order & Payment Health:** AOV, `Prepaid` vs. `Pending` vs. `Cancelled` split, shipping fee frequency, top ordered products, and **non-PII Ad Attribution counts** (`utm_content` / `fbclid` / `utm_source` present on orders).
4. **ShopifyQL Conversion Funnel (30d / 90d / 365d):** `Sessions -> Cart Additions -> Reached Checkout -> Completed Checkout`, top traffic sources, and top landing pages by conversion rate.

### Option B: Cart-Value Checkout Drop-Off Comparison (`--action compare-dropoff`)
```bash
docker run --rm -v "$PWD:/workspace" -w /workspace brand-studio-devcontainer:latest \
  python scripts/shopify_connector.py --action compare-dropoff --threshold <amount>
```
Compares completed orders vs. abandoned checkouts **below** vs. **at/above** `--threshold` (defaults to `FREE_SHIPPING_THRESHOLD` from `.env`) to quantify how much checkout abandonment is caused by shipping fees or low-AOV single-unit carts.

### Option C: Sync Live Catalog (`--action sync-products`)
```bash
docker run --rm -v "$PWD:/workspace" -w /workspace brand-studio-devcontainer:latest \
  python scripts/shopify_connector.py --action sync-products
```
Updates `brand/products.json` (including `pricing_bugs` and `duplicates` flags) and auto-populates new SKUs into `brand/whatsapp_repurchase_rules.json`.

### Option D: Stage or Upload Creative to Shopify Files CDN (`--action upload-file`)
```bash
docker run --rm -v "$PWD:/workspace" -w /workspace brand-studio-devcontainer:latest \
  python scripts/shopify_connector.py --action upload-file --file-path <path> --dry-run
```
*(Remove `--dry-run` only when the user explicitly approves uploading the file to Shopify Content -> Files CDN.)*

---

## 4. Review Gate
Present a structured summary of the findings:
1. **Critical Website Faults (Blockers Before Running Ads):** Highlight any inverted `compare_at_price` SKUs, shipping fee surprises (`< threshold` drop-off rate vs `>= threshold`), or tax-at-checkout friction.
2. **Funnel & Order Attribution Summary:** Show the 30d/90d `Session -> Cart -> Checkout -> Order` conversion rates, Prepaid vs. Pending/COD mix, and how many orders carried `utm_content={{ad.id}}` / `fbclid`.
3. **What Shopify Tracks vs. External Layers:** Remind the user if a metric requires `campaign-analytics` (pre-click Meta Ad impressions/CTR/placement spend), offline CAPI sync, or session heatmaps.

---

## 5. Hand-Off
- Once website pricing and checkout faults are resolved (and `sync-products` shows `0` pricing bugs on target SKUs), offer to hand off to **`paid-ads-campaign`** to stage `LC` Website or `CTWA` Messaging campaigns.
