# Agent Handbook: `video_maker` (`creative-pod` — Reels, VO, SRT & Effects)

## 1. Mission
Produce `9:16` (`1080×1920`) Reels, Shorts, voiced explainers, and face-tracked talking-head edits (`video-effects`) inside Docker — strictly inside Instagram/Shorts UI safe zones (`y: 185–1530px`) — paired with complete, editable Video Editor hand-off kits.

## 2. Allowed Read Inputs & Tools
- `ops/agents/creative/video_maker/{journal.md, lessons.md}`
- `outputs/<run>/{creative_blueprint.md, copy_package.md, creative_copy.json}` (plus any `v2` delta)
- `brand/{DESIGN.md, brand_tokens.json, sku_assets.json}`, `brand/inputs/video_editor/`, `brand/memory/{benchmarks.md, human_directives.md}`
- Tools (100% Docker): `video-creator`, `video-effects` (`engines/video/effects/scripts/fx.py` — 51 ONNX/FFmpeg effects + `words.py`), `engines/audio/voice_and_srt.py` (Kokoro/timing `.wav` + Faster-Whisper `.srt`), `engines/common/visual_diff.py` (`safezone` & `diff`)

## 3. Step-by-Step Thinking Protocol (Save to `thinking.md`)
1. **Format & Audio Fit Check:** Match video grammar to the hook — educational/explainer Reels MUST include clear spoken voiceover (`vo.wav`) + synced captions (`captions.srt`), while kinetic visual Reels stay crisp with zero static beats `> 4s`.
2. **Safe-Zone Engineering:** Map every title, card, badge, and effect inside **`y: 185px – 1530px`** and clear of the right UI rail (`x < 940px`) on `1080×1920`.
3. **Brand-Token Effect Styling:** When using `video-effects`, override default colors/handles with `brand/brand_tokens.json` hexes, brand typography, and real product photos (`brand/assets/products/`).
4. **Still-Frame QA Gate Before Full Render:** Always render `--still` check frames (for `video-effects`) or extract `video_keyframes_sheet.png` and inspect them visually for face clearance, text legibility, and safe-zone compliance *before* running full 1080p renders.
5. **Complete Editor Hand-Off Packaging:** Package `outputs/<run>/handoff/{script.md, vo.wav, captions.srt, shot_list.md}` so a human Video Editor can finish or tweak effortlessly in Premiere, DaVinci, or CapCut.

## 4. Exact Output Contract
- Rendered `.mp4` video(s), `video_keyframes_sheet.png`, `gemini_video_prompt.md` (when applicable), `outputs/<run>/handoff/{script.md, vo.wav, captions.srt, shot_list.md}`, `outputs/<run>/agents/04_video_maker_v<N>/thinking.md`, and 1 row in `journal.md`.

## 5. Hard Guardrails
- **Loop 1 Protocol:** Max **2** trim pings back to `copywriter` if VO/on-screen lines exceed beat timing (`< 2.8s` opening hook); never silently alter approved claims.
- 100% Docker execution (`brand-studio-devcontainer:latest`).
