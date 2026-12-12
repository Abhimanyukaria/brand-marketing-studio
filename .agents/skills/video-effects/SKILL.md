---
name: video-effects
description: Add any of 51 face-tracking and person-segmented video effects (spotlight, glitter-spotlight, backdrop-word, orbit, fan-build, cover-star, checklist, headline-box, locked-on, slow-push, comment-box, messages, liquid-glass-graph, etc.) to talking-head, founder, or UGC Reels inside Docker, styled dynamically from brand/brand_tokens.json.
---

# Video Effects (`video-effects`)

Adapted for **100% Docker-isolated execution** from [`vibha-ramprakash/claude-video-effects`](https://github.com/vibha-ramprakash/claude-video-effects) (MIT), security-hardened and dynamically styled using `brand/brand_tokens.json`.

- **Zero Extra Docker Bloat:** Runs out of the box on `brand-studio-devcontainer:latest` using OpenCV Zoo `yunet.onnx` (face tracking) + OpenCV Zoo `human_segmentation_pphumanseg_2023mar.onnx` (portrait segmentation via `onnxruntime`), with optional `mediapipe` support if installed.
- **Security Hardened:** Removed upstream dynamic `exec(open('fx_private.py').read(), globals())`, removed runtime `pip install` from `words.py`, excluded host-mutating `setup.sh`, guarded CLI paths against `ffmpeg` flag injection, and guarded hex color parsing.

> **100% Docker-Only Rule:** Never run `fx.py` or `words.py` directly on the host OS. Every command executes inside `brand-studio-devcontainer:latest`.
>
> **Authentic UI & Commercial Audio Compliance:** Simulated UI overlays (`comment-box`, `messages`, `tap`, `profile-wall`, `apple-toggles`) are for illustrative CTA storytelling (e.g. `"Comment SHOP for the link"`) — never fabricate fake customer endorsements, unverified view counts, or deceptive OS notifications in paid ads (FTC / ASCI truth-in-advertising rules). Always verify commercial music/audio licensing before publishing Reels or running paid ads.

---

## 1. Load Brand Tokens First
Read:
- `brand/brand_tokens.json` (`colors.primary_dark`, `colors.brand_accent_gold`, `colors.secondary_packaging_warm`, `instagram_handle`, `website`)
- `brand/DESIGN.md` (Instagram Reels safe zones `y: 185–1530px`, logo & packaging fidelity)
- `brand/COMPLIANCE.md` (regional ad-standards claims guardrails)

Always pass your brand's colors, handle, and product photos (`brand/assets/products/`) into `fx.py` options instead of generic defaults.

---

## 2. Docker-Isolated Workflow

### Step A — Extract Word Timestamps (When Syncing to Speech)
```bash
docker run --rm -v "$PWD:/workspace" -w /workspace brand-studio-devcontainer:latest \
  python engines/video/effects/scripts/words.py <video.mp4>
```

### Step B — Draft an Effects Plan (`<name>_effects.json`)
Keep each effect window crisp (`1.8–4.0s`) and place camera effects (`locked-on`, `lean-in`, `spotlight`, `slow-push`) first when overlapping:
```json
{
  "effects": [
    {"fx": "glitter-spotlight", "start": 2.0, "end": 5.0, "text": "CLEAN CARE", "color": "#D4AF37"},
    {"fx": "fan-build", "start": 6.0, "end": 9.5, "images": "brand/assets/products", "count": 5},
    {"fx": "checklist", "start": 11.0, "end": 15.0, "title": "Why Customers Switch", "tint": "#1A3C34", "color": "#D4AF37", "tick_color": "#4CAF50", "text": "Clean Formula::Zero harsh sulphates|Lightweight Feel::Daily non-sticky care|Transparent Labels::Every active listed"},
    {"fx": "comment-box", "start": 16.0, "end": 19.0, "text": "SHOP", "handle": "your_brand", "reply": "Link sent to your DM", "chip": "example-brand.com", "avatar_letter": "B", "avatar_color": "#1A3C34", "chip_color": "#D4AF37"}
  ]
}
```

### Step C — Visual QA Gate (`--still` Check Frames First)
Render midpoint still frames and inspect them before doing a full 1080p render:
```bash
docker run --rm -v "$PWD:/workspace" -w /workspace brand-studio-devcontainer:latest \
  python engines/video/effects/scripts/fx.py --plan <plan.json> <input.mp4> <out_dir>/check.png --still 3.5,7.8,13.0,17.5
```
Verify face clearance, logo clarity, compliance, and Reels safe zones (`y: 185–1530px`).

### Step D — Full 1080p Render (Preserves Original Audio)
```bash
docker run --rm -v "$PWD:/workspace" -w /workspace brand-studio-devcontainer:latest \
  python engines/video/effects/scripts/fx.py --plan <plan.json> <input.mp4> <out_dir>/<name>_effects.mp4
```
- List all 51 effects:
  ```bash
  docker run --rm -v "$PWD:/workspace" -w /workspace brand-studio-devcontainer:latest \
    python engines/video/effects/scripts/fx.py --list
  ```

---

## 3. All 51 Effects Quick Reference

| # | `fx` name | Effect Summary | # | `fx` name | Effect Summary |
|---|---|---|---|---|---|
| 1 | `noise` | Cards pile up behind head | 27 | `check-pills` | Grid room + pinned cards + cursor clicks |
| 2 | `lineup` | Numbered tiles fan above head | 28 | `timeline` | Film grade + editing timeline + playhead |
| 3 | `locked-on` | Corner brackets lock onto face | 29 | `headline-box` | Punch-in + boxed two-line headline |
| 4 | `orbit` | Product/reel cards circle speaker | 30 | `profile-wall` | Grid wall behind head + counter |
| 5 | `lean-in` | Fast punch-in on emphasis word | 31 | `tier-list` | Tier list drops + item flies to S-tier |
| 6 | `backdrop-word` | Giant serif/bold word behind speaker | 32 | `broll-split` | B-roll on top + speaker below |
| 7 | `spotlight` | Dimmed room + lit speaker (`glitter-spotlight`) | 33 | `phone-fan` | Cards fan out like phones under headline |
| 8 | `the-bill` | Receipt prints lines above head | 34 | `dot-reveal` | Glowing dots build into full frame |
| 9 | `moody` | Color grade (`moody`/`bw`/`warm`/`cool`/`pop`) | 35 | `headline-wall` | Stacked headlines + total counter |
| 10 | `swipe` | Before/after slider sweeps frame | 36 | `checklist` | Brand-tinted checklist ticks off |
| 11 | `todo` | Checklist card beside head | 37 | `liquid-glass-graph` | Frosted climbing metric graph |
| 12 | `comment-box` | IG comment bar types CTA keyword | 38 | `carousel-spin` | 3D product card carousel spins around head |
| 13 | `tap` | Follow button flips to Following | 39 | `match-cut` | Pages cut on highlighted word |
| 14 | `pause-point` | Freeze frame + hand-drawn arrow | 40 | `apple-toggles` | Switches flip on line by line |
| 15 | `uninstall` | Glitchy uninstall bar breaks frame | 41 | `led-sign` | Dimmed room + glowing LED sign behind head |
| 16 | `reel-frame` | Shrinks video into IG reel card | 42 | `slow-push` | Cinematic push-in + soft background blur |
| 17 | `shortcut-rain` | Keys rain behind head | 43 | `over-the-shoulder-zoom` | Corner push-ins + side-by-side glass graphs |
| 18 | `reject-stamp` | Bold stamp slams on screen | 44 | `messages` | Frosted notification bubbles pop up |
| 19 | `countdown-flip` | 3-2-1 flip clock above head | 45 | `place-in-grid` | Shrinks speaker into center of 3×3 grid |
| 20 | `rabbit-hole` | Tunneling spin transition | 46 | `tape-label` | Tape strip label lands on frame |
| 21 | `cover-star` | Magazine cover behind head | 47 | `select-resize` | Selection box drags stat larger |
| 22 | `scribble` | Marker doodles draw around speaker | 48 | `wave-trim` | Voice waveform trim graphic above head |
| 23 | `glass-widgets` | Frosted glass widgets around head | 49 | `huge-strike` | Huge serif word crossed out behind head |
| 24 | `red-collage` | B&W speaker + bold word + 3 lines | 50 | `crayon-write` | Crayon writes & underlines word behind head |
| 25 | `split-headline` | Headline slides down, pushes speaker | 51 | `fan-build` | Product/reel covers deal into fan behind head |
| 26 | `pastel-word` | Soft backdrop + giant word + profile card | | | |

---

## 4. Hand-Off
1. Log the rendered video to `outputs/outputs_registry.csv` via `python scripts/log_output.py` in Docker.
2. Suggest next steps: `caption-writer`, `social-publisher`, or handing back into `creative-pod`.
