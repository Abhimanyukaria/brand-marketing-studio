"""Docker-ready Instagram & Pinterest Trend/Hook Scraper.

Adapted from sergebulaev/instagram-skills (MIT License; see THIRD_PARTY_NOTICES.md).
Features:
1. Outlier Multiple Ranking (views / account_median_views or engagement / median_engagement)
2. 26 Spoken/On-Screen Reel Hook Formulas (mapped to IG1-IG10)
3. Pre-Shoot / Pre-AI-Render 5-Check Hook Scorer (hook_and_beat_scorer.py)

Usage (Always run inside Docker):
  docker run --rm -v "$PWD:/workspace" -w /workspace brand-studio-devcontainer:latest \
    python .agents/skills/trend-hook-extractor/scripts/trend_scraper.py --hashtag d2cbrands --limit 15
"""
from __future__ import annotations
import argparse
import json
import os
import statistics
import sys
import urllib.request
from typing import Any, Optional

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_SCRIPTS = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", "scripts"))
for _p in (HERE, REPO_SCRIPTS):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from hook_and_beat_scorer import classify_hook_26, score_hook  # noqa: E402
from untrusted_data import sanitize_external_text, wrap_untrusted_payload  # noqa: E402

HASHTAG_ACTOR = "apify~instagram-hashtag-scraper"
PROFILE_ACTOR = "apify~instagram-profile-scraper"
REEL_ACTOR = "apify~instagram-reel-scraper"
RUN_SYNC = "https://api.apify.com/v2/acts/{actor}/run-sync-get-dataset-items?token={token}"


def _default_hashtags() -> list[str]:
    raw = os.environ.get("DEFAULT_TREND_HASHTAGS", "d2cbrands,skincareroutine,producttok,cleandailycare")
    return [t.strip().lstrip("#") for t in raw.split(",") if t.strip()]


def _count(value: Any) -> Optional[int]:
    if isinstance(value, int) and value >= 0:
        return value
    return None


def classify_hook_shape(caption: str) -> str:
    """Map a caption/spoken hook's first line to the 26 Spoken/On-Screen Reel Formulas + IG1-IG10."""
    info = classify_hook_26(caption)
    return info.get("formula_name", "IG4/IG9 — Origin Story / Pattern-Interrupt")


def compute_outlier_multiples(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """
    Compute Outlier Multiple (views / baseline_median or engagement / baseline_median).
    Groups by owner username when multiple posts per account exist; otherwise uses batch median
    as baseline so small creator breakouts surface at the top (> 3.0x = VIRAL_OUTLIER).
    """
    if not items:
        return items

    by_owner: dict[str, list[float]] = {}
    all_views: list[float] = []
    all_eng: list[float] = []

    for it in items:
        owner = it.get("owner") or "_batch_"
        v = float(it.get("views") or 0)
        e = float(it.get("engagement_score") or 0)
        metric = v if v > 0 else e
        if metric > 0:
            by_owner.setdefault(owner, []).append(metric)
        if v > 0:
            all_views.append(v)
        if e > 0:
            all_eng.append(e)

    batch_view_med = statistics.median(all_views) if all_views else 0.0
    batch_eng_med = statistics.median(all_eng) if all_eng else 1.0

    for it in items:
        owner = it.get("owner") or "_batch_"
        v = float(it.get("views") or 0)
        e = float(it.get("engagement_score") or 0)
        owner_vals = by_owner.get(owner, [])
        if len(owner_vals) >= 3:
            baseline = statistics.median(owner_vals)
            baseline_type = "account_median"
        else:
            baseline = batch_view_med if (v > 0 and batch_view_med > 0) else batch_eng_med
            baseline_type = "niche_batch_median"

        metric = v if (v > 0 and baseline == batch_view_med) or (v > 0 and baseline_type == "account_median") else e
        mult = round(metric / baseline, 2) if baseline and baseline > 0 else 1.0
        it["baseline_median"] = round(baseline, 1)
        it["baseline_type"] = baseline_type
        it["outlier_multiple"] = mult
        it["outlier_tier"] = (
            "VIRAL_OUTLIER (>=3x)" if mult >= 3.0 else ("ABOVE_MEDIAN (1.5x-3x)" if mult >= 1.5 else "NORMAL (<1.5x)")
        )

    items.sort(key=lambda x: (x.get("outlier_multiple") or 0.0, x.get("engagement_score") or 0), reverse=True)
    return items


def run_apify_actor(actor: str, payload: dict, token: str, timeout: int = 120) -> list[dict]:
    url = RUN_SYNC.format(actor=actor, token=token)
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={
            "Content-Type": "application/json",
            "User-Agent": "Mozilla/5.0 (compatible; BrandTrendScraper/2.0)",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        res = json.loads(resp.read().decode("utf-8"))
        return res if isinstance(res, list) else []


def _parse_post_item(p: dict[str, Any], default_kind: str = "reels") -> dict[str, Any]:
    shortcode = p.get("shortCode") or p.get("shortcode")
    caption, inj_flags = sanitize_external_text(p.get("caption") or "")
    first_line = caption.strip().split("\n")[0][:140] if caption else ""
    first_125 = caption.strip().replace("\n", " ")[:125]
    likes = _count(p.get("likesCount") if "likesCount" in p else p.get("like_count"))
    comments = _count(p.get("commentsCount") if "commentsCount" in p else p.get("comments_count"))
    views = _count(p.get("videoPlayCount") or p.get("videoViewCount") or p.get("playCount"))
    score = (likes or 0) + (comments or 0) * 3
    hook_eval = score_hook(first_line or first_125)
    return {
        "id": p.get("id") or shortcode,
        "owner": sanitize_external_text(p.get("ownerUsername") or (p.get("owner") or {}).get("username") or p.get("username") or "")[0] or None,
        "type": p.get("type") or p.get("productType") or p.get("media_type") or default_kind,
        "views": views,
        "likes": likes,
        "comments": comments,
        "engagement_score": score,
        "hook_first_125_chars": first_125,
        "detected_formula": hook_eval["formula"]["formula_name"],
        "ig_code": hook_eval["formula"]["ig_code"],
        "hook_score": hook_eval["overall"],
        "hook_verdict": hook_eval["verdict"],
        "hook_flags": hook_eval["flags"],
        "injection_flags": inj_flags,
        "full_caption": caption[:600],
        "url": p.get("url") or p.get("permalink") or (f"https://www.instagram.com/p/{shortcode}/" if shortcode else None),
    }


def fetch_instagram_hashtag_trends(hashtag: str, token: str, limit: int = 15, kind: str = "reels") -> list[dict]:
    tag = hashtag.lstrip("#")
    rows = run_apify_actor(HASHTAG_ACTOR, {"hashtags": [tag], "resultsLimit": limit, "resultsType": kind}, token)
    parsed = [_parse_post_item(p, kind) for p in rows if isinstance(p, dict)]
    return compute_outlier_multiples(parsed)


def fetch_instagram_profile(username: str, token: str) -> Optional[dict]:
    handle = username.lstrip("@")
    rows = run_apify_actor(PROFILE_ACTOR, {"usernames": [handle]}, token)
    for p in rows:
        if isinstance(p, dict) and p.get("username"):
            latest_posts = p.get("latestPosts") or []
            parsed_posts = compute_outlier_multiples([_parse_post_item(post, "post") for post in latest_posts if isinstance(post, dict)])
            return {
                "username": p.get("username"),
                "full_name": p.get("fullName"),
                "followers": p.get("followersCount"),
                "following": p.get("followsCount"),
                "posts": p.get("postsCount"),
                "bio": sanitize_external_text(p.get("biography") or "")[0],
                "category": p.get("businessCategoryName") or p.get("categoryName"),
                "external_url": p.get("externalUrl"),
                "url": f"https://www.instagram.com/{p.get('username')}/",
                "outlier_ranked_posts": parsed_posts[:12],
            }
    return None


def analyze_local_ig_dump(dump_path: str = "/workspace/scratch/brand_ig_media_dump.json") -> dict[str, Any]:
    """Rank a local IG Graph API media dump by Outlier Multiple + 26 Hook Formulas."""
    if not os.path.exists(dump_path):
        return {"error": f"File not found: {dump_path}"}
    with open(dump_path, encoding="utf-8") as f:
        raw = json.load(f)
    account = os.environ.get("BRAND_IG_USERNAME", "your_brand").lstrip("@")
    parsed = []
    for p in raw:
        if isinstance(p, dict):
            if not p.get("username"):
                p["username"] = account
            parsed.append(_parse_post_item(p, p.get("media_type", "VIDEO")))
    ranked = compute_outlier_multiples(parsed)
    outliers = [r for r in ranked if (r.get("outlier_multiple") or 0) >= 2.0]
    return {
        "account": account,
        "total_posts_analyzed": len(ranked),
        "outliers_count": len(outliers),
        "top_outliers": ranked[:15],
    }


def _load_dotenv(dotenv_path: str = "/workspace/.env") -> None:
    """Load key=value pairs from /workspace/.env silently in memory."""
    if not os.path.exists(dotenv_path):
        return
    with open(dotenv_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            k, v = k.strip(), v.strip().strip('"').strip("'")
            if k and v and k not in os.environ:
                os.environ[k] = v


def main():
    _load_dotenv("/workspace/.env")
    parser = argparse.ArgumentParser(description="Scrape Instagram niche trends & rank by Outlier Multiple")
    parser.add_argument("--hashtag", type=str, help="Hashtag to scan (single tag without #, e.g. d2cbrands)")
    parser.add_argument("--profile", type=str, help="Instagram profile handle to benchmark (includes outlier-ranked posts)")
    parser.add_argument("--local-dump", type=str, help="Analyze local IG media JSON dump with Outlier Multiple & Hook Scorer")
    parser.add_argument("--limit", type=int, default=12, help="Max items to pull")
    parser.add_argument("--output", type=str, default="/workspace/scratch/latest_trends.json", help="Output JSON path")
    args = parser.parse_args()

    result: dict[str, Any] = {}
    if args.local_dump:
        result = wrap_untrusted_payload({"local_outlier_analysis": analyze_local_ig_dump(args.local_dump)})
        os.makedirs(os.path.dirname(args.output), exist_ok=True)
        with open(args.output, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        print(json.dumps(result, indent=2, ensure_ascii=False)[:3500])
        return

    token = os.environ.get("APIFY_TOKEN", "").strip()
    if not token:
        print(json.dumps({
            "status": "NO_APIFY_TOKEN",
            "message": "No APIFY_TOKEN environment variable set.",
            "recommended_hashtags": _default_hashtags(),
        }, indent=2))
        return

    if args.hashtag:
        result["hashtag_trends"] = fetch_instagram_hashtag_trends(args.hashtag, token, limit=args.limit)
    if args.profile:
        result["profile"] = fetch_instagram_profile(args.profile, token)

    wrapped = wrap_untrusted_payload(result)
    os.makedirs(os.path.dirname(args.output), exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(wrapped, f, indent=2, ensure_ascii=False)
    print(f"Saved trend report to {args.output}")
    print(json.dumps(wrapped, indent=2, ensure_ascii=False)[:3000])


if __name__ == "__main__":
    main()
