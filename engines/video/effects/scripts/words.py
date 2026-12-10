#!/usr/bin/env python3
"""Find when each word is said, so effects can land on the right word.

usage: python words.py input.mp4            -> prints "12.34  word" lines and saves input.words.json
Uses faster-whisper pre-installed inside brand-studio-devcontainer:latest.
"""
import json, os, sys

if len(sys.argv) < 2 or sys.argv[1].startswith('-'):
    sys.exit('Usage: python words.py <input.mp4>')
src = sys.argv[1]
out = os.path.splitext(src)[0] + '.words.json'
words = []
try:
    from faster_whisper import WhisperModel
except ImportError:
    sys.exit('faster-whisper is not installed in this container. Rebuild brand-studio-devcontainer:latest via .devcontainer/Dockerfile.')
model = WhisperModel(os.environ.get('WHISPER_MODEL', 'base'), device='cpu', compute_type='int8')
segs, _ = model.transcribe(src, word_timestamps=True, vad_filter=True)
words = [{'w': w.word.strip(), 's': round(w.start, 2), 'e': round(w.end, 2)} for s in segs for w in (s.words or [])]

with open(out, 'w', encoding='utf-8') as f:
    json.dump(words, f, indent=0)
for w in words: print(f"{w['s']:7.2f}  {w['w']}")
print(f'\nSaved {len(words)} words to {out}')
