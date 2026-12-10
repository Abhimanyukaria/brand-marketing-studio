# Regulatory & Claims Compliance (`brand/COMPLIANCE.md`)

> Universal ad-standards guardrails + **Optional Regional Compliance Packs**.
> Configure your active region(s) in Section 2 and add your own brand-specific forbidden/approved claims in Section 4. `humanizer`, `paid-ads-creative`, and `hook_and_beat_scorer.py` enforce these rules before publishing.

---

## 1. Universal Brand-Safe Rules (Apply Worldwide)

Every ad creative, caption, video script, and product page must follow platform policies (Meta & Google Ads) and general truth-in-advertising standards:

| Violation (Never Use) | Why It Fails | Compliant Alternative |
|---|---|---|
| **"Cures / Treats [disease or condition]"** or **"Guaranteed 100% permanent results"** | Unsubstantiated medical/therapeutic claim; triggers ad rejections and regulatory penalties worldwide. | *"Supports healthy-looking [area]"*, *"Formulated to help reduce [appearance/breakage] with consistent use."* |
| **"100% Chemical-Free"** | Scientifically inaccurate (water and natural extracts are chemical compounds) and flagged by ad regulators. | *"Formulated without sulphates, parabens, silicones, synthetic dyes, or mineral oils."* |
| **Unverified "Clinically Proven / Doctor Recommended"** | Prohibited unless backed by documented, product-specific clinical testing on file. | *"Inspired by traditional recipes"* or *"Tested by [X]+ real customers."* |
| **Deceptive Before/After or Body-Shaming Hooks** | Explicitly banned by Meta Ads Personal Attributes & Health policies. | Show texture pours, ingredient spotlights, or realistic multi-week routine journals. |

---

## 2. Optional Regional Compliance Packs

Uncomment or mark **`[ACTIVE]`** for the markets where you advertise:

### Pack A — United States (FTC & FDA Cosmetics / Supplements) `[OPTIONAL]`
- Distinguish cosmetic claims (*cleanses, beautifies, improves appearance*) from drug claims (*treats, prevents, cures disease*).
- Include mandatory clear & conspicuous `#ad` / `#sponsored` disclosures on influencer or affiliate posts.
- Avoid structure/function drug claims on topical cosmetics (e.g., do not claim topical products cure acne, eczema, or alopecia).

### Pack B — United Kingdom & EU (ASA / CAP Code & EU Regulation 655/2013) `[OPTIONAL]`
- Common criteria for cosmetic claims: legal compliance, truthfulness, evidential support, honesty, fairness, informed decision-making.
- "Free from..." claims cannot disparage legally permitted ingredients.
- Environmental claims ("eco-friendly", "sustainable") must state the specific lifecycle basis.

### Pack C — India (ASCI Guidelines & Drugs & Magic Remedies Act) `[OPTIONAL]`
- Comply with the **ASCI (Advertising Standards Council of India) Code** and **Drugs and Magic Remedies Act**.
- Strictly avoid **fairness / skin whitening** claims; use *"enhances natural skin glow, targets tan & uneven skin tone"*.
- Never claim permanent cure for baldness, alopecia, pigmentation disorders, or medical conditions.

---

## 3. Mandatory Product Disclaimers (Customize per Category)

- **Patch-Test / Sensitivity Notice:**
  > *Perform a 24-hour patch test prior to first use. Discontinue if irritation occurs. Individual results may vary.*
- **Small-Batch / Natural Variation Notice:**
  > *Crafted in small batches with natural ingredients; color, aroma, and texture may vary slightly.*
- **General Wellness Disclaimer:**
  > *Consistent daily routines yield the best results. For persistent medical conditions, consult a qualified specialist.*

---

## 4. Brand-Specific Custom Blocklist & Approved Claims

Add any extra claims your legal/compliance team forbids or approves below:

- **Extra Forbidden Phrases:** `["<add phrase 1>", "<add phrase 2>"]`
- **Approved Hero Claims:**
  - `<e.g., "Free from sulphates, parabens, and mineral oils">`
  - `<e.g., "Lightweight, fast-absorbing daily formula">`
