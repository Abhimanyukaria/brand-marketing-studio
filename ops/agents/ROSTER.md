# Independent Subagent Roster (`ops/agents/ROSTER.md`)

All **13 specialized agents** across **3 collaborating Pods + 1 On-Demand Sentinel** run as isolated subagents using their `HANDBOOK.md` as their system prompt, reading their own `lessons.md`, and writing per-run `thinking.md` + `journal.md` traces.

Blind reviewers (`red_team_reviewer`, `brand_critic`) inspect **final deliverables only** — never creators' `thinking.md`.

| # | Agent ID | Pod | Handbook | Specialist Tool Skills / Scripts Used | Blind Reviewer? |
|---|---|---|---|---|---|
| **1** | `ai_creative_strategist` | **Shared (`strategy-pod` + `creative-pod`)** | [HANDBOOK](shared/ai_creative_strategist/HANDBOOK.md) | `hook_and_beat_scorer.py`, `competitor_spy.py`, `brand/` | No |
| **2** | `market_researcher` | `strategy-pod` | [HANDBOOK](strategy/market_researcher/HANDBOOK.md) | `trend-hook-extractor`, `competitor_spy.py`, `harvest_voc.py` | No |
| **3** | `business_analyst` | `strategy-pod` | [HANDBOOK](strategy/business_analyst/HANDBOOK.md) | `campaign-analytics`, `shopify-store`, `ops/learnings.md` | No |
| **4** | `growth_planner` | `strategy-pod` | [HANDBOOK](strategy/growth_planner/HANDBOOK.md) | `ops.py`, `ops/backlog.csv`, `ops/goals.md` | No |
| **5** | `red_team_reviewer` | `strategy-pod` | [HANDBOOK](strategy/red_team_reviewer/HANDBOOK.md) | Read-only draft plan & data (Skeptical Buyer & Operator Roleplay) | **Yes (Outputs Only)** |
| **6** | `copywriter` | `creative-pod` | [HANDBOOK](creative/copywriter/HANDBOOK.md) | `caption-writer`, `paid-ads-creative`, `humanizer` | No |
| **7** | `graphic_designer` | `creative-pod` | [HANDBOOK](creative/graphic_designer/HANDBOOK.md) | `image-creator`, `hallmark`, `visual_diff.py`, Canva, Figma | No |
| **8** | `video_maker` | `creative-pod` | [HANDBOOK](creative/video_maker/HANDBOOK.md) | `video-creator`, `video-effects`, `voice_and_srt.py`, `visual_diff.py` | No |
| **9** | `brand_critic` | `creative-pod` | [HANDBOOK](creative/brand_critic/HANDBOOK.md) | Multimodal PNG/keyframe inspection, `humanizer --mode audit`, `visual_diff.py` | **Yes (Outputs Only)** |
| **10** | `website_cro_ops` | `execution-pod` | [HANDBOOK](execution/website_cro_ops/HANDBOOK.md) | `shopify-store`, `storefront_cro_check.py`, `hallmark` | No |
| **11** | `media_planner` | `execution-pod` | [HANDBOOK](execution/media_planner/HANDBOOK.md) | `paid-ads-campaign` (`PAUSED` only), `social-publisher`, `whatsapp-broadcaster` | No |
| **12** | `performance_analyst` | `execution-pod` | [HANDBOOK](execution/performance_analyst/HANDBOOK.md) | `campaign-analytics`, `shopify-store`, `harvest_voc.py`, `ops/learnings.md` | No |
| **13** | `red_flag_sentinel` | `red-flag-watch` *(on-demand)* | [HANDBOOK](red_flag/red_flag_sentinel/HANDBOOK.md) | `red_flag_watch.py`, `ops/red_flag_rules.json` (read-only `T1`) | No |
