# Storefront UX & Conversion Audit Checklist (`brand/WEBSITE_AUDIT.md`)

> Template audit checklist. Run `python scripts/shopify_connector.py --action full-audit` inside Docker to generate a live store diagnostic report in `outputs/shopify_store_audit.md`, then log prioritized fixes here.

---

## 1. Pre-Ads Storefront Readiness Gate

Before spending on paid acquisition, verify all items below:

| # | Audit Area | What to Check | Status | Fix Owner |
|---|---|---|---|---|
| **1** | **Compare-At Pricing (`MRP > Sell`)** | Ensure no variant has `compare_at_price < selling_price` (`pricing_bugs_count == 0` in `brand/products.json`). | `[ ]` Pending check | Store Admin |
| **2** | **Duplicate Listings** | Merge standalone size/pack listings (e.g., `Product 500ml`) into unified variants so reviews and SEO stay consolidated. | `[ ]` Pending check | Store Admin |
| **3** | **Shipping Fee Surprise** | Verify cart free-shipping threshold aligns with ad promises and test checkout below vs. above threshold (`--action compare-dropoff`). | `[ ]` Pending check | Store Admin |
| **4** | **Tax Display Clarity** | Check whether taxes are included in listed prices (`taxes_included`) so checkout totals don't spike unexpectedly. | `[ ]` Pending check | Store Admin |
| **5** | **Mobile Sticky Add-to-Cart** | Confirm product pages on mobile (`~390px`) keep price and Add-to-Cart accessible while reading ingredients/FAQs. | `[ ]` Pending check | Theme / Dev |
| **6** | **Express Checkout & Local Payments** | Enable frictionless one-tap wallets/express checkout methods preferred by your target market. | `[ ]` Pending check | Store Admin |
| **7** | **Pixel / CAPI & UTM Tracking** | Verify Meta Pixel / GA4 events (`ViewContent`, `AddToCart`, `InitiateCheckout`, `Purchase`) and `?utm_content={{ad.id}}` tracking. | `[ ]` Pending check | Analytics |
| **8** | **Clean Asset Filenames & Alt Text** | Rename generic upload filenames (`IMG_1234.jpg`) to descriptive product slugs for SEO. | `[ ]` Pending check | Marketing |
