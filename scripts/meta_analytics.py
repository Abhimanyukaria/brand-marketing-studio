"""Unified read-only Meta Ads & Organic Analytics reporter with post-cutoff cohort filtering and separated Website vs. WhatsApp placement tables."""

import argparse
import csv
import json
import os
from datetime import datetime
from typing import Any, Dict, List, Optional, Set, Tuple
import requests

GRAPH_URL = "https://graph.facebook.com/v21.0"
DEFAULT_AD_ACCOUNT = "act_XXXXXXXXXXXX"
DEFAULT_CUTOFF_DATE = os.getenv("ANALYTICS_CUTOFF_DATE", "2026-01-01")
CURRENCY = os.getenv("BRAND_CURRENCY_SYMBOL", "$")
CAMPAIGNS_CSV = "outputs/meta_campaigns_registry.csv"

ACTION_KEYS = {
    "lpv": ["landing_page_view", "omni_landing_page_view"],
    "atc": ["add_to_cart", "omni_add_to_cart", "offsite_conversion.fb_pixel_add_to_cart"],
    "ic": ["initiate_checkout", "omni_initiated_checkout", "offsite_conversion.fb_pixel_initiate_checkout"],
    "purchase": ["purchase", "omni_purchase", "offsite_conversion.fb_pixel_purchase"],
    "wa_chat": [
        "onsite_conversion.messaging_conversation_started_7d",
        "onsite_conversion.total_messaging_connection",
    ],
}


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


def extract_action(actions_list: Optional[List[Dict[str, Any]]], keys: List[str]) -> float:
    if not actions_list:
        return 0.0
    for a in actions_list:
        if a.get("action_type") in keys:
            return float(a.get("value", 0) or 0)
    return 0.0


def load_registered_campaign_ids(csv_path: str = CAMPAIGNS_CSV) -> Tuple[Set[str], Set[str]]:
    """Return (registered_campaign_ids, registered_campaign_names) from outputs/meta_campaigns_registry.csv."""
    c_ids: Set[str] = set()
    c_names: Set[str] = set()
    if os.path.exists(csv_path):
        with open(csv_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                cid = (row.get("meta_campaign_id") or "").strip()
                cname = (row.get("campaign_name") or "").strip()
                if cid and cid not in ("STAGED_ONLY", "PENDING_TOKEN", "READY"):
                    c_ids.add(cid)
                if cname:
                    c_names.add(cname)
    return c_ids, c_names


def fetch_campaign_metadata(token: str, ad_account: str) -> Dict[str, Dict[str, Any]]:
    """Fetch campaign created_time, name, and objective for cohort classification."""
    r = requests.get(
        f"{GRAPH_URL}/{ad_account}/campaigns",
        params={"fields": "id,name,created_time,start_time,objective,effective_status", "limit": 200, "access_token": token},
        timeout=30,
    ).json()
    meta: Dict[str, Dict[str, Any]] = {}
    for c in r.get("data", []):
        meta[c["id"]] = c
    return meta


def fetch_adset_metadata(token: str, ad_account: str) -> Dict[str, Dict[str, Any]]:
    """Fetch adset destination_type and optimization_goal to separate Website vs WhatsApp adsets."""
    r = requests.get(
        f"{GRAPH_URL}/{ad_account}/adsets",
        params={"fields": "id,name,campaign_id,destination_type,optimization_goal", "limit": 300, "access_token": token},
        timeout=30,
    ).json()
    meta: Dict[str, Dict[str, Any]] = {}
    for a in r.get("data", []):
        meta[a["id"]] = a
    return meta


def is_current_campaign(
    campaign_id: str,
    campaign_name: str,
    camp_meta: Dict[str, Dict[str, Any]],
    reg_ids: Set[str],
    reg_names: Set[str],
    cutoff_date: str = DEFAULT_CUTOFF_DATE,
) -> bool:
    """True if campaign was created on/after cutoff_date, starts with BMS_/SA_, or is in meta_campaigns_registry.csv."""
    if campaign_id in reg_ids or campaign_name in reg_names:
        return True
    if (campaign_name or "").startswith(("BMS_", "SA_")):
        return True
    cm = camp_meta.get(campaign_id, {})
    created = (cm.get("created_time") or cm.get("start_time") or "")[:10]
    if created and created >= cutoff_date:
        return True
    return False


def fetch_insights(
    token: str,
    target_id: str,
    level: str = "campaign",
    date_preset: str = "last_7d",
    breakdowns: Optional[str] = None,
    limit: int = 200,
) -> List[Dict[str, Any]]:
    params: Dict[str, Any] = {
        "level": level,
        "date_preset": date_preset,
        "fields": (
            "campaign_id,campaign_name,adset_id,adset_name,ad_id,ad_name,objective,"
            "spend,impressions,reach,frequency,clicks,ctr,cpc,cpm,"
            "inline_link_clicks,inline_link_click_ctr,cost_per_inline_link_click,"
            "actions,action_values,purchase_roas,website_purchase_roas"
        ),
        "limit": limit,
        "access_token": token,
    }
    if breakdowns:
        params["breakdowns"] = breakdowns
    r = requests.get(f"{GRAPH_URL}/{target_id}/insights", params=params, timeout=30).json()
    if "error" in r:
        raise RuntimeError(f"Meta API error: {r['error'].get('message', 'unknown')}")
    return r.get("data", [])


def _num(d: Dict[str, Any], key: str) -> float:
    try:
        return float(d.get(key, 0) or 0)
    except (TypeError, ValueError):
        return 0.0


def _pct(num: float, den: float) -> str:
    return f"{(num / den * 100):.2f}%" if den > 0 else "0.00%"


def is_whatsapp_adset(row: Dict[str, Any], adset_meta: Dict[str, Dict[str, Any]]) -> bool:
    """Classify an adset/insight row as WhatsApp (CTWA) vs Website (LC/PC)."""
    as_id = row.get("adset_id", "")
    am = adset_meta.get(as_id, {})
    dest = (am.get("destination_type") or "").upper()
    opt = (am.get("optimization_goal") or "").upper()
    if "WHATSAPP" in dest or opt in ("CONVERSATIONS", "REPLIES"):
        return True
    if dest in ("WEBSITE", "SHOP_AUTOMATIC") or opt in ("LANDING_PAGE_VIEWS", "OFFSITE_CONVERSIONS", "LINK_CLICKS"):
        return False
    wa_chats = extract_action(row.get("actions", []), ACTION_KEYS["wa_chat"])
    lpv = extract_action(row.get("actions", []), ACTION_KEYS["lpv"])
    obj = (row.get("objective") or "").upper()
    if obj == "OUTCOME_ENGAGEMENT" or (wa_chats > 0 and lpv == 0):
        return True
    return False


def aggregate_campaign_summary(camps: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Synthesize an account-level summary dict from filtered campaign rows."""
    spend = sum(_num(c, "spend") for c in camps)
    impr = sum(_num(c, "impressions") for c in camps)
    reach = sum(_num(c, "reach") for c in camps)
    clicks = sum(_num(c, "inline_link_clicks") or _num(c, "clicks") for c in camps)
    lpv = sum(extract_action(c.get("actions", []), ACTION_KEYS["lpv"]) for c in camps)
    atc = sum(extract_action(c.get("actions", []), ACTION_KEYS["atc"]) for c in camps)
    ic = sum(extract_action(c.get("actions", []), ACTION_KEYS["ic"]) for c in camps)
    purch = sum(extract_action(c.get("actions", []), ACTION_KEYS["purchase"]) for c in camps)
    wa_chat = sum(extract_action(c.get("actions", []), ACTION_KEYS["wa_chat"]) for c in camps)
    rev = sum(extract_action(c.get("action_values", []), ACTION_KEYS["purchase"]) for c in camps)

    return {
        "spend": spend,
        "impressions": impr,
        "reach": reach,
        "frequency": (impr / reach) if reach > 0 else 0.0,
        "inline_link_clicks": clicks,
        "inline_link_click_ctr": (clicks / impr * 100.0) if impr > 0 else 0.0,
        "cpm": (spend / impr * 1000.0) if impr > 0 else 0.0,
        "actions": [
            {"action_type": "landing_page_view", "value": lpv},
            {"action_type": "add_to_cart", "value": atc},
            {"action_type": "initiate_checkout", "value": ic},
            {"action_type": "purchase", "value": purch},
            {"action_type": "onsite_conversion.messaging_conversation_started_7d", "value": wa_chat},
        ],
        "action_values": [{"action_type": "purchase", "value": rev}],
    }


def build_separated_placement_tables(
    adset_pl_rows: List[Dict[str, Any]],
    adset_meta: Dict[str, Dict[str, Any]],
) -> List[str]:
    """Build Table 2A (Website Placements) and Table 2B (WhatsApp Placements) separated by destination."""
    web_agg: Dict[Tuple[str, str], Dict[str, float]] = {}
    wa_agg: Dict[Tuple[str, str], Dict[str, float]] = {}

    for r in adset_pl_rows:
        key = (r.get("publisher_platform", "?"), r.get("platform_position", "?"))
        target = wa_agg if is_whatsapp_adset(r, adset_meta) else web_agg
        b = target.setdefault(key, {"spend": 0.0, "impr": 0.0, "clicks": 0.0, "lpv": 0.0, "wa": 0.0, "purch": 0.0})
        b["spend"] += _num(r, "spend")
        b["impr"] += _num(r, "impressions")
        b["clicks"] += _num(r, "inline_link_clicks") or _num(r, "clicks")
        b["lpv"] += extract_action(r.get("actions", []), ACTION_KEYS["lpv"])
        b["wa"] += extract_action(r.get("actions", []), ACTION_KEYS["wa_chat"])
        b["purch"] += extract_action(r.get("actions", []), ACTION_KEYS["purchase"])

    lines: List[str] = []
    if web_agg:
        lines.append("### Table 2A: Website Campaigns (`LC` / `PC`) — Real Estate (Placement) Cut")
        lines.append(f"| Platform | Placement | Spend ({CURRENCY}) | Ad Views (Impr) | Web Link Clicks | LPV | CTR (%) | LPV / Click (%) | Cost / LPV ({CURRENCY}) | Purchases |")
        lines.append("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|")
        for (plat, pos), m in sorted(web_agg.items(), key=lambda x: -x[1]["spend"]):
            ctr = (m["clicks"] / m["impr"] * 100.0) if m["impr"] > 0 else 0.0
            lpv_rate = (m["lpv"] / m["clicks"] * 100.0) if m["clicks"] > 0 else 0.0
            cost_lpv = f"{(m['spend'] / m['lpv']):,.2f}" if m["lpv"] > 0 else "—"
            lines.append(
                f"| {plat} | {pos} | {m['spend']:,.2f} | {int(m['impr']):,} | {int(m['clicks']):,} | "
                f"{int(m['lpv']):,} | {ctr:.2f}% | {lpv_rate:.1f}% | {cost_lpv} | {int(m['purch'])} |"
            )
        lines.append("")

    if wa_agg:
        lines.append("### Table 2B: WhatsApp Campaigns (`CTWA`) — Real Estate (Placement) Cut")
        lines.append(f"| Platform | Placement | Spend ({CURRENCY}) | Ad Views (Impr) | WA Link Clicks | Chats Started | CTR (%) | Chats / Click (%) | Cost / Chat ({CURRENCY}) |")
        lines.append("|---|---|---:|---:|---:|---:|---:|---:|---:|")
        for (plat, pos), m in sorted(wa_agg.items(), key=lambda x: -x[1]["spend"]):
            ctr = (m["clicks"] / m["impr"] * 100.0) if m["impr"] > 0 else 0.0
            chat_rate = (m["wa"] / m["clicks"] * 100.0) if m["clicks"] > 0 else 0.0
            cost_chat = f"{(m['spend'] / m['wa']):,.2f}" if m["wa"] > 0 else "—"
            lines.append(
                f"| {plat} | {pos} | {m['spend']:,.2f} | {int(m['impr']):,} | {int(m['clicks']):,} | "
                f"{int(m['wa']):,} | {ctr:.2f}% | {chat_rate:.1f}% | {cost_chat} |"
            )
        lines.append("")

    return lines


def build_ads_markdown(
    data: Dict[str, Any],
    scope: str,
    campaign_id: str,
    date_preset: str,
    depth: str,
    cohort: str = "current",
    cutoff_date: str = DEFAULT_CUTOFF_DATE,
) -> str:
    acc_list = data.get("account_summary", [])
    all_camps = data.get("campaign_insights", [])
    all_ads = data.get("ad_insights", [])
    camp_meta = data.get("campaign_metadata", {})
    adset_meta = data.get("adset_metadata", {})
    reg_ids, reg_names = load_registered_campaign_ids()

    def _keep(c_id: str, c_name: str) -> bool:
        curr = is_current_campaign(c_id, c_name, camp_meta, reg_ids, reg_names, cutoff_date)
        if cohort == "current":
            return curr
        if cohort == "legacy":
            return not curr
        return True

    camps = [c for c in all_camps if _keep(c.get("campaign_id", ""), c.get("campaign_name", ""))]
    ads = [a for a in all_ads if _keep(a.get("campaign_id", ""), a.get("campaign_name", ""))]
    excluded_count = len(all_camps) - len(camps)

    if scope == "campaign" and campaign_id:
        camps = [c for c in camps if c.get("campaign_id") == campaign_id]
        ads = [a for a in ads if a.get("campaign_id") == campaign_id]
        summary = camps[0] if camps else {}
    elif cohort in ("current", "legacy"):
        summary = aggregate_campaign_summary(camps) if camps else {}
    else:
        summary = acc_list[0] if acc_list else (aggregate_campaign_summary(camps) if camps else {})

    spend = _num(summary, "spend")
    impr = _num(summary, "impressions")
    reach = _num(summary, "reach")
    freq = _num(summary, "frequency")
    clicks = _num(summary, "inline_link_clicks") or _num(summary, "clicks")
    ctr = _num(summary, "inline_link_click_ctr") or _num(summary, "ctr")
    cpm = _num(summary, "cpm")

    actions = summary.get("actions", [])
    vals = summary.get("action_values", [])
    lpv = extract_action(actions, ACTION_KEYS["lpv"])
    atc = extract_action(actions, ACTION_KEYS["atc"])
    ic = extract_action(actions, ACTION_KEYS["ic"])
    purch = extract_action(actions, ACTION_KEYS["purchase"])
    wa_chats = extract_action(actions, ACTION_KEYS["wa_chat"])
    rev = extract_action(vals, ACTION_KEYS["purchase"])
    roas = (rev / spend) if spend > 0 else 0.0

    lines: List[str] = [
        f"# Meta Ads Analytics Report ({scope.upper()} — Cohort: `{cohort.upper()}`)",
        f"- **Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        f"- **Ad Account:** `{data.get('ad_account_id', DEFAULT_AD_ACCOUNT)}`",
        f"- **Date Preset:** `{date_preset}` | **Depth:** `{depth}` | **Cohort Filter:** `{cohort}` (Cutoff: `{cutoff_date}`)",
        "",
    ]

    if cohort == "current":
        lines.append(
            f"> [!NOTE] **Post-Cutoff Filter Active (`--cohort current`):** Showing `{len(camps)}` campaign(s) launched on/after `{cutoff_date}` (or prefixed `BMS_`). "
            f"`{excluded_count}` historical legacy campaign(s) were ignored by default. Pass `--cohort all` or `--cohort legacy` if you want historical benchmarks."
        )
        lines.append("")

    lines.extend([
        "## 1. Executive Health & Funnel Drop-Off",
        "",
        "| Metric | Value | Conversion / Rate |",
        "|---|---|---|",
        f"| Spend | {CURRENCY}{spend:,.2f} | ROAS: {roas:.2f}x (Rev: {CURRENCY}{rev:,.2f}) |",
        f"| Impressions / Reach | {int(impr):,} / {int(reach):,} | Frequency: {freq:.2f} |",
        f"| Link Clicks | {int(clicks):,} | Link CTR: {ctr:.2f}% · CPM: {CURRENCY}{cpm:.2f} |",
        f"| WhatsApp / Messaging Chats | {int(wa_chats):,} | Cost/Chat: {CURRENCY}{(spend / wa_chats):.2f} |" if wa_chats > 0 else "| WhatsApp / Messaging Chats | 0 | — |",
        f"| Landing Page Views (LPV) | {int(lpv):,} | Click -> LPV: {_pct(lpv, clicks)} |",
        f"| Add to Cart (ATC) | {int(atc):,} | LPV -> ATC: {_pct(atc, lpv)} |",
        f"| Initiate Checkout (IC) | {int(ic):,} | ATC -> IC: {_pct(ic, atc)} |",
        f"| Purchases | {int(purch):,} | IC -> Purchase: {_pct(purch, ic)} (CPA: {CURRENCY}{(spend / purch):.2f}) |" if purch > 0 else "| Purchases | 0 | IC -> Purchase: 0.00% |",
        "",
    ])

    fatigued = [a for a in ads if _num(a, "frequency") > 2.4]
    if fatigued:
        lines.append(f"> [!WARNING] **Creative Fatigue Alert:** {len(fatigued)} ad(s) have Frequency > 2.4.")
        lines.append("")

    if depth == "quick":
        lines.append("## 2. Campaigns by Spend")
        lines.append("")
        if not camps:
            lines.append("_No campaigns in this cohort have recorded spend yet._")
            return "\n".join(lines) + "\n"
        lines.append(f"| Campaign | Spend ({CURRENCY}) | Impr | Link Clicks | LPV | WA Chats | Purchases | ROAS |")
        lines.append("|---|---:|---:|---:|---:|---:|---:|---:|")
        for c in sorted(camps, key=lambda x: _num(x, "spend"), reverse=True)[:15]:
            cs = _num(c, "spend")
            clpv = extract_action(c.get("actions", []), ACTION_KEYS["lpv"])
            cp = extract_action(c.get("actions", []), ACTION_KEYS["purchase"])
            cwa = extract_action(c.get("actions", []), ACTION_KEYS["wa_chat"])
            cr = extract_action(c.get("action_values", []), ACTION_KEYS["purchase"])
            lines.append(
                f"| {c.get('campaign_name','?')} | {cs:,.2f} | {int(_num(c,'impressions')):,} | "
                f"{int(_num(c,'inline_link_clicks')):,} | {int(clpv)} | {int(cwa)} | {int(cp)} | {(cr/cs if cs>0 else 0):.2f}x |"
            )
        return "\n".join(lines) + "\n"

    # Full dissection
    lines.append("## 2. Audience & Real Estate (Placement) Efficiency Matrix")
    lines.append("")

    adset_pl_raw = data.get("adset_placement_breakdown", [])
    adset_pl = [r for r in adset_pl_raw if _keep(r.get("campaign_id", ""), r.get("campaign_name", ""))]
    if adset_pl:
        lines.extend(build_separated_placement_tables(adset_pl, adset_meta))
    else:
        pl = sorted(data.get("placement_breakdown", []), key=lambda x: _num(x, "spend"), reverse=True)[:10]
        if pl and (cohort == "all" or camps):
            lines.append("### Placements (Top 10 by Spend)")
            lines.append(f"| Platform | Position | Spend ({CURRENCY}) | CTR (%) | LPV | WA Chats | Purchases |")
            lines.append("|---|---|---:|---:|---:|---:|---:|")
            for row in pl:
                rlpv = extract_action(row.get("actions", []), ACTION_KEYS["lpv"])
                rp = extract_action(row.get("actions", []), ACTION_KEYS["purchase"])
                rwa = extract_action(row.get("actions", []), ACTION_KEYS["wa_chat"])
                lines.append(
                    f"| {row.get('publisher_platform','?')} | {row.get('platform_position','?')} | "
                    f"{_num(row,'spend'):,.2f} | {_num(row,'inline_link_click_ctr'):.2f}% | {int(rlpv)} | {int(rwa)} | {int(rp)} |"
                )
            lines.append("")

    ag = sorted(data.get("age_gender_breakdown", []), key=lambda x: _num(x, "spend"), reverse=True)[:12]
    if ag and (cohort == "all" or camps):
        lines.append("### Age × Gender (Top 12 by Spend)")
        lines.append(f"| Age | Gender | Spend ({CURRENCY}) | Link Clicks | WA Chats | Purchases | CPA ({CURRENCY}) |")
        lines.append("|---|---|---:|---:|---:|---:|---:|")
        for row in ag:
            rs = _num(row, "spend")
            rp = extract_action(row.get("actions", []), ACTION_KEYS["purchase"])
            rwa = extract_action(row.get("actions", []), ACTION_KEYS["wa_chat"])
            cpa = f"{(rs / rp):,.2f}" if rp > 0 else "—"
            lines.append(f"| {row.get('age','?')} | {row.get('gender','?')} | {rs:,.2f} | {int(_num(row,'inline_link_clicks')):,} | {int(rwa)} | {int(rp)} | {cpa} |")
        lines.append("")

    reg = sorted(data.get("region_breakdown", []), key=lambda x: _num(x, "spend"), reverse=True)[:10]
    if reg and (cohort == "all" or camps):
        lines.append("### Regions (Top 10 by Spend)")
        lines.append(f"| Region | Spend ({CURRENCY}) | Link Clicks | Purchases |")
        lines.append("|---|---:|---:|---:|")
        for row in reg:
            rp = extract_action(row.get("actions", []), ACTION_KEYS["purchase"])
            lines.append(f"| {row.get('region','?')} | {_num(row,'spend'):,.2f} | {int(_num(row,'inline_link_clicks')):,} | {int(rp)} |")
        lines.append("")

    lines.append("## 3. Creative Performance & Fatigue Tracker")
    lines.append("")
    lines.append(f"| Ad Name | Spend ({CURRENCY}) | Freq | Link CTR | LPV | WA Chats | Purchases | Status |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|---|")
    wins: List[str] = []
    leaks: List[str] = []
    for a in sorted(ads, key=lambda x: _num(x, "spend"), reverse=True)[:20]:
        as_ = _num(a, "spend")
        af = _num(a, "frequency")
        actr = _num(a, "inline_link_click_ctr") or _num(a, "ctr")
        alpv = extract_action(a.get("actions", []), ACTION_KEYS["lpv"])
        ap = extract_action(a.get("actions", []), ACTION_KEYS["purchase"])
        awa = extract_action(a.get("actions", []), ACTION_KEYS["wa_chat"])
        ar = extract_action(a.get("action_values", []), ACTION_KEYS["purchase"])
        flag = "FATIGUE (>2.4)" if af > 2.4 else ("OK" if (ap > 0 or awa > 0) else "NO CONV")
        lines.append(f"| {a.get('ad_name','?')} | {as_:,.2f} | {af:.2f} | {actr:.2f}% | {int(alpv)} | {int(awa)} | {int(ap)} | {flag} |")
        if as_ > 0 and ap > 0 and (ar / as_) >= 1.5:
            wins.append(f"- **{a.get('ad_name','?')}**: {int(ap)} web purchases, {(ar/as_):.2f}x ROAS on {CURRENCY}{as_:,.0f} spend")
        elif as_ > 0 and awa >= 20 and (as_ / awa) <= 25.0:
            wins.append(f"- **{a.get('ad_name','?')}**: {int(awa)} WhatsApp chats at {CURRENCY}{(as_/awa):.2f}/chat on {CURRENCY}{as_:,.0f} spend")
        elif as_ >= 1000 and ap == 0 and awa == 0:
            leaks.append(f"- **{a.get('ad_name','?')}**: {CURRENCY}{as_:,.0f} spend with 0 web purchases & 0 WA chats (Freq {af:.2f})")

    lines.extend(["", "## 4. Wins vs. Budget Leaks", "", "### Wins"])
    lines.extend(wins or ["- No ads met the >= 1.5x ROAS or chat-efficiency benchmark in this slice."])
    lines.extend(["", "### Budget Leaks"])
    lines.extend(leaks or [f"- No single ad spent >= {CURRENCY}1,000 with 0 conversions in this slice."])
    return "\n".join(lines) + "\n"


def fetch_organic_markdown(token: str) -> str:
    p_res = requests.get(
        f"{GRAPH_URL}/me/accounts",
        params={"fields": "id,name,access_token,fan_count,followers_count,instagram_business_account{id,username,followers_count,media_count}", "access_token": token},
        timeout=30,
    ).json()
    if "error" in p_res:
        raise RuntimeError(f"Meta API error: {p_res['error'].get('message', 'unknown')}")

    lines = ["# Meta Organic Social Audit", f"- **Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}", ""]
    for p in p_res.get("data", []):
        ptok = p.get("access_token", token)
        ig = p.get("instagram_business_account") or {}
        lines.append(f"## FB Page: {p.get('name')} (Followers: {p.get('followers_count', 0)})")
        lines.append(f"- **IG:** @{ig.get('username', '?')} · Followers: {ig.get('followers_count', 0)} · Media: {ig.get('media_count', 0)}")
        posts = requests.get(
            f"{GRAPH_URL}/{p['id']}/posts",
            params={"fields": "id,message,created_time,permalink_url", "limit": 15, "access_token": ptok},
            timeout=30,
        ).json()
        lines.append("")
        for po in posts.get("data", [])[:15]:
            msg = (po.get("message") or "").replace("\n", " ")[:120]
            lines.append(f"- [{po.get('created_time', '')[:10]}] {msg}")
        lines.append("")
    return "\n".join(lines)


def main() -> None:
    global CURRENCY
    env = load_env()
    CURRENCY = env.get("BRAND_CURRENCY_SYMBOL") or os.getenv("BRAND_CURRENCY_SYMBOL") or CURRENCY
    default_acc = env.get("META_AD_ACCOUNT_ID") or os.getenv("META_AD_ACCOUNT_ID") or DEFAULT_AD_ACCOUNT

    parser = argparse.ArgumentParser(description="Unified Meta Ads & Organic Analytics reporter.")
    parser.add_argument("--scope", default="account", choices=["account", "campaign", "organic"])
    parser.add_argument("--cohort", default="current", choices=["current", "legacy", "all"], help="current = post-cutoff (>= cutoff-date or BMS_ prefix, ignores legacy campaigns); legacy = pre-cutoff only; all = everything")
    parser.add_argument("--cutoff-date", default=DEFAULT_CUTOFF_DATE, help="YYYY-MM-DD cutoff date for --cohort current (default from ANALYTICS_CUTOFF_DATE or 2026-01-01)")
    parser.add_argument("--campaign-id", default="")
    parser.add_argument("--date-preset", default="last_7d", choices=["last_7d", "last_30d", "maximum"])
    parser.add_argument("--depth", default="quick", choices=["quick", "full"])
    parser.add_argument("--ad-account", default=default_acc)
    parser.add_argument("--offline-json", default="", help="Use a saved analytics JSON file instead of live API")
    parser.add_argument("--out", default="", help="Output markdown report path")
    args = parser.parse_args()

    if args.offline_json:
        with open(args.offline_json, "r", encoding="utf-8") as f:
            data = json.load(f)
        md = build_ads_markdown(data, args.scope, args.campaign_id, args.date_preset, args.depth, args.cohort, args.cutoff_date)
    else:
        token = env.get("META_ACCESS_TOKEN", "")
        if not token:
            raise RuntimeError("META_ACCESS_TOKEN not set in .env. See docs/META_SETUP_GUIDE.md.")
        if args.scope == "organic":
            md = fetch_organic_markdown(token)
        else:
            target = args.campaign_id if (args.scope == "campaign" and args.campaign_id) else args.ad_account
            data: Dict[str, Any] = {
                "ad_account_id": args.ad_account,
                "campaign_metadata": fetch_campaign_metadata(token, args.ad_account),
                "adset_metadata": fetch_adset_metadata(token, args.ad_account),
                "account_summary": fetch_insights(token, args.ad_account, "account", args.date_preset),
                "campaign_insights": fetch_insights(token, args.ad_account, "campaign", args.date_preset),
                "ad_insights": fetch_insights(token, target, "ad", args.date_preset),
            }
            if args.depth == "full":
                data["age_gender_breakdown"] = fetch_insights(token, target, "account", args.date_preset, "age,gender", 200)
                data["region_breakdown"] = fetch_insights(token, target, "account", args.date_preset, "region", 200)
                data["placement_breakdown"] = fetch_insights(token, target, "account", args.date_preset, "publisher_platform,platform_position", 200)
                data["adset_placement_breakdown"] = fetch_insights(token, target, "adset", args.date_preset, "publisher_platform,platform_position", 500)
            md = build_ads_markdown(data, args.scope, args.campaign_id, args.date_preset, args.depth, args.cohort, args.cutoff_date)

    out_path = args.out or os.path.join("outputs", "analytics", f"{datetime.now().strftime('%Y-%m-%d')}_{args.scope}_{args.cohort}_{args.depth}.md")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(md)
    print(f"Saved analytics report -> {out_path}")


if __name__ == "__main__":
    main()
