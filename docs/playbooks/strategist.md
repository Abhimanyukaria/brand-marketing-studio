# 1-Page Playbook: Strategist Hat (`docs/playbooks/strategist.md`)

> **Zero code required.** You steer market hypotheses, competitor references, channel mix, and A/B experiments — `strategy-pod` handles scraping, analytics, and blind Red-Team stress-testing.

## 1. What You Own
- **Campaign Priorities:** Decide which SKUs, hooks, and channels matter next (no forced sprint cadence or rigid channel split).
- **Competitor & Market Signals:** Share competitor handles, viral links, or ad screenshots to ground research.
- **Gate `G1` Approvals:** Sign off on campaign briefs and opt in whenever you want to test a fresh `Explore` visual angle.

## 2. Where to Drop Inputs
- [`brand/inputs/strategist/competitor_notes/`](../../brand/inputs/strategist/competitor_notes/) — competitor screenshots, landing pages, positioning notes.
- [`brand/inputs/paid_ads/`](../../brand/inputs/paid_ads/) — `sku_price_sheets/` and `winning_ad_refs/`.
- [`brand/inputs/social_and_copy/customer_reviews/`](../../brand/inputs/social_and_copy/customer_reviews/) — customer review exports to refresh buyer **Win Points** & **Pain Points**.

## 3. Plain-English Prompts You Can Type
- *"Run Strategy Pod for Hero Product A — pull viral hooks, competitor 30d+ ads, customer win/pain points, and propose 3 A/B test pitches."*
- *"Audit our last 30 days of Meta Ads and Shopify checkout drop-offs."*
- *"Queue a new work item testing our top customer review quote as a carousel opener."*
- *"Approve Gate G1 on `WI-0001` and hand off to Creative Pod."*

## 4. Inspecting Agent Reasoning (`http://localhost:8765`)
- Open **Tab 2 — Live Pod Monitor** to inspect every subagent's `thinking.md` (options weighed, `Data-Backed` vs. `Hypothesis` tags, and the blind `red_team_reviewer` pre-mortem risks) before handing off to `creative-pod`.
