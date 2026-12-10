---
name: creative-pod
description: Run Pod 2 (Creative Pod) using independent subagents (shared AI Creative Strategist -> Copywriter -> parallel Graphic Designer & Video Maker -> isolated Brand Critic) following ops/PROTOCOL.md, saving per-agent thinking.md + RUN.json, building editable Designer/Video handoff kits, supporting surgical v1->v2 @Agent iterations, and handing off approved assets to Execution Pod.
---

# Creative Pod (`creative-pod` — Pod 2 of 3)

> **Canonical Protocol:** Obeys [`ops/PROTOCOL.md`](../../../ops/PROTOCOL.md). This is the studio's unified multi-agent creative pipeline (users can also invoke lower-level tools like `image-creator`, `video-creator`, `video-effects`, `caption-writer`, or `humanizer` directly anytime).

---

## 1. Load Shared Context & Strategy Handoff
Read:
- `ops/agents/ROSTER.md` & `ops/agents/shared/ai_creative_strategist/{HANDBOOK.md, lessons.md}`
- Any handed-off `WI-xxxx` ticket from `ops/backlog.csv` and `research_dossier.md` from `strategy-pod`
- `brand/{DESIGN.md, brand_tokens.json, VOICE.md, AUDIENCE.md, COMPLIANCE.md, products.json, sku_assets.json, reviews.md}`
- `brand/memory/{human_directives.md, content_log.md, benchmarks.md, critique_log.md}`

---

## 2. Stage 1 — Intake (`Gate G0`)
- **If handed off from `strategy-pod` (`WI-xxxx` in `ops/backlog.csv`):** Read the brief, SKU, focus, and `research_dossier.md` directly — do not re-ask intake questions.
- **If invoked standalone:** Run one concise intake screen using `brand/questionnaire/QUESTION_BANK.md` (`Q-SKU`, scope, `Exploit` vs. `Explore`, `Quick` vs. `Customize`).
- Initialize `outputs/<YYYY-MM-DD>_pod_<slug>/RUN.json` via `python scripts/ops.py init-run` inside Docker (`brand-studio-devcontainer:latest`).

---

## 3. Stage 2–4 — Execute Independent Subagents (File-Baton + `thinking.md`)
Load each agent's `HANDBOOK.md` + `lessons.md` under `ops/agents/`. Run via subagents or `ops/workflows/creative_pod_run.py`:

1. **`ai_creative_strategist`** (`ops/agents/shared/ai_creative_strategist/`):
   - Writes `creative_blueprint.md` (with `WHY → WHAT → HOW`, 10-Lever Playbook choices, real cutout paths, and `hook_and_beat_scorer.py` score `>= 70` on videos) + `thinking.md` + `journal.md`.
   - *Gate G1 Check:* Pause for `Strategist` confirmation if `Explore` visual departure is proposed.
2. **`copywriter`** (`ops/agents/creative/copywriter/`):
   - Uses `caption-writer` / `paid-ads-creative` + `humanizer` (`--mode audit >= 35/50`). Enforces `brand/VOICE.md` (language, signature symbols) and `brand/COMPLIANCE.md`.
   - Writes `copy_package.md` + `creative_copy.json` + `thinking.md` + `journal.md`.
3. **Parallel Makers — `graphic_designer` ∥ `video_maker`**:
   - **`graphic_designer`** (`ops/agents/creative/graphic_designer/`): Uses `image-creator`, `hallmark`, `engines/common/visual_diff.py`, and optional Canva/Figma. Composites **real product cutouts only**. Writes `handoff/design_handoff.md` + `thinking.md` + `journal.md`.
   - **`video_maker`** (`ops/agents/creative/video_maker/`): Uses `video-creator`, `video-effects`, `engines/audio/voice_and_srt.py` (`.wav` + `.srt`), and `video_keyframes_sheet.png`. Enforces `y: 185–1530px` safe zones. Writes `handoff/{script.md, vo.wav, captions.srt, shot_list.md}` + `thinking.md` + `journal.md`.
   - *Loop 1:* Max 2 safe-zone trim pings back to `copywriter`.
4. **Blind `brand_critic`** (`ops/agents/creative/brand_critic/`):
   - **STRICT ISOLATION:** Inspects final renders, keyframes, and `copy_package.md` ONLY (never reads creators' `thinking.md`).
   - Runs Pass A Binary Hard Gate + Pass B 6-Dimension Rubric (`benchmarks.md`) + Pass C Skeptical Customer Roleplay.
   - Saves `critic_scorecard.md` + `thinking.md` + `journal.md`. Routes `< 4/5` defects back to exact owner (max **2** loops).

---

## 4. Stage 5 — Human Craft Check (`Gate G2`), Surgical Iterations (`v1 → v2`) & Handoff to `execution-pod`
1. Register Gate `G2` via `python scripts/ops.py request-approval --tier T2 --hat "Graphic Designer"` (or `"Video Editor"`), rebuild `ops/hq.html` (`scripts/build_hq.py`), and optionally sync via `studio-hq-sync`.
2. **If Human posts `@Agent` Iterate feedback (via `http://localhost:8765`, chat, or synced comments):**
   - `ai_creative_strategist` writes a surgical delta; **only** the targeted agent re-runs `v{N+1}`, builds `v1_vs_v2_diff.png` (`engines/common/visual_diff.py`), passes `brand_critic`, and re-posts to HQ (**untouched deliverables stay Approved**).
   - Strictly separate `Contextual` (this ticket only) vs. `Pinned` (permanent rule / Loop 4 Brand Evolution).
3. **File-Baton Handoff (`Pod 2 → Pod 3`):** On Approve, log deliverables to `outputs/outputs_registry.csv` (`scripts/log_output.py`), log to `brand/memory/content_log.md`, mark `WI-xxxx` `Approved`, and offer clean handoff to `execution-pod`.
