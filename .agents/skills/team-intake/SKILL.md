---
name: team-intake
description: Single zero-code front door for human inputs (Owner/CEO offers/budgets/vetoes, Strategist hypotheses/competitors, Graphic Designer assets/styles, Video Editor B-roll/pacing, Customer reviews) — classifies by hat, routes to ops/ or brand/, and wraps brand-setup for file drops.
---

# Team Intake (`team-intake`)

Single front door for human updates and file drops across the 4 studio hats (`ops/team.md`). Specialists never need to touch code.

## Hat Routing Rules
1. **Owner / CEO Hat (`brand/inputs/ceo/`):**
   - Offers, monthly budgets, channel priorities → update `ops/goals.md`.
   - Standing rules / vetoes → append to `brand/memory/human_directives.md` (explicitly mark `Contextual` vs. `Pinned`).
   - Product details / prices → update `brand/products.json` / `brand/DESIGN.md`.
2. **Strategist Hat (`brand/inputs/strategist/`, `brand/inputs/paid_ads/`):**
   - Campaign ideas, hypotheses, A/B pitches → `python scripts/ops.py add-item ...` into `ops/backlog.csv` (ICE-scored, user-chosen `--focus` tag).
   - Competitor notes / ad screenshots → save to `brand/inputs/strategist/competitor_notes/`.
3. **Graphic Designer Hat (`brand/inputs/graphic_designer/`):**
   - Packaging, cutouts, fonts, reference designs → invoke `brand-setup` inside Docker (`build_sku_assets.py` / `make_cutout.py`).
   - Aesthetic feedback → record as `Contextual` for the active ticket unless explicitly marked `Pinned`.
4. **Video Editor Hat (`brand/inputs/video_editor/`):**
   - Raw B-roll, audio tracks, reference Reels, overlays → index via `brand-setup`; run `scripts/competitor_spy.py` on reference Reels to extract beat sheets & Faster-Whisper transcripts.
5. **Social & Reviews (`brand/inputs/social_and_copy/`):**
   - Customer reviews/ratings → run `python scripts/harvest_voc.py` in Docker to append deduplicated win/pain quotes into `brand/reviews.md`.
   - Favorite past captions → calibrate `brand/VOICE.md` and `humanizer --mode profile`.

Always confirm in **1–2 lines** which hat was matched and which files were updated, then rebuild `ops/hq.html` (`scripts/build_hq.py`).
