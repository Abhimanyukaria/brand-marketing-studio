# Studio Operations Brain (`ops/`)

`ops/` holds the shared orchestration protocol, 3-Pod subagent homes, backlog, approval ledger, red-flag rules, and Interactive Local HQ dashboard (`ops/hq.html`).

| File / Folder | Purpose |
|---|---|
| [`PROTOCOL.md`](PROTOCOL.md) | 3-Pod handoff contract, 6-stage lifecycle, `T1–T4` approval tiers, blind-critic isolation & `v1 → v2` iteration rules |
| [`agents/ROSTER.md`](agents/ROSTER.md) | Master directory of all **13 independent subagents** (`HANDBOOK.md`, `journal.md`, `lessons.md`) |
| [`goals.md`](goals.md) | Your brand's KPIs, budget guardrails, and preferred channel focus |
| [`team.md`](team.md) | Decision hats (`Owner/CEO`, `Strategist`, `Graphic Designer`, `Video Editor`) — works for solo founders or full teams |
| [`backlog.csv`](backlog.csv) | ICE-scored work items (`WI-xxxx`) moving across `strategy-pod` → `creative-pod` → `execution-pod` |
| [`approvals.csv`](approvals.csv) | Gate `G1`, `G2`, and `G3/T4` approval ledger |
| [`feedback_queue.jsonl`](feedback_queue.jsonl) | Surgical `@Agent` iteration queue submitted from Local HQ (`http://localhost:8765`) or chat |
| [`red_flags.csv`](red_flags.csv) & [`red_flag_rules.json`](red_flag_rules.json) | On-demand anomaly checks (pricing bugs, missing cutouts, failed sends, stale approvals) |
| [`learnings.md`](learnings.md) | Validated experiment verdicts fed back into `strategy-pod` |
| [`drive.json`](drive.json) | Optional Google Drive Studio HQ allowlist (empty by default; local-first out of the box) |
| [`hq.html`](hq.html) | Built Interactive / Offline Local HQ dashboard (`http://localhost:8765`) |
| [`workflows/`](workflows/) | Parallelized 3-Pod workflow scripts (`strategy_pod_run.py`, `creative_pod_run.py`, `execution_pod_run.py`) |
