# Studio Question Bank (`QUESTION_BANK.md`)

> Single source of truth for all intake questions across every skill.
> Skills **never** invent their own ad-hoc questionnaire. They reference Question IDs from this file, show them in a single `ask_question` call (2–4 questions max), skip any question the user already answered in their prompt, and put the `(Recommended)` option first.

---

## Universal Rules

1. **One Screen Per Stage:** Ask at most 4 questions in the first `ask_question` call.
2. **Quick Mode Default:** Every producing skill ends its first screen with `Q-MODE`. If the user selects `Quick (Recommended)`, execute immediately using the `(Recommended)` defaults for all remaining options.
3. **Customize Mode:** If the user selects `Customize`, run one follow-up `ask_question` for that skill's Customize questions + the [Creative Brief](CREATIVE_BRIEF_TEMPLATE.md).
4. **No Saved Presets:** Always ask fresh per run.
5. **Dynamic Brand Data:**
   - `Q-SKU` options are populated from `brand/products.json` (`products[].title` / `handle`).
   - `IMG-PALETTE` options are populated from `brand/brand_tokens.json` (`palettes`).
   - Currency symbol/code and free-shipping threshold default to `brand/brand_tokens.json` (`currency_symbol`, `free_shipping_threshold`) or `.env` (`BRAND_CURRENCY_SYMBOL`, `FREE_SHIPPING_THRESHOLD`).

---

## Core Questions (Shared)

### `Q-SKU`
- **Prompt:** Which product or portfolio is this for?
- **Options:**
  1. `(Recommended) Hero Product / Core Bundle from brand/products.json`
  2. `Discovery / Secondary Portfolio from brand/products.json`
  3. `Single specific SKU from brand/products.json`
  4. `Multi-SKU Collection / Storewide`
- **Used by:** `image-creator`, `video-creator`, `creative-pod`, `paid-ads-campaign`

### `Q-GOAL`
- **Prompt:** What is the main goal?
- **Options:**
  1. `(Recommended) Sales / Conversions`
  2. `Awareness / Reach`
  3. `Engagement (Saves & Shares)`
  4. `Launch / Seasonal Offer`
- **Used by:** `strategy-pod`, `creative-pod`, `execution-pod`, `paid-ads-campaign`

### `Q-MODE`
- **Prompt:** How much control do you want?
- **Options:**
  1. `(Recommended) Quick — use recommended defaults and start now`
  2. `Customize — pick colours, brief details, or advanced options`
- **Used by:** `image-creator`, `video-creator`, `creative-pod`, `paid-ads-campaign`

---

## Image Questions (`image-creator`)

### `IMG-ENGINE`
- **Prompt:** Which image style should we generate?
- **Options:**
  1. `(Recommended) AI Scene + Real Product Cutout (Hybrid)`
  2. `Clean Code Layout (Fastest, 100% geometric)`
  3. `Both (Code Layout + AI Hybrid)`

### `IMG-ASPECT`
- **Prompt:** Image size / aspect ratio?
- **Options:**
  1. `(Recommended) 4:5 Feed Portrait (1080x1350)`
  2. `1:1 Square (1080x1080 — Grid / Messaging)`
  3. `9:16 Story (1080x1920)`
  4. `1.91:1 Landscape Banner (1200x628)`

### `IMG-CONCEPT`
- **Prompt:** Which design layout(s)?
- **Options:**
  1. `(Recommended) Standard 3-Design Set (Hero Badges + Mistake Comparison + 3-Step Routine)`
  2. `One Specific Concept (describe in brief or chat)`
  3. `Match a Reference in brand/inputs/graphic_designer/`

### `IMG-PALETTE` *(Customize Mode)*
- **Prompt:** Colour palette?
- **Options:** Read keys & labels from `brand/brand_tokens.json -> palettes` (first key marked `(Recommended)`), plus `Custom hex colours`.

### `IMG-AI-METHOD` *(Customize Mode — shown only if AI Scene or Both is selected)*
- **Prompt:** Advanced AI conditioning method?
- **Options:**
  1. `(Recommended) Way 1 — Hybrid (AI background + code-centered product & text)`
  2. `Way 2 — JSON Spatial Bounding-Box Schema`
  3. `Way 3 — Wireframe Blueprint Conditioning`
  4. `Way 4 — Triple-Reference Asset Locking`

---

## Video Questions (`video-creator`)

### `VID-TYPE`
- **Prompt:** Which video output(s) do you want?
- **Options:**
  1. `(Recommended) All 3 (Simple Motion MP4 + Trend Remake MP4 + Gemini Video Prompt)`
  2. `Simple Motion MP4 only`
  3. `Trend Remake MP4 only`
  4. `Gemini Video Prompt (.md) only`

### `VID-ASPECT`
- **Prompt:** Video size / aspect ratio?
- **Options:**
  1. `(Recommended) 9:16 Reels / Stories (1080x1920, safe-zone guarded)`
  2. `4:5 Feed Video (1080x1350)`
  3. `1:1 Square Video (1080x1080)`
  4. `16:9 Landscape / YouTube (1920x1080)`

### `VID-SOURCE` *(Shown only when Trend Remake or All 3 is selected)*
- **Prompt:** Where should we get the trend / Reel structure?
- **Options:**
  1. `(Recommended) Auto-find latest viral Instagram trends for this product`
  2. `A specific Instagram Reel link (paste URL)`
  3. `A reference file in brand/inputs/video_editor/reference_reels/`

### `VID-AUDIO` *(Customize Mode)*
- **Prompt:** Audio for the rendered MP4?
- **Options:**
  1. `(Recommended) Silent (add trending audio directly in Instagram)`
  2. `Mix track from brand/inputs/video_editor/audio_tracks/`
  3. `AI Voiceover script + audio`

---

## Creative Pod Questions (`creative-pod` — Standalone Mode)

### `POD-SCOPE`
- **Prompt:** What should this Creative Pod run produce?
- **Options:**
  1. `(Recommended) Full Package (Statics/Carousel + 9:16 Reel + Copy + Editable Handoff Kits)`
  2. `Statics / Carousel + Copy only`
  3. `Reel / Video Effects + Copy only`

### `POD-EXPLORE`
- **Prompt:** Visual exploration mode (10-Lever Playbook)?
- **Options:**
  1. `(Recommended) Exploit — stay within proven locked brand DNA & palettes`
  2. `Explore — propose a fresh visual/motion experiment (pauses at Gate G1 for sign-off)`

### `CC-CHANNELS`
- **Prompt:** Which channels need copy?
- **Options:**
  1. `(Recommended) Instagram + Facebook + Paid Ads`
  2. `Instagram only`
  3. `Instagram + Facebook + WhatsApp`

---

## Paid Ads Questions (`paid-ads-campaign`)

### `ADS-TYPE`
- **Prompt:** What is the Meta Ads campaign objective?
- **Options:**
  1. `(Recommended) CTWA — WhatsApp Conversations (OUTCOME_ENGAGEMENT -> WHATSAPP -> CONVERSATIONS)`
  2. `LC — Website Traffic (OUTCOME_TRAFFIC -> WEBSITE -> LANDING_PAGE_VIEWS)`
  3. `Both — 2-Campaign Split (Scaled Messaging CTWA + Scaled Website LC)`
  4. `PC — Website Conversions (OUTCOME_SALES -> PURCHASE or VIEW_CONTENT)`
  5. `VC / RC — Video Views or Brand Reach`

### `ADS-PACK`
- **Prompt:** Which creative pack structure should we stage inside the Ad Set?
- **Options:**
  1. `(Recommended) Unified 3-Ad Pack in 1 Focused Ad Set (5-Card Multi-Product Carousel + 1 Video Reel + 1 Hero Static — Zero Price Mention)`
  2. `Use existing approved creatives only (no new creative upload unless asked)`
  3. `Single Format Only (Carousel only, Video Reel only, or Static only)`
  4. `Dynamic Catalog Carousel — auto-populate from Product Set (Advantage+ / DPA)`

### `ADS-FORMAT` *(Shown when Single Format Only is selected)*
- **Prompt:** Which specific creative format?
- **Options:**
  1. `(Recommended) Multi-Product Carousel (2–10 cards)`
  2. `Single Video / Reel (1 best hook type)`
  3. `Single Static Image (4:5)`
  4. `Dynamic Catalog Carousel — auto-populate from Product Set (Advantage+ / DPA)`

### `ADS-BUDGET`
- **Prompt:** Daily budget (`BRAND_CURRENCY_CODE`)?
- **Options:**
  1. `(Recommended) Standard Acquisition Tier (e.g., {{CURRENCY}} 30/day)`
  2. `Traffic / Secondary Tier (e.g., {{CURRENCY}} 20/day)`
  3. `Discovery / New Product Test Tier (e.g., {{CURRENCY}} 10/day)`
  4. `Custom daily budget`

### `ADS-AUDIENCE` *(Customize Mode — Screen 2)*
- **Prompt:** Target gender & age bracket?
- **Options:**
  1. `(Recommended) Core Converting Demographic from brand/AUDIENCE.md (e.g., 25–55)`
  2. `Discovery Test Segment (e.g., 24–55)`
  3. `Advantage+ Broad (21–55, All Genders)`
  4. `Custom age / gender / interests`

### `ADS-GEO` *(Customize Mode — Screen 2)*
- **Prompt:** Target geography (States / Regions / Countries)?
- **Options:**
  1. `(Recommended) Core Target Regions from brand/AUDIENCE.md`
  2. `Nationwide / Broad (No sub-region constraints)`
  3. `Custom Regions or Metro Cities`

### `ADS-PLACEMENTS` *(Customize Mode — Screen 2)*
- **Prompt:** Ad placements?
- **Options:**
  1. `(Recommended) Open to All including Stories (FB + IG Feed, Reels & Stories — exclude Audience Network)`
  2. `Reels + Feed Only (FB & IG Feed + Reels)`
  3. `Instagram Only (IG Feed, Reels & Stories)`

### `ADS-EXCLUSION` *(Customize Mode — Screen 2)*
- **Prompt:** Past-buyer exclusion & attribution rule (Acquisition Mode)?
- **Options:**
  1. `(Recommended) Exclude Website Purchasers (180d) + CAPI / Hashed Customer List`
  2. `Strict Acquisition (Also exclude 30d recent clickers / responders)`
  3. `No exclusions (Retargeting / Repeat Buyer campaign)`

### `ADS-CATALOG` *(Customize Mode, or auto-asked for Catalog / Retargeting campaigns)*
- **Prompt:** Attach a Meta / Shopify Catalog Product Set to this campaign?
- **Options:**
  1. `(Recommended) No Product Set — standard curated Carousel / Video / Static pack`
  2. `Attach existing Product Set (Advantage+ Catalog Prospecting)`
  3. `Attach existing Product Set (Dynamic Retargeting — ViewContent / AddToCart)`
  4. `Create or modify a Product Set from brand/products.json first, then attach`

---

## Social Publisher Questions (`social-publisher`)

### `PUB-WHAT`
- **Prompt:** What do you want to publish or schedule?
- **Options:**
  1. `(Recommended) Latest campaign folder in outputs/`
  2. `Pick a specific file path`
  3. `Carousel of multiple images`

### `PUB-WHERE`
- **Prompt:** Which platforms?
- **Options:**
  1. `(Recommended) Instagram + Facebook`
  2. `Instagram only`
  3. `Facebook only`

### `PUB-WHEN`
- **Prompt:** How should we handle publishing?
- **Options:**
  1. `(Recommended) Stage for review only (preview HTML, nothing posted)`
  2. `Schedule for next optimal time slot after approval`
  3. `Publish now (requires explicit final confirmation)`

---

## Campaign Analytics Questions (`campaign-analytics`)

### `AN-SCOPE`
- **Prompt:** What do you want to analyse?
- **Options:**
  1. `(Recommended) Whole Ad Account`
  2. `One specific Campaign ID`
  3. `Organic Instagram & Facebook Posts`

### `AN-COHORT`
- **Prompt:** Which campaign cohort should we analyse?
- **Options:**
  1. `(Recommended) Current Campaigns Only (Launched >= configured cutoff date)`
  2. `All Campaigns (Include historical campaigns)`
  3. `Legacy Campaigns Only (Pre-cutoff historical benchmark)`

### `AN-RANGE`
- **Prompt:** Date range?
- **Options:**
  1. `(Recommended) Last 7 days`
  2. `Last 30 days`
  3. `Lifetime (maximum)`

### `AN-DEPTH`
- **Prompt:** Report depth?
- **Options:**
  1. `(Recommended) Quick health summary (spend, ROAS, messaging chats, CTR, top alerts)`
  2. `Full dissection (Separated Website vs Messaging placement tables, Funnel drop-off, Audience matrix, Creative fatigue, Wins vs Leaks)`

---

## Brand Setup Questions (`brand-setup`)

### `BS-WHO`
- **Prompt:** What are you setting up?
- **Options:**
  1. `(Recommended) Ingest new files dropped in brand/inputs/`
  2. `New team member tour (5-minute walkthrough)`
  3. `New laptop / machine setup (Docker + .env)`
  4. `Brand-new business onboarding`

---

## WhatsApp Repurchase Questions (`whatsapp-broadcaster`)

### `WA-TASK`
- **Prompt:** What do you want to do for WhatsApp repurchase reminders?
- **Options:**
  1. `(Recommended) Plan due repurchase reminders & generate preview`
  2. `Update repurchase frequency (days) for a SKU`
  3. `Run mock / dry-run test on stub buyer dataset`
  4. `Verify WhatsApp Cloud API credentials & templates`

### `WA-FREQ`
- **Prompt:** Which product SKU or frequency change should we apply?
- **Options:**
  1. `(Recommended) Keep configured repurchase days in brand/whatsapp_repurchase_rules.json`
  2. `Set custom repurchase frequency (days) for one SKU`
  3. `Filter due check to one specific SKU`

### `WA-SEND`
- **Prompt:** How should we handle queued reminders?
- **Options:**
  1. `(Recommended) Stage only (review preview HTML, nothing sent)`
  2. `Approve & run offline mock / dry-run validation`
  3. `Send live via WhatsApp Cloud API (requires explicit final confirmation)`

---

## Shopify Store & Funnel Questions (`shopify-store`)

### `SH-TASK`
- **Prompt:** What do you want to audit or run on your Shopify store?
- **Options:**
  1. `(Recommended) Full Website Faults, Order & Funnel Diagnostic Audit (Pricing bugs, ShopifyQL funnel, shipping/tax faults, UTM order attribution)`
  2. `Compare Checkout Drop-Off by Cart Value Threshold (< threshold vs >= threshold shipping-barrier test)`
  3. `Sync Live Shopify Catalog to brand/products.json & WhatsApp repurchase rules`
  4. `Stage or Upload a Creative File to Shopify Files CDN`

### `SH-THRESHOLD` *(Shown when Compare Checkout Drop-Off is selected)*
- **Prompt:** Cart value threshold (`BRAND_CURRENCY_CODE`) to test for checkout abandonment?
- **Options:**
  1. `(Recommended) Store Free-Shipping Threshold from brand/brand_tokens.json / .env (FREE_SHIPPING_THRESHOLD)`
  2. `Custom threshold value`
