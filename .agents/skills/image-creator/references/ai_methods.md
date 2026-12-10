# Advanced AI Image Conditioning Methods (Ways 1–4)

Use **Way 1 (Hybrid)** by default. Only explain or switch to Ways 2–4 when the user selects them in Customize Mode or asks for context.

## Way 1 — Hybrid Engine (Default)
1. Call `image-generator` to generate **only the background studio scene** (lighting, pedestal, natural props, clean center negative space, zero text, zero bottles).
2. Run `engines/image/hybrid_composite.py` inside Docker to overlay the pixel-exact product cutout, brand seal, circular ingredient badges, and centered vector typography.

## Way 2 — JSON Spatial Bounding-Box Schema
When calling `image-generator` directly, never use a loose paragraph prompt. Pass:
- **3 Reference Images:** `[Ref 1: Product Cutout PNG]`, `[Ref 2: Official Brand Seal]`, `[Ref 3: Code-Rendered Layout Blueprint PNG]`.
- **Normalized `0–1000` `[ymin, xmin, ymax, xmax]` spatial schema** locking `brand_seal`, `headline_stack`, `hero_product_bottle`, `left_ingredient_callouts`, `right_ingredient_callouts`, and `footer_cta_pill`, reading `background_hex` and `border_hex` from `brand/brand_tokens.json`.

## Way 3 — Wireframe Blueprint Conditioning
1. Run `engines/image/ai_conditioning_prep.py --sku <handle> --way 3 --copy <copy.json> --out <dir>` in Docker.
2. Pass the generated `way3_wireframe_blueprint.png` to `image-generator`, instructing it to preserve every bounding box while rendering photorealistic studio textures.

## Way 4 — Triple-Reference Asset Locking
1. Run `engines/image/ai_conditioning_prep.py --sku <handle> --way 4 --copy <copy.json> --out <dir>` in Docker.
2. Pass `[Ref 1: Product Cutout]`, `[Ref 2: Official Brand Seal]`, and `[Ref 3: way4_code_reference_anchor.png]` together into `image-generator`.
