#!/usr/bin/env python3
"""Brand Bootstrapper & 6-Pillar Readiness Checker (`scripts/onboard_brand.py`).

Scaffolds a new company's `brand/`, `brand/memory/`, `brand/inputs/`, and `ops/`
workspace inside Docker. Also provides `--status` (6-pillar onboarding readiness)
and `--interactive` Q&A mode. Never asks for or prints API keys — users configure
optional credentials locally by copying `.env.example` to `.env`.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict

ROOT = Path(__file__).resolve().parent.parent


def _check_env_booleans() -> Dict[str, bool]:
    """Check whether optional API keys are populated in .env (boolean only, never reads/prints values)."""
    env_path = ROOT / ".env"
    present: Dict[str, bool] = {}
    if env_path.exists():
        for raw in env_path.read_text(encoding="utf-8", errors="ignore").splitlines():
            s = raw.strip()
            if s and not s.startswith("#") and "=" in s:
                k, v = s.split("=", 1)
                val = v.strip().strip('"').strip("'")
                present[k.strip()] = bool(val) and not val.startswith(("your_", "apify_api_YOUR")) and val != "act_"
    return {
        "meta_api": bool(present.get("META_ACCESS_TOKEN") or os.environ.get("META_ACCESS_TOKEN")),
        "shopify_api": bool(
            present.get("SHOPIFY_ADMIN_TOKEN")
            or present.get("SHOPIFY_CLIENT_ID")
            or os.environ.get("SHOPIFY_ADMIN_TOKEN")
            or os.environ.get("SHOPIFY_CLIENT_ID")
        ),
        "apify_api": bool(present.get("APIFY_TOKEN") or os.environ.get("APIFY_TOKEN")),
        "whatsapp_api": bool(present.get("WHATSAPP_CLOUD_TOKEN") or os.environ.get("WHATSAPP_CLOUD_TOKEN")),
    }


def compute_onboarding_status() -> Dict[str, Any]:
    tokens_path = ROOT / "brand" / "brand_tokens.json"
    tokens: Dict[str, Any] = {}
    if tokens_path.exists():
        try:
            tokens = json.loads(tokens_path.read_text(encoding="utf-8"))
        except Exception:
            pass

    brand_name = tokens.get("brand_name", "Your Brand")
    website = tokens.get("website", "https://example-brand.com")
    is_configured = (
        brand_name not in ("", "Your Brand", "Acme Care")
        and "example-brand.com" not in website
    )

    logo_ok = (ROOT / "brand" / "assets" / "logo" / "logo_main.png").exists()
    product_files = [
        p for p in (ROOT / "brand" / "assets" / "products").rglob("*")
        if p.is_file() and p.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}
    ] if (ROOT / "brand" / "assets" / "products").exists() else []
    video_inputs = [
        p for p in (ROOT / "brand" / "inputs" / "video_editor").rglob("*")
        if p.is_file() and p.suffix.lower() in {".mp4", ".mov", ".mp3", ".wav"}
    ] if (ROOT / "brand" / "inputs" / "video_editor").exists() else []
    font_files = [
        p for p in (ROOT / "brand" / "assets" / "fonts").rglob("*")
        if p.is_file() and p.suffix.lower() in {".ttf", ".otf"}
    ] if (ROOT / "brand" / "assets" / "fonts").exists() else []
    review_drops = [
        p for p in (ROOT / "brand" / "inputs" / "social_and_copy" / "customer_reviews").rglob("*")
        if p.is_file() and not p.name.startswith(".")
    ] if (ROOT / "brand" / "inputs" / "social_and_copy" / "customer_reviews").exists() else []

    env_bools = _check_env_booleans()

    return {
        "is_configured": is_configured,
        "brand_name": brand_name,
        "website": website,
        "instagram_handle": tokens.get("instagram_handle", "@your_brand"),
        "pillars": {
            "1_visual_assets": {"logo_present": logo_ok, "product_images_count": len(product_files), "video_audio_inputs_count": len(video_inputs)},
            "2_digital_presence": {"website_configured": "example-brand.com" not in website, "instagram_configured": tokens.get("instagram_handle", "@your_brand") != "@your_brand"},
            "3_fonts_and_design_system": {"custom_fonts_count": len(font_files), "design_md_exists": (ROOT / "brand" / "DESIGN.md").exists()},
            "4_reviews_and_voc": {"review_files_dropped": len(review_drops), "reviews_md_exists": (ROOT / "brand" / "reviews.md").exists()},
            "5_marketing_and_store_apis": env_bools,
            "6_voice_language_symbols": {
                "language": tokens.get("language", "English"),
                "signature_symbol": tokens.get("signature_symbol", ""),
                "voice_md_exists": (ROOT / "brand" / "VOICE.md").exists(),
            },
        },
        "env_setup_note": "Copy .env.example to .env locally to enable Meta/Shopify/Apify/WhatsApp connectors. Never paste API keys in chat.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Bootstrap or check a brand workspace in Brand Marketing Studio.")
    parser.add_argument("--status", action="store_true", help="Print JSON 6-pillar onboarding readiness status and exit")
    parser.add_argument("--interactive", action="store_true", help="Prompt interactively for brand details (never asks for API keys)")
    parser.add_argument("--brand-name", default="Your Brand", help="Brand display name")
    parser.add_argument("--tagline", default="Clean, High-Performance Everyday Essentials", help="Brand tagline")
    parser.add_argument("--website", default="https://example-brand.com", help="Brand website URL")
    parser.add_argument("--instagram", default="@your_brand", help="Brand Instagram handle or URL")
    parser.add_argument("--facebook", default="", help="Brand Facebook page URL")
    parser.add_argument("--youtube", default="", help="Brand YouTube channel URL")
    parser.add_argument("--pinterest", default="", help="Brand Pinterest profile URL")
    parser.add_argument("--linkedin", default="", help="Brand LinkedIn page URL")
    parser.add_argument("--tiktok", default="", help="Brand TikTok profile URL")
    parser.add_argument("--phone", default="+1 555-010-0000", help="WhatsApp / Customer support phone")
    parser.add_argument("--language", default="English", help="Primary brand language/dialect (e.g., English, Hinglish, Bilingual)")
    parser.add_argument("--signature-symbol", default="", help="Signature brand symbol, seal, or motif description")
    parser.add_argument("--primary-color", "--primary-bg", dest="primary_bg", default="#1E242B", help="Primary dark background hex")
    parser.add_argument("--card-bg", default="#2B3440", help="Card surface background hex")
    parser.add_argument("--accent-color", default="#D9A441", help="Accent/border hex")
    parser.add_argument("--secondary-color", "--kraft-color", dest="secondary_color", default="#E8DFD1", help="Packaging/secondary warm hex")
    parser.add_argument("--seal-black", default="#14171A", help="Dark badge/footer hex")
    parser.add_argument("--default-country", default="", help="ISO-2 target market country code (e.g. IN or US)")
    parser.add_argument("--design-style", default="editorial_clean", choices=["editorial_clean", "dark_glow"], help="Default social card visual style")
    parser.add_argument("--currency-symbol", default="$", help="Currency symbol (default: $)")
    parser.add_argument("--currency-code", default="USD", help="ISO 4217 currency code (default: USD)")
    parser.add_argument("--free-shipping-threshold", type=float, default=50.0, help="Free-shipping threshold (default: 50)")
    parser.add_argument("--reset-brand", action="store_true", help="Overwrite brand_tokens.json with new brand settings")
    args = parser.parse_args()

    if args.status:
        print(json.dumps(compute_onboarding_status(), indent=2))
        return 0

    if args.interactive:
        print("=== Brand Marketing Studio — Interactive Brand Bootstrapper ===")
        print("(Note: Optional API keys are NEVER entered here. Copy .env.example -> .env locally.)\n")
        args.brand_name = input(f"Brand Name [{args.brand_name}]: ").strip() or args.brand_name
        args.tagline = input(f"Tagline [{args.tagline}]: ").strip() or args.tagline
        args.website = input(f"Website URL [{args.website}]: ").strip() or args.website
        args.instagram = input(f"Instagram Handle [{args.instagram}]: ").strip() or args.instagram
        args.facebook = input("Facebook Page URL (optional): ").strip() or args.facebook
        args.youtube = input("YouTube Channel URL (optional): ").strip() or args.youtube
        args.pinterest = input("Pinterest Profile URL (optional): ").strip() or args.pinterest
        args.linkedin = input("LinkedIn Page URL (optional): ").strip() or args.linkedin
        args.tiktok = input("TikTok Profile URL (optional): ").strip() or args.tiktok
        args.language = input(f"Primary Language / Dialect [{args.language}]: ").strip() or args.language
        args.signature_symbol = input("Signature Brand Symbol / Seal / Motif (optional): ").strip() or args.signature_symbol
        args.primary_bg = input(f"Primary Dark Color Hex [{args.primary_bg}]: ").strip() or args.primary_bg
        args.accent_color = input(f"Accent Color Hex [{args.accent_color}]: ").strip() or args.accent_color
        args.currency_symbol = input(f"Currency Symbol [{args.currency_symbol}]: ").strip() or args.currency_symbol
        args.currency_code = input(f"Currency Code [{args.currency_code}]: ").strip() or args.currency_code
        args.reset_brand = True

    dirs = [
        "brand/assets/logo",
        "brand/assets/fonts",
        "brand/assets/packaging_hd",
        "brand/assets/products",
        "brand/assets/creatives",
        "brand/memory",
        "brand/inputs/ceo",
        "brand/inputs/strategist/competitor_notes",
        "brand/inputs/graphic_designer/new_packaging",
        "brand/inputs/graphic_designer/new_cutouts_or_photos",
        "brand/inputs/graphic_designer/new_fonts",
        "brand/inputs/graphic_designer/reference_designs",
        "brand/inputs/video_editor/b_roll_clips",
        "brand/inputs/video_editor/reference_reels",
        "brand/inputs/video_editor/audio_tracks",
        "brand/inputs/video_editor/overlays_or_transitions",
        "brand/inputs/social_and_copy/customer_reviews",
        "brand/inputs/social_and_copy/past_captions",
        "brand/inputs/social_and_copy/competitor_screenshots",
        "brand/inputs/paid_ads/sku_price_sheets",
        "brand/inputs/paid_ads/winning_ad_refs",
        "brand/inputs/whatsapp",
        "ops",
        "outputs",
        "outputs/onboarding",
        "scratch/.pip-cache",
    ]
    for d in dirs:
        (ROOT / d).mkdir(parents=True, exist_ok=True)

    tokens_path = ROOT / "brand" / "brand_tokens.json"
    if not tokens_path.exists() or args.reset_brand:
        ig_handle = args.instagram if args.instagram.startswith("@") else (
            "@" + args.instagram.rstrip("/").split("/")[-1] if "instagram.com/" in args.instagram else f"@{args.instagram.lstrip('@')}"
        )
        ig_url = args.instagram if args.instagram.startswith("http") else f"https://www.instagram.com/{ig_handle.lstrip('@')}"
        tokens = {
            "brand_name": args.brand_name,
            "brand_logotype": args.brand_name,
            "tagline": args.tagline,
            "website": args.website,
            "instagram_handle": ig_handle,
            "instagram": ig_url,
            "socials": {
                "website": args.website,
                "storefront": args.website,
                "instagram": ig_url,
                "facebook": args.facebook,
                "youtube": args.youtube,
                "pinterest": args.pinterest,
                "linkedin": args.linkedin,
                "tiktok": args.tiktok,
            },
            "language": args.language,
            "default_country": args.default_country.strip().upper(),
            "design_style": args.design_style,
            "signature_symbol": args.signature_symbol,
            "email": f"hello@{args.website.replace('https://', '').replace('http://', '').strip('/').split('/')[0]}",
            "whatsapp_phone": args.phone,
            "phone_whatsapp": args.phone,
            "currency_symbol": args.currency_symbol,
            "currency_code": args.currency_code,
            "free_shipping_threshold": args.free_shipping_threshold,
            "welcome_coupon": "WELCOME10",
            "colors": {
                "logo_seal_dark": args.seal_black,
                "brand_accent_gold": args.accent_color,
                "secondary_packaging_warm": args.secondary_color,
                "primary_dark": args.primary_bg,
                "card_surface": args.card_bg,
                "studio_sand_beige": args.secondary_color,
                "seal_black": args.seal_black,
                "white": "#FFFFFF",
                "crisp_white": "#FFFFFF",
            },
            "palettes": {
                "primary_dark": {
                    "label": "Deep Brand Primary & Accent",
                    "bg": args.primary_bg,
                    "card": args.card_bg,
                    "accent": args.accent_color,
                    "accent_light": "#F3E5AB",
                    "seal_bg": args.seal_black,
                    "text": "#FFFFFF",
                    "text_muted": "#E2EEE7",
                    "danger": "#BE3732",
                    "danger_card": "#3A1614",
                },
                "warm_sand": {
                    "label": "Warm Studio Sand & Espresso",
                    "bg": args.secondary_color,
                    "card": args.seal_black,
                    "accent": args.accent_color,
                    "accent_light": "#F3E5AB",
                    "seal_bg": args.seal_black,
                    "text": "#FFFFFF",
                    "text_muted": args.secondary_color,
                    "danger": "#BE3732",
                    "danger_card": "#3A1614",
                },
                "editorial_light": {
                    "label": "Clean Studio Ivory & Charcoal",
                    "bg": "#F4F1EA",
                    "card": args.primary_bg,
                    "accent": args.accent_color,
                    "accent_light": "#F5E7C4",
                    "seal_bg": args.seal_black,
                    "text": "#FFFFFF",
                    "text_muted": "#2B3440",
                    "danger": "#BE3732",
                    "danger_card": "#3A1614",
                },
            },
            "typography": {
                "packaging_serif_font": "Cormorant Garamond, Playfair Display, Georgia, serif",
                "heading_font": "Poppins, Montserrat, Helvetica, sans-serif",
                "body_font": "Poppins, sans-serif",
                "heading_serif": "Playfair Display",
                "body_sans": "Poppins",
            },
            "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        }
        tokens_path.write_text(json.dumps(tokens, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"[OK] Wrote {tokens_path}")

    reg_path = ROOT / "outputs" / "outputs_registry.csv"
    if not reg_path.exists():
        headers = [
            "created_at", "sku_id", "product_name", "campaign_folder",
            "asset_type", "option_or_variation", "aspect_ratio", "resolution",
            "engine", "local_file_path", "canva_design_id", "canva_view_url",
            "canva_edit_url", "prompt_or_notes",
        ]
        with reg_path.open("w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow(headers)
        print(f"[OK] Initialized {reg_path}")

    print("\n=== Next Steps (6-Pillar Onboarding) ===")
    print("1. Drop logo in brand/assets/logo/logo_main.png & product photos/videos in brand/inputs/.")
    print("2. Drop customer reviews in brand/inputs/social_and_copy/customer_reviews/ & past captions in past_captions/.")
    print("3. Optional APIs: copy .env.example to .env locally (NEVER paste API keys in chat).")
    print("4. Open in Gemini/Antigravity, Claude Code, or Codex and say 'start' or 'onboard my brand'.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
