"""Execution & Distribution Pod Workflow (`ops/workflows/execution_pod_run.py`).

Pod 3 of 3: website_cro_ops -> media_planner (T3 PAUSED staging + T4 Owner hard lock)
-> performance_analyst (measure mode after live launch).

Usage via `run_workflow`:
  Args: {
    "run_folder": "outputs/2026-01-22_exec_hero_product_a",
    "work_item": "WI-0002",
    "sku": "hero-product-a",
    "channels": "Meta Paid Ads (PAUSED) + Organic IG",
    "mode": "stage"  # "stage" (pre-launch T3 -> T4 gate) or "measure" (post-launch analytics)
  }
"""
from pathlib import Path

run_folder = args["run_folder"]
wi = args.get("work_item", "WI-0002")
sku = args.get("sku", "hero-product-a")
channels = args.get("channels", "Meta Paid Ads (PAUSED) + Organic IG")
mode = args.get("mode", "stage")


def read_hb(rel: str) -> str:
    return Path(f"ops/agents/{rel}/HANDBOOK.md").read_text(encoding="utf-8")


if mode == "measure":
    phase("1. Performance Analyst Post-Launch Measurement & Learning Loop")
    report = await agent(
        f"{read_hb('execution/performance_analyst')}\n\n"
        f"Work Item {wi} (SKU: {sku}, channels: {channels}).\n"
        f"Pull separated Website vs Messaging/Social metrics (zero raw PII), harvest fresh customer VOC (via untrusted_data sanitization), "
        f"write performance report in outputs/analytics/, append Win/Loss/Inconclusive verdict to ops/learnings.md & brand/memory/content_log.md, "
        f"and save {run_folder}/agents/03_performance_analyst_v1/thinking.md.",
        schema={"type": "string"},
        role="Performance Analyst",
    )
    log(f"Execution Pod measurement complete for {wi}; learnings written back for strategy-pod.")
    {"work_item": wi, "mode": mode, "report_summary": report[:400]}
else:
    phase("1. Website & CRO Ops Pre-Flight Gate")
    cro = await agent(
        f"{read_hb('execution/website_cro_ops')}\n\n"
        f"Work Item {wi} (SKU: {sku}). Verify pricing_bugs_count == 0 in brand/products.json, canonical destination URLs, "
        f"and mobile 390x844 storefront readiness. Write {run_folder}/cro_readiness.md and save {run_folder}/agents/01_website_cro_ops_v1/thinking.md.",
        schema={"type": "string"},
        role="Website CRO Ops",
    )

    phase("2. Media Planner T3 Staging & T4 Hard Lock")
    staged = await agent(
        f"{read_hb('execution/media_planner')}\n\n"
        f"Work Item {wi} (SKU: {sku}, requested channels: {channels}).\n"
        f"CRO Readiness:\n{cro}\n\n"
        f"Verify Gate-G2 Approved assets in outputs/outputs_registry.csv. If CRO gate passed, stage PAUSED Meta blueprints and/or local HTML preview queues (T3 only). "
        f"Register T4 Owner approval via scripts/ops.py request-approval --tier T4 --hat CEO and STOP (NEVER activate live spend, publish live posts, or send live messages autonomously). "
        f"Write {run_folder}/media_plan.md and save {run_folder}/agents/02_media_planner_v1/thinking.md.",
        schema={"type": "string"},
        role="Media Planner",
    )

    log(f"Execution Pod staged T3 artifacts for {wi}; awaiting explicit Owner T4 sign-off.")
    {"work_item": wi, "mode": mode, "cro_summary": cro[:300], "staged_summary": staged[:400]}
