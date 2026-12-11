# 1-Page Playbook: Video Editor Hat (`docs/playbooks/video_editor.md`)

> **Zero code required.** Never edit FFmpeg scripts. Drop raw clips, audio, or reference Reels into your folder — the studio builds `9:16` safe-zone renders, 51 talking-head video effects, and editable Premiere/CapCut hand-off kits inside Docker.

## 1. What You Own
- **Motion, Pacing & Safe Zones:** Reviewing `9:16` Reels (`y: 185–1530px` safe zone), voiceover pacing, captions, and Gate `G2` video sign-off.
- **Editable Hand-Off Kits:** Every `creative-pod` video run delivers `outputs/<run>/handoff/{script.md, vo.wav, captions.srt, shot_list.md}` ready for Premiere Pro, DaVinci Resolve, or CapCut.

## 2. Your Zero-Code Drop Folders (`brand/inputs/video_editor/`)
| Folder | Drop Here | What Happens Automatically |
|---|---|---|
| `b_roll_clips/` | Raw `.mp4` / `.mov` product pours, unboxings, founder clips | Spliced, cropped to `9:16`, or styled with `video-effects` in Docker |
| `reference_reels/` | Downloaded viral `.mp4` Reels you want to reverse-engineer | Extracts 6-beat sheets + Faster-Whisper transcripts (`competitor_spy.py`) |
| `audio_tracks/` | `.mp3` / `.wav` music beds, voiceovers, or SFX | Mixed into rendered Reels and synced to beats |
| `overlays_or_transitions/` | Transparent PNG badges, lower thirds, or light leaks | Composited safely inside `y: 185–1530px` |

## 3. Plain-English Prompts You Can Type
- *"I dropped a talking-head clip in `brand/inputs/video_editor/b_roll_clips/` — add `glitter-spotlight`, brand-tinted `checklist`, and a `comment-box` CTA using our brand colors."*
- *"Extract the beat sheet and spoken hook transcript from the reference Reel I dropped."*
- *"Generate a 9:16 Reel + voiceover `.wav` + `.srt` captions hand-off kit for Hero Product A."*
- *"00:08 beat: move the checklist card up 60px so it clears the caption bar and trim 1 second from the intro."*

## 4. Surgical `v1 → v2` Feedback (`http://localhost:8765`)
In **Tab 1 — Inbox & Iterations**, select **Iterate**, route to **`@Video Maker`**, pin the timestamp (e.g., `00:08`), and write your tweak. Only `video_maker` re-runs (`v2`) — untouched approved statics and copy remain `Approved`.
