"""Scan brand/assets/products/ and map every products.json handle to its local assets."""

import argparse
import difflib
import json
import os
import re
from typing import Any, Dict, List


PRODUCTS_PATH = os.path.join("brand", "products.json")
ASSETS_ROOT = os.path.join("brand", "assets", "products")
OUT_PATH = os.path.join("brand", "sku_assets.json")

# Known common typos/aliases in storefront handles vs asset folder names (purely generic normalization)
STOP_TOKENS = {"500", "200", "100", "ml", "gm", "g", "pack", "of", "1", "2", "3"}


def _norm_tokens(s: str) -> List[str]:
    cleaned = re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()
    return [t for t in cleaned.split() if t and t not in STOP_TOKENS]


def _score_match(handle: str, title: str, dir_name: str) -> float:
    h_toks = _norm_tokens(handle)
    t_toks = _norm_tokens(title)
    d_toks = _norm_tokens(dir_name)
    if not d_toks:
        return 0.0
    if "-".join(h_toks) == "-".join(d_toks):
        return 1.0
    h_str = " ".join(h_toks)
    t_str = " ".join(t_toks)
    d_str = " ".join(d_toks)
    r1 = difflib.SequenceMatcher(None, h_str, d_str).ratio()
    r2 = difflib.SequenceMatcher(None, t_str, d_str).ratio()
    # Token overlap bonus
    overlap = len(set(h_toks) & set(d_toks)) / float(max(len(set(h_toks) | set(d_toks)), 1))
    return max(r1, r2) * 0.65 + overlap * 0.35


def _scan_dir(dir_path: str) -> Dict[str, Any]:
    files = sorted(os.listdir(dir_path))
    cutout = ""
    studio_photos: List[str] = []
    badges: List[str] = []
    for fn in files:
        full = os.path.join(dir_path, fn).replace("\\", "/")
        low = fn.lower()
        if not low.endswith((".png", ".jpg", ".jpeg", ".webp")):
            continue
        if "cutout" in low and low.endswith(".png"):
            if not cutout:
                cutout = full
        elif low.startswith("badge_") and low.endswith(".png"):
            badges.append(full)
        else:
            studio_photos.append(full)
    # Prefer studio_* files first in studio_photos
    studio_photos.sort(key=lambda p: (0 if "studio_" in os.path.basename(p).lower() else 1, p))
    return {
        "asset_dir": dir_path.replace("\\", "/"),
        "cutout": cutout,
        "studio_photos": studio_photos,
        "badges": badges,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Build brand/sku_assets.json from products.json and brand/assets/products/")
    parser.add_argument("--threshold", type=float, default=0.58, help="Fuzzy match threshold (0-1)")
    args = parser.parse_args()

    existing_overrides: Dict[str, str] = {}
    if os.path.exists(OUT_PATH):
        with open(OUT_PATH, "r", encoding="utf-8") as f:
            existing_overrides = json.load(f).get("manual_overrides", {})

    with open(PRODUCTS_PATH, "r", encoding="utf-8") as f:
        products = json.load(f).get("products", [])

    asset_dirs = []
    if os.path.isdir(ASSETS_ROOT):
        asset_dirs = sorted(
            d for d in os.listdir(ASSETS_ROOT)
            if os.path.isdir(os.path.join(ASSETS_ROOT, d))
        )

    skus: Dict[str, Any] = {}
    missing_assets: List[str] = []
    missing_cutouts: List[str] = []

    for prod in products:
        handle = prod["handle"]
        title = prod.get("title", handle)
        matched_dir = existing_overrides.get(handle, "")
        if not matched_dir and asset_dirs:
            best_dir, best_score = "", 0.0
            for d in asset_dirs:
                sc = _score_match(handle, title, d)
                if sc > best_score:
                    best_score = sc
                    best_dir = d
            if best_score >= args.threshold:
                matched_dir = best_dir

        if matched_dir and os.path.isdir(os.path.join(ASSETS_ROOT, matched_dir)):
            info = _scan_dir(os.path.join(ASSETS_ROOT, matched_dir))
            skus[handle] = info
            if not info["cutout"]:
                missing_cutouts.append(handle)
        else:
            missing_assets.append(handle)

    payload = {
        "manual_overrides": existing_overrides,
        "skus": skus,
        "missing_assets": missing_assets,
        "missing_cutouts": missing_cutouts,
    }
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)

    print(f"Mapped {len(skus)}/{len(products)} SKUs -> {OUT_PATH}")
    print(f"Missing assets ({len(missing_assets)}): {missing_assets}")
    print(f"Has folder but missing cutout ({len(missing_cutouts)}): {missing_cutouts}")


if __name__ == "__main__":
    main()
