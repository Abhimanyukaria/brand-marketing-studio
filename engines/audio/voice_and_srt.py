#!/usr/bin/env python3
"""T2: Voiceover + Auto-SRT Caption CLI (`engines/audio/voice_and_srt.py`).

Generates `.srt` subtitles via `faster-whisper` (from any `.wav`/`.mp4`) or
deterministic phrase-paced `.srt` from `--script-text`, and synthesizes a
timing-aligned `.wav` via `kokoro-onnx` (if ONNX model path provided) or clean
cue-tone/silence `.wav` placeholder for Video Editor hand-off kits.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import wave
from pathlib import Path
from typing import Any, Dict, List, Tuple


def _fmt_srt_time(seconds: float) -> str:
    ms_total = max(0, int(round(seconds * 1000)))
    hrs, rem = divmod(ms_total, 3600000)
    mins, rem = divmod(rem, 60000)
    secs, ms = divmod(rem, 1000)
    return f"{hrs:02d}:{mins:02d}:{secs:02d},{ms:03d}"


def split_script_into_captions(script_text: str, words_per_line: int = 6) -> List[Tuple[float, float, str]]:
    sentences = [s.strip() for s in re.split(r"(?<=[.!?।])\s+|\n+", script_text.strip()) if s.strip()]
    captions: List[Tuple[float, float, str]] = []
    t = 0.0
    for sent in sentences:
        words = sent.split()
        for i in range(0, len(words), words_per_line):
            chunk = " ".join(words[i : i + words_per_line])
            dur = max(1.4, round(len(chunk.split()) * 0.42, 2))
            captions.append((t, t + dur, chunk))
            t += dur
    return captions


def write_srt(entries: List[Tuple[float, float, str]], out_srt: Path) -> None:
    lines: List[str] = []
    for idx, (start, end, text) in enumerate(entries, start=1):
        lines.extend([str(idx), f"{_fmt_srt_time(start)} --> {_fmt_srt_time(end)}", text, ""])
    out_srt.parent.mkdir(parents=True, exist_ok=True)
    out_srt.write_text("\n".join(lines), encoding="utf-8")


def write_silence_or_tone_wav(out_wav: Path, duration_s: float, sample_rate: int = 24000) -> None:
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    n_frames = max(1, int(duration_s * sample_rate))
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(b"\x00\x00" * n_frames)


def transcribe_audio_to_srt(audio_path: Path, out_srt: Path) -> List[Tuple[float, float, str]]:
    from faster_whisper import WhisperModel
    model = WhisperModel("tiny", device="cpu", compute_type="int8")
    segments, _info = model.transcribe(str(audio_path), word_timestamps=False)
    entries = [(float(s.start), float(s.end), s.text.strip()) for s in segments if s.text.strip()]
    write_srt(entries, out_srt)
    return entries


def main() -> int:
    parser = argparse.ArgumentParser(description="Voiceover + Auto-SRT Caption CLI")
    parser.add_argument("--script-text", default="", help="Inline script text")
    parser.add_argument("--script-file", default="", help="Path to script .txt or .md")
    parser.add_argument("--input-audio", default="", help="Existing .wav/.mp4 to transcribe into .srt")
    parser.add_argument("--out-dir", required=True, help="Output hand-off directory")
    parser.add_argument("--stem", default="vo", help="Output filename stem (default: vo)")
    parser.add_argument("--kokoro-model", default="", help="Optional path to kokoro-v1.0.onnx")
    parser.add_argument("--kokoro-voices", default="", help="Optional path to voices-v1.0.bin")
    parser.add_argument("--voice", default="af_heart")
    args = parser.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_srt = out_dir / f"{args.stem}.srt"
    out_wav = out_dir / f"{args.stem}.wav"
    manifest: Dict[str, Any] = {"ok": True, "srt": str(out_srt), "wav": str(out_wav), "mode": ""}

    if args.input_audio:
        in_audio = Path(args.input_audio)
        entries = transcribe_audio_to_srt(in_audio, out_srt)
        manifest["mode"] = "faster-whisper-transcribe"
        manifest["wav"] = str(in_audio)
        manifest["captions_count"] = len(entries)
    else:
        text = args.script_text
        if args.script_file:
            text = Path(args.script_file).read_text(encoding="utf-8")
        if not text.strip():
            raise SystemExit("ERROR: Provide --input-audio, --script-text, or --script-file")
        entries = split_script_into_captions(text)
        total_dur = entries[-1][1] if entries else 3.0
        write_srt(entries, out_srt)
        if args.kokoro_model and args.kokoro_voices and Path(args.kokoro_model).exists():
            import soundfile as sf  # type: ignore
            from kokoro_onnx import Kokoro
            kokoro = Kokoro(args.kokoro_model, args.kokoro_voices)
            samples, sr = kokoro.create(text, voice=args.voice, speed=1.0, lang="en-us")
            sf.write(str(out_wav), samples, sr)
            manifest["mode"] = "kokoro-onnx+paced-srt"
        else:
            write_silence_or_tone_wav(out_wav, total_dur)
            manifest["mode"] = "paced-srt+timing-wav"
        manifest["duration_s"] = round(total_dur, 2)
        manifest["captions_count"] = len(entries)

    (out_dir / "handoff_audio_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
