"""Load brand tokens, colour palettes, SKU catalog metadata, and local product assets."""

import json
import os
from typing import Any, Dict, List, Optional, Tuple


BRAND_DIR = "brand"
TOKENS_PATH = os.path.join(BRAND_DIR, "brand_tokens.json")
PRODUCTS_PATH = os.path.join(BRAND_DIR, "products.json")
SKU_ASSETS_PATH = os.path.join(BRAND_DIR, "sku_assets.json")


def hex_to_rgba(hex_color: str, alpha: int = 255) -> Tuple[int, int, int, int]:
    """Convert #RRGGBB or #RRGGBBAA hex string to an RGBA tuple."""
    h = hex_color.strip().lstrip("#")
    if len(h) == 6:
        return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)
    if len(h) == 8:
        return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), int(h[6:8], 16))
    raise ValueError(f"Invalid hex colour: {hex_color}")


def load_tokens(path: str = TOKENS_PATH) -> Dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


PALETTE_ALIASES = {
    "forest_gold": "primary_dark",
    "sand_kraft": "warm_sand",
    "herbal_teal": "brand_teal",
}


def load_palette(name: Optional[str] = None, tokens: Optional[Dict[str, Any]] = None) -> Dict[str, Tuple[int, int, int, int]]:
    """Return RGBA colour dictionary for a named palette in brand_tokens.json."""
    tok = tokens or load_tokens()
    palettes = tok.get("palettes", {})
    if not palettes:
        raise KeyError("No 'palettes' section found in brand_tokens.json")
    key = name or next(iter(palettes.keys()))
    if key not in palettes and key in PALETTE_ALIASES and PALETTE_ALIASES[key] in palettes:
        key = PALETTE_ALIASES[key]
    if key not in palettes:
        raise KeyError(f"Palette '{key}' not found. Available: {list(palettes.keys())}")
    raw = palettes[key]
    out: Dict[str, Tuple[int, int, int, int]] = {}
    for k, v in raw.items():
        if isinstance(v, str) and v.startswith("#"):
            alpha = 242 if k == "card" else (245 if k == "danger_card" else 255)
            out[k] = hex_to_rgba(v, alpha=alpha)
    return out


def _clean_domain(website: str) -> str:
    return website.replace("https://", "").replace("http://", "").rstrip("/")


def load_brand_meta(tokens: Optional[Dict[str, Any]] = None) -> Dict[str, str]:
    tok = tokens or load_tokens()
    website = tok.get("website", "")
    return {
        "brand_name": tok.get("brand_name", ""),
        "tagline": tok.get("tagline", ""),
        "website": website,
        "domain": _clean_domain(website),
        "phone": tok.get("phone_whatsapp", ""),
        "logo_main": tok.get("assets", {}).get("logo_main", "brand/assets/logo/logo_main.png"),
    }


def load_sku(sku_handle: str) -> Dict[str, Any]:
    """Load product metadata from products.json and asset paths from sku_assets.json."""
    with open(PRODUCTS_PATH, "r", encoding="utf-8") as f:
        prods = json.load(f).get("products", [])

    product = next((p for p in prods if p.get("handle") == sku_handle), None)
    if not product:
        # Fallback: match by slugified title or partial handle
        norm = sku_handle.lower().strip()
        product = next((p for p in prods if norm in p.get("handle", "").lower()), None)
    if not product:
        available = [p.get("handle") for p in prods]
        raise KeyError(f"SKU '{sku_handle}' not found in {PRODUCTS_PATH}. Available: {available}")

    assets_map: Dict[str, Any] = {}
    if os.path.exists(SKU_ASSETS_PATH):
        with open(SKU_ASSETS_PATH, "r", encoding="utf-8") as f:
            assets_map = json.load(f).get("skus", {})

    handle = product["handle"]
    asset_info = assets_map.get(handle, {})
    return {
        "handle": handle,
        "title": product.get("title", handle),
        "product_type": product.get("product_type", ""),
        "product_url": product.get("product_url", ""),
        "description": product.get("description", ""),
        "variants": product.get("variants", []),
        "asset_dir": asset_info.get("asset_dir", ""),
        "cutout": asset_info.get("cutout", ""),
        "studio_photos": asset_info.get("studio_photos", []),
        "badges": asset_info.get("badges", []),
    }


def resolve_hero_and_bgs(sku_info: Dict[str, Any]) -> Tuple[str, str, str]:
    """Return (cutout_path, studio_bg_path, flatlay_bg_path) with sensible fallbacks."""
    cutout = sku_info.get("cutout") or ""
    photos: List[str] = sku_info.get("studio_photos") or []
    if not cutout and photos:
        cutout = photos[0]
    if not cutout:
        raise FileNotFoundError(
            f"No cutout or studio photo found for SKU '{sku_info['handle']}'. "
            "Run engines/assets/make_cutout.py first."
        )
    studio_bg = photos[0] if photos else cutout
    flatlay_bg = photos[1] if len(photos) > 1 else studio_bg
    return cutout, studio_bg, flatlay_bg
