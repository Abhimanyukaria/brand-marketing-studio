#!/usr/bin/env python3
"""Optional Google Drive Sync Helper (`scripts/prep_drive_sync.py`).

Prepares Google Sheets sync payloads and enforces `ops/drive.json` scope safety
so Drive mutations can NEVER touch files outside the user's explicit allowlist.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import ops  # noqa: E402


def load_drive_config() -> Dict[str, Any]:
    if not ops.DRIVE_JSON.exists():
        return {}
    return json.loads(ops.DRIVE_JSON.read_text(encoding="utf-8"))


def verify_id_allowed(target_id: str) -> bool:
    cfg = load_drive_config()
    allowed = set(cfg.get("allowed_ids", []))
    if cfg.get("folder_id"):
        allowed.add(cfg["folder_id"])
    if cfg.get("tracker_sheet", {}).get("spreadsheet_id"):
        allowed.add(cfg["tracker_sheet"]["spreadsheet_id"])
    for b in cfg.get("books", {}).values():
        if b.get("doc_id"):
            allowed.add(b["doc_id"])
    return target_id in allowed


def build_sheet_rows_payload() -> Dict[str, List[List[str]]]:
    aprs = ops.read_csv(ops.APPROVALS_CSV)
    backlog = ops.read_csv(ops.BACKLOG_CSV)
    flags = ops.read_csv(ops.RED_FLAGS_CSV)

    apr_rows = [[
        "id", "work_item", "pod", "gate", "tier", "approver_hat",
        "summary_why", "summary_what", "summary_how", "artifacts",
        "Decision", "decided_by", "decided_at", "Note",
    ]]
    for r in aprs:
        apr_rows.append([r.get(k, "") for k in ops.APPROVAL_FIELDS])

    b_rows = [[
        "id", "created", "title", "type", "focus", "source_hat", "pod", "sku",
        "hypothesis", "impact", "confidence", "ease", "ice", "status",
        "approver_hat", "run_folder", "notes",
    ]]
    for r in backlog:
        b_rows.append([r.get(k, "") for k in ops.BACKLOG_FIELDS])

    rf_rows = [ops.RED_FLAG_FIELDS] + [[r.get(k, "") for k in ops.RED_FLAG_FIELDS] for r in flags]

    reg_csv = ROOT / "outputs" / "outputs_registry.csv"
    reg_rows = [[
        "created_at", "sku_id", "product_name", "campaign_folder", "asset_type",
        "option_or_variation", "aspect_ratio", "resolution", "engine",
        "local_file_path", "canva_design_id", "canva_view_url",
    ]]
    for r in ops.read_csv(reg_csv)[-40:]:
        reg_rows.append([r.get(k, "") for k in reg_rows[0]])

    return {
        "Approvals_Iterations": apr_rows,
        "Backlog_ICE": b_rows,
        "Red_Flags": rf_rows,
        "Asset_Registry": reg_rows,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Prepare optional Google Sheets sync payloads & check Drive scope")
    parser.add_argument("--check-id", default="")
    parser.add_argument("--out-json", default="scratch/drive_sheet_payload.json")
    args = parser.parse_args()

    if args.check_id:
        ok = verify_id_allowed(args.check_id)
        print(json.dumps({"allowed": ok, "id": args.check_id}))
        return 0 if ok else 3

    payload = build_sheet_rows_payload()
    out_p = Path(args.out_json) if Path(args.out_json).is_absolute() else ROOT / args.out_json
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({"ok": True, "out": str(out_p), "tabs": {k: len(v) for k, v in payload.items()}}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
