#!/usr/bin/env python3
"""Read-only On-Demand Red-Flag Sentinel (`scripts/red_flag_watch.py`).

Checks Shopify catalog/pricing health, missing SKU visual assets, Social/WhatsApp
queues, stale approvals, and boolean `.env` key availability (NEVER reads, prints,
or logs raw secret values — directs users to `.env.example`).
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import ops  # noqa: E402

RULES_PATH = ROOT / "ops" / "red_flag_rules.json"


def check_env_presence(rules: Dict[str, Any]) -> Dict[str, bool]:
    """Boolean-only .env key availability check (zero secret exposure)."""
    env_path = ROOT / ".env"
    present: Dict[str, bool] = {}
    if env_path.exists():
        for raw in env_path.read_text(encoding="utf-8", errors="ignore").splitlines():
            s = raw.strip()
            if s and not s.startswith("#") and "=" in s:
                k, v = s.split("=", 1)
                val = v.strip().strip('"').strip("'")
                present[k.strip()] = bool(val) and not val.startswith("your_")
    studio_rules = rules.get("thresholds", {}).get("studio_ops", {})
    status: Dict[str, bool] = {}
    for k in studio_rules.get("optional_env_keys", []):
        status[k] = bool(present.get(k) or os.environ.get(k))
    shopify_keys = studio_rules.get("shopify_env_any_of", [])
    if shopify_keys:
        status["SHOPIFY_AUTH"] = any(bool(present.get(k) or os.environ.get(k)) for k in shopify_keys)
    return status


def collect_flags(rules: Dict[str, Any]) -> List[Dict[str, str]]:
    findings: List[Dict[str, str]] = []
    th = rules.get("thresholds", {})

    # 1. Shopify pricing bugs & missing SKU assets
    products_path = ROOT / "brand" / "products.json"
    if products_path.exists():
        prods = json.loads(products_path.read_text(encoding="utf-8"))
        bugs = int(prods.get("pricing_bugs_count", 0) or 0)
        if bugs > int(th.get("shopify", {}).get("max_pricing_bugs", 0)):
            findings.append({
                "category": "shopify",
                "severity": "critical",
                "title": f"Shopify pricing_bugs_count is {bugs}",
                "detail": "brand/products.json reports inverted compare-at or pricing bugs.",
                "owning_pod": "execution-pod",
                "owner_hat": "CEO",
                "proposed_fix": "Run shopify-store audit and fix pricing in Shopify Admin before spending on ads.",
            })

    sku_assets_path = ROOT / "brand" / "sku_assets.json"
    if sku_assets_path.exists() and th.get("shopify", {}).get("require_hero_sku_assets", True):
        sku_assets = json.loads(sku_assets_path.read_text(encoding="utf-8"))
        missing = sku_assets.get("missing_assets", [])
        if missing:
            findings.append({
                "category": "shopify",
                "severity": "medium",
                "title": "Missing HD packaging/cutouts for catalog SKUs",
                "detail": f"{len(missing)} SKUs missing assets: {', '.join(missing[:6])}",
                "owning_pod": "creative-pod",
                "owner_hat": "Graphic Designer",
                "proposed_fix": "Drop studio photos or cutouts into brand/inputs/graphic_designer/new_cutouts_or_photos/ and run brand-setup.",
            })

    # 2. Social & WhatsApp failure checks
    social_csv = ROOT / "outputs" / "social" / "social_schedule_queue.csv"
    if social_csv.exists() and th.get("channels", {}).get("flag_failed_scheduled_posts", True):
        for row in ops.read_csv(social_csv):
            if "fail" in (row.get("approval_status", "") + row.get("preview_notes", "")).lower():
                findings.append({
                    "category": "social",
                    "severity": "high",
                    "title": f"Social queue failure on {row.get('post_id', 'post')}",
                    "detail": row.get("preview_notes", "Scheduled post error"),
                    "owning_pod": "execution-pod",
                    "owner_hat": "CEO",
                    "proposed_fix": "Inspect outputs/social/social_schedule_queue.csv and re-stage media.",
                })

    wa_log = ROOT / "outputs" / "whatsapp" / "whatsapp_sent_log.csv"
    if wa_log.exists() and th.get("channels", {}).get("flag_whatsapp_send_failures", True):
        fails = [r for r in ops.read_csv(wa_log) if r.get("status", "").lower() in {"failed", "error"}]
        if fails:
            findings.append({
                "category": "messaging",
                "severity": "high",
                "title": f"{len(fails)} WhatsApp live send error(s)",
                "detail": fails[0].get("error", "Check WhatsApp Cloud API log"),
                "owning_pod": "execution-pod",
                "owner_hat": "CEO",
                "proposed_fix": "Inspect outputs/whatsapp/whatsapp_sent_log.csv and template status.",
            })

    # 3. Studio Ops: stale pending approvals
    max_wait_h = float(th.get("studio_ops", {}).get("approval_waiting_max_hours", 48))
    now = dt.datetime.now(dt.timezone.utc)
    for run_json in (ROOT / "outputs").glob("*/RUN.json"):
        try:
            rdata = json.loads(run_json.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
        if rdata.get("is_demo"):
            continue
        if rdata.get("status") == "Awaiting-Approval" and rdata.get("updated_at"):
            try:
                upd = dt.datetime.fromisoformat(rdata["updated_at"])
                if upd.tzinfo is None:
                    upd = upd.replace(tzinfo=dt.timezone.utc)
                age_h = (now - upd).total_seconds() / 3600.0
                if age_h > max_wait_h:
                    findings.append({
                        "category": "studio_ops",
                        "severity": "high",
                        "title": f"Approval waiting >{int(max_wait_h)}h on {rdata.get('work_item_id')}",
                        "detail": f"Run {rdata.get('run_id')} waiting {age_h:.1f}h at Gate {rdata.get('current_gate')}.",
                        "owning_pod": rdata.get("pod", "creative-pod"),
                        "owner_hat": "CEO",
                        "proposed_fix": "Review item in http://localhost:8765 or ops/approvals.csv.",
                    })
            except ValueError:
                pass

    return findings


def sync_findings(findings: List[Dict[str, str]]) -> Dict[str, Any]:
    rows = ops.read_csv(ops.RED_FLAGS_CSV)
    existing_open = {r["title"]: r for r in rows if r.get("status") == "Open"}
    added = []
    for f in findings:
        if f["title"] in existing_open:
            continue
        rf_id = ops.next_id(rows, "RF")
        row = {
            "id": rf_id,
            "created_at": ops.now_iso(),
            "category": f["category"],
            "severity": f["severity"],
            "title": f["title"],
            "detail": f["detail"],
            "owning_pod": f["owning_pod"],
            "owner_hat": f["owner_hat"],
            "proposed_fix": f["proposed_fix"],
            "status": "Open",
            "resolved_at": "",
        }
        rows.append(row)
        added.append(row)
    ops.write_csv(ops.RED_FLAGS_CSV, ops.RED_FLAG_FIELDS, rows)
    return {
        "open_total": sum(1 for r in rows if r.get("status") == "Open"),
        "newly_added": len(added),
        "open_flags": [r for r in rows if r.get("status") == "Open"],
    }


def render_markdown(summary: Dict[str, Any], env_status: Dict[str, bool]) -> str:
    lines = [
        f"# Studio Health & Red-Flag Report (`{ops.today_iso()}`)",
        "",
        "## Optional Connector Readiness (`.env` — Boolean Only)",
    ]
    for k, ok in env_status.items():
        lines.append(f"- `{k}`: {'Connected' if ok else 'Not configured (optional — copy `.env.example` to `.env` to enable)'}")
    lines.extend(["", f"## Open Red Flags ({summary['open_total']})"])
    if not summary["open_flags"]:
        lines.append("- None — all automated checks passed.")
    else:
        for f in summary["open_flags"]:
            lines.append(
                f"- **{f['id']} [{f['severity'].upper()}]** `{f['title']}` ({f['owning_pod']} / {f['owner_hat']}): "
                f"{f['detail']} — *Fix:* {f['proposed_fix']}"
            )
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Run read-only Studio Red-Flag Watch")
    parser.add_argument("--mode", default="check", choices=["check", "daily", "audit"])
    parser.add_argument("--out", default="", help="Optional markdown summary output path")
    args = parser.parse_args()

    rules = json.loads(RULES_PATH.read_text(encoding="utf-8")) if RULES_PATH.exists() else {}
    env_status = check_env_presence(rules)
    findings = collect_flags(rules)
    summary = sync_findings(findings)
    summary["env_status"] = env_status
    summary["mode"] = args.mode

    if args.out:
        out_p = Path(args.out) if Path(args.out).is_absolute() else ROOT / args.out
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(render_markdown(summary, env_status), encoding="utf-8")

    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
