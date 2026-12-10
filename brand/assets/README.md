# Brand Visual Assets (`brand/assets/`)

Place your verified brand assets here so Docker image and video engines composite your real products and logo instead of generating placeholders.

## Folder Map

| Folder | What Goes Here |
|---|---|
| `logo/` | Transparent PNG logo (`logo_main.png`) and icon (`favicon.png`) |
| `fonts/` | Offline TrueType/OpenType fonts (`PlayfairDisplay-Bold.ttf`, `Poppins-Bold.ttf`, `Poppins-SemiBold.ttf`, `Poppins-Regular.ttf`) |
| `packaging_hd/` | High-resolution label and box proofs (`.jpg`, `.png`, `.pdf`) inspected by agents before generating creatives |
| `products/<sku>/` | Studio photos (`studio_main.jpg`) and transparent RGBA cutouts (`*_cutout.png`) per SKU handle |
| `creatives/` | Previously approved brand creatives used as visual references |
| `contact_sheets/` | Optional multi-image reference grids |

After adding photos under `brand/assets/products/<sku>/`, run:
```bash
docker run --rm -v "$PWD:/workspace" -w /workspace brand-studio-devcontainer:latest \
  python engines/assets/make_cutout.py --sku <sku-handle>
docker run --rm -v "$PWD:/workspace" -w /workspace brand-studio-devcontainer:latest \
  python engines/assets/build_sku_assets.py
```
