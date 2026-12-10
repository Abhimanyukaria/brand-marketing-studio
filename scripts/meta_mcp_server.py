#!/usr/bin/env python3
"""
Your Brand — Unified Meta MCP Server (Bridges Option 1 + Option 3)
1. Option 1 (Official Meta Hosted Ads MCP Proxy):
   When META_ACCESS_TOKEN is present in .env, automatically forwards MCP requests
   with `Authorization: Bearer <META_ACCESS_TOKEN>` to `https://mcp.facebook.com/ads`,
   unlocking all of Meta's official hosted Ads MCP tools without exposing your token!
2. Option 3 (Local Container Tools for File Uploads, RC/VC/LC/PC Carousels & Organic Posting):
   - meta_verify_connection
   - meta_create_campaign (RC / VC / LC / PC — Static, Video, Carousel 2-10 cards in PAUSED mode)
   - meta_stage_organic_post (IG & FB Organic Posts, Carousels, Reels + FB Business Suite Drafts)
   - meta_call_official_ads_mcp (Direct authenticated passthrough to https://mcp.facebook.com/ads)
"""
import sys
import os
import json
import subprocess
import requests

WORKSPACE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(WORKSPACE_DIR)
OFFICIAL_META_MCP_URL = "https://mcp.facebook.com/ads"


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


LOCAL_TOOLS = [
    {
        "name": "meta_verify_connection",
        "description": "Verify META_ACCESS_TOKEN from .env (without ever printing the token) and auto-discover FB_PAGE_ID, IG_USER_ID, META_AD_ACCOUNT_ID, and META_PIXEL_ID.",
        "inputSchema": {
            "type": "object",
            "properties": {},
            "required": []
        }
    },
    {
        "name": "meta_create_campaign",
        "description": "Create an Official Meta Ads campaign in PAUSED review mode for RC (Reach), VC (Views Campaign), LC (Link Clicks/Leads), or PC (Purchase Conversions) using static, video, or carousel (2-10 cards) format.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "campaign_type": {
                    "type": "string",
                    "enum": ["RC", "VC", "LC", "PC"],
                    "description": "RC = Reach, VC = Views Campaign, LC = Link Clicks/Leads, PC = Purchase Conversions"
                },
                "ad_format": {
                    "type": "string",
                    "enum": ["static", "video", "carousel", "catalog"],
                    "description": "Creative format: static, video, carousel (2-10 cards), or catalog (Dynamic Product Ad / Advantage+ Catalog)"
                },
                "sku_id": {"type": "string", "description": "SKU slug, e.g., hero-product-a"},
                "product_name": {"type": "string", "description": "Product display name"},
                "daily_budget": {"type": "integer", "description": "Daily budget in brand currency"},
                "daily_budget_inr": {"type": "integer", "description": "Daily budget (compatibility alias for daily_budget)"},
                "media_path": {"type": "string", "description": "Path to static image or video file"},
                "carousel_media": {"type": "string", "description": "Comma-separated list of 2-10 media paths for carousel format"},
                "carousel_headlines": {"type": "string", "description": "Pipe-separated (|) headlines per carousel card"},
                "headline": {"type": "string", "description": "Ad headline"},
                "primary_text": {"type": "string", "description": "Ad primary text"},
                "catalog_id": {"type": "string", "description": "Optional Meta Product Catalog ID"},
                "product_set_id": {"type": "string", "description": "Optional existing Meta Product Set ID to attach"},
                "product_set_skus": {"type": "string", "description": "Comma-separated SKU handles/IDs from brand/products.json to stage/create a Product Set"},
                "product_set_name": {"type": "string", "description": "Optional name for a new Product Set"},
                "catalog_mode": {"type": "string", "enum": ["none", "prospecting", "retargeting"], "description": "none, prospecting (Advantage+ Catalog broad), or retargeting (DPA ViewContent/AddToCart)"},
                "retargeting_days": {"type": "integer", "description": "Lookback window in days for Dynamic Retargeting (default 30)"},
                "stage_only": {"type": "boolean", "description": "If true, saves blueprint locally without pushing to Meta API"},
                "age_min": {"type": "integer", "description": "Minimum target age (default 21)"},
                "age_max": {"type": "integer", "description": "Maximum target age (default 55)"},
                "gender": {"type": "string", "enum": ["all", "women", "men"], "description": "Target gender"},
                "strict_audience": {"type": "boolean", "description": "If true, disables Advantage+ audience expansion"}
            },
            "required": ["campaign_type"]
        }
    },
    {
        "name": "meta_manage_product_sets",
        "description": "Inspect Meta Shopify-synced Product Catalogs, list items/sets, or create/modify focused Product Sets from brand/products.json SKUs.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "action": {"type": "string", "enum": ["list-catalogs", "list-sets", "list-products", "create-set", "update-set"]},
                "catalog_id": {"type": "string"},
                "product_set_id": {"type": "string"},
                "name": {"type": "string"},
                "skus": {"type": "string", "description": "Comma-separated SKU handles, titles, or product group IDs"},
                "add_skus": {"type": "string"},
                "remove_skus": {"type": "string"},
                "dry_run": {"type": "boolean"}
            },
            "required": ["action"]
        }
    },
    {
        "name": "meta_stage_organic_post",
        "description": "Stage an Instagram/Facebook organic post, carousel, or Reel in the local approval queue or push as an unpublished DRAFT to Facebook Business Suite.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "enum": ["stage", "push-fb-draft", "approve"],
                    "description": "stage = local review queue, push-fb-draft = push unpublished draft to Meta Business Suite, approve = mark staged post APPROVED (never publishes live)"
                },
                "post_id": {"type": "string", "description": "Required when action is 'approve'"},
                "sku_id": {"type": "string"},
                "platforms": {"type": "string", "description": "IG+FB, IG, or FB"},
                "media_type": {"type": "string", "enum": ["IMAGE", "CAROUSEL", "REELS"]},
                "media_path": {"type": "string"},
                "public_url": {"type": "string", "description": "Public HTTPS URL(s) required for Instagram publishing"},
                "caption": {"type": "string"},
                "schedule_time": {"type": "string", "description": "Scheduled time, e.g. '2026-06-15 19:00'"}
            },
            "required": ["media_type", "caption"]
        }
    },
    {
        "name": "meta_call_official_ads_mcp",
        "description": "Option 1 Bridge: Calls Meta's Official Hosted Ads MCP Server (https://mcp.facebook.com/ads) directly using the META_ACCESS_TOKEN from .env (attaching Authorization: Bearer header automatically).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "mcp_method": {
                    "type": "string",
                    "description": "JSON-RPC method to send to https://mcp.facebook.com/ads (e.g. 'tools/list' or 'tools/call')"
                },
                "mcp_params": {
                    "type": "object",
                    "description": "Parameters object for the remote MCP call"
                }
            },
            "required": ["mcp_method"]
        }
    }
]


def run_script(cmd_args):
    proc = subprocess.run(
        [sys.executable] + cmd_args,
        cwd=WORKSPACE_DIR,
        capture_output=True,
        text=True,
        encoding="utf-8"
    )
    out = (proc.stdout or "") + ("\n" + proc.stderr if proc.stderr else "")
    return out.strip()


def call_remote_meta_mcp(method, params=None):
    env = load_env()
    token = env.get("META_ACCESS_TOKEN", "")
    if not token or token.startswith("YOUR_"):
        return {"error": "META_ACCESS_TOKEN not yet set in .env. Once added, this bridges directly to https://mcp.facebook.com/ads."}
    try:
        r = requests.post(
            OFFICIAL_META_MCP_URL,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {token}"
            },
            json={
                "jsonrpc": "2.0",
                "id": 1,
                "method": method,
                "params": params or {}
            },
            timeout=25
        )
        return r.json()
    except Exception as e:
        return {"error": str(e)}


def get_combined_tools():
    tools = list(LOCAL_TOOLS)
    env = load_env()
    token = env.get("META_ACCESS_TOKEN", "")
    if token and not token.startswith("YOUR_"):
        remote = call_remote_meta_mcp("tools/list", {})
        remote_tools = (remote.get("result") or {}).get("tools") or []
        existing_names = {t["name"] for t in tools}
        for rt in remote_tools:
            if rt.get("name") and rt["name"] not in existing_names:
                tools.append(rt)
    return tools


def handle_call_tool(params):
    name = params.get("name")
    args = params.get("arguments") or {}

    if name == "meta_verify_connection":
        output = run_script(["scripts/meta_verify_and_discover.py"])
        return {"content": [{"type": "text", "text": output}]}

    elif name == "meta_create_campaign":
        cmd = [
            "scripts/meta_ads_campaign_builder.py",
            "--type", args.get("campaign_type", "VC"),
            "--format", args.get("ad_format", "static")
        ]
        for k, flag in [
            ("sku_id", "--sku-id"),
            ("product_name", "--product-name"),
            ("daily_budget", "--daily-budget"),
            ("daily_budget_inr", "--daily-budget"),
            ("media_path", "--media-path"),
            ("carousel_media", "--carousel-media"),
            ("carousel_headlines", "--carousel-headlines"),
            ("headline", "--headline"),
            ("primary_text", "--primary-text"),
            ("catalog_id", "--catalog-id"),
            ("product_set_id", "--product-set-id"),
            ("product_set_skus", "--product-set-skus"),
            ("product_set_name", "--product-set-name"),
            ("catalog_mode", "--catalog-mode"),
            ("retargeting_days", "--retargeting-days"),
            ("age_min", "--age-min"),
            ("age_max", "--age-max"),
            ("gender", "--gender")
        ]:
            if args.get(k) is not None and args.get(k) != "":
                cmd += [flag, str(args[k])]
        if args.get("strict_audience"):
            cmd.append("--strict-audience")
        if args.get("stage_only"):
            cmd.append("--stage-only")

        output = run_script(cmd)
        return {"content": [{"type": "text", "text": output}]}

    elif name == "meta_manage_product_sets":
        cmd = ["scripts/meta_catalog_manager.py", "--action", args.get("action", "list-sets")]
        for k, flag in [
            ("catalog_id", "--catalog-id"),
            ("product_set_id", "--product-set-id"),
            ("name", "--name"),
            ("skus", "--skus"),
            ("add_skus", "--add-skus"),
            ("remove_skus", "--remove-skus"),
        ]:
            if args.get(k):
                cmd += [flag, str(args[k])]
        if args.get("dry_run"):
            cmd.append("--dry-run")
        output = run_script(cmd)
        return {"content": [{"type": "text", "text": output}]}

    elif name == "meta_stage_organic_post":
        cmd = [
            "scripts/meta_organic_scheduler.py",
            "--action", args.get("action", "stage"),
            "--media-type", args.get("media_type", "IMAGE"),
            "--caption", args.get("caption", "")
        ]
        for k, flag in [
            ("post_id", "--post-id"),
            ("sku_id", "--sku-id"),
            ("platforms", "--platforms"),
            ("media_path", "--media-path"),
            ("public_url", "--public-url"),
            ("schedule_time", "--schedule-time")
        ]:
            if args.get(k):
                cmd += [flag, str(args[k])]

        output = run_script(cmd)
        return {"content": [{"type": "text", "text": output}]}

    elif name == "meta_call_official_ads_mcp":
        res = call_remote_meta_mcp(args.get("mcp_method", "tools/list"), args.get("mcp_params") or {})
        return {"content": [{"type": "text", "text": json.dumps(res, indent=2)}]}

    else:
        # Automatic passthrough to Option 1 (https://mcp.facebook.com/ads) for any official remote tool!
        res = call_remote_meta_mcp("tools/call", {"name": name, "arguments": args})
        if "result" in res:
            return res["result"]
        return {"content": [{"type": "text", "text": json.dumps(res, indent=2)}]}


def main():
    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except Exception:
            continue

        method = msg.get("method", "")
        req_id = msg.get("id")

        if method == "initialize":
            resp = {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": "meta-ads-mcp", "version": "1.1.0"}
                }
            }
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()

        elif method == "notifications/initialized":
            continue

        elif method == "tools/list":
            resp = {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"tools": get_combined_tools()}
            }
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()

        elif method == "tools/call":
            result = handle_call_tool(msg.get("params") or {})
            resp = {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": result
            }
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()

        elif req_id is not None:
            resp = {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {}
            }
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
