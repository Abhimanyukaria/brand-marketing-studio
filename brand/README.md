# Brand Knowledge Base & Design System (`brand/`)

This directory holds your brand's local design tokens, guidelines, product catalog, compliance rules, and media assets. Once populated, every creative, caption, video, and ad workflow runs locally without needing external drives.

---

## Directory Structure

```text
brand/
├── DESIGN.md                       # Visual identity: palette hex codes, typography, layout & packaging specs
├── VOICE.md                        # Brand persona, tone, vocabulary, channel formats & hashtags
├── AUDIENCE.md                     # Buyer personas, demographics, geographies & seasonal hooks
├── COMPLIANCE.md                   # Universal & optional regional advertising-standards rules
├── WEBSITE_AUDIT.md                # Storefront UX & pricing/funnel checklist template
├── NEXT_SESSION_REMINDERS.md       # Pending brand inputs & launch checklist
├── products.json                   # Structured SKU catalog (synced from Shopify or edited directly)
├── products.md                     # Human-readable product catalog summary
├── sku_assets.json                 # Maps SKU handles to cutout & studio photo paths
├── reviews.md                      # Grounded customer reviews & verbatim buyer objections
├── brand_tokens.json               # Machine-readable colors, palettes, typography & dimensions
├── canva.json                      # Optional Canva folder & uploaded asset IDs
├── whatsapp_repurchase_rules.json  # Per-SKU repurchase reminder intervals
├── questionnaire/                  # Central intake QUESTION_BANK.md & CREATIVE_BRIEF_TEMPLATE.md
├── inputs/                         # Zero-code drop-in folders for creative teams
└── assets/
    ├── logo/                       # logo_main.png & favicon.png
    ├── fonts/                      # Offline .ttf / .otf font files
    ├── packaging_hd/               # High-res packaging proofs
    ├── products/<sku>/             # Studio product photos + transparent *_cutout.png
    └── creatives/                  # Reference finished creatives
```

---

## Quick Start for a New Brand

1. Run `scripts/onboard_brand.py` inside Docker to initialize colors and metadata.
2. Add `brand/assets/logo/logo_main.png` and product photos under `brand/assets/products/<sku>/`.
3. Update `brand/products.json` (or sync from Shopify via `scripts/shopify_connector.py --action sync-catalog`).
4. Customize `VOICE.md`, `AUDIENCE.md`, `DESIGN.md`, and `COMPLIANCE.md`.
