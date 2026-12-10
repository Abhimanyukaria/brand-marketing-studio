# Brand Design Language (`brand/DESIGN.md`)

> Brand identity specification for AI agents, designers, and automated Docker renderers.
> Run `scripts/onboard_brand.py` or edit this file + [`brand/brand_tokens.json`](brand_tokens.json) to match your visual system.

---

## 1. Visual Identity Overview

- **Brand Name:** Your Brand (`[Brand Logotype]`)
- **Primary Creative Palette:** Defined in `brand/brand_tokens.json -> palettes` (`primary_dark`, `warm_sand`, `brand_teal`).
- **Storefront UI Palette:** Clean high-contrast web colors matching your e-commerce theme.

> [!IMPORTANT]
> **Strict Product Fidelity Rule:** Never substitute generic AI-generated bottles, jars, or altered labels. Always composite the actual transparent product cutouts from `brand/assets/products/<sku>/` and your real brand logo from `brand/assets/logo/logo_main.png`.

---

## 2. Color System & Hex Codes

Customize these tokens in `brand/brand_tokens.json`:

| Role | Default Token | Hex Code | Usage |
|---|---|---|---|
| **Primary Dark Backdrop** | `primary_dark` | `#1A3C34` | Hero social carousels, dark lifestyle cards |
| **Card Surface** | `card_surface` | `#234E44` | Translucent benefit callout pills & checklist cards |
| **Brand Accent** | `brand_accent_gold` | `#D4AF37` | Borders, circular highlights, premium accents |
| **Warm Studio Backdrop** | `studio_sand_beige` | `#E6D2B5` | Studio pedestal & neutral light backgrounds |
| **Secondary Packaging Tone** | `secondary_packaging_warm` | `#D9C7A7` | Label / outer box accent tone |
| **Dark Seal / Ink** | `logo_seal_dark` | `#12100E` | High-contrast dark ink, logo badges |
| **Crisp White** | `white` | `#FFFFFF` | Headlines, pointer lines, CTA text |

---

## 3. Typography Hierarchy

Drop custom `.ttf` / `.otf` files into `brand/assets/fonts/` (`PlayfairDisplay-Bold.ttf`, `Poppins-Bold.ttf`, `Poppins-SemiBold.ttf`, `Poppins-Regular.ttf`) for offline Docker rendering:

| Context | Font Style | Weight | Usage |
|---|---|---|---|
| **Heritage / Product Display** | High-Contrast Serif (`Playfair Display` / `Cormorant Garamond`) | 600–700 | Product titles & editorial accents |
| **Social Headlines & UI** | Geometric Sans-Serif (`Poppins` / `Montserrat`) | 600–700 | Top hooks, comparison titles, `SHOP TODAY` CTA |
| **Callout Micro-Copy** | `Poppins` | 400–600 | 2–5 word badge titles and benefit bullets |

---

## 4. Logo Usage Guidelines

- **Main Logo File:** [`brand/assets/logo/logo_main.png`](assets/logo/logo_main.png) (transparent PNG)
- **Favicon:** [`brand/assets/logo/favicon.png`](assets/logo/favicon.png)
- **Placement:** Centered cleanly in top headers or closing CTA cards with clear margin around the mark. Never distort aspect ratio or recolor without brand approval.

---

## 5. Product Packaging & Morphology (`brand/assets/packaging_hd/`)

Document each physical container/label here so agents never hallucinate packaging details:

| Category / SKU | Container & Cap | Label / Box Details | Real Asset Path |
|---|---|---|---|
| **Hero Product A** (`hero-product-a`) | `<e.g., 200ml dark amber bottle with matte black cap>` | `<e.g., Wraparound neutral matte label with centered seal>` | `brand/assets/products/hero-product-a/` |
| **Daily Essential B** (`daily-essential-b`) | `<e.g., 250ml tall cylindrical bottle with pump/flip cap>` | `<e.g., Minimal label with botanical corner artwork>` | `brand/assets/products/daily-essential-b/` |

---

## 6. Production Standards (Centering, Dimensions & Safe Zones)

- **Mathematical Centering (`anchor="mm"`):** Never guess `x` coordinates for centered text. Use `anchor="mm"` on `CX = W // 2` (or card center) and align circular ingredient badges on the exact same horizontal center axis as the cards beneath them.
- **Minimal Copy Density:** Maximum **2 to 5 words** per callout pill or bullet point across images and videos.
- **Dimensions & Safe Zones:**
  - **Static Images:** Default **`4:5` (`1080 × 1350 px`)**; supports `1:1` (`1080 × 1080`), `9:16` (`1080 × 1920`), and `1.91:1` (`1200 × 628`).
  - **Videos / Reels:** Default **`9:16` (`1080 × 1920 px`, 24fps MP4)** with **Instagram Reels UI Safe Zone (`y: 185px – 1530px`)**; supports `4:5`, `1:1`, and `16:9` (`1920 × 1080`).
- **3-Design Iteration Standard:**
  1. `design_1_standard.png` — Standard Brand Hero + 4 Feature Badges
  2. `design_2_trend_mistake_hook.png` — Trend Variation A (Mistake vs. Better Way Comparison)
  3. `design_3_trend_ritual_hook.png` — Trend Variation B (3-Step Routine / Ritual)
- **3-Video Option Standard:**
  1. `reel_option_1_simple_animation.mp4` — Simple motion showcase
  2. `reel_option_2_trend_reversal.mp4` — Trend / myth-reversal split
  3. `gemini_video_prompt.md` — Timecoded master prompt
- **Full-Bleed Canva Sync (Optional):** Place `1080×1350` renders at `top: 0, left: 0, width: 1080, height: 1350` after clearing old overlapping template layers.

---

## 7. 10-Lever Design Storytelling Playbook (Used by `creative-pod`)

Every creative brief selects settings across 3 lock tiers so designs stay cohesive yet never feel robotic:

| Tier | Levers | Rule |
|---|---|---|
| **Tier 1 — Locked Brand DNA** | 1. Real Packaging / Cutout Fidelity<br>2. Official Logo & Signature Symbol<br>3. Brand Typography System | **Locked.** Never broken without explicit Owner sign-off. |
| **Tier 2 — Playable Storytelling (`Exploit`)** | 4. Palette Mood (Dark Primary / Warm Light / Storefront)<br>5. Layout Hierarchy (Centered Hero / Editorial Asymmetric / Split Comparison)<br>6. Visual Annotation Style (`•───` pointers, badges, soft fades vs. cards)<br>7. Photographic / Texture Framing | **Freely played** by `ai_creative_strategist` & `graphic_designer` to match the hook. |
| **Tier 3 — Human-Approved `Explore`** | 8. Experimental Theme / Color Departure<br>9. Novel Motion / Video-Effects Grammar<br>10. New Campaign Sub-Identity | Requires explicit **Gate `G1`** opt-in before production. |

---

## 8. Brand Evolution Log (Loop 4 — Graduated Visual Systems)

When a Human-approved `Explore` visual direction outperforms or is explicitly pinned (*"Keep this style for future campaigns"*), graduate it here and into `brand/brand_tokens.json` + `brand/memory/benchmarks.md`:

| Date | Graduated Lever / Theme | Approved From | Tokens / Rules Updated |
|---|---|---|---|
| _YYYY-MM-DD_ | _Example: Warm Editorial Light Theme_ | _`WI-0001` Gate G2 Pinned_ | _`brand_tokens.json -> palettes.warm_sand`_ |
