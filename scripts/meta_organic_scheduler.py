"""Stage, preview, draft, approve, and publish Instagram & Facebook organic posts safely."""

import argparse
import csv
import json
import os
import time
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional, Tuple
import requests

QUEUE_CSV = "outputs/social_schedule_queue.csv"
PREVIEW_HTML = "outputs/social_queue_preview.html"
GRAPH_URL = "https://graph.facebook.com/v21.0"
IST = timezone(timedelta(hours=5, minutes=30))

QUEUE_HEADERS = [
    "post_id", "created_at", "scheduled_time_ist", "sku_id", "platforms",
    "media_type", "local_media_path", "public_media_url", "caption",
    "approval_status", "fb_review_mode", "meta_post_ids", "preview_notes",
]


def load_env(path: str = ".env") -> Dict[str, str]:
    env: Dict[str, str] = {}
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                s = line.strip()
                if s and not s.startswith("#") and "=" in s:
                    k, v = s.split("=", 1)
                    env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def ensure_queue_csv() -> None:
    os.makedirs("outputs", exist_ok=True)
    if not os.path.exists(QUEUE_CSV):
        with open(QUEUE_CSV, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow(QUEUE_HEADERS)


def read_queue() -> List[Dict[str, str]]:
    ensure_queue_csv()
    with open(QUEUE_CSV, "r", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write_queue(rows: List[Dict[str, str]]) -> None:
    ensure_queue_csv()
    with open(QUEUE_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=QUEUE_HEADERS)
        writer.writeheader()
        for r in rows:
            writer.writerow({k: r.get(k, "") for k in QUEUE_HEADERS})


def parse_ist_to_unix(schedule_str: str) -> Optional[int]:
    """Parse 'YYYY-MM-DD HH:MM IST' or 'YYYY-MM-DD HH:MM' to a Unix timestamp."""
    s = schedule_str.replace("IST", "").strip()
    if not s:
        return None
    dt = datetime.strptime(s, "%Y-%m-%d %H:%M").replace(tzinfo=IST)
    return int(dt.timestamp())


def discover_meta_ids(token: str, env: Dict[str, str]) -> Tuple[str, str, str]:
    """Return (fb_page_id, fb_page_token, ig_user_id) dynamically from /me/accounts + .env fallbacks."""
    fb_page_id = env.get("FB_PAGE_ID", "")
    ig_user_id = env.get("IG_USER_ID", "")
    fb_page_token = env.get("FB_PAGE_ACCESS_TOKEN", "")

    res = requests.get(
        f"{GRAPH_URL}/me/accounts",
        params={"fields": "id,name,access_token,instagram_business_account{id,username}", "access_token": token},
        timeout=20,
    ).json()
    for p in res.get("data", []):
        if not fb_page_id or p.get("id") == fb_page_id:
            fb_page_id = p.get("id", fb_page_id)
            fb_page_token = p.get("access_token", fb_page_token) or token
            ig = p.get("instagram_business_account") or {}
            if ig.get("id"):
                ig_user_id = ig["id"]
            break
    return fb_page_id, (fb_page_token or token), ig_user_id


def build_html_preview() -> None:
    rows = read_queue()
    cards_html = ""
    for r in rows:
        status = r.get("approval_status", "PENDING_APPROVAL")
        badge_color = "#D4AF37" if status == "PENDING_APPROVAL" else ("#2E8B57" if status in ("APPROVED", "PUBLISHED") else "#245247")
        first_media = (r.get("local_media_path") or "").split(",")[0].strip()
        media_rel = os.path.relpath(first_media, "outputs").replace("\\", "/") if first_media and os.path.exists(first_media) else first_media
        media_tag = (
            f'<video src="{media_rel}" controls style="width:100%;border-radius:10px;"></video>'
            if r.get("media_type") == "REELS"
            else f'<img src="{media_rel}" style="width:100%;border-radius:10px;" />'
        )
        cards_html += f"""
        <div class="card">
          <div class="header">
            <span class="sku">{r.get('sku_id')} ({r.get('platforms')})</span>
            <span class="status" style="background:{badge_color}">{status}</span>
          </div>
          <div class="meta">Scheduled: <b>{r.get('scheduled_time_ist')}</b> | Type: <b>{r.get('media_type')}</b> | FB Mode: <b>{r.get('fb_review_mode')}</b></div>
          <div class="media">{media_tag}</div>
          <pre class="caption">{r.get('caption')}</pre>
          <div class="footer">Post ID: {r.get('post_id')} | Meta IDs: {r.get('meta_post_ids') or 'Not pushed yet (Safe Review State)'}</div>
        </div>
        """

    html = f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8"/>
  <title>Instagram & Facebook Pre-Publish Review Queue</title>
  <style>
    body {{ font-family: 'Segoe UI', sans-serif; background: #1A3C34; color: #FAF6F0; margin: 0; padding: 32px; }}
    h1 {{ color: #D4AF37; margin-bottom: 6px; }}
    p.sub {{ color: #E2EEE7; margin-top: 0; margin-bottom: 24px; }}
    .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(360px, 1fr)); gap: 24px; }}
    .card {{ background: #245247; border: 2px solid #D4AF37; border-radius: 16px; padding: 18px; }}
    .header {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px; }}
    .sku {{ font-weight: 700; color: #F3E5AB; }}
    .status {{ padding: 4px 10px; border-radius: 20px; font-size: 12px; font-weight: 700; color: #12100E; }}
    .meta {{ font-size: 13px; color: #D8C3A5; margin-bottom: 12px; }}
    .caption {{ white-space: pre-wrap; background: #12100E; padding: 12px; border-radius: 10px; font-size: 13px; color: #FFF; max-height: 180px; overflow-y: auto; }}
    .footer {{ font-size: 12px; color: #E2EEE7; margin-top: 10px; }}
  </style>
</head>
<body>
  <h1>IG & FB Pre-Publish Review Queue</h1>
  <p class="sub">Review all queued posts below before any live publishing. Nothing goes live until approved and explicitly confirmed.</p>
  <div class="grid">{cards_html}</div>
</body>
</html>"""
    with open(PREVIEW_HTML, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"[OK] Updated visual review dashboard -> {PREVIEW_HTML}")


def publish_facebook(
    page_id: str,
    page_token: str,
    media_type: str,
    local_paths: List[str],
    caption: str,
    mode: str = "draft",
    schedule_unix: Optional[int] = None,
) -> str:
    """Publish, schedule, or save as DRAFT on Facebook Page.
    mode: 'draft' | 'scheduled' | 'live'
    """
    if mode == "scheduled":
        now_ts = int(time.time())
        if not schedule_unix or schedule_unix < now_ts + 600 or schedule_unix > now_ts + 30 * 86400:
            raise ValueError("Facebook scheduled_publish_time must be 10 minutes to 30 days in the future.")

    if media_type == "IMAGE":
        p = local_paths[0]
        data: Dict[str, Any] = {"caption": caption, "access_token": page_token}
        if mode == "draft":
            data.update({"published": "false", "unpublished_content_type": "DRAFT"})
        elif mode == "scheduled":
            data.update({"published": "false", "scheduled_publish_time": str(schedule_unix)})
        else:
            data["published"] = "true"
        with open(p, "rb") as f:
            res = requests.post(f"{GRAPH_URL}/{page_id}/photos", data=data, files={"source": f}, timeout=60).json()
        if "id" not in res:
            raise RuntimeError(f"Facebook photo error: {res}")
        return f"FB_{mode.upper()}:{res.get('post_id') or res['id']}"

    if media_type == "REELS":
        p = local_paths[0]
        data = {"description": caption, "access_token": page_token}
        if mode == "draft":
            data.update({"published": "false", "unpublished_content_type": "DRAFT"})
        elif mode == "scheduled":
            data.update({"published": "false", "scheduled_publish_time": str(schedule_unix)})
        else:
            data["published"] = "true"
        with open(p, "rb") as f:
            res = requests.post(f"{GRAPH_URL}/{page_id}/videos", data=data, files={"source": f}, timeout=120).json()
        if "id" not in res:
            raise RuntimeError(f"Facebook video error: {res}")
        return f"FB_{mode.upper()}:{res['id']}"

    if media_type == "CAROUSEL":
        if len(local_paths) < 2:
            raise ValueError("Facebook CAROUSEL requires at least 2 local image files.")
        attached = []
        for p in local_paths[:10]:
            with open(p, "rb") as f:
                up = requests.post(
                    f"{GRAPH_URL}/{page_id}/photos",
                    data={"published": "false", "access_token": page_token},
                    files={"source": f},
                    timeout=60,
                ).json()
            if "id" not in up:
                raise RuntimeError(f"Facebook carousel item upload error: {up}")
            attached.append({"media_fbid": up["id"]})

        feed_data: Dict[str, Any] = {
            "message": caption,
            "attached_media": json.dumps(attached),
            "access_token": page_token,
        }
        if mode == "draft":
            feed_data.update({"published": "false", "unpublished_content_type": "DRAFT"})
        elif mode == "scheduled":
            feed_data.update({"published": "false", "scheduled_publish_time": str(schedule_unix)})
        else:
            feed_data["published"] = "true"
        res = requests.post(f"{GRAPH_URL}/{page_id}/feed", data=feed_data, timeout=60).json()
        if "id" not in res:
            raise RuntimeError(f"Facebook carousel post error: {res}")
        return f"FB_{mode.upper()}:{res['id']}"

    raise ValueError(f"Unsupported media_type: {media_type}")


def _wait_ig_container(creation_id: str, token: str, max_wait_s: int = 90) -> None:
    deadline = time.time() + max_wait_s
    while time.time() < deadline:
        r = requests.get(
            f"{GRAPH_URL}/{creation_id}",
            params={"fields": "status_code,status", "access_token": token},
            timeout=20,
        ).json()
        code = r.get("status_code", "")
        if code in ("FINISHED", "PUBLISHED"):
            return
        if code == "ERROR":
            raise RuntimeError(f"IG container processing failed: {r}")
        time.sleep(3)
    raise TimeoutError(f"IG container {creation_id} did not finish within {max_wait_s}s")


def publish_instagram(
    ig_user_id: str,
    token: str,
    media_type: str,
    public_urls: List[str],
    caption: str,
    dry_run: bool = False,
) -> str:
    """Publish IMAGE, REELS, or CAROUSEL to Instagram using public HTTPS media URLs.
    If dry_run=True, creates/validates the media container(s) without calling media_publish.
    """
    if not ig_user_id:
        raise ValueError("IG_USER_ID not discovered or set.")
    if not public_urls or any(not u.startswith("https://") for u in public_urls):
        raise ValueError(
            "Instagram Graph API requires public HTTPS URL(s) (--public-url). "
            "Local files cannot be uploaded directly to IG."
        )

    if media_type == "IMAGE":
        c = requests.post(
            f"{GRAPH_URL}/{ig_user_id}/media",
            data={"image_url": public_urls[0], "caption": caption, "access_token": token},
            timeout=30,
        ).json()
        if "id" not in c:
            raise RuntimeError(f"IG image container error: {c}")
        if dry_run:
            return f"IG_CONTAINER_DRYRUN:{c['id']}"
        _wait_ig_container(c["id"], token)
        pub = requests.post(
            f"{GRAPH_URL}/{ig_user_id}/media_publish",
            data={"creation_id": c["id"], "access_token": token},
            timeout=30,
        ).json()
        if "id" not in pub:
            raise RuntimeError(f"IG publish error: {pub}")
        return f"IG_LIVE:{pub['id']}"

    if media_type == "REELS":
        c = requests.post(
            f"{GRAPH_URL}/{ig_user_id}/media",
            data={"media_type": "REELS", "video_url": public_urls[0], "caption": caption, "access_token": token},
            timeout=30,
        ).json()
        if "id" not in c:
            raise RuntimeError(f"IG Reel container error: {c}")
        if dry_run:
            return f"IG_REEL_CONTAINER_DRYRUN:{c['id']}"
        _wait_ig_container(c["id"], token, max_wait_s=150)
        pub = requests.post(
            f"{GRAPH_URL}/{ig_user_id}/media_publish",
            data={"creation_id": c["id"], "access_token": token},
            timeout=30,
        ).json()
        if "id" not in pub:
            raise RuntimeError(f"IG Reel publish error: {pub}")
        return f"IG_REEL_LIVE:{pub['id']}"

    if media_type == "CAROUSEL":
        if len(public_urls) < 2:
            raise ValueError("Instagram CAROUSEL requires 2 to 10 public HTTPS URLs.")
        children: List[str] = []
        for u in public_urls[:10]:
            is_vid = u.lower().split("?")[0].endswith((".mp4", ".mov"))
            payload: Dict[str, Any] = {"is_carousel_item": "true", "access_token": token}
            if is_vid:
                payload.update({"media_type": "VIDEO", "video_url": u})
            else:
                payload["image_url"] = u
            ci = requests.post(f"{GRAPH_URL}/{ig_user_id}/media", data=payload, timeout=30).json()
            if "id" not in ci:
                raise RuntimeError(f"IG carousel item error: {ci}")
            _wait_ig_container(ci["id"], token)
            children.append(ci["id"])

        parent = requests.post(
            f"{GRAPH_URL}/{ig_user_id}/media",
            data={"media_type": "CAROUSEL", "children": ",".join(children), "caption": caption, "access_token": token},
            timeout=30,
        ).json()
        if "id" not in parent:
            raise RuntimeError(f"IG carousel parent error: {parent}")
        if dry_run:
            return f"IG_CAROUSEL_CONTAINER_DRYRUN:{parent['id']}"
        _wait_ig_container(parent["id"], token)
        pub = requests.post(
            f"{GRAPH_URL}/{ig_user_id}/media_publish",
            data={"creation_id": parent["id"], "access_token": token},
            timeout=30,
        ).json()
        if "id" not in pub:
            raise RuntimeError(f"IG carousel publish error: {pub}")
        return f"IG_CAROUSEL_LIVE:{pub['id']}"

    raise ValueError(f"Unsupported media_type: {media_type}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Stage, preview, draft, approve, and publish IG & FB organic posts safely.")
    parser.add_argument("--action", default="stage", choices=["stage", "push-fb-draft", "approve", "publish-approved"])
    parser.add_argument("--post-id", default="", help="Queue post_id for approve or publish-approved")
    parser.add_argument("--sku-id", default="hero-product-a")
    parser.add_argument("--platforms", default="IG+FB", help="IG+FB, IG, or FB")
    parser.add_argument("--media-type", default="IMAGE", choices=["IMAGE", "CAROUSEL", "REELS"])
    parser.add_argument("--media-path", default="", help="Local media path (comma-separated for CAROUSEL)")
    parser.add_argument("--public-url", default="", help="Public HTTPS URL(s) required for Instagram (comma-separated for CAROUSEL)")
    parser.add_argument("--auto-shopify-cdn", action="store_true", help="Upload local approved media into Shopify Content -> Files CDN (not storefront) to auto-fill IG HTTPS URLs")
    parser.add_argument("--caption", default="")
    parser.add_argument("--schedule-time", default="", help="Optional schedule time e.g. '2026-06-15 19:00'")
    parser.add_argument("--confirm-live", action="store_true", help="Required safety flag for publish-approved")
    parser.add_argument("--dry-run", action="store_true", help="Validate containers/tokens without publishing live")
    args = parser.parse_args()

    ensure_queue_csv()
    env = load_env()
    token = env.get("META_ACCESS_TOKEN", "")

    def _maybe_shopify_upload(local_paths: List[str], dry_run: bool = False) -> List[str]:
        from shopify_connector import action_upload_file, resolve_shopify_credentials
        domain, s_tok, _ = resolve_shopify_credentials(env)
        return [action_upload_file(domain, s_tok, lp, dry_run=dry_run) for lp in local_paths]

    if args.action in ("stage", "push-fb-draft"):
        if not args.media_path or not args.caption:
            raise ValueError("--media-path and --caption are required for stage / push-fb-draft.")
        local_paths = [p.strip() for p in args.media_path.split(",") if p.strip()]
        public_url_val = args.public_url
        if args.auto_shopify_cdn and not public_url_val:
            public_url_val = ",".join(_maybe_shopify_upload(local_paths, dry_run=args.dry_run))
        post_id = f"POST-{int(time.time())}"
        meta_ids = ""
        fb_mode = "LOCAL_ONLY"
        if args.action == "push-fb-draft":
            if not token:
                raise RuntimeError("META_ACCESS_TOKEN not set in .env.")
            page_id, page_tok, _ = discover_meta_ids(token, env)
            meta_ids = publish_facebook(page_id, page_tok, args.media_type, local_paths, args.caption, mode="draft")
            fb_mode = "UNPUBLISHED_DRAFT (Meta Business Suite)"

        rows = read_queue()
        rows.append({
            "post_id": post_id,
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "scheduled_time_ist": args.schedule_time or "Immediate upon approval",
            "sku_id": args.sku_id,
            "platforms": args.platforms,
            "media_type": args.media_type,
            "local_media_path": args.media_path,
            "public_media_url": public_url_val,
            "caption": args.caption,
            "approval_status": "PENDING_APPROVAL",
            "fb_review_mode": fb_mode,
            "meta_post_ids": meta_ids,
            "preview_notes": "Review in outputs/social_queue_preview.html before approving",
        })
        write_queue(rows)
        print(f"[OK] Staged {post_id} in {QUEUE_CSV} (Status: PENDING_APPROVAL)")
        build_html_preview()
        return

    if args.action == "approve":
        if not args.post_id:
            raise ValueError("--post-id is required for --action approve.")
        rows = read_queue()
        found = False
        for r in rows:
            if r.get("post_id") == args.post_id:
                r["approval_status"] = "APPROVED"
                r["preview_notes"] = f"Approved on {datetime.now().strftime('%Y-%m-%d %H:%M')}"
                found = True
        if not found:
            raise KeyError(f"Post ID '{args.post_id}' not found in {QUEUE_CSV}")
        write_queue(rows)
        build_html_preview()
        print(f"[OK] Marked {args.post_id} as APPROVED (still NOT published yet).")
        return

    if args.action == "publish-approved":
        if not args.post_id:
            raise ValueError("--post-id is required for --action publish-approved.")
        if not args.confirm_live and not args.dry_run:
            raise PermissionError("Refusing to publish: pass --confirm-live (after user approval) or --dry-run.")

        rows = read_queue()
        target = next((r for r in rows if r.get("post_id") == args.post_id), None)
        if not target:
            raise KeyError(f"Post ID '{args.post_id}' not found in {QUEUE_CSV}")
        if target.get("approval_status") != "APPROVED":
            raise PermissionError(f"Post '{args.post_id}' is '{target.get('approval_status')}', must be 'APPROVED' first.")
        if not token:
            raise RuntimeError("META_ACCESS_TOKEN not set in .env.")

        page_id, page_tok, ig_id = discover_meta_ids(token, env)
        platforms = target.get("platforms", "IG+FB").upper()
        media_type = target.get("media_type", "IMAGE")
        local_paths = [p.strip() for p in (target.get("local_media_path") or "").split(",") if p.strip()]
        public_urls = [u.strip() for u in (target.get("public_media_url") or args.public_url).split(",") if u.strip()]
        caption = target.get("caption", "")

        results: List[str] = []
        if "FB" in platforms:
            if args.dry_run:
                results.append(f"FB_DRYRUN_READY:{page_id}")
            else:
                sched_ts = parse_ist_to_unix(target.get("scheduled_time_ist", "")) if "IST" in target.get("scheduled_time_ist", "") else None
                fb_mode = "scheduled" if sched_ts else "live"
                results.append(publish_facebook(page_id, page_tok, media_type, local_paths, caption, mode=fb_mode, schedule_unix=sched_ts))

        if "IG" in platforms:
            if not public_urls and args.auto_shopify_cdn and local_paths:
                if args.dry_run:
                    _maybe_shopify_upload(local_paths, dry_run=True)
                    results.append(f"IG_DRYRUN_SHOPIFY_CDN_READY:{ig_id}")
                else:
                    public_urls = _maybe_shopify_upload(local_paths, dry_run=False)
                    target["public_media_url"] = ",".join(public_urls)
                    results.append(publish_instagram(ig_id, token, media_type, public_urls, caption, dry_run=False))
            else:
                results.append(publish_instagram(ig_id, token, media_type, public_urls, caption, dry_run=args.dry_run))

        if not args.dry_run:
            target["approval_status"] = "PUBLISHED"
            target["meta_post_ids"] = " | ".join(results)
            write_queue(rows)
            build_html_preview()
        print("[OK] Result:", " | ".join(results))


if __name__ == "__main__":
    main()
