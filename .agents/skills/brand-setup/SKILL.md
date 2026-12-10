---
name: brand-setup
description: Onboard a new company or brand using the 6-Pillar Brand Discovery & Synthesis Wizard (images, videos, Instagram, website, fonts, existing or auto-synthesized design system, reviews/ratings for pain & win points, marketing strengths/weaknesses from Meta/Shopify .env APIs, and brand voice/language/symbols), configure a new laptop, or ingest assets dropped into brand/inputs/.
---

# Brand Setup & 6-Pillar Onboarding (`brand-setup`)

Use this skill when onboarding a **new company/brand**, setting up a **new workstation**, or ingesting new assets dropped into `brand/inputs/`.

> **ZERO-SECRET RULE (CRITICAL):** NEVER ask the user to paste API keys, access tokens, or secrets into chat, and NEVER read or print `.env`. Always instruct the user to copy `.env.example` to `.env` and enter their optional keys directly in `.env`.

---

## Mode 1 — New Brand Onboarding (6-Pillar Discovery & Synthesis Wizard)

Follow [`brand/questionnaire/BRAND_ONBOARDING_INTAKE.md`](../../../brand/questionnaire/BRAND_ONBOARDING_INTAKE.md). Collect whatever the user already has across all **6 pillars** (nothing blocks them — synthesize clean defaults for anything missing):

### Pillar 1 — Visual Assets (Images & Videos)
- Ask the user to drop their **logo** (`brand/assets/logo/logo_main.png`), **product photos / packaging proofs** (`brand/inputs/graphic_designer/`), and any **raw B-roll / reference Reels / audio** (`brand/inputs/video_editor/`).
- Run `engines/assets/make_cutout.py` and `engines/assets/build_sku_assets.py` inside Docker to build transparent cutouts and populate `brand/sku_assets.json`.
- If reference Reels were dropped, run `scripts/competitor_spy.py --reel-video <clip.mp4>` to extract beat sheets and pacing.

### Pillar 2 — Digital Presence (Instagram, Website & Catalog)
- Ask for their **website URL**, **Instagram handle / URL**, optional Facebook/YouTube links, and hero SKUs (or price sheet in `brand/inputs/paid_ads/sku_price_sheets/`).
- Inspect the live website/IG visually (or run `scripts/storefront_cro_check.py --url <site>` in Docker) to capture positioning and mobile storefront baselines.
- If Shopify is configured in `.env`, run `shopify-store` (`scripts/shopify_connector.py --action sync-catalog`) to populate `brand/products.json` automatically.

### Pillar 3 — Fonts & Brand Design System *(Use Existing OR Synthesize One!)*
- Ask if they have custom **fonts (`.ttf/.otf`)**, a **Brand Book / Figma / Canva kit / hex codes**, or 3–5 favorite past designs (`brand/inputs/graphic_designer/reference_designs/`).
- **If NO design system exists yet:** Synthesize a complete, cohesive brand design system directly from their logo, packaging photos, product images, and website!
  - Extract dominant dark/light backdrop colors, packaging accent tones, and accessible contrast pairs into `brand/brand_tokens.json` (`primary_dark`, `warm_sand`, `brand_teal` palettes).
  - Pair display serif + clean sans typography (`brand/assets/fonts/`).
  - Write `brand/DESIGN.md` (including the **10-Lever Design Playbook**) using anti-slop craft principles (`hallmark`) and present it for 1-click user confirmation.

### Pillar 4 — Customer Reviews & Ratings (Pain Points + Win Points)
- Ask the user to drop customer reviews, ratings, testimonials, or support feedback exports (`.txt`, `.md`, `.csv`, or screenshots) into `brand/inputs/social_and_copy/customer_reviews/` (or share review links / connect Meta IG in `.env`).
- Run `python scripts/harvest_voc.py` inside Docker to deduplicate quotes into `brand/reviews.md` and synthesize **Win Points** (why customers buy & love the product) vs. **Pain Points** (objections, doubts, friction) inside `brand/AUDIENCE.md`.

### Pillar 5 — Required & Optional Connectors + Marketing/Store Data (Configure Locally in `.env`)
- **Explicitly ask the user which connectors they plan to use**, then point them to [`.env.example`](../../../.env.example) and tell them the exact variable names to fill into their own local `.env` file (**NEVER ask them to paste API keys in chat** — have them edit `.env` directly and reply `"done"`):
  - **Meta Ads & IG/FB Insights / Publishing:** `META_ACCESS_TOKEN`, `META_APP_ID`, `META_APP_SECRET`, `META_AD_ACCOUNT_ID`, `FB_PAGE_ID`, `IG_USER_ID`, `META_PIXEL_ID` *(see `docs/META_SETUP_GUIDE.md`)*
  - **Shopify Storefront & Orders:** `SHOPIFY_STORE_DOMAIN` + `SHOPIFY_ADMIN_TOKEN` *(or `SHOPIFY_CLIENT_ID` / `SHOPIFY_CLIENT_SECRET`; see `docs/SHOPIFY_GUIDE.md`)*
  - **Trend & Competitor Research (Apify):** `APIFY_TOKEN`, `AD_LIBRARY_COUNTRY`
  - **WhatsApp Cloud API (Optional Retention):** `WHATSAPP_CLOUD_TOKEN`, `WHATSAPP_PHONE_NUMBER_ID`, `WHATSAPP_BUSINESS_ACCOUNT_ID`
  - **MCP Connectors (Optional):** Canva, Figma, Google Drive *(see `docs/MCP_AND_CONNECTORS.md`)*
- Once the user says they have saved `.env` (or prefers to start offline with CSV exports in `brand/inputs/paid_ads/`), check boolean `.env` readiness via `scripts/red_flag_watch.py --mode check` (never reads or prints secret values).
- If Meta/Shopify connectors are ready, run read-only `campaign-analytics` and `shopify-store` audits inside Docker and summarize **Marketing Strengths & Weaknesses** into `ops/goals.md` and `brand/WEBSITE_AUDIT.md`.

### Pillar 6 — Brand Voice, Language, Signature Symbols & Rules
- Ask about:
  - **Voice & personality** (warm, founder-led, clinical, playful, luxury, etc.) + 3–5 favorite past captions/messages in `brand/inputs/social_and_copy/past_captions/`
  - **Language / script / dialect** (e.g., English, Hinglish, Spanglish, regional greetings or idioms)
  - **Signature symbols & motifs** (circular seal, trademark `™`/`®`, recurring icon/crest, tagline, emoji rules)
  - **Compliance & hard vetoes** (regional ad-standards like FTC/ASCI/ASA → `brand/COMPLIANCE.md`; banned words/claims → `brand/memory/human_directives.md`)
- Update `brand/VOICE.md`, `brand/COMPLIANCE.md`, `brand/memory/human_directives.md`, and run `scripts/onboard_brand.py` inside Docker.

---

## Mode 2 — Ingest Dropped Files (`brand/inputs/`)
When a designer, video editor, social manager, or founder drops files into `brand/inputs/` and describes what they want in plain English:
1. Scan `brand/inputs/` for new files.
2. Copy fonts → `brand/assets/fonts/`, packaging → `brand/assets/packaging_hd/`, cutouts/photos → `brand/assets/products/<sku>/` (running `engines/assets/make_cutout.py` in Docker if needed), reviews → run `scripts/harvest_voc.py`.
3. Rebuild `ops/hq.html` (`scripts/build_hq.py`) and report exact files updated.

---

## Mode 3 — New Workstation Setup
Verify Docker (`docker --version`), guide the user to build `brand-studio-devcontainer:latest`, copy `.env.example` → `.env` locally (never in chat), and for Claude Code run `scripts/sync_agent_skills.ps1` (Windows) or `./scripts/sync_agent_skills.sh` (macOS/Linux).
