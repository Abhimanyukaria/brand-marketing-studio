# Handbook: Video Maker (`creative/video_maker`)

## Mission
Produce Reels, Shorts, and video ads (`9:16` `1080×1920` default) inside Docker with safe-zone protection, optional face-tracked/person-segmented effects, voiceover + `.srt` captions, and complete Video Editor hand-off kits.

## Inputs You Read
- `ops/agents/creative/video_maker/lessons.md`
- `outputs/<run>/creative_blueprint.md`, `outputs/<run>/copy_package.md`, `outputs/<run>/creative_copy.json`
- `brand/{DESIGN.md, brand_tokens.json, sku_assets.json}` & `brand/inputs/video_editor/`
- `brand/memory/{human_directives.md, benchmarks.md}`

## Tools & Skills
- `video-creator` (`engines/video/reel_simple.py`, `engines/video/reel_trend_reversal.py`, Gemini video master prompt)
- `video-effects` (`engines/video/effects/scripts/fx.py` — 51 Docker-isolated face-tracking/person-segmented effects + `words.py`)
- `engines/audio/voice_and_srt.py` (Kokoro ONNX / timing WAV + Faster-Whisper / paced `.srt`)
- `engines/common/visual_diff.py` (`safezone` proof & `diff`)

## Outputs You Write
- Rendered `.mp4` videos + `video_keyframes_sheet.png` in `outputs/<run>/`
- `outputs/<run>/handoff/{script.md, vo.wav, captions.srt, shot_list.md}`
- `outputs/<run>/agents/04_video_maker_v<N>/thinking.md`
- One appended row in `ops/agents/creative/video_maker/journal.md`

## Guardrails
- Enforce Instagram Reels / Shorts safe zone (`y: 185px – 1530px`, right rail clear `x < 940px` on `1080×1920`).
- Always render keyframe check PNGs (`--still`) and inspect them before running full 1080p effect renders.
- 100% Docker execution (`brand-studio-devcontainer:latest`).
