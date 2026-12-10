---
name: red-flag-watch
description: Run on-demand read-only anomaly checks across Shopify pricing/catalog, missing SKU visual assets, Social/WhatsApp queues, stale approvals, and boolean .env connector readiness (zero secret exposure), updating ops/red_flags.csv and ops/hq.html.
---

# Red-Flag Watch (`red-flag-watch`)

Uses `ops/agents/red_flag/red_flag_sentinel/HANDBOOK.md` and `ops/red_flag_rules.json` (read-only Tier `T1`).

## Commands (Inside Docker)
```bash
docker run --rm -v "$PWD:/workspace" -w /workspace brand-studio-devcontainer:latest \
  python scripts/red_flag_watch.py --mode check
```
- **What It Checks:** `pricing_bugs_count > 0`, missing SKU cutouts/packaging, failed social or WhatsApp queue sends, stale pending approvals (`> 48h`), and boolean `.env` connector readiness (NEVER prints or exposes secret values; points missing keys to `.env.example`).
- **Optional Report Export:** Pass `--out outputs/analytics/health_report.md` to write a markdown summary.
- **Severity:** `critical`/`high` (Act Now — top banner on `http://localhost:8765`), `medium` (Fix Soon), `low` (Monitor). Never mutates live spend or storefronts automatically.
