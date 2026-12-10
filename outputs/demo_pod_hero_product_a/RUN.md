# Run State: `demo_pod_hero_product_a` (`WI-0001`)

- **Pod:** `creative-pod` · **Focus:** `launch` · **SKU:** `hero-product-a`
- **Status:** `Awaiting-Approval` · **Current Gate:** `G2`

## Agent Execution Steps

| Step | Agent | Version | Status | Confidence | Thinking Trace | Deliverables |
|---|---|---|---|---|---|---|
| `01_ai_creative_strategist` | `ai_creative_strategist` | `v1` | `Approved` | `5/5` | `agents/01_ai_creative_strategist_v1/thinking.md` | creative_blueprint.md |
| `02_copywriter` | `copywriter` | `v1` | `Approved` | `5/5` | `agents/02_copywriter_v1/thinking.md` | copy_package.md |
| `03_graphic_designer` | `graphic_designer` | `v2` | `Completed` | `5/5` | `agents/03_graphic_designer_v2/thinking.md` | handoff/design_handoff.md |
| `04_video_maker` | `video_maker` | `v1` | `Approved` | `4/5` | `agents/04_video_maker_v1/thinking.md` | handoff/shot_list.md |
| `05_brand_critic` | `brand_critic` | `v2` | `Passed` | `5/5` | `agents/05_brand_critic_v2/thinking.md` | critic_scorecard.md |
