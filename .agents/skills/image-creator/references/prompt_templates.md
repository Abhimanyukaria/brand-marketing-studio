# Creative & Image Generation Prompt Formulas (`prompt_templates.md`)

> [!IMPORTANT]
> **Critical Rule for Product Creatives**: Never ask an AI image generator to invent the product bottle or box from scratch — AI models will hallucinate wrong caps, labels, and logos. Always generate the **background scene only** (no bottles, no text), then composite the real cutout from `brand/sku_assets.json` and the official logo from `brand/brand_tokens.json` via `engines/image/hybrid_composite.py`.

---

## 1. Moody Forest & River Stone Pedestal Background
```text
Atmospheric nature background photography for a hero product placement: mossy river stones and a flat natural stone pedestal resting in shallow, crystal-clear water (matching brand_tokens.json primary dark background). Warm golden morning sunbeams filtering diagonally through a soft forest canopy in the background (shallow bokeh). Empty center space on the front stone pedestal ready for product placement, 8k resolution, photorealistic, no bottles, no text.
```

## 2. Warm Sandstone & Wooden Pedestal Background
```text
Minimalist warm studio product background: two stacked natural teak wood blocks resting on a smooth warm sand-beige surface (matching brand_tokens.json warm background) against a soft beige backdrop with subtle diagonal morning sunlight shadow. Fresh botanical ingredients arranged on the edges. Empty center space on top of the wooden block for product placement, 8k resolution, photorealistic, no text.
```

## 3. Artisanal Flat-Lay Scene
```text
Top-down studio flat-lay background on softly draped off-white pure cotton fabric with a small rustic wooden bowl holding dried botanicals on the side, leaving clean central space for the product box and bar, soft diffused natural daylight, photorealistic, no text.
```

## 4. 5-Slide Social Carousel Structure
- **Slide 1 (Hero Hook):** Punchy 3-word hook + real product on pedestal + `Swipe >>`.
- **Slide 2 (Problem Pointers):** Real product angled with 3 pointer lines (`•───`) calling out relatable struggles.
- **Slide 3 (Ingredient Spotlight):** 4 circular ingredient cutouts with horizontal pointer lines + 4-word benefit below each.
- **Slide 4 (What It Fixes):** Translucent card (using `brand_tokens.json` card colour) with 3 concise checkmarks.
- **Slide 5 (Closing CTA):** Centered brand seal, `SHOP TODAY`, website domain & WhatsApp from `brand_tokens.json`.
