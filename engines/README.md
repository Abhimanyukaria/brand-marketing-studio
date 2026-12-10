# Generic Studio Render Engines (`engines/`)

All image, video, and cutout engines are **brand-neutral** and run exclusively inside the project Docker container (`brand-studio-devcontainer:latest`). They read colours, fonts, and contact details from `brand/brand_tokens.json`, product metadata from `brand/products.json`, local asset paths from `brand/sku_assets.json`, and on-image copy from a `--copy` JSON file ([example](examples/creative_copy.example.json)).

## Engine CLI Reference

| Script | Purpose | Required Args | Optional Args |
|---|---|---|---|
| `engines/assets/build_sku_assets.py` | Scan `brand/assets/products/` and update `brand/sku_assets.json` | — | `--threshold 0.58` |
| `engines/assets/make_cutout.py` | Remove light background from a studio photo to create `*_cutout.png` | `--sku` | `--src`, `--out-name`, `--thresh 38`, `--bottom-cut 0.0` |
| `engines/image/render_designs.py` | Render 1–3 centered designs (Hero Badges, Mistake Comparison, 3-Step Ritual) | `--sku`, `--copy`, `--out` | `--aspect 4:5\|1:1\|9:16\|1.91:1`, `--palette`, `--designs 1,2,3` |
| `engines/image/hybrid_composite.py` | Way 1 Hybrid: composite real bottle, seal & callouts onto an AI scene | `--sku`, `--bg`, `--copy`, `--out` | `--aspect 4:5\|1:1\|9:16\|1.91:1`, `--palette` |
| `engines/image/ai_conditioning_prep.py` | Generate Way 3 wireframe or Way 4 reference anchor PNG | `--sku`, `--way 3\|4`, `--copy`, `--out` | `--aspect`, `--palette` |
| `engines/video/reel_simple.py` | Render Option 1 (8s simple motion MP4 inside IG safe zones) | `--sku`, `--copy`, `--out` | `--aspect 9:16\|4:5\|1:1\|16:9`, `--palette` |
| `engines/video/reel_trend_reversal.py` | Render Option 2 (8s mistake-hook + 3-step ritual MP4) | `--sku`, `--copy`, `--out` | `--aspect`, `--palette`, `--trend` |

## Standard Docker Invocation

```powershell
docker run --rm -v "$PWD:/workspace" -w /workspace brand-studio-devcontainer:latest `
  python engines/image/render_designs.py --sku <handle> --aspect 4:5 `
  --copy outputs/<campaign>/creative_copy.json --out outputs/<campaign>
```
