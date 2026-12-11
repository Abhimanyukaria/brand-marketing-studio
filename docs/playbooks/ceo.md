# 1-Page Playbook: Owner / CEO Hat (`docs/playbooks/ceo.md`)

> **Zero code required.** You steer goals, offers, budgets, and final approvals — while the 3 Pods handle research, production, and safe staging inside Docker.

## 1. What You Own
- **Goals & Guardrails:** Update [`ops/goals.md`](../../ops/goals.md) with your monthly budget, priority SKUs, and channel mix (you decide your own acquisition/retention priorities).
- **Standing Rules & Vetoes:** Any permanent *"never say / never do"* rule goes into [`brand/memory/human_directives.md`](../../brand/memory/human_directives.md) (`Pinned`).
- **Final Spend & Public Launch Lock (`Tier T4`):** Nothing spends money, publishes live to Instagram/Facebook, sends WhatsApp broadcasts, or edits live Shopify prices/themes without your explicit approval.

## 2. Where to Drop Inputs
- Folder: [`brand/inputs/ceo/`](../../brand/inputs/ceo/) (new offer notes, updated pricing docs, standing brand rules).
- Optional API Keys: Copy [`.env.example`](../../.env.example) → `.env` on your own machine and paste keys **directly into `.env` — never into chat**.

## 3. Plain-English Prompts You Can Type
- *"start"* — opens Interactive Local HQ (`http://localhost:8765`), shows pending approvals and any red flags.
- *"Here is our new holiday offer: 15% off orders above $60 — update our goals and run Strategy Pod."*
- *"Pin this rule permanently: never include pricing tags on top-of-funnel ad visuals."*
- *"Approve `APR-0001` and hand off `WI-0001` to Execution Pod."*

## 4. How You Review & Approve (`http://localhost:8765`)
1. Open **Tab 1 — Inbox & Iterations** in Local HQ.
2. Check the **`WHY → WHAT → HOW`** summary and preview cards.
3. Click **Approve**, **Iterate** (with a note routed to a specific `@Agent`), **Hold**, or **Kill**.
4. Choose **`This Ticket Only (Contextual)`** for one-off tweaks or **`Pin as Permanent Rule`** when you want the studio to remember it forever.
