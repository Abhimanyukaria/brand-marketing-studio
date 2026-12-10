"""Creative Pod Parallelized Execution Workflow (`ops/workflows/creative_pod_run.py`).

Example orchestration script for agents supporting `run_workflow` (or parallel subagents).
Args:
  {"run_folder": "outputs/2026-01-15_pod_hero_product_a", "work_item": "WI-0001", "dossier": "outputs/strategy/research_dossier.md", "brief": "..."}
"""
from pathlib import Path

run_folder = args["run_folder"]
wi = args.get("work_item", "WI-0001")
dossier = args.get("dossier", "")
brief = args.get("brief", "")


def read_hb(rel: str) -> str:
    return Path(f"ops/agents/{rel}/HANDBOOK.md").read_text(encoding="utf-8")


phase("1. AI Creative Strategist Blueprint")
blueprint = await agent(
    f"{read_hb('shared/ai_creative_strategist')}\n\n"
    f"Work Item {wi} ({run_folder}). Research dossier: {dossier or 'inline brief'}.\n"
    f"Brief: {brief}\n"
    f"Write {run_folder}/creative_blueprint.md + agents/01_ai_creative_strategist_v1/thinking.md.",
    schema={"type": "string"},
    role="AI Creative Strategist",
)

phase("2. Copywriter")
copy_pkg = await agent(
    f"{read_hb('creative/copywriter')}\n\n"
    f"Work Item {wi}. Blueprint:\n{blueprint}\n"
    f"Write {run_folder}/copy_package.md + creative_copy.json + agents/02_copywriter_v1/thinking.md "
    f"(must pass humanizer audit >= 35/50 and brand/COMPLIANCE.md).",
    schema={"type": "string"},
    role="Copywriter",
)

phase("3. Parallel Makers (Graphic Designer || Video Maker)")
makers = await parallel(
    [
        (
            "Graphic Designer",
            "creative/graphic_designer",
            f"Render statics/carousels + handoff/design_handoff.md in {run_folder} using real product cutouts only.",
        ),
        (
            "Video Maker",
            "creative/video_maker",
            f"Render 9:16 Reel + keyframes sheet + handoff/ (.wav, .srt, script.md, shot_list.md) in {run_folder}.",
        ),
    ],
    lambda m: agent(
        f"{read_hb(m[1])}\n\nWork Item {wi}. Copy & Blueprint ready in {run_folder}.\n"
        f"{m[2]}\nSave thinking.md under {run_folder}/agents/.",
        schema={"type": "string"},
        role=m[0],
    ),
)

phase("4. Isolated Brand Critic (Blind Review)")
critique = await agent(
    f"{read_hb('creative/brand_critic')}\n\n"
    f"STRICT ISOLATION: Inspect final renders & copy_package.md in {run_folder} via read_file ONLY "
    f"(NEVER read creators' thinking.md). Output {run_folder}/critic_scorecard.md.",
    schema={"type": "string"},
    role="Brand Critic",
)

log(f"Creative Pod finished Critic pass for {wi}; queue Gate G2 in ops/approvals.csv")
{"work_item": wi, "run_folder": run_folder, "critique": critique[:400]}
