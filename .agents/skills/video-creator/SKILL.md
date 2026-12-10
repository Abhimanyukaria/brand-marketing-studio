---
name: video-creator
description: Create Reels and short-form social videos (9:16, 4:5, 1:1, 16:9) with Instagram UI safe-zone protection, offering 3 options: Simple Motion MP4, Trend Reversal MP4, and a Gemini Video Master Prompt.
---

# Video Creator (`video-creator`)

Use this skill when the user wants Reels, Shorts, or video ads for a product.

---

## 1. Load Context
Read:
- `brand/brand_tokens.json` (`palettes`, `website`, `phone_whatsapp`, `assets.logo_main`)
- `brand/DESIGN.md` (safe-zone & video standards)
- `brand/COMPLIANCE.md`
- `brand/products.json` & `brand/sku_assets.json`
- `brand/questionnaire/QUESTION_BANK.md`

---

## 2. Intake (From `QUESTION_BANK.md`)
- **Screen 1 (one `ask_question` call — skip any already answered):**
  `Q-SKU`, `VID-TYPE`, `VID-ASPECT`, `VID-SOURCE` (only if Trend Remake or All 3 is chosen), `Q-MODE`
- **If `Q-MODE == Customize`:**
  Run one follow-up `ask_question` with `VID-AUDIO`, `IMG-PALETTE` (from `brand_tokens.json -> palettes`), and `brand/questionnaire/CREATIVE_BRIEF_TEMPLATE.md`.
  Save the completed brief to `outputs/<YYYY-MM-DD>_<sku>/brief.md`.

---

## 3. Execute
1. **Asset & Copy Prep:** Ensure `creative_copy.json` exists in `outputs/<YYYY-MM-DD>_<sku>/` (reuse from `image-creator` if present, or draft one). Verify cutout exists via `sku_assets.json`.
2. **Trend Input & Pre-Render Hook/Beat Scoring:**
   - If auto-scrape: run `trend-hook-extractor` (`trend_scraper.py` with Outlier Multiple ranking).
   - If Reel URL or file in `brand/inputs/video_editor/reference_reels/`: extract beat timings (`0–2.6s`, `2.6–6.0s`, `6.0–8.0s`) and hook text.
   - **Pre-Shoot / Pre-AI-Render Hook & Beat Gate:** Run `.agents/skills/trend-hook-extractor/scripts/hook_and_beat_scorer.py` inside Docker on the spoken/on-screen hook (`--hook`) and script (`--beats`) so the hook lands in `< 2.8s` (`>= 70 STRONG` or `>= 50 OK`), no static beat exceeds `4.0s`, and the final beat loops back to Beat 1.
3. **Render Requested Options in Docker:**
   - **Option 1 — Simple Motion MP4:**
     ```bash
     docker run --rm -v "$PWD:/workspace" -w /workspace brand-studio-devcontainer:latest \
       python engines/video/reel_simple.py --sku <handle> --aspect <aspect> --palette <palette_key> \
       --copy outputs/<date>_<sku>/creative_copy.json --out outputs/<date>_<sku>
     ```
   - **Option 2 — Trend Reversal MP4:**
     ```bash
     docker run --rm -v "$PWD:/workspace" -w /workspace brand-studio-devcontainer:latest \
       python engines/video/reel_trend_reversal.py --sku <handle> --aspect <aspect> --palette <palette_key> \
       --copy outputs/<date>_<sku>/creative_copy.json --out outputs/<date>_<sku>
     ```
   - **Option 3 — Gemini Video Master Prompt:**
     Fill [references/gemini_video_prompt_template.md](references/gemini_video_prompt_template.md) using the SKU's assets, `brand_tokens.json` hexes, and timecoded beats, and save to `outputs/<date>_<sku>/gemini_video_prompt.md`.
   - **Custom Audio (if requested in Customize):** Mix track from `brand/inputs/video_editor/audio_tracks/` using `ffmpeg` inside Docker.

---

## 4. Review Gate
Share the `.mp4` paths, preview keyframes, and/or `gemini_video_prompt.md`. Ask if the user wants timing, copy, or aspect-ratio adjustments.

---

## 5. Hand-Off
1. Log every generated video and prompt to `outputs/outputs_registry.csv` via `python scripts/log_output.py` in Docker.
2. Suggest next steps: `caption-writer` (for Reel caption) or `social-publisher`.
