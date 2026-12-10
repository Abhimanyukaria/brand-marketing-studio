# Orchestration Guide (`docs/ORCHESTRATION_GUIDE.md`)

How **Brand Marketing Studio** coordinates **13 independent subagents across 3 Pods** without chat drift, hallucinated packaging, or accidental live ad spend — while letting you drop down to any **lower-level tool skill** directly whenever you want speed.

---

## 1. Why 3 Pods + Blind Reviewers?

Single mega-prompts fail on real brands because research, copywriting, visual craft, compliance, and media buying blur together in one context window. Splitting the studio into **3 Pods** with **File-Baton handoffs** solves this:

1. **Pod 1 (`strategy-pod`) — Research & Plan**
   - `market_researcher` + `business_analyst` gather viral hooks, competitor 30d+ ads, customer win/pain points (`brand/reviews.md`), and Meta/Shopify strengths/weaknesses.
   - `ai_creative_strategist` *(shared)* + `growth_planner` turn evidence into an ICE-ranked brief (`WI-xxxx`).
   - `red_team_reviewer` *(blind)* critiques the finished plan without seeing creators' `thinking.md`.
2. **Pod 2 (`creative-pod`) — Produce & Critique**
   - `ai_creative_strategist` *(shared)* carries strategic intent straight into `creative_blueprint.md` (10-Lever Design Playbook).
   - `copywriter` drafts hooks/scripts/ads calibrated to `brand/VOICE.md` (language, signature symbols) and passes `humanizer` (`>= 35/50`).
   - `graphic_designer` and `video_maker` render in parallel inside Docker using real cutouts, 51 video effects, and Kokoro/Whisper audio/SRT.
   - `brand_critic` *(blind)* visually inspects final PNGs/keyframes and `copy_package.md` only (Pass A Hard Gate + Pass B 6-Dim Rubric + Pass C Skeptical Customer Check).
3. **Pod 3 (`execution-pod`) — Verify, Stage Safely & Learn**
   - `website_cro_ops` checks `pricing_bugs_count == 0`, captures mobile `390×844` Chromium snapshots, and optionally builds Hallmark prototypes.
   - `media_planner` stages only `Approved` assets as `PAUSED` Meta campaigns (`T3`) and HTML preview queues (`social-publisher`, `whatsapp-broadcaster`), pausing at **Gate `G3 / T4`** for explicit Owner approval.
   - `performance_analyst` logs measured verdicts to `ops/learnings.md` and `brand/memory/content_log.md`, closing the loop back into Pod 1.

---

## 2. Glass-Box Monitoring & Surgical `v1 → v2` Iterations

Run the Docker Interactive HQ server (`http://localhost:8765`):
- **Inspect every agent's reasoning:** Open any `RUN.json` step to read its `thinking.md` (options weighed, `WHY → WHAT → HOW`, confidence `1–5`).
- **Surgical `@Agent` tweaks:** Comment on Slide 2 targeting `@graphic_designer` — `ops.py consume-feedback` marks *only* `graphic_designer` as `Needs-Iteration` (`v2`), generates a pixel-level `v1_vs_v2_diff.png`, and keeps already-approved copy and video untouched.
- **Scoped memory (`Contextual` vs. `Pinned`):** One-off tweaks stay on the ticket; clicking `Pinned` permanently upgrades `lessons.md` or graduates a visual style into `brand/DESIGN.md` (Loop 4 Brand Evolution).

---

## 3. Direct Lower-Level Tool Mode

You never have to run a full Pod for a quick task. All **13 Tier-3 skills** (`image-creator`, `video-creator`, `video-effects`, `hallmark`, `caption-writer`, `humanizer`, `trend-hook-extractor`, `paid-ads-creative`, `paid-ads-campaign`, `social-publisher`, `whatsapp-broadcaster`, `campaign-analytics`, `shopify-store`) are directly callable and automatically read your `brand/` truth files and Docker guardrails.
