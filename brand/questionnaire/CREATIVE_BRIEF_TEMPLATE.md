# Creative Brief Template (`CREATIVE_BRIEF_TEMPLATE.md`)

> Used **only in Customize Mode** to capture custom inputs that make creatives, captions, and ads sharper.
> Any blank field falls back to the brand defaults in `brand/brand_tokens.json`, `brand/VOICE.md`, and `brand/products.json`.
> When completed, the skill saves this run's brief to `outputs/<YYYY-MM-DD>_<sku>/brief.md`.

---

## Prompts to Ask the User (Single Free-Text / Structured Input)

Ask the user to fill in whichever fields they care about (skipping any is fine):

1. **Offer / Price Hook:** *(e.g. "Free shipping on prepaid orders", "10% off with WELCOME10", or leave blank)*
2. **Occasion / Season:** *(e.g. Summer, Holiday gifting, Back to school, Daily routine)*
3. **Target Buyer:** *(e.g. "Busy parents", "Professionals 25–45 looking for lightweight daily care")*
4. **One Message That MUST Appear:** *(exact claim, ingredient, or angle to highlight)*
5. **Words or Claims to AVOID:** *(passed directly to `humanizer` audit as extra blocklist items)*
6. **Reference Link or File:** *(optional Instagram Reel URL, Canva link, or file in `brand/inputs/`)*
7. **Language Mix:** `English` / `<Your local or bilingual language mix>`

---

## Saved Output Format (`outputs/<YYYY-MM-DD>_<sku>/brief.md`)

```markdown
# Creative Brief — <Product Title> (<YYYY-MM-DD>)

- **SKU Handle:** `<sku_handle>`
- **Goal:** `<Q-GOAL>`
- **Offer / Price Hook:** `<answer or "Brand default">`
- **Occasion / Season:** `<answer or "Evergreen">`
- **Target Buyer:** `<answer or "From brand/AUDIENCE.md">`
- **Must-Include Message:** `<answer or "None">`
- **Avoid Words / Claims:** `<answer or "None beyond brand/COMPLIANCE.md">`
- **Reference:** `<URL or path or "None">`
- **Language Mix:** `<English | Local Language Mix>`
```
