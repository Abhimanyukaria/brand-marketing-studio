---
name: studio-hq-sync
description: Optional connector to synchronize local ops/ state with an isolated Google Drive Studio HQ folder (explicitly allowlisted in ops/drive.json) and consume human feedback/decisions from Local HQ (http://localhost:8765 / ops/feedback_queue.jsonl), synced Google Docs/Sheets, or Canva comments.
---

# Studio HQ Sync (`studio-hq-sync` — Local HQ + Optional Drive Connector)

> **LOCAL-FIRST DEFAULT:** Local Interactive HQ (`http://localhost:8765`) works with **zero** cloud setup. Google Drive syncing is 100% optional and stays dormant until you populate `ops/drive.json`.
> **STRICT DRIVE SAFETY GUARD:** Before any Google Drive/Docs/Sheets write, every target ID MUST pass `python scripts/ops.py check-drive-id <ID>` inside Docker. Never touch, move, rename, or delete any file outside `ops/drive.json`.

---

## 1. Pull Human Inputs & Decisions (`sync-pull`)
1. **Local Interactive HQ (`http://localhost:8765`):** Run `python scripts/ops.py consume-feedback` inside Docker to apply any queued `ops/feedback_queue.jsonl` entries (marks only targeted `@Agent` step as `Needs-Iteration`, leaves untouched deliverables `Approved`, writes `pinned` rules to `lessons.md`).
2. **Optional Google Drive Studio HQ (only if `ops/drive.json` has IDs populated):**
   - Read `Approvals_Iterations` and `Backlog_ICE` from your Tracker Sheet and sync any changed decisions via `ops.py decide` / `ops.py submit-feedback`.
   - Read open comments from your allowlisted Pod Docs and log them strictly as human feedback text (`ops.py submit-feedback`).
3. **Optional Canva Comments:** If a creative was synced to Canva, inspect reviewer comments via Canva MCP and log actionable edits via `ops.py submit-feedback`.

## 2. Push Studio Updates (`sync-push`)
1. Rebuild `ops/hq.html` (`python scripts/build_hq.py`) inside Docker.
2. *(Optional Drive)* Run `python scripts/prep_drive_sync.py` inside Docker to build tab payloads and verify IDs against `ops/drive.json`, then push to your allowlisted Sheet and Pod Docs.
