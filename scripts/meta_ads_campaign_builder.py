import os
import re
import csv
import json
import argparse
import requests
from datetime import datetime

from meta_catalog_manager import build_product_set_filter, discover_catalog_id, resolve_sku_group_ids

GRAPH_URL = "https://graph.facebook.com/v21.0"
CAMPAIGNS_CSV = "outputs/meta_campaigns_registry.csv"

# Maps CTWA / RC / VC / LC / PC directly to Official Meta Marketing API Objectives & Optimization Goals
CAMPAIGN_TYPE_MAP = {
    "CTWA": {
        "label": "Click-to-WhatsApp Conversations Campaign (CTWA)",
        "objective": "OUTCOME_ENGAGEMENT",
        "destination_type": "WHATSAPP",
        "optimization_goal": "CONVERSATIONS",
        "billing_event": "IMPRESSIONS",
        "cta_type": "WHATSAPP_MESSAGE",
    },
    "RC": {
        "label": "Reach / Brand Awareness Campaign (RC)",
        "objective": "OUTCOME_AWARENESS",
        "destination_type": "WEBSITE",
        "optimization_goal": "REACH",
        "billing_event": "IMPRESSIONS",
        "cta_type": "LEARN_MORE",
    },
    "VC": {
        "label": "Views Campaign (VC — Content / Page / Ad Views)",
        "objective": "OUTCOME_ENGAGEMENT",
        "destination_type": "ON_AD",
        "optimization_goal": "POST_ENGAGEMENT",
        "billing_event": "IMPRESSIONS",
        "cta_type": "LEARN_MORE",
    },
    "LC": {
        "label": "Link Clicks / Website Traffic / Leads Campaign (LC)",
        "objective": "OUTCOME_TRAFFIC",
        "destination_type": "WEBSITE",
        "optimization_goal": "LANDING_PAGE_VIEWS",
        "billing_event": "IMPRESSIONS",
        "cta_type": "SHOP_NOW",
    },
    "PC": {
        "label": "Purchase / Sales Conversion Performance Campaign (PC)",
        "objective": "OUTCOME_SALES",
        "destination_type": "WEBSITE",
        "optimization_goal": "OFFSITE_CONVERSIONS",
        "billing_event": "IMPRESSIONS",
        "cta_type": "SHOP_NOW",
    },
}

GENDER_MAP = {
    "all": [1, 2],
    "men": [1],
    "women": [2],
}

PLACEMENT_PRESETS = {
    "open_all_with_stories": {
        "publisher_platforms": ["facebook", "instagram"],
        "facebook_positions": ["feed", "facebook_reels", "story", "video_feeds"],
        "instagram_positions": ["stream", "reels", "story", "explore"],
        "note": "Open to FB + IG Feed, Reels & Stories (Audience Network excluded)",
    },
    "reels_and_feed_only": {
        "publisher_platforms": ["facebook", "instagram"],
        "facebook_positions": ["feed", "facebook_reels"],
        "instagram_positions": ["stream", "reels"],
        "note": "FB + IG Feed & Reels only (Stories & Audience Network excluded)",
    },
    "instagram_only": {
        "publisher_platforms": ["instagram"],
        "facebook_positions": [],
        "instagram_positions": ["stream", "reels", "story", "explore"],
        "note": "Instagram Feed, Reels, Stories & Explore only",
    },
}


def load_env(path=".env"):
    env = {}
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                s = line.strip()
                if s and not s.startswith("#") and "=" in s:
                    k, v = s.split("=", 1)
                    env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def is_video_file(path_str):
    return str(path_str).lower().endswith((".mp4", ".mov", ".m4v"))


def check_store_pricing_gate():
    """Inspect brand/products.json for inverted compare_at_price bugs before launching campaigns."""
    if not os.path.exists("brand/products.json"):
        return {"checked": False, "pricing_bugs_count": 0, "bugs": []}
    with open("brand/products.json", "r", encoding="utf-8") as f:
        pdata = json.load(f)
    bugs = pdata.get("pricing_bugs", [])
    return {
        "checked": True,
        "pricing_bugs_count": int(pdata.get("pricing_bugs_count", len(bugs))),
        "bugs": bugs[:15],
    }


def validate_no_price_mention(texts):
    """Ensure no price strings or currency figures appear in ad copy when --no-price-mention is set."""
    price_re = re.compile(r"(?:₹|\$|€|£|\bRs\.?\s*\d+|\bINR\s*\d+|\bUSD\s*\d+|\bEUR\s*\d+|\bGBP\s*\d+|\bMRP\b)", re.I)
    violations = []
    for label, txt in texts.items():
        if txt and price_re.search(str(txt)):
            violations.append(f"{label}: '{txt}'")
    if violations:
        raise ValueError(
            "Zero-Price-Mention violation (--no-price-mention is enabled, but price strings were found): "
            + "; ".join(violations)
        )


def build_carousel_cards(args, default_cta):
    """
    Builds 2 to 10 carousel cards from either:
      1. --carousel-json (file path or inline JSON string)
      2. --carousel-media (comma-separated paths) + --carousel-headlines / --carousel-descriptions / --carousel-links (pipe-separated)
      3. Dynamic products from brand/products.json (with generic fallback sequence)
    """
    cards = []

    if args.carousel_json:
        if os.path.exists(args.carousel_json):
            with open(args.carousel_json, "r", encoding="utf-8") as f:
                raw_cards = json.load(f)
        else:
            raw_cards = json.loads(args.carousel_json)
        for idx, c in enumerate(raw_cards, 1):
            m_path = c.get("media_path", args.media_path)
            cards.append({
                "card_index": idx,
                "media_type": "VIDEO" if is_video_file(m_path) else "IMAGE",
                "local_media_path": m_path,
                "name": c.get("headline", f"{args.headline} ({idx})"),
                "description": c.get("description", args.description),
                "link": c.get("link", args.landing_url),
                "call_to_action": {"type": c.get("cta_type", default_cta), "value": {"link": c.get("link", args.landing_url)}},
            })
    elif args.carousel_media:
        media_list = [m.strip() for m in args.carousel_media.split(",") if m.strip()]
        headlines = [h.strip() for h in args.carousel_headlines.split("|")] if args.carousel_headlines else []
        descriptions = [d.strip() for d in args.carousel_descriptions.split("|")] if args.carousel_descriptions else []
        links = [l.strip() for l in args.carousel_links.split("|")] if args.carousel_links else []

        for idx, m_path in enumerate(media_list):
            card_link = links[idx] if idx < len(links) else args.landing_url
            cards.append({
                "card_index": idx + 1,
                "media_type": "VIDEO" if is_video_file(m_path) else "IMAGE",
                "local_media_path": m_path,
                "name": headlines[idx] if idx < len(headlines) else f"{args.headline} — Card {idx + 1}",
                "description": descriptions[idx] if idx < len(descriptions) else args.description,
                "link": card_link,
                "call_to_action": {"type": default_cta, "value": {"link": card_link}},
            })
    else:
        default_slides = []
        if os.path.exists("brand/products.json"):
            try:
                with open("brand/products.json", "r", encoding="utf-8") as f:
                    prods = json.load(f).get("products", [])
                for idx, p in enumerate(prods[:5]):
                    if p.get("is_duplicate_listing"):
                        continue
                    title = p.get("title") or p.get("name") or f"Product {idx + 1}"
                    handle = p.get("handle") or p.get("id") or f"product-{idx + 1}"
                    media_img = (
                        args.media_path
                        if idx % 2 == 0
                        else "outputs/example_campaign/design_3_trend_ritual.png"
                    )
                    default_slides.append({
                        "media_path": media_img,
                        "headline": title,
                        "description": (p.get("product_type") or "Clean Everyday Essential") + " | No Artificial Fillers",
                        "link": p.get("product_url") or f"{args.landing_url.rstrip('/')}/{handle}",
                    })
            except Exception:
                default_slides = []

        if len(default_slides) < 2:
            default_slides = [
                {
                    "media_path": "outputs/example_campaign/design_1_standard.png",
                    "headline": "Complete Daily Care Routine",
                    "description": "Clean Actives | Everyday Safe Formula",
                    "link": args.landing_url,
                },
                {
                    "media_path": "outputs/example_campaign/design_2_trend_mistake.png",
                    "headline": "Step 1: Hero Product A",
                    "description": "Deep Nourishment & Targeted Support",
                    "link": "https://example-brand.com/products/hero-product-a",
                },
                {
                    "media_path": "outputs/example_campaign/design_3_trend_ritual.png",
                    "headline": "Step 2: Daily Essential B",
                    "description": "Gentle Daily Cleanser & Balance",
                    "link": "https://example-brand.com/products/daily-essential-b",
                },
                {
                    "media_path": "outputs/example_campaign/design_1_standard.png",
                    "headline": "Step 3: Targeted Care Formula",
                    "description": "Dermatologically Tested Actives",
                    "link": args.landing_url,
                },
                {
                    "media_path": "outputs/example_campaign/design_3_trend_ritual.png",
                    "headline": "Step 4: Restorative Night Care",
                    "description": "Overnight Barrier Repair",
                    "link": args.landing_url,
                },
            ]

        for idx, s in enumerate(default_slides[:10], 1):
            cards.append({
                "card_index": idx,
                "media_type": "VIDEO" if is_video_file(s["media_path"]) else "IMAGE",
                "local_media_path": s["media_path"],
                "name": s["headline"],
                "description": s["description"],
                "link": s.get("link", args.landing_url),
                "call_to_action": {"type": default_cta, "value": {"link": s.get("link", args.landing_url)}},
            })

    if len(cards) < 2 or len(cards) > 10:
        raise ValueError(f"Meta Carousel Ads require between 2 and 10 cards (got {len(cards)}).")

    return cards


def build_single_creative_payload(
    campaign_name,
    ad_format,
    args,
    spec,
    page_id,
    ig_user_id,
    product_set_id,
    catalog_mode,
    ref_suffix="",
):
    """Build a single Ad Creative payload (CAROUSEL, VIDEO, STATIC, or CATALOG) with URL tags or CTWA greeting."""
    is_ctwa = args.type == "CTWA"
    url_tags = args.url_tags if not is_ctwa else ""
    ref_code = f"{args.wa_ref_code}{ref_suffix}" if is_ctwa else ""
    icebreakers = [i.strip() for i in args.wa_icebreakers.split("|") if i.strip()] if is_ctwa else []
    wa_autofill_message = f"{args.wa_greeting} [Ref: {ref_code}]" if is_ctwa else ""

    ctwa_greeting_spec = (
        {
            "destination": "WHATSAPP",
            "prefilled_greeting": wa_autofill_message,
            "icebreakers": icebreakers[:3],
            "ref_code": ref_code,
        }
        if is_ctwa
        else None
    )

    if ad_format == "catalog":
        payload = {
            "name": f"{campaign_name}_Dynamic_Catalog_Creative",
            "format": "CATALOG",
            "product_set_id": product_set_id or "<META_PRODUCT_SET_ID>",
            "catalog_mode": catalog_mode,
            "url_tags": url_tags,
            "object_story_spec": {
                "page_id": page_id or "<FB_PAGE_ID>",
                "instagram_actor_id": ig_user_id or "<IG_USER_ID>",
                "template_data": {
                    "link": args.landing_url,
                    "message": args.primary_text,
                    "name": "{{product.name}}",
                    "description": "" if args.no_price_mention else "{{product.current_price}}",
                    "multi_share_end_card": False,
                    "call_to_action": {"type": spec["cta_type"], "value": {"link": args.landing_url}},
                },
            },
        }
        summary = f"CATALOG({catalog_mode}): set={product_set_id or 'ALL'}"
        return payload, summary

    if ad_format == "carousel":
        cards = build_carousel_cards(args, spec["cta_type"])
        child_attachments = []
        for c in cards:
            attachment = {
                "link": c["link"],
                "name": c["name"],
                "description": c["description"],
                "call_to_action": c["call_to_action"],
                "local_media_path": c["local_media_path"],
                "media_type": c["media_type"],
            }
            if c["media_type"] == "VIDEO":
                attachment["video_id"] = "<UPLOADED_VIDEO_ID>"
            else:
                attachment["image_hash"] = "<UPLOADED_IMAGE_HASH>"
            child_attachments.append(attachment)

        payload = {
            "name": f"{campaign_name}_Ad_Carousel_{len(cards)}Cards",
            "format": "CAROUSEL",
            "card_count": len(cards),
            "url_tags": url_tags,
            "whatsapp_conversation_spec": ctwa_greeting_spec,
            "object_story_spec": {
                "page_id": page_id or "<FB_PAGE_ID>",
                "instagram_actor_id": ig_user_id or "<IG_USER_ID>",
                "link_data": {
                    "link": args.landing_url,
                    "message": args.primary_text,
                    "child_attachments": child_attachments,
                    "multi_share_optimized": not args.lock_card_order,
                    "multi_share_end_card": False,
                    "call_to_action": {"type": spec["cta_type"]},
                },
            },
        }
        summary = f"CAROUSEL({len(cards)} cards)"
        return payload, summary

    if ad_format == "video":
        vpath = args.video_media_path if args.ad_pack == "unified_3ad" else args.media_path
        payload = {
            "name": f"{campaign_name}_Ad_Video_Reel",
            "format": "VIDEO",
            "local_media_path": vpath,
            "url_tags": url_tags,
            "whatsapp_conversation_spec": ctwa_greeting_spec,
            "object_story_spec": {
                "page_id": page_id or "<FB_PAGE_ID>",
                "instagram_actor_id": ig_user_id or "<IG_USER_ID>",
                "video_data": {
                    "video_id": "<UPLOADED_VIDEO_ID>",
                    "message": args.primary_text,
                    "title": args.headline,
                    "link_description": args.description,
                    "call_to_action": {
                        "type": spec["cta_type"],
                        "value": {"link": args.landing_url},
                    },
                },
            },
        }
        summary = f"VIDEO: {vpath}"
        return payload, summary

    spath = args.static_media_path if args.ad_pack == "unified_3ad" else args.media_path
    payload = {
        "name": f"{campaign_name}_Ad_Static_Hero",
        "format": "STATIC",
        "local_media_path": spath,
        "url_tags": url_tags,
        "whatsapp_conversation_spec": ctwa_greeting_spec,
        "object_story_spec": {
            "page_id": page_id or "<FB_PAGE_ID>",
            "instagram_actor_id": ig_user_id or "<IG_USER_ID>",
            "link_data": {
                "image_hash": "<UPLOADED_IMAGE_HASH>",
                "link": args.landing_url,
                "message": args.primary_text,
                "name": args.headline,
                "description": args.description,
                "call_to_action": {"type": spec["cta_type"]},
            },
        },
    }
    summary = f"STATIC: {spath}"
    return payload, summary


def main():
    parser = argparse.ArgumentParser(
        description="Official Meta Marketing API Campaign Builder for CTWA (WhatsApp Conversations), LC (Website LPV), PC (Conversions), VC, and RC campaigns in PAUSED review mode."
    )
    parser.add_argument("--type", required=True, choices=["CTWA", "RC", "VC", "LC", "PC"], help="Campaign type: CTWA (WhatsApp Conversations), LC (Website LPV), PC (Purchase/ViewContent), VC, RC")
    parser.add_argument("--ad-pack", default="single", choices=["single", "unified_3ad"], help="single = 1 creative format; unified_3ad = 1 Multi-Product Carousel + 1 Video Reel + 1 Hero Static inside 1 Focused Ad Set")
    parser.add_argument("--format", default="static", choices=["static", "video", "carousel", "catalog"], help="Ad creative format when --ad-pack=single")
    parser.add_argument("--sku-id", default="hero-product-a")
    parser.add_argument("--product-name", default="Hero Product A")
    parser.add_argument("--daily-budget", "--daily-budget-inr", dest="daily_budget_inr", type=int, default=50, help="Daily budget in brand currency (default: 50)")
    parser.add_argument("--media-path", default="outputs/example_campaign/design_1_standard.png", help="Media path for single static or video format")
    parser.add_argument("--video-media-path", default="outputs/example_campaign/reel_1_simple_motion.mp4", help="Video Reel path for unified_3ad pack")
    parser.add_argument("--static-media-path", default="outputs/example_campaign/design_1_standard.png", help="Static Hero path for unified_3ad pack")
    parser.add_argument("--headline", default="Clean, Effective Daily Care Routine")
    parser.add_argument("--primary-text", default="Ready to upgrade your daily routine? Switch to clean, clinical-grade formulas crafted for visible daily results.")
    parser.add_argument("--description", default="Clean Formula — Dermatologically Tested & Everyday Safe")
    parser.add_argument("--landing-url", default="https://example-brand.com/collections/all")

    # Tracking, WhatsApp CTWA & Zero-Price-Mention arguments
    parser.add_argument("--no-price-mention", action="store_true", help="Enforce Zero Price Mention rule on ad copy and headlines")
    parser.add_argument("--url-tags", default="utm_source=meta&utm_medium=paid&utm_campaign={{campaign.id}}&utm_content={{ad.id}}", help="URL parameters appended to Website LC/PC ads for Ad-ID attribution")
    parser.add_argument("--wa-ref-code", default="WA", help="Base [Ref: ...] code embedded in pre-filled WhatsApp CTWA messages")
    parser.add_argument("--wa-greeting", default="Hi! I saw your ad and would like help choosing the right routine.", help="Pre-filled WhatsApp greeting message for CTWA ads")
    parser.add_argument("--wa-icebreakers", default="Help me choose a routine (Hero Product A)|Daily care essentials (Daily Essential B)|Bundle & shipping questions", help="Pipe-separated (|) 3 one-tap WhatsApp icebreaker prompts")
    parser.add_argument("--conversion-event", default="PURCHASE", choices=["PURCHASE", "VIEW_CONTENT", "ADD_TO_CART", "INITIATE_CHECKOUT"], help="Conversion event for PC campaigns")

    # Shopify / Meta Product Catalog & Product Set arguments
    parser.add_argument("--catalog-id", default="", help="Meta Product Catalog ID")
    parser.add_argument("--product-set-id", default="", help="Existing Meta Product Set ID")
    parser.add_argument("--product-set-skus", default="", help="Comma-separated SKU handles/IDs from brand/products.json")
    parser.add_argument("--product-set-name", default="", help="Name for a new Product Set")
    parser.add_argument("--catalog-mode", default="none", choices=["none", "prospecting", "retargeting"])
    parser.add_argument("--retargeting-days", type=int, default=30)
    parser.add_argument("--stage-only", action="store_true", help="Save blueprint and registry locally without calling Meta Campaigns POST API")
    parser.add_argument("--ignore-pricing-bugs", action="store_true", help="Bypass the pre-launch Shopify compare_at_price bug gate when pushing to Meta API")

    # Carousel-specific arguments
    parser.add_argument("--carousel-media", default="")
    parser.add_argument("--carousel-headlines", default="")
    parser.add_argument("--carousel-descriptions", default="")
    parser.add_argument("--carousel-links", default="")
    parser.add_argument("--carousel-json", default="")
    parser.add_argument("--lock-card-order", action="store_true")

    # Audience, Geography, Placement & Exclusion arguments
    parser.add_argument("--countries", default="US", help="Comma-separated ISO country codes (default: US)")
    parser.add_argument("--regions", default="", help="Comma-separated state/region names (e.g., 'California,New York,Texas'); empty = Nationwide")
    parser.add_argument("--age-min", type=int, default=25)
    parser.add_argument("--age-max", type=int, default=55)
    parser.add_argument("--gender", default="women", choices=["all", "women", "men"])
    parser.add_argument("--placements", default="open_all_with_stories", choices=list(PLACEMENT_PRESETS.keys()), help="Placement preset (default: open_all_with_stories)")
    parser.add_argument("--exclude-purchasers-180d", action="store_true", help="Exclude Website Purchasers (180d) + SHA-256 Buyers Custom Audience")
    parser.add_argument("--interests", default="")
    parser.add_argument("--strict-audience", action="store_true")

    args = parser.parse_args()

    # Step 0: Check Store Pricing Gate & Zero-Price-Mention Rule
    pricing_gate = check_store_pricing_gate()
    if pricing_gate["pricing_bugs_count"] > 0:
        print(
            f"[PRE-FLIGHT GATE WARNING] brand/products.json currently reports {pricing_gate['pricing_bugs_count']} "
            "inverted compare_at_price SKU(s) on Shopify! Fix prices in Shopify Admin and run "
            "'shopify_connector.py --action sync-products' before activating ads."
        )
        if not args.stage_only and not args.ignore_pricing_bugs:
            raise RuntimeError(
                f"Blocked live Meta API creation because {pricing_gate['pricing_bugs_count']} Shopify SKU(s) have "
                "inverted compare_at_price bugs. Pass --stage-only to stage locally, or fix Shopify prices first."
            )

    if args.no_price_mention:
        texts_to_check = {
            "headline": args.headline,
            "primary_text": args.primary_text,
            "description": args.description,
            "carousel_headlines": args.carousel_headlines,
            "carousel_descriptions": args.carousel_descriptions,
        }
        validate_no_price_mention(texts_to_check)

    spec = CAMPAIGN_TYPE_MAP[args.type]
    env = load_env()
    token = env.get("META_ACCESS_TOKEN", "")
    ad_account_id = env.get("META_AD_ACCOUNT_ID", "")
    page_id = env.get("FB_PAGE_ID", "")
    ig_user_id = env.get("IG_USER_ID", "")
    pixel_id = env.get("META_PIXEL_ID", "")

    ad_format = args.format
    if args.ad_pack == "unified_3ad":
        ad_format = "unified_3ad"
    else:
        if ad_format == "static" and is_video_file(args.media_path) and not args.carousel_media and not args.carousel_json:
            ad_format = "video"
        if (args.carousel_media or args.carousel_json) and ad_format == "static":
            ad_format = "carousel"

    catalog_mode = args.catalog_mode
    if ad_format == "catalog" and catalog_mode == "none":
        catalog_mode = "prospecting"
    use_catalog = (ad_format == "catalog") or (catalog_mode != "none") or bool(args.product_set_id) or bool(args.product_set_skus)

    catalog_id = args.catalog_id or env.get("META_CATALOG_ID", "")
    if use_catalog and not catalog_id and token and not token.startswith("YOUR_"):
        try:
            catalog_id = discover_catalog_id(token, env, "")
        except Exception:
            catalog_id = ""
    catalog_id = catalog_id or "<META_CATALOG_ID>"

    prefix = env.get("CAMPAIGN_PREFIX", "BMS")
    staged_product_set = None
    product_set_id = args.product_set_id
    if args.product_set_skus and not product_set_id:
        gids, matched, missing = resolve_sku_group_ids(args.product_set_skus)
        if missing:
            raise KeyError(f"Unrecognized SKUs in --product-set-skus: {missing}")
        set_name = args.product_set_name or f"{prefix}_Set_{args.sku_id}_{datetime.now().strftime('%Y%m%d')}"
        staged_product_set = {"name": set_name, "matched_skus": matched, "filter": build_product_set_filter(gids)}
        if not args.stage_only and token and not token.startswith("YOUR_") and not catalog_id.startswith("<"):
            ps_res = requests.post(
                f"{GRAPH_URL}/{catalog_id}/product_sets",
                data={"name": set_name, "filter": json.dumps(staged_product_set["filter"]), "access_token": token},
                timeout=20,
            ).json()
            product_set_id = ps_res.get("id", "<NEW_PRODUCT_SET_ID>")
            staged_product_set["created_id"] = product_set_id
            print(f"[API] Created Product Set '{set_name}' -> {product_set_id}")
        else:
            product_set_id = f"<STAGED_PRODUCT_SET:{set_name}>"

    os.makedirs("outputs", exist_ok=True)
    campaign_name = f"{prefix}_{args.type}_{ad_format.upper()}_{args.product_name.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d')}"
    budget_minor = args.daily_budget_inr * 100

    # Build Audience & Geo Targeting spec
    countries_list = [c.strip().upper() for c in args.countries.split(",") if c.strip()]
    regions_list = [r.strip() for r in args.regions.split(",") if r.strip()]
    geo_locations = {"countries": countries_list}
    if regions_list:
        geo_locations["regions_requested"] = regions_list
        geo_label = "_".join(r[:3].upper() for r in regions_list)
    else:
        geo_label = "_".join(countries_list)

    placement_cfg = PLACEMENT_PRESETS[args.placements]
    targeting_spec = {
        "geo_locations": geo_locations,
        "age_min": args.age_min,
        "age_max": args.age_max,
        "genders": GENDER_MAP[args.gender],
        "publisher_platforms": placement_cfg["publisher_platforms"],
        "facebook_positions": placement_cfg["facebook_positions"],
        "instagram_positions": placement_cfg["instagram_positions"],
        "targeting_automation": {"advantage_audience": 0 if args.strict_audience else 1},
    }
    if args.interests:
        targeting_spec["flexible_spec_interests_requested"] = [i.strip() for i in args.interests.split(",") if i.strip()]

    if args.exclude_purchasers_180d:
        targeting_spec["excluded_custom_audiences"] = [
            {
                "name": "Website_Purchasers_180d",
                "rule": {"event": "Purchase", "retention_days": 180, "pixel_id": pixel_id or "<META_PIXEL_ID>"},
            },
            {
                "name": "Offline_CRM_And_Website_SHA256_Purchasers",
                "rule": {"customer_file_source": "USER_PROVIDED_ONLY", "hash_format": "SHA256_PHONE_E164"},
            },
        ]

    if catalog_mode == "retargeting":
        lookback_sec = args.retargeting_days * 86400
        pset_ref = product_set_id or "<META_PRODUCT_SET_ID>"
        targeting_spec["product_audience_specs"] = [{
            "product_set_id": pset_ref,
            "inclusions": [
                {"retention_seconds": lookback_sec, "rule": {"event": {"eq": "ViewContent"}}},
                {"retention_seconds": lookback_sec, "rule": {"event": {"eq": "AddToCart"}}},
            ],
            "exclusions": [
                {"retention_seconds": lookback_sec, "rule": {"event": {"eq": "Purchase"}}},
            ],
        }]

    adset_payload = {
        "name": f"{campaign_name}_AdSet_{geo_label}_{args.gender.upper()}_{args.age_min}_{args.age_max}",
        "daily_budget": budget_minor,
        " destination_type": spec.get("destination_type", "WEBSITE"),
        "destination_type": spec.get("destination_type", "WEBSITE"),
        "billing_event": spec["billing_event"],
        "optimization_goal": spec["optimization_goal"],
        "status": "PAUSED",
        "targeting": targeting_spec,
    }
    adset_payload.pop(" destination_type", None)

    if args.type == "CTWA":
        adset_payload["promoted_object"] = {"page_id": page_id or "<FB_PAGE_ID>"}
    elif args.type == "PC":
        adset_promoted = {
            "pixel_id": pixel_id or "<META_PIXEL_ID>",
            "custom_event_type": args.conversion_event,
        }
        if product_set_id:
            adset_promoted["product_set_id"] = product_set_id
        adset_payload["promoted_object"] = adset_promoted
    elif product_set_id:
        adset_payload["promoted_object"] = {"product_set_id": product_set_id}

    # Build Creative Payload(s)
    if args.ad_pack == "unified_3ad":
        c_car, s_car = build_single_creative_payload(
            campaign_name, "carousel", args, spec, page_id, ig_user_id, product_set_id, catalog_mode, ref_suffix="-C1"
        )
        c_vid, s_vid = build_single_creative_payload(
            campaign_name, "video", args, spec, page_id, ig_user_id, product_set_id, catalog_mode, ref_suffix="-V1"
        )
        c_sta, s_sta = build_single_creative_payload(
            campaign_name, "static", args, spec, page_id, ig_user_id, product_set_id, catalog_mode, ref_suffix="-S1"
        )
        creative_payload = {
            "ad_pack_mode": "UNIFIED_3_AD_PACK_IN_1_ADSET",
            "no_price_mention": bool(args.no_price_mention),
            "ads": [c_car, c_vid, c_sta],
        }
        media_summary = f"UNIFIED_3AD: {s_car} | {s_vid} | {s_sta}"
    else:
        creative_payload, media_summary = build_single_creative_payload(
            campaign_name, ad_format, args, spec, page_id, ig_user_id, product_set_id, catalog_mode, ref_suffix="-A1"
        )

    campaign_payload = {
        "name": campaign_name,
        "objective": spec["objective"],
        "status": "PAUSED",
        "special_ad_categories": [],
    }
    if use_catalog:
        campaign_payload["promoted_object"] = {"product_catalog_id": catalog_id}

    blueprint = {
        "campaign_type": args.type,
        "campaign_type_label": spec["label"],
        "ad_format": ad_format.upper(),
        "ad_pack": args.ad_pack,
        "no_price_mention": bool(args.no_price_mention),
        "placement_preset": args.placements,
        "placement_note": placement_cfg["note"],
        "pre_launch_pricing_gate": pricing_gate,
        "catalog_mode": catalog_mode,
        "product_set": staged_product_set or ({"id": product_set_id} if product_set_id else None),
        "safety_state": "PAUSED (Zero spend until manually enabled in Meta Ads Manager)",
        "campaign_payload": campaign_payload,
        "adset_payload": adset_payload,
        "creative_payload": creative_payload,
    }

    bp_path = f"outputs/meta_{args.type.lower()}_{ad_format.lower()}_{args.sku_id}_blueprint.json"
    with open(bp_path, "w", encoding="utf-8") as f:
        json.dump(blueprint, f, indent=2, ensure_ascii=False)
    print(f"[OK] Saved Meta {args.type} ({ad_format.upper()}) Campaign API Blueprint -> {bp_path}")

    csv_exists = os.path.exists(CAMPAIGNS_CSV)
    with open(CAMPAIGNS_CSV, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if not csv_exists:
            w.writerow(["created_at", "type", "format", "campaign_name", "objective", "optimization_goal", "daily_budget_inr", "media_summary", "status", "meta_campaign_id", "blueprint_file"])
        w.writerow([
            datetime.now().strftime("%Y-%m-%d %H:%M"),
            args.type,
            ad_format.upper(),
            campaign_name,
            spec["objective"],
            spec["optimization_goal"],
            args.daily_budget_inr,
            media_summary,
            "PAUSED_DRAFT",
            "STAGED_ONLY" if args.stage_only else ("PENDING_TOKEN" if not token else "READY"),
            bp_path,
        ])

    if args.stage_only:
        print("[INFO] --stage-only set: saved PAUSED API blueprint & Product Set spec locally (zero Meta API calls made).")
    elif token and not token.startswith("YOUR_") and ad_account_id:
        print(f"[API] Pushing {campaign_name} ({ad_format.upper()}) to Meta Ad Account {ad_account_id} in PAUSED state...")
        req_data = {
            "name": campaign_name,
            "objective": spec["objective"],
            "status": "PAUSED",
            "special_ad_categories": "[]",
            "access_token": token,
        }
        if use_catalog and not catalog_id.startswith("<"):
            req_data["promoted_object"] = json.dumps({"product_catalog_id": catalog_id})
        r_camp = requests.post(f"{GRAPH_URL}/{ad_account_id}/campaigns", data=req_data).json()
        print("[API] Meta Campaign Response:", r_camp)
    else:
        print("[INFO] META_ACCESS_TOKEN / META_AD_ACCOUNT_ID not yet in .env — saved complete PAUSED API payload & registry entry locally.")


if __name__ == "__main__":
    main()
