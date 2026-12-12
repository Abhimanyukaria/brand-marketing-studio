"""WhatsApp Cloud API repurchase reminder planner, queue previewer, mock tester, and sender."""
from __future__ import annotations

import argparse
import csv
import html
import json
import os
import re
import sys
import time
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

from compliance_check import assert_copy_compliant, assert_not_placeholder  # noqa: E402
from http_client import meta_graph_url, request_with_retry  # noqa: E402
from human_gate import require_human_approval  # noqa: E402

RULES_PATH = "brand/whatsapp_repurchase_rules.json"
TOKENS_PATH = "brand/brand_tokens.json"
SUPPRESSION_CSV = "brand/inputs/whatsapp/opt_out_suppression.csv"
QUEUE_CSV = "outputs/whatsapp_repurchase_queue.csv"
LIVE_LOG_CSV = "outputs/whatsapp_sent_log.csv"
MOCK_LOG_CSV = "outputs/whatsapp_mock_log.csv"
PREVIEW_HTML = "outputs/whatsapp_queue_preview.html"
PLAN_REPORT_MD = "outputs/whatsapp_plan_report.md"

SUPPRESSION_HEADERS = ["phone_e164", "opted_out_at", "reason"]

QUEUE_HEADERS = [
    "reminder_id", "created_at", "as_of_date", "order_id", "customer_name",
    "phone_e164", "sku_id", "product_name", "purchase_date", "qty",
    "repurchase_days", "days_since_purchase", "template_name", "language_code",
    "offer_hook", "product_url", "preview_text", "approval_status", "send_mode",
    "meta_message_id", "notes",
]

LOG_HEADERS = [
    "timestamp_utc", "mode", "reminder_id", "order_id", "phone_e164",
    "sku_id", "status", "meta_message_id", "error",
]


def now_utc_str() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def load_env(path: str = ".env") -> Dict[str, str]:
    """Read key-value pairs silently from .env without printing secrets."""
    env: Dict[str, str] = {}
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                s = line.strip()
                if s and not s.startswith("#") and "=" in s:
                    k, v = s.split("=", 1)
                    env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def load_brand_tokens(path: str = TOKENS_PATH) -> Dict[str, Any]:
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}


def resolve_default_country_code(rules_cfg: Dict[str, Any], env: Optional[Dict[str, str]] = None) -> str:
    """Resolve explicit country calling code (digits only, e.g. '91', '1', '44'). Never guesses '1'."""
    tokens = load_brand_tokens()
    e = env if env is not None else load_env()
    raw = (
        str(rules_cfg.get("defaults", {}).get("country_code", "") or "").strip()
        or str(tokens.get("default_country_code", "") or "").strip()
        or str(e.get("DEFAULT_COUNTRY_CODE", "") or os.environ.get("DEFAULT_COUNTRY_CODE", "")).strip()
    )
    return re.sub(r"\D", "", raw)


def ensure_csv(path: str, headers: List[str]) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    if not os.path.exists(path):
        with open(path, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow(headers)


def read_csv_rows(path: str, headers: List[str]) -> List[Dict[str, str]]:
    ensure_csv(path, headers)
    with open(path, "r", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write_csv_rows(path: str, headers: List[str], rows: List[Dict[str, str]]) -> None:
    ensure_csv(path, headers)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        for r in rows:
            writer.writerow({k: r.get(k, "") for k in headers})


def append_log(log_path: str, entry: Dict[str, str]) -> None:
    rows = read_csv_rows(log_path, LOG_HEADERS)
    rows.append(entry)
    write_csv_rows(log_path, LOG_HEADERS, rows)


def load_suppressed_phones(path: str = SUPPRESSION_CSV) -> Set[str]:
    rows = read_csv_rows(path, SUPPRESSION_HEADERS)
    out: Set[str] = set()
    for r in rows:
        digits = re.sub(r"\D", "", r.get("phone_e164", "") or "")
        if digits:
            out.add(digits)
    return out


def action_record_opt_out(phone: str, reason: str = "STOP") -> None:
    digits = re.sub(r"\D", "", phone or "")
    if not (10 <= len(digits) <= 15):
        raise ValueError(f"Invalid E.164 phone for opt-out suppression: '{phone}' (include country code, e.g. +447700900123)")
    rows = read_csv_rows(SUPPRESSION_CSV, SUPPRESSION_HEADERS)
    if any(re.sub(r"\D", "", r.get("phone_e164", "")) == digits for r in rows):
        print(f"[OK] +{digits} is already on the STOP suppression list ({SUPPRESSION_CSV}).")
        return
    rows.append({"phone_e164": digits, "opted_out_at": now_utc_str(), "reason": reason or "STOP"})
    write_csv_rows(SUPPRESSION_CSV, SUPPRESSION_HEADERS, rows)
    print(f"[OK] Recorded STOP opt-out for +{digits} in {SUPPRESSION_CSV}.")


def load_rules(path: str = RULES_PATH) -> Dict[str, Any]:
    if not os.path.exists(path):
        raise FileNotFoundError(f"Missing rules config: {path}")
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def resolve_rule(rules_cfg: Dict[str, Any], sku_id: str) -> Dict[str, Any]:
    merged = dict(rules_cfg.get("defaults", {}))
    sku_rule = rules_cfg.get("rules", {}).get(sku_id, {})
    merged.update(sku_rule)
    merged.setdefault("product_name", sku_id.replace("-", " ").title())
    merged.setdefault("product_url", "")
    merged.setdefault("enabled", True)
    return merged


def normalize_phone(raw_phone: str, default_cc: str = "") -> Optional[str]:
    """Normalize phone numbers to E.164 digits (without leading '+').

    Never guesses US '+1': if a local number lacks an explicit `+` or `00` prefix
    and `default_cc` is empty, raises ValueError instructing the user to configure
    `country_code` in `brand/whatsapp_repurchase_rules.json` or `.env`.
    """
    raw = (raw_phone or "").strip()
    if not raw:
        return None
    has_intl_prefix = raw.startswith("+") or re.sub(r"[^\d+]", "", raw).startswith("00")
    digits = re.sub(r"\D", "", raw)
    if digits.startswith("00"):
        digits = digits[2:]
        has_intl_prefix = True

    cc = re.sub(r"\D", "", default_cc or "")
    if not has_intl_prefix:
        if len(digits) == 11 and digits.startswith("0"):
            if not cc:
                raise ValueError(
                    f"Local phone '{raw_phone}' has no country code (+/00) and DEFAULT_COUNTRY_CODE is unset. "
                    f"Set defaults.country_code in {RULES_PATH} or DEFAULT_COUNTRY_CODE in .env."
                )
            digits = cc + digits[1:]
        elif len(digits) == 10:
            if not cc:
                raise ValueError(
                    f"10-digit local phone '{raw_phone}' has no country code (+/00) and DEFAULT_COUNTRY_CODE is unset. "
                    f"Set defaults.country_code in {RULES_PATH} or DEFAULT_COUNTRY_CODE in .env (never silently assuming +1)."
                )
            digits = cc + digits
        elif cc and not digits.startswith(cc) and len(digits) < 11:
            return None

    if not (11 <= len(digits) <= 15):
        return None
    if digits.startswith("91") and len(digits) != 12:
        return None
    if digits.startswith("1") and len(digits) != 11:
        return None
    return digits


def is_opted_in(val: str) -> bool:
    return (val or "").strip().lower() in {"1", "true", "yes", "opted_in"}


def parse_date(val: str) -> Optional[date]:
    s = (val or "").strip()[:10]
    try:
        return datetime.strptime(s, "%Y-%m-%d").date()
    except ValueError:
        return None


def build_preview_text(
    customer_name: str, product_name: str, repurchase_days: int, offer_hook: str, product_url: str
) -> str:
    first_name = (customer_name or "there").strip().split()[0]
    link_part = f" Reorder here: {product_url}" if product_url else ""
    return (
        f"Hi {first_name}, it has been ~{repurchase_days} days since your {product_name} order â€” "
        f"time for a fresh restock to keep your routine consistent. {offer_hook}.{link_part} "
        f"Reply STOP to opt out."
    )


def build_cloud_payload(row: Dict[str, str]) -> Dict[str, Any]:
    """Build an official Meta WhatsApp Cloud API template message payload."""
    first_name = (row.get("customer_name") or "Friend").strip().split()[0]
    params = [
        {"type": "text", "text": first_name},
        {"type": "text", "text": row.get("product_name", "")},
        {"type": "text", "text": str(row.get("repurchase_days", "45"))},
        {"type": "text", "text": row.get("offer_hook", "Fresh batch ready")},
        {"type": "text", "text": row.get("product_url", "") or "Direct Store"},
    ]
    return {
        "messaging_product": "whatsapp",
        "recipient_type": "individual",
        "to": row["phone_e164"],
        "type": "template",
        "template": {
            "name": row.get("template_name") or "repurchase_reminder_v1",
            "language": {"code": row.get("language_code") or "en"},
            "components": [{"type": "body", "parameters": params}],
        },
    }


def render_html_preview() -> None:
    rows = read_csv_rows(QUEUE_CSV, QUEUE_HEADERS)
    cards: List[str] = []
    for r in rows:
        status = r.get("approval_status", "PENDING_APPROVAL")
        color = "#D4AF37" if status == "PENDING_APPROVAL" else ("#2E8B57" if status in ("APPROVED", "SENT") else "#8B2635")
        cards.append(
            f"<div style='border:1px solid #D8C3A5;border-radius:12px;padding:16px;width:360px;background:#1A3C34;color:#FAF6F0;'>"
            f"<div style='display:flex;justify-content:space-between;align-items:center;'>"
            f"<strong>{html.escape(r.get('reminder_id', ''))}</strong>"
            f"<span style='background:{color};color:#12100E;padding:3px 10px;border-radius:12px;font-weight:700;font-size:12px;'>{html.escape(status)}</span>"
            f"</div>"
            f"<p style='font-size:13px;color:#E6D2B5;margin:8px 0 4px;'>{html.escape(r.get('customer_name', ''))} Â· +{html.escape(r.get('phone_e164', ''))}</p>"
            f"<p style='font-size:12px;color:#D8C3A5;margin:0 0 8px;'>SKU: {html.escape(r.get('product_name', ''))} (Freq: {html.escape(r.get('repurchase_days', ''))}d Â· Elapsed: {html.escape(r.get('days_since_purchase', ''))}d)</p>"
            f"<div style='background:#245247;padding:10px;border-radius:8px;font-size:13px;line-height:1.45;'>{html.escape(r.get('preview_text', ''))}</div>"
            f"<p style='font-size:11px;color:#D8C3A5;margin:8px 0 0;'>Template: {html.escape(r.get('template_name', ''))} | Order: {html.escape(r.get('order_id', ''))}</p>"
            f"</div>"
        )
    page = (
        "<!doctype html><html><head><meta charset='utf-8'><title>WhatsApp Repurchase Queue</title></head>"
        "<body style='font-family:Poppins,sans-serif;background:#12100E;color:#FAF6F0;padding:24px;'>"
        "<h1 style='color:#D4AF37;margin-top:0;'>WhatsApp Repurchase Reminder Queue</h1>"
        f"<p style='color:#D8C3A5;'>Total queued items: {len(rows)} Â· Live sends require explicit human approval</p>"
        f"<div style='display:flex;flex-wrap:wrap;gap:16px;'>{''.join(cards) or '<p>No reminders staged yet.</p>'}</div>"
        "</body></html>"
    )
    os.makedirs("outputs", exist_ok=True)
    with open(PREVIEW_HTML, "w", encoding="utf-8") as f:
        f.write(page)


def action_verify(env: Dict[str, str]) -> None:
    tok = env.get("WHATSAPP_CLOUD_TOKEN", "")
    phone_id = env.get("WHATSAPP_PHONE_NUMBER_ID", "")
    waba_id = env.get("WHATSAPP_BUSINESS_ACCOUNT_ID", "")
    if not tok or not phone_id:
        print("[NOT READY] Set WHATSAPP_CLOUD_TOKEN and WHATSAPP_PHONE_NUMBER_ID in .env (see .env.example).")
        print("            Offline planning & mock mode (--action plan-repurchase / --mock) work without API keys.")
        return
    graph_url = meta_graph_url(env)
    res = request_with_retry(
        "GET",
        f"{graph_url}/{phone_id}",
        params={"fields": "id,display_phone_number,verified_name,quality_rating,code_verification_status"},
        headers={"Authorization": f"Bearer {tok}"},
        timeout=20,
    ).json()
    if "error" in res:
        raise RuntimeError(f"WhatsApp API verify error: {res['error'].get('message', 'unknown')}")
    print(f"[OK] Connected WhatsApp Number: {res.get('verified_name')} ({res.get('display_phone_number')}) | Quality: {res.get('quality_rating')}")
    if waba_id:
        tpl = request_with_retry(
            "GET",
            f"{graph_url}/{waba_id}/message_templates",
            params={"fields": "name,status,category,language", "limit": 25},
            headers={"Authorization": f"Bearer {tok}"},
            timeout=20,
        ).json()
        approved = [f"{t.get('name')} ({t.get('language')})" for t in tpl.get("data", []) if t.get("status") == "APPROVED"]
        print(f"[OK] Approved Templates ({len(approved)}): {', '.join(approved) if approved else 'None yet'}")


def action_list_rules() -> None:
    cfg = load_rules()
    print("=== Default Repurchase Settings ===")
    print(json.dumps(cfg.get("defaults", {}), indent=2))
    print("\n=== Per-SKU Repurchase Rules ===")
    for sku, r in cfg.get("rules", {}).items():
        state = "ON " if r.get("enabled", True) else "OFF"
        print(f"  [{state}] {sku:<28} | {r.get('repurchase_days', 45):>3} days | tpl={r.get('template_name')} | {r.get('product_name')}")


def action_set_rule(args: argparse.Namespace) -> None:
    if not args.sku_id:
        raise ValueError("--sku-id is required for --action set-rule.")
    cfg = load_rules()
    rules = cfg.setdefault("rules", {})
    entry = rules.setdefault(args.sku_id, {"product_name": args.sku_id.replace("-", " ").title(), "enabled": True})
    if args.repurchase_days is not None:
        if args.repurchase_days < 7 or args.repurchase_days > 365:
            raise ValueError("--repurchase-days must be between 7 and 365.")
        entry["repurchase_days"] = args.repurchase_days
    if args.template_name:
        entry["template_name"] = args.template_name
    if args.offer_hook:
        assert_copy_compliant([args.offer_hook], context=f"WhatsApp offer_hook ({args.sku_id})")
        entry["offer_hook"] = args.offer_hook
    if args.enabled is not None:
        entry["enabled"] = args.enabled.lower() == "true"
    if args.country_code is not None:
        cfg.setdefault("defaults", {})["country_code"] = re.sub(r"\D", "", args.country_code)
    with open(RULES_PATH, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2, ensure_ascii=False)
    print(f"[OK] Updated repurchase rule for '{args.sku_id}': {json.dumps(entry)}")


def evaluate_purchase_row(
    row: Dict[str, str],
    as_of: date,
    rules_cfg: Dict[str, Any],
    default_cc: str,
    suppressed_phones: Set[str],
    latest_by_buyer_sku: Dict[Tuple[str, str], date],
    sent_keys: Set[Tuple[str, str, str]],
    sent_orders: Set[str],
    queued_orders: Set[str],
    last_sent_by_buyer_sku: Dict[Tuple[str, str], date],
    include_overdue: bool,
    sku_filter: str,
) -> Tuple[str, Optional[Dict[str, str]]]:
    order_id = (row.get("order_id") or "").strip()
    sku_id = (row.get("sku_id") or "").strip()
    if sku_filter and sku_id != sku_filter:
        return "FILTERED_SKU", None
    if not is_opted_in(row.get("opt_in", "")):
        return "OPTED_OUT", None

    phone_e164 = normalize_phone(row.get("phone", ""), default_cc)
    if not phone_e164:
        return "INVALID_PHONE", None
    if phone_e164 in suppressed_phones:
        return "SUPPRESSED_STOP_LIST", None

    rule = resolve_rule(rules_cfg, sku_id)
    if not rule.get("enabled", True):
        return "RULE_DISABLED", None

    p_date = parse_date(row.get("purchase_date", ""))
    if not p_date or p_date > as_of:
        return "INVALID_DATE", None

    newest = latest_by_buyer_sku.get((phone_e164, sku_id))
    if newest and newest > p_date:
        return "ALREADY_REPURCHASED", None

    if order_id in queued_orders:
        return "ALREADY_QUEUED", None
    if order_id in sent_orders or (order_id, sku_id, phone_e164) in sent_keys:
        return "ALREADY_REMINDED_ORDER", None

    qty = max(1, int(float(row.get("qty") or 1)))
    base_days = int(rule.get("repurchase_days", 45))
    cycle_days = base_days * qty if rule.get("scale_by_qty", True) else base_days
    window_days = int(rule.get("window_days", 14))
    elapsed = (as_of - p_date).days

    if elapsed < cycle_days:
        return "NOT_DUE_YET", None
    if not include_overdue and elapsed > (cycle_days + window_days):
        return "OUTSIDE_WINDOW_OVERDUE", None

    cooldown = int(rule.get("min_days_between_reminders", 14))
    last_sent = last_sent_by_buyer_sku.get((phone_e164, sku_id))
    if last_sent and (as_of - last_sent).days < cooldown:
        return "COOLDOWN_ACTIVE", None

    preview_text = build_preview_text(
        row.get("customer_name", ""), rule["product_name"], cycle_days, rule["offer_hook"], rule["product_url"]
    )
    assert_copy_compliant([rule.get("offer_hook", ""), preview_text], context=f"WhatsApp reminder ({sku_id})")

    return "DUE", {
        "order_id": order_id,
        "customer_name": (row.get("customer_name") or "").strip(),
        "phone_e164": phone_e164,
        "sku_id": sku_id,
        "product_name": rule["product_name"],
        "purchase_date": p_date.isoformat(),
        "qty": str(qty),
        "repurchase_days": str(cycle_days),
        "days_since_purchase": str(elapsed),
        "template_name": rule.get("template_name", "repurchase_reminder_v1"),
        "language_code": rule.get("language_code", "en"),
        "offer_hook": rule.get("offer_hook", ""),
        "product_url": rule.get("product_url", ""),
        "preview_text": preview_text,
    }


def action_plan_repurchase(args: argparse.Namespace, env: Dict[str, str]) -> None:
    if not os.path.exists(args.input_csv):
        raise FileNotFoundError(f"Purchase CSV not found: {args.input_csv}")

    as_of = parse_date(args.as_of_date) if args.as_of_date else datetime.now(timezone.utc).date()
    if not as_of:
        raise ValueError(f"Invalid --as-of-date: {args.as_of_date}")

    rules_cfg = load_rules()
    default_cc = re.sub(r"\D", "", args.country_code) if args.country_code else resolve_default_country_code(rules_cfg, env)
    suppressed_phones = load_suppressed_phones()

    with open(args.input_csv, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        fieldnames = set(reader.fieldnames or [])
        purchases = list(reader)

    if purchases and not ({"consent_timestamp", "consent_date", "opt_in_source"} & fieldnames):
        print(
            "[CONSENT AUDIT NOTICE] Purchase CSV has 'opt_in' boolean without 'consent_date'/'opt_in_source' columns. "
            "Recommended: export consent provenance columns from your CRM/checkout."
        )

    latest_by_buyer_sku: Dict[Tuple[str, str], date] = {}
    for p in purchases:
        ph = normalize_phone(p.get("phone", ""), default_cc)
        dt = parse_date(p.get("purchase_date", ""))
        sku = (p.get("sku_id") or "").strip()
        if ph and dt and sku and dt <= as_of:
            prev = latest_by_buyer_sku.get((ph, sku))
            if not prev or dt > prev:
                latest_by_buyer_sku[(ph, sku)] = dt

    log_path = MOCK_LOG_CSV if args.mode == "mock" else LIVE_LOG_CSV
    logs = read_csv_rows(log_path, LOG_HEADERS)
    sent_orders = {r.get("order_id", "") for r in logs if r.get("status") in ("SENT", "MOCK_SENT") and r.get("order_id")}
    sent_keys = {
        (r.get("order_id", ""), r.get("sku_id", ""), r.get("phone_e164", ""))
        for r in logs
        if r.get("status") in ("SENT", "MOCK_SENT")
    }
    last_sent_by_buyer_sku: Dict[Tuple[str, str], date] = {}
    for l in logs:
        if l.get("status") in ("SENT", "MOCK_SENT"):
            ts_val = l.get("timestamp_utc") or l.get("timestamp_ist") or ""
            dt = parse_date(ts_val)
            k = (l.get("phone_e164", ""), l.get("sku_id", ""))
            if dt and (k not in last_sent_by_buyer_sku or dt > last_sent_by_buyer_sku[k]):
                last_sent_by_buyer_sku[k] = dt

    queue_rows = read_csv_rows(QUEUE_CSV, QUEUE_HEADERS)
    queued_orders = {r.get("order_id", "") for r in queue_rows if r.get("approval_status") in ("PENDING_APPROVAL", "APPROVED")}

    decisions: Dict[str, int] = {}
    staged_now: List[str] = []
    base_ts = int(time.time())
    for idx, p in enumerate(purchases):
        reason, candidate = evaluate_purchase_row(
            p, as_of, rules_cfg, default_cc, suppressed_phones, latest_by_buyer_sku,
            sent_keys, sent_orders, queued_orders, last_sent_by_buyer_sku,
            args.include_overdue, args.sku_filter,
        )
        decisions[reason] = decisions.get(reason, 0) + 1
        if reason == "DUE" and candidate:
            rid = f"WA-{base_ts}-{idx + 1}"
            candidate.update({
                "reminder_id": rid,
                "created_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
                "as_of_date": as_of.isoformat(),
                "approval_status": "PENDING_APPROVAL",
                "send_mode": args.mode.upper(),
                "meta_message_id": "",
                "notes": "Review in outputs/whatsapp_queue_preview.html before approving",
            })
            queue_rows.append(candidate)
            queued_orders.add(candidate["order_id"])
            staged_now.append(rid)

    write_csv_rows(QUEUE_CSV, QUEUE_HEADERS, queue_rows)
    render_html_preview()

    report_lines = [
        "# WhatsApp Repurchase Plan Report",
        f"- **As-of Date:** {as_of.isoformat()} | **Mode:** `{args.mode}` | **Input CSV:** `{args.input_csv}`",
        f"- **Total Rows Evaluated:** {len(purchases)} | **Newly Staged (`PENDING_APPROVAL`):** {len(staged_now)}",
        "", "## Decision Breakdown", "", "| Outcome | Count |", "|---|---:|",
    ]
    for k, v in sorted(decisions.items()):
        report_lines.append(f"| {k} | {v} |")
    with open(PLAN_REPORT_MD, "w", encoding="utf-8") as f:
        f.write("\n".join(report_lines) + "\n")

    print(f"[OK] Evaluated {len(purchases)} row(s) as of {as_of.isoformat()} | Staged {len(staged_now)} DUE reminder(s): {staged_now}")
    print(f"     Breakdown: {decisions}")
    print(f"     Review HTML: {PREVIEW_HTML} | Report: {PLAN_REPORT_MD}")


def action_approve(args: argparse.Namespace) -> None:
    rows = read_csv_rows(QUEUE_CSV, QUEUE_HEADERS)
    if not args.reminder_id and not args.all_pending:
        raise ValueError("Pass --reminder-id <ID> (comma-separated allowed) or --all-pending.")
    targets = {x.strip() for x in args.reminder_id.split(",") if x.strip()} if args.reminder_id else set()
    matching = [
        r for r in rows
        if r.get("approval_status") == "PENDING_APPROVAL" and (args.all_pending or r.get("reminder_id") in targets)
    ]
    if not matching:
        raise KeyError("No matching PENDING_APPROVAL reminders found to approve.")

    gate_target = "ALL_PENDING_WHATSAPP" if args.all_pending else ",".join(sorted(r["reminder_id"] for r in matching))
    provenance = require_human_approval(gate_target, "Approve WhatsApp reminders")

    approved_ids: List[str] = []
    for r in matching:
        r["approval_status"] = "APPROVED"
        r["notes"] = f"Approved ({provenance}) on {now_utc_str()}"
        approved_ids.append(r["reminder_id"])

    write_csv_rows(QUEUE_CSV, QUEUE_HEADERS, rows)
    render_html_preview()
    print(f"[OK] Approved {len(approved_ids)} reminder(s): {approved_ids} (still NOT sent).")


def action_send_approved(args: argparse.Namespace, env: Dict[str, str]) -> None:
    if not (args.confirm_live or args.dry_run or args.mock):
        raise PermissionError("Refusing to send: pass --confirm-live (after human approval), --dry-run, or --mock.")

    rows = read_csv_rows(QUEUE_CSV, QUEUE_HEADERS)
    targets = {x.strip() for x in args.reminder_id.split(",") if x.strip()} if args.reminder_id else set()
    to_send = [
        r for r in rows
        if r.get("approval_status") == "APPROVED" and (not targets or r.get("reminder_id") in targets)
    ]
    if not to_send:
        raise RuntimeError("No APPROVED reminders found matching selection.")

    suppressed_phones = load_suppressed_phones()
    tok = env.get("WHATSAPP_CLOUD_TOKEN", "")
    phone_id = env.get("WHATSAPP_PHONE_NUMBER_ID", "")

    if args.confirm_live and not (args.dry_run or args.mock):
        gate_target = ",".join(sorted(r["reminder_id"] for r in to_send))
        require_human_approval(gate_target, "Live WhatsApp Cloud API broadcast")
        if not tok or not phone_id:
            raise RuntimeError("WHATSAPP_CLOUD_TOKEN and WHATSAPP_PHONE_NUMBER_ID must be set in .env for --confirm-live.")
        for r in to_send:
            assert_copy_compliant([r.get("offer_hook", ""), r.get("preview_text", "")], context=f"WhatsApp live send ({r['reminder_id']})")
            assert_not_placeholder(
                urls=[r.get("product_url", "")] if r.get("product_url") else [],
                texts=[r.get("product_name", ""), r.get("preview_text", "")],
                context=f"WhatsApp live send ({r['reminder_id']})",
            )

    graph_url = meta_graph_url(env)
    results: List[str] = []
    for r in to_send:
        rid = r["reminder_id"]
        ph = re.sub(r"\D", "", r.get("phone_e164", "") or "")
        if ph in suppressed_phones:
            r["approval_status"] = "SUPPRESSED_STOP"
            r["notes"] = f"Blocked at send time by STOP suppression list ({now_utc_str()})"
            if not args.dry_run:
                write_csv_rows(QUEUE_CSV, QUEUE_HEADERS, rows)
            results.append(f"SUPPRESSED_STOP:{rid}")
            continue

        # Crash-safe idempotency check right before each individual send
        active_log = MOCK_LOG_CSV if args.mock else LIVE_LOG_CSV
        prior_logs = read_csv_rows(active_log, LOG_HEADERS)
        already_sent = any(
            l.get("status") in ("SENT", "MOCK_SENT")
            and (
                l.get("reminder_id") == rid
                or (l.get("order_id") == r.get("order_id") and l.get("sku_id") == r.get("sku_id") and l.get("phone_e164") == ph)
            )
            for l in prior_logs
        )
        if already_sent and not args.dry_run:
            r["approval_status"] = "ALREADY_SENT_DEDUPED"
            r["notes"] = f"Skipped duplicate send ({now_utc_str()})"
            write_csv_rows(QUEUE_CSV, QUEUE_HEADERS, rows)
            results.append(f"DEDUP_SKIPPED:{rid}")
            continue

        payload = build_cloud_payload(r)
        ts_now = now_utc_str()
        if args.dry_run:
            results.append(f"DRY_RUN_OK:{rid}:{payload['to']}:{payload['template']['name']}")
            continue

        if args.mock:
            mock_id = f"wamid.MOCK_{rid}_{int(time.time())}"
            r["approval_status"] = "MOCK_SENT"
            r["meta_message_id"] = mock_id
            r["notes"] = f"Mock sent at {ts_now}"
            append_log(MOCK_LOG_CSV, {
                "timestamp_utc": ts_now, "mode": "MOCK", "reminder_id": rid,
                "order_id": r["order_id"], "phone_e164": ph,
                "sku_id": r["sku_id"], "status": "MOCK_SENT", "meta_message_id": mock_id, "error": "",
            })
            write_csv_rows(QUEUE_CSV, QUEUE_HEADERS, rows)
            results.append(f"MOCK_SENT:{rid}:{mock_id}")
            continue

        res = request_with_retry(
            "POST",
            f"{graph_url}/{phone_id}/messages",
            headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json"},
            json=payload,
            timeout=25,
        ).json()
        if "error" in res:
            err_msg = res["error"].get("message", "unknown error")
            r["approval_status"] = "FAILED"
            r["notes"] = err_msg[:180]
            append_log(LIVE_LOG_CSV, {
                "timestamp_utc": ts_now, "mode": "LIVE", "reminder_id": rid,
                "order_id": r["order_id"], "phone_e164": ph,
                "sku_id": r["sku_id"], "status": "FAILED", "meta_message_id": "", "error": err_msg[:180],
            })
            write_csv_rows(QUEUE_CSV, QUEUE_HEADERS, rows)
            results.append(f"FAILED:{rid}:{err_msg}")
        else:
            wamid = (res.get("messages") or [{}])[0].get("id", "")
            r["approval_status"] = "SENT"
            r["meta_message_id"] = wamid
            r["notes"] = f"Live sent at {ts_now}"
            append_log(LIVE_LOG_CSV, {
                "timestamp_utc": ts_now, "mode": "LIVE", "reminder_id": rid,
                "order_id": r["order_id"], "phone_e164": ph,
                "sku_id": r["sku_id"], "status": "SENT", "meta_message_id": wamid, "error": "",
            })
            write_csv_rows(QUEUE_CSV, QUEUE_HEADERS, rows)
            results.append(f"SENT:{rid}:{wamid}")

    if not args.dry_run:
        render_html_preview()
    print("[OK] Results:", " | ".join(results))


def main() -> None:
    parser = argparse.ArgumentParser(description="WhatsApp Cloud API repurchase reminder engine.")
    parser.add_argument(
        "--action",
        required=True,
        choices=["verify", "list-rules", "set-rule", "plan-repurchase", "approve", "send-approved", "record-opt-out"],
    )
    parser.add_argument("--sku-id", default="")
    parser.add_argument("--repurchase-days", type=int, default=None)
    parser.add_argument("--template-name", default="")
    parser.add_argument("--offer-hook", default="")
    parser.add_argument("--enabled", default=None, choices=["true", "false"])
    parser.add_argument("--country-code", default=None, help="Explicit country calling code digits (e.g. 91, 1, 44)")
    parser.add_argument("--phone", default="", help="E.164 phone for --action record-opt-out")
    parser.add_argument("--reason", default="STOP", help="Opt-out reason for --action record-opt-out")
    parser.add_argument("--input-csv", default="brand/inputs/whatsapp/purchases_stub_sample.csv")
    parser.add_argument("--as-of-date", default="", help="YYYY-MM-DD override for deterministic testing")
    parser.add_argument("--sku-filter", default="")
    parser.add_argument("--include-overdue", action="store_true")
    parser.add_argument("--mode", default="live", choices=["live", "mock"], help="Dedup log mode for plan-repurchase")
    parser.add_argument("--reminder-id", default="", help="Single or comma-separated reminder_id(s)")
    parser.add_argument("--all-pending", action="store_true")
    parser.add_argument("--confirm-live", action="store_true", help="Explicit human approval gate for live Meta Cloud API POST")
    parser.add_argument("--dry-run", action="store_true", help="Validate payloads without sending or mutating queue")
    parser.add_argument("--mock", action="store_true", help="Simulate delivery offline and log to whatsapp_mock_log.csv")
    args = parser.parse_args()

    env = load_env()
    if args.action == "verify":
        action_verify(env)
    elif args.action == "list-rules":
        action_list_rules()
    elif args.action == "set-rule":
        action_set_rule(args)
    elif args.action == "record-opt-out":
        action_record_opt_out(args.phone, args.reason)
    elif args.action == "plan-repurchase":
        action_plan_repurchase(args, env)
    elif args.action == "approve":
        action_approve(args)
    elif args.action == "send-approved":
        action_send_approved(args, env)


if __name__ == "__main__":
    main()
