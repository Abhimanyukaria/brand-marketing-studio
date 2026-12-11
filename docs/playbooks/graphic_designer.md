# 1-Page Playbook: Graphic Designer Hat (`docs/playbooks/graphic_designer.md`)

> **Zero code required.** Never touch Python or JSON. Drop brand visuals in your folder, describe layout tweaks in plain English, and leave surgical `@graphic_designer` comments in Local HQ.

## 1. What You Own
- **Visual Fidelity & Craft:** Real product cutouts, official logo, typography hierarchy, and Gate `G2` visual sign-off.
- **Brand Evolution (Loop 4):** Decide which experimental visual directions stay one-off (`Contextual`) vs. graduate permanently (`Pinned`) into [`brand/DESIGN.md`](../../brand/DESIGN.md) and [`brand/memory/benchmarks.md`](../../brand/memory/benchmarks.md).

## 2. Your Zero-Code Drop Folders (`brand/inputs/graphic_designer/`)
| Folder | Drop Here | What Happens Automatically |
|---|---|---|
| `new_packaging/` | High-res label/box proofs (`.jpg`, `.png`, `.pdf`) | Updates packaging fidelity specs in `brand/DESIGN.md` |
| `new_cutouts_or_photos/` | Studio bottle/product shots or transparent PNGs | Creates clean cutouts (`make_cutout.py`) and indexes `brand/sku_assets.json` |
| `new_fonts/` | Custom `.ttf` / `.otf` font files | Installs fonts into `brand/assets/fonts/` for Docker renders |
| `reference_designs/` | Layout screenshots, moodboards, or favorite past posts | Guides spacing, editorial craft, and hierarchy in `creative-pod` |

## 3. Plain-English Prompts You Can Type
- *"I dropped new product photos and a serif font in `brand/inputs/graphic_designer/` — ingest them into the brand."*
- *"Create 4:5 Instagram images for Hero Product A using our warm light palette."*
- *"Slide 2: enlarge the product cutout by 15%, remove the heavy box border, and use subtle pointer lines instead."*
- *"Pin this light editorial style permanently to `brand/DESIGN.md` and `benchmarks.md`."*

## 4. Surgical `v1 → v2` Feedback (`http://localhost:8765`)
In **Tab 1 — Inbox & Iterations**, select **Iterate**, route to **`@Graphic Designer`**, add your slide pin (e.g., `Slide 2`), and comment. Only the designer step re-runs `v2` and generates a side-by-side `v1_vs_v2_diff.png` — already-approved copy and video stay untouched!
