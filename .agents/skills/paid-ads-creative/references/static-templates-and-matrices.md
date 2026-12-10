# Static Ad Templates & 3×2 Creative Testing Matrix Reference

Adapted from [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) (`static-ad-templates.md` & `hook-system.md`), MIT licensed (see `THIRD_PARTY_NOTICES.md`), calibrated via `brand/` files.

---

## 1. Prioritized Static Ad Templates

| Tier | Template Name | Funnel Role | Visual Layout (Using Tokens from `brand/brand_tokens.json`) | Copy Slot Formula |
|---|---|---|---|---|
| **S-Tier** | **1. Founder / Origin Note** | Unicorn Cold-Scaler | Warm neutral or primary dark card from `brand/brand_tokens.json`, top brand logo, plain honest note + small real product cutout at bottom right. | *"Why we refused to take shortcuts with cheap fillers in Hero Product A..."* |
| **A-Tier** | **2. Multi-SKU Routine Grid Static** | Cold-Scaler & AOV Booster | Clean 2×2 or 3-tile grid on your `primary_dark` or `warm_sand` palette showing real cutouts of complementary SKUs (e.g., *Hero Product A + Daily Essential B*). | *"The Complete 2-Step Daily Routine • Free Shipping Over Threshold • Code: WELCOME10"* |
| **B-Tier** | **3. Ingredient Callout Pointer (`•───`)** | High-Converting Mid-Funnel | Real product cutout centered on clean studio pedestal with 4 crisp white pointer lines (`•───`) + circular feature/ingredient badges. | 4 feature names + 2–5 word conversational benefit below each. |
| **B-Tier** | **4. Us vs. Them Comparison** | Consideration / Switcher Converter | Split card: Left side muted danger/grey (*"Typical Formulas"* with `✕`), Right side brand primary card & accent (*"Your Brand"* with real product cutout and `✓`). | 4 factual comparison rows (`✓ Clean Active Base` vs `✕ Harsh Sulphates & Fillers`). |
| **B-Tier** | **5. Problem / Solution Split** | Fast Pain-Point Converter | Top half names the exact customer frustration; bottom half reveals the real product cutout as the practical answer. | Top: *"Tired of heavy, sticky formulas?"* -> Bottom: *"Meet Hero Product A — Fast-Absorbing Care"*. |
| **B-Tier** | **6. Objection FAQ Card** | Retargeting Closer | Styled as a clean Q&A pill box over your primary palette with the real product anchored beside it. | **Q:** *"Is Daily Essential B gentle enough for sensitive routines?"* **A:** *"Yes — formulated without sulphates, parabens, or synthetic dyes."* |

---

## 2. Output Template: 3 Hooks × 2 Visual Angles Matrix

When asked to generate an ad creative matrix for any SKU, output this exact table first, followed by the character-validated copy variations:

```markdown
### 3 Hooks × 2 Visual Angles Testing Matrix — [Product Name]

| Ad ID | Hook Angle & Segment | Visual Angle | Headline / On-Screen Hook | Visual / Scene Spec (Real Asset) | Falsifiable Test Hypothesis |
|---|---|---|---|---|---|
| **Ad 1A** | Hook 1 (Symptom/Pain) | Visual A (Static: Callout Pointer) | ... | Real cutout `brand/assets/products/...` using `brand_tokens.json` palette | Beats control on thumbstop & CTR (+15%) among problem-aware buyers |
| **Ad 1B** | Hook 1 (Symptom/Pain) | Visual B (9:16 Video: 3-Part Hook) | **Visual:** ... **VO:** ... **Caption:** ... | ... | Achieves >28% 3-sec thumbstop and >15% 15-sec hold rate |
| **Ad 2A** | Hook 2 (Ingredient/Us vs Them) | Visual A (Static: Us vs. Them) | ... | ... | Higher lander-to-cart CVR among comparison shoppers |
| **Ad 2B** | Hook 2 (Ingredient/Us vs Them) | Visual B (9:16 Video: Texture Demo) | **Visual:** ... **VO:** ... **Caption:** ... | ... | ... |
| **Ad 3A** | Hook 3 (Founder Note / Bundle Offer) | Visual A (Static: Grid or Founder Note) | ... | ... | Drives AOV above `free_shipping_threshold` |
| **Ad 3B** | Hook 3 (Founder Note / Bundle Offer) | Visual B (9:16 Video: Routine Walkthrough) | **Visual:** ... **VO:** ... **Caption:** ... | ... | ... |
```
