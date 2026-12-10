---
name: paid-ads-creative
description: Generate Meta (Facebook/Instagram) and Google Ads campaign structures, 3 Hooks x 2 Visual Angles creative testing matrices per SKU, S/A/B-tier static ad concepts, 3-component video ad hooks, and character-validated primary text, headline, and description variations calibrated to brand/ files.
---

# Paid Ads & Ad Creative Matrix (`paid-ads-creative`)

*Adapted from [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) (`ads` v2.7 + `ad-creative` v2.12), MIT licensed (see THIRD_PARTY_NOTICES.md), calibrated to your brand via `brand/` files.*

Use this skill whenever the user asks to design Meta/Google ad campaigns, generate ad copy variations, build a **3 Hooks × 2 Visual Angles** creative testing matrix for a product or bundle, plan static/video ad formats, or structure retargeting funnels.

---

## 1. Mandatory Pre-Load Context
Before generating any ad matrix or copy:
1. [brand/products.json](/brand/products.json) — exact SKU title, variant sizes, selling price, compare-at price, and verified ingredients/features.
2. [brand/DESIGN.md](/brand/DESIGN.md), [brand/brand_tokens.json](/brand/brand_tokens.json), and [brand/canva.json](/brand/canva.json) — active brand palette, typography, packaging rules, and real product cutouts.
3. [brand/AUDIENCE.md](/brand/AUDIENCE.md) & [brand/COMPLIANCE.md](/brand/COMPLIANCE.md) — buyer personas and ad-standards compliance rules (e.g., FTC in US, ASA in UK, ASCI in India; Meta & Google swiftly reject unsubstantiated medical or unrealistic before/after promises).
4. [references/static-templates-and-matrices.md](/.agents/skills/paid-ads-creative/references/static-templates-and-matrices.md) — S/A/B-tier static ad templates and 3×2 matrix blueprints.

---

## 2. Core Discipline: Creative IS the Targeting (Andromeda Playbook)

In modern Meta Ads, **80%+ of targeting happens inside the creative** rather than narrow interest stacking:
- Target broadly (aligned with `brand/AUDIENCE.md`, or open Advantage+ Shopping) and let **distinct creative hooks + visual angles** self-select specific buyer segments.
- **AOV & Free Shipping Rule**: Lower-priced entry SKUs should be advertised in **Ritual Bundles** or **Value Sizes** so average order value comfortably clears your `free_shipping_threshold` (from `brand/brand_tokens.json` / `.env`) and maintains healthy ROAS.

---

## 2.5 Canonical Campaign Taxonomy (`RC / VC / LC / PC`)

Whenever setting up or designing campaigns on Meta Ads ([scripts/meta_ads_campaign_builder.py](/scripts/meta_ads_campaign_builder.py)) or Google Ads, strictly follow this 4-tier campaign taxonomy:
- **`RC` — Reach Campaigns**: Top-of-funnel maximum unique reach & brand awareness (`OUTCOME_AWARENESS` / `REACH`).
- **`VC` — Views Campaigns**: Content, post, page, or ad views & engagement across static images, carousels, and videos (`OUTCOME_ENGAGEMENT` / `POST_ENGAGEMENT` or `VIEW_CONTENT`).
- **`LC` — Lead / Link Click Campaigns**: Mid-funnel website traffic, landing page views, or lead generation (`OUTCOME_TRAFFIC` / `OUTCOME_LEADS`).
- **`PC` — Purchase / Performance Conversion Campaigns**: Bottom-of-funnel website purchases & ROAS optimization (`OUTCOME_SALES` / `OFFSITE_CONVERSIONS`).

---

## 3. The 3 Hooks × 2 Visual Angles Testing Matrix (Per SKU)

Whenever generating an ad creative package for any SKU, always produce this **6-Ad Testing Matrix (3 Distinct Hook Motivations × 2 High-Converting Visual Formats)** plus a falsifiable test hypothesis:

### Step A: Select 3 Distinct Hook Angles (Never 3 Rewordings of the Same Angle)
Choose 3 from these 6 proven D2C angles:
1. **Angle 1 — Problem / Relatable Symptom Callout** (*"Dealing with [specific daily frustration] by midday?"*)
2. **Angle 2 — Ingredient / Formulation Contrarian** (*"Why we formulate Hero Product A with [key active] instead of cheap fillers."*)
3. **Angle 3 — Us vs. Them / Clean Switch** (*"Conventional harsh formulas vs. Daily Essential B."*)
4. **Angle 4 — Routine / Multi-SKU Bundle Value** (*"The 2-Step Morning Routine — Save on the complete bundle + Free Shipping."*)
5. **Angle 5 — Founder / Craft Origin Note (S-Tier Cold Scaler)** (*"Why we spent months refusing to use synthetic fillers in our everyday essentials."*)
6. **Angle 6 — Objection-Killer FAQ Card** (*"Will Hero Product A feel heavy or sticky? Designed to absorb fast in seconds."*)

### Step B: Pair With 2 Visual Angles (Static or Video)
- **Visual Angle A (Static — S/A/B-Tier Template)**:
  - *S-Tier (Cold Reach)*: **Founder Note / Origin Static** or **Multi-SKU Ritual Grid Static** (`1080x1080` or `1080x1350`).
  - *B-Tier (High-Converting Callout)*: **Ingredient Callout Pointer (`•───`) Static** or **Us vs. Them Comparison Table** using the **real product cutout** from `brand/assets/products/<sku>/`.
- **Visual Angle B (9:16 Reel / UGC Video — 3-Component Hook)**:
  - Specify all 3 non-duplicating hook columns for Seconds 0–3:
    1. **Visual Action (0–3s)** — What stops the thumb (macro texture pour, unboxing, or direct application).
    2. **Spoken VO Line (0–3s)** — Opens the curiosity loop.
    3. **On-Screen Caption (0–3s)** — Anchors the claim for sound-off viewers (within the `9:16` safe zone `y: 185–1530px`).

---

## 4. Platform Copy Variations & Strict Character Limits

For every SKU campaign, generate **3 Primary Text variations**, **5 Headlines**, and **3 Descriptions**, validating character counts before outputting:

### Meta Ads (Facebook & Instagram Feed / Reels / Stories)
| Element | Hard Spec | Requirement |
|---|---|---|
| **Primary Text** | **First 125 chars visible** before `"..more"` (up to 600 chars total) | Front-load the hook in Line 1 (`<= 125 chars`). Run through `humanizer` to strip AI tells. Include offer/coupon (e.g., `welcome_coupon` from `brand/brand_tokens.json`) and website URL unless `--no-price-mention` is set. |
| **Headline** | **≤ 40 characters** | Specific benefit + product name or offer (e.g., `Hero Product A • 10% Off (WELCOME10)` — 36 chars). |
| **Description** | **≤ 30 characters** | Trust signal or shipping (e.g., `Clean Formula • Free Ship $50+` — 30 chars). |

### Google Ads (Responsive Search Ads & Performance Max)
| Element | Hard Spec | Requirement |
|---|---|---|
| **RSA Headlines (x5–10)** | **≤ 30 characters each** | Mix Keyword, Benefit, Ingredient/Material, and Offer (`Use Code WELCOME10`). |
| **RSA Descriptions (x3–4)** | **≤ 90 characters each** | Must make sense in any combination; comply with `brand/COMPLIANCE.md`. |

---

## 5. The 4-Component D2C Retargeting Framework (Warm & Hot Audiences)

Never retarget non-converters by showing the exact same top-of-funnel ad harder. Build 4 simultaneous retargeting ads (7–30 day window):
1. **Objection-Handling FAQ Card Static**: Answers the #1 buyer hesitation from `brand/reviews.md`.
2. **Ingredient & Routine Proof Carousel**: Shows exact ingredients/features and step-by-step usage.
3. **Cross-Category / Bundle Switch Offer**: If they viewed a single SKU and didn't buy, retarget with the complementary bundle crossing the free-shipping threshold.
4. **Direct Consultation / Messaging Ad (CTWA)**: Low-friction click-to-message ad for buyers who prefer asking product-fit questions before ordering.
