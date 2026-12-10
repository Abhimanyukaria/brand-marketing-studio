"""Create a transparent PNG cutout from a white/light-background studio product photo."""

import argparse
import os
import sys
from PIL import Image, ImageFilter

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from engines.common.brand import load_sku


def remove_light_bg(img: Image.Image, thresh: int = 38, bottom_cut_ratio: float = 0.0) -> Image.Image:
    rgba = img.convert("RGBA")
    w, h = rgba.size
    px = rgba.load()
    bottom_y = int(h * (1.0 - bottom_cut_ratio)) if bottom_cut_ratio > 0 else h

    bg_mask = [[False] * w for _ in range(h)]
    visited = [[False] * w for _ in range(h)]
    stack = []
    for x in range(w):
        stack.append((0, x))
        stack.append((h - 1, x))
    for y in range(h):
        stack.append((y, 0))
        stack.append((y, w - 1))

    thresh_sq = thresh * thresh
    while stack:
        cy, cx = stack.pop()
        if visited[cy][cx]:
            continue
        visited[cy][cx] = True
        r, g, b, _ = px[cx, cy]
        dist_sq = (255 - r) ** 2 + (255 - g) ** 2 + (255 - b) ** 2
        if dist_sq < thresh_sq:
            bg_mask[cy][cx] = True
            if cy > 0 and not visited[cy - 1][cx]:
                stack.append((cy - 1, cx))
            if cy < h - 1 and not visited[cy + 1][cx]:
                stack.append((cy + 1, cx))
            if cx > 0 and not visited[cy][cx - 1]:
                stack.append((cy, cx - 1))
            if cx < w - 1 and not visited[cy][cx + 1]:
                stack.append((cy, cx + 1))

    alpha_img = Image.new("L", (w, h), 255)
    apx = alpha_img.load()
    for y in range(h):
        for x in range(w):
            if y >= bottom_y or bg_mask[y][x]:
                apx[x, y] = 0

    alpha_smooth = alpha_img.filter(ImageFilter.GaussianBlur(radius=0.8))
    spx = alpha_smooth.load()
    for y in range(h):
        for x in range(w):
            a = 0 if (y >= bottom_y or bg_mask[y][x]) else spx[x, y]
            cr, cg, cb, _ = px[x, y]
            px[x, y] = (cr, cg, cb, a)

    bbox = rgba.getbbox()
    return rgba.crop(bbox) if bbox else rgba


def main() -> None:
    parser = argparse.ArgumentParser(description="Create a transparent PNG cutout for a SKU.")
    parser.add_argument("--sku", required=True, help="SKU handle from brand/products.json")
    parser.add_argument("--src", default="", help="Optional source image path (defaults to first studio photo)")
    parser.add_argument("--out-name", default="", help="Optional output filename inside SKU asset_dir")
    parser.add_argument("--thresh", type=int, default=38, help="White background distance threshold")
    parser.add_argument("--bottom-cut", type=float, default=0.0, help="Optional fraction of bottom shadow to crop (0.0-0.3)")
    args = parser.parse_args()

    sku = load_sku(args.sku)
    src_path = args.src or (sku["studio_photos"][0] if sku["studio_photos"] else "")
    if not src_path or not os.path.exists(src_path):
        raise FileNotFoundError(f"Source photo not found for SKU '{args.sku}': {src_path}")

    out_dir = sku["asset_dir"] or os.path.join("brand", "assets", "products", sku["handle"])
    os.makedirs(out_dir, exist_ok=True)
    out_name = args.out_name or f"{sku['handle'].replace('-', '_')}_cutout.png"
    out_path = os.path.join(out_dir, out_name)

    img = Image.open(src_path)
    out = remove_light_bg(img, thresh=args.thresh, bottom_cut_ratio=args.bottom_cut)
    out.save(out_path, "PNG")
    print(f"Saved cutout ({out.size[0]}x{out.size[1]}) -> {out_path}")


if __name__ == "__main__":
    main()
