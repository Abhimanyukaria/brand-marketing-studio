"""Create a transparent PNG cutout from a studio product photo with adaptive corner-background sampling."""
from __future__ import annotations

import argparse
import os
import sys
from typing import Tuple
from PIL import Image, ImageFilter

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from engines.common.brand import load_sku


def _sample_corner_bg_rgb(rgba: Image.Image) -> Tuple[int, int, int]:
    """Sample median RGB across the 4 corners so warm ivory/light-grey sweeps cut out cleanly."""
    w, h = rgba.size
    px = rgba.load()
    patch = max(1, min(6, w // 10, h // 10))
    rs, gs, bs = [], [], []
    corner_origins = [
        (0, 0),
        (max(0, w - patch), 0),
        (0, max(0, h - patch)),
        (max(0, w - patch), max(0, h - patch)),
    ]
    for ox, oy in corner_origins:
        for dy in range(patch):
            for dx in range(patch):
                cx = min(w - 1, ox + dx)
                cy = min(h - 1, oy + dy)
                r, g, b, a = px[cx, cy]
                if a > 16:
                    rs.append(r)
                    gs.append(g)
                    bs.append(b)
    if not rs:
        return (255, 255, 255)
    rs.sort()
    gs.sort()
    bs.sort()
    mid = len(rs) // 2
    return (rs[mid], gs[mid], bs[mid])


def remove_light_bg(img: Image.Image, thresh: int = 38, bottom_cut_ratio: float = 0.0) -> Image.Image:
    if bottom_cut_ratio < 0.0 or bottom_cut_ratio > 0.45:
        raise ValueError(f"bottom_cut_ratio must be between 0.0 and 0.45 (got {bottom_cut_ratio}).")
    if thresh < 1 or thresh > 180:
        raise ValueError(f"thresh must be between 1 and 180 (got {thresh}).")

    rgba = img.convert("RGBA")
    w, h = rgba.size
    if w < 2 or h < 2:
        return rgba

    orig_copy = rgba.copy()
    bg_r, bg_g, bg_b = _sample_corner_bg_rgb(rgba)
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
        r, g, b, a = px[cx, cy]
        dist_sq = (bg_r - r) ** 2 + (bg_g - g) ** 2 + (bg_b - b) ** 2
        if a == 0 or dist_sq < thresh_sq:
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
    if not bbox:
        # Guard against high threshold wiping low-contrast product shots completely
        return orig_copy
    return rgba.crop(bbox)


def main() -> None:
    parser = argparse.ArgumentParser(description="Create a transparent PNG cutout for a SKU.")
    parser.add_argument("--sku", required=True, help="SKU handle from brand/products.json")
    parser.add_argument("--src", default="", help="Optional source image path (defaults to first studio photo)")
    parser.add_argument("--out-name", default="", help="Optional output filename inside SKU asset_dir")
    parser.add_argument("--thresh", type=int, default=38, help="Background color distance threshold (1-180)")
    parser.add_argument("--bottom-cut", type=float, default=0.0, help="Optional fraction of bottom shadow to crop (0.0-0.45)")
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
