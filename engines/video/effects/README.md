# Docker Video Effects Engine (`engines/video/effects/`)

Adapted from [`vibha-ramprakash/claude-video-effects`](https://github.com/vibha-ramprakash/claude-video-effects) (MIT License) for **Antigravity + 100% Docker-isolated execution**.

## What Changed From Upstream
1. **Security Hardening:**
   - Removed the upstream dynamic `exec(open('fx_private.py').read(), globals())` hook.
   - Removed runtime `pip install faster-whisper` from `scripts/words.py` and dropped host-mutating `setup.sh`.
   - Replaced unclosed `open(...)` calls with `with open(...)` context managers.
   - Added CLI path validation (rejects paths starting with `-` to prevent `ffmpeg` flag injection), hex color parsing guards, and a safe upper clamp on `slow-push` blur sigma (`<= 0.04 * W`).
2. **Docker-Native ONNX Segmentation (Zero Image Bloat):**
   - Added automatic fallback in `Tracker` to official OpenCV Zoo `human_segmentation_pphumanseg_2023mar.onnx` (Apache 2.0) running on our pre-installed `onnxruntime`, so all 51 effects work out of the box in `brand-studio-devcontainer:latest` without installing `mediapipe` / `opencv-contrib-python` (~200 MB saved).
   - Retains `mediapipe` support automatically if installed.
3. **Brand-Theming Extensions (Backward Compatible):**
   - `checklist`: supports `tint`, `color`, and `tick_color` hex options (pass colors from `brand/brand_tokens.json`).
   - `comment-box`: supports `handle`, `reply`, `chip`, `avatar_letter`, `avatar_color`, and `chip_color` hex options.

## Quick Docker Commands

```bash
# List all 51 effects
docker run --rm -v "$PWD:/workspace" -w /workspace brand-studio-devcontainer:latest \
  python engines/video/effects/scripts/fx.py --list

# Extract word-level timestamps for syncing effects to speech
docker run --rm -v "$PWD:/workspace" -w /workspace brand-studio-devcontainer:latest \
  python engines/video/effects/scripts/words.py <video.mp4>

# Render visual QA check frames first (fast)
docker run --rm -v "$PWD:/workspace" -w /workspace brand-studio-devcontainer:latest \
  python engines/video/effects/scripts/fx.py --plan <plan.json> <input.mp4> <out>/check.png --still 6.0,9.7,18.8

# Render final 1080p MP4 (original audio preserved)
docker run --rm -v "$PWD:/workspace" -w /workspace brand-studio-devcontainer:latest \
  python engines/video/effects/scripts/fx.py --plan <plan.json> <input.mp4> <out>/output_effects.mp4
```

See [`.agents/skills/video-effects/SKILL.md`](../../../.agents/skills/video-effects/SKILL.md) for the full 51-effect table and brand-token presets.
