# Next Session Reminders & Brand Onboarding Checklist (`brand/NEXT_SESSION_REMINDERS.md`)

> Checked automatically at the start of sessions (`studio-start`, `paid-ads-campaign`). Update or clear items as you complete them for your brand.

---

## 0. Pre-Launch Gates (Before Running Paid Ads)

1. **Storefront & Pricing Check (`brand/products.json`):**
   - Run `python scripts/shopify_connector.py --action sync-catalog` (or update `brand/products.json` manually) and confirm `pricing_bugs_count` is `0`.
   - Run `python scripts/shopify_connector.py --action full-audit` to confirm checkout shipping thresholds and taxes behave cleanly.
2. **Environment & Connector Verification:**
   - Copy `.env.example` to `.env` and run `python scripts/meta_verify_and_discover.py` inside Docker if using Meta Ads / IG / FB connectors.

---

## 1. Brand Setup Inputs Still Needed

1. **Logo & Packaging Proofs:**
   - Save transparent brand logo at `brand/assets/logo/logo_main.png`.
   - Save high-resolution packaging labels/proofs in `brand/assets/packaging_hd/` and document container specs in `brand/DESIGN.md`.
2. **Product Photos & Transparent Cutouts:**
   - Add studio photos under `brand/assets/products/<sku>/` and generate transparent cutouts via `engines/assets/make_cutout.py` + `engines/assets/build_sku_assets.py`.
3. **Voice, Reviews & Compliance:**
   - Customize `brand/VOICE.md`, `brand/AUDIENCE.md`, and `brand/COMPLIANCE.md` (select your active regional compliance pack).
   - Add 3–5 past favorite captions in `brand/inputs/social_and_copy/past_captions/` and real customer reviews in `brand/reviews.md`.
