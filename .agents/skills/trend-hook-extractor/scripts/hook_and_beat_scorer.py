#!/usr/bin/env python3
"""
Pre-Shoot & Pre-AI-Render Hook Scorer + Timed Beat Sheet + Outlier Swipe Ranker.

Adapted from Jakeschincariol/instagram-agent-skill (hookscore.py, beats.py, swipe.py),
MIT License (see THIRD_PARTY_NOTICES.md). Dynamically loads product markers and optional
compliance blocklist phrases from brand/products.json and brand/brand_tokens.json.

Always execute inside Docker:
  docker run --rm -v "$PWD:/workspace" -w /workspace brand-studio-devcontainer:latest \
    python .agents/skills/trend-hook-extractor/scripts/hook_and_beat_scorer.py \
    --hook "Stop layering 3 heavy steps. Switch to one clean daily ritual instead."

  docker run --rm -v "$PWD:/workspace" -w /workspace brand-studio-devcontainer:latest \
    python .agents/skills/trend-hook-extractor/scripts/hook_and_beat_scorer.py \
    --beats script.txt --target 20
"""
from __future__ import annotations
import argparse
import json
import os
import re
import statistics
from typing import Any, Optional

HERE = os.path.dirname(os.path.abspath(__file__))
HOOKS_JSON = os.path.join(HERE, "..", "references", "reel_hooks_26.json")
PRODUCTS_JSON = os.path.join("brand", "products.json")
TOKENS_JSON = os.path.join("brand", "brand_tokens.json")

WORD_RE = re.compile(r"[A-Za-z0-9₹$€£%'’-]+")
NUMBER_RE = re.compile(
    r"(?:₹|rs\.?|\$|€|£)\s?\d[\d,]*(?:\.\d+)?"
    r"|\b\d[\d,]*(?:\.\d+)?\s?"
    r"(?:%|k\b|x\b|ml\b|oz\b|g\b|gm\b|hrs?\b|hours?\b|mins?\b|minutes?\b"
    r"|days?\b|weeks?\b|months?\b|years?\b|steps?\b|drops?\b|spoons?\b)?",
    re.IGNORECASE,
)
PROPER_RE = re.compile(r"(?<!^)\b[A-Z][a-z]{2,}\b")
HASHTAG_RE = re.compile(r"(?:^|\s)#\w+")

SPOKEN_NUMBERS = {
    "zero", "two", "three", "four", "five", "six", "seven", "eight", "nine",
    "ten", "eleven", "twelve", "fifteen", "twenty", "thirty", "forty", "fifty",
    "sixty", "seventy", "eighty", "ninety", "hundred", "thousand",
    "half", "twice", "triple",
}

BASE_SPECIFICITY_MARKERS = {
    "ml", "oz", "grams", "seconds", "minutes", "days", "weeks",
    "formula", "serum", "cleanser", "oil", "cream", "mask", "routine",
    "bundle", "kit", "bottle", "label", "ingredients", "actives",
}

STAKES = {
    "stop", "never", "wrong", "mistake", "mistakes", "lost", "lose", "losing",
    "cost", "costs", "wasted", "waste", "nobody", "no", "not", "don't", "dont",
    "doesn't", "didn't", "can't", "won't", "quit", "replaced", "replaces",
    "cut", "saved", "first", "worst", "truth", "secret", "hidden", "before",
    "until", "instead", "but", "except", "unless", "problem", "risk", "warning",
    "still", "already", "only", "without", "versus", "vs", "actually",
    "dry", "dryness", "itchy", "greasy", "sticky", "residue", "breakage",
    "flakes", "flaky", "dull", "rough", "irritation", "sulphates", "sulfates",
    "parabens", "fillers", "harsh", "overpriced", "cluttered",
}

WEAK_OPENERS = [
    "so", "ok", "okay", "hey", "hi", "hello", "guys", "welcome",
    "today", "basically", "honestly", "look", "listen", "um", "just", "let",
    "lets", "let's", "i wanted", "i want", "one of", "have you", "did you",
    "do you", "are you", "in this", "in today", "the thing", "a lot",
    "there is", "there are", "as a", "when it", "you know",
]

IMPERATIVES = {
    "stop", "steal", "copy", "delete", "try", "watch", "read", "save",
    "use", "switch", "mix", "apply", "wash", "skip", "quit",
    "never", "always", "don't", "dont", "do", "put", "check", "look",
}

BASE_DEALBREAKERS = [
    (re.compile(r"(?i)^\s*(?:stop scrolling|don'?t scroll|wait a second)"),
     "Opens with 'stop scrolling'. Asking for attention proves the hook hasn't earned it."),
    (re.compile(r"(?i)\b(?:in (?:this|today'?s) (?:video|reel)|i'?m going to show you|let'?s talk about)\b"),
     "Video preamble ('In this video...'). Delete it and open directly on the claim."),
    (re.compile(r"(?i)^\s*(?:hey |hi |hello |welcome )"),
     "Greeting opener. Viewers scroll past greetings in < 1.5s."),
    (HASHTAG_RE,
     "Hashtag inside the spoken/on-screen hook. Move hashtags to the bottom of the caption."),
    # Universal ad-standards dealbreakers (see brand/COMPLIANCE.md)
    (re.compile(r"(?i)\b(?:100%\s*chemical[- ]?free|chemical[- ]?free)\b"),
     "Compliance Violation: Avoid '100% Chemical-Free'. Specify what is excluded (e.g., 'Free from sulphates, parabens & mineral oils')."),
    (re.compile(r"(?i)\b(?:cures?\s+baldness|permanent\s+hair\s+regrowth|100%\s+hair\s*fall\s+stop|cures?\s+(?:alopecia|acne|eczema|psoriasis)|guaranteed\s+100%)\b"),
     "Compliance Violation: Never make unsubstantiated permanent-cure or guaranteed-outcome claims."),
    (re.compile(r"(?i)\b(?:skin\s+whitening|fairness\s+cream|makes?\s+skin\s+fair|instant\s+fairness)\b"),
     "Compliance Violation: Never use whitening/fairness claims. Use 'enhances natural radiance & even-looking tone'."),
]

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "been", "but", "by", "do", "for",
    "from", "had", "has", "have", "he", "her", "here", "him", "his", "how", "i",
    "if", "in", "into", "is", "it", "its", "it's", "just", "me", "my", "no",
    "not", "of", "on", "one", "or", "our", "out", "she", "so", "some", "that",
    "the", "their", "them", "then", "there", "these", "they", "this", "to", "up",
    "us", "was", "we", "were", "what", "when", "which", "who", "why", "will",
    "with", "would", "you", "your", "you're",
}


def _load_brand_markers() -> set[str]:
    markers = set(BASE_SPECIFICITY_MARKERS)
    if os.path.exists(PRODUCTS_JSON):
        try:
            with open(PRODUCTS_JSON, encoding="utf-8") as f:
                data = json.load(f)
            for p in data.get("products", []):
                for field in (p.get("title", ""), p.get("product_type", "")):
                    for w in re.findall(r"[A-Za-z]{3,}", field.lower()):
                        markers.add(w)
                for tag in p.get("tags", []) or []:
                    for w in re.findall(r"[A-Za-z]{3,}", str(tag).lower()):
                        markers.add(w)
        except Exception:
            pass
    return markers


def _load_dealbreakers() -> list[tuple[re.Pattern, str]]:
    rules = list(BASE_DEALBREAKERS)
    if os.path.exists(TOKENS_JSON):
        try:
            with open(TOKENS_JSON, encoding="utf-8") as f:
                tok = json.load(f)
            for phrase in tok.get("custom_forbidden_phrases", []) or []:
                p_str = str(phrase).strip()
                if p_str:
                    rules.append((
                        re.compile(re.escape(p_str), re.IGNORECASE),
                        f"Brand Custom Blocklist Violation: '{p_str}'",
                    ))
        except Exception:
            pass
    return rules


BRAND_MARKERS = _load_brand_markers()
DEALBREAKERS = _load_dealbreakers()


def clamp(n: float) -> float:
    return max(0.0, min(100.0, n))


def words(text: str) -> list[str]:
    return WORD_RE.findall(re.sub(r"(?<=\d),(?=\d)", "", text))


def load_formulas(path: str = HOOKS_JSON) -> list[dict[str, Any]]:
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        d = json.load(f)
    by_id = {h["id"]: h for h in d.get("hooks", [])}
    order = d.get("classify_order") or sorted(by_id)
    compiled = []
    for i in order:
        if i in by_id:
            h = dict(by_id[i])
            h["_regex"] = re.compile(h["match"], re.IGNORECASE)
            compiled.append(h)
    return compiled


def classify_hook_26(hook_text: str, formulas: Optional[list[dict[str, Any]]] = None) -> dict[str, Any]:
    """Match a hook against the 26 Spoken/On-Screen Reel formulas + IG1-IG10 fallback."""
    if formulas is None:
        formulas = load_formulas()
    clean = (hook_text or "").strip().split("\n")[0][:160]
    if not clean:
        return {"formula_id": None, "ig_code": "Unknown", "formula_name": "Visual-only hook"}

    for h in formulas:
        if h["_regex"].search(clean):
            return {
                "formula_id": h["id"],
                "ig_code": h["ig_code"],
                "formula_name": f"#{h['id']} {h['name']} ({h['ig_code']})",
                "on_screen_pattern": h.get("on_screen", ""),
            }

    low = clean.lower()
    if any(w in low for w in ["myth", "wrong", "stop ", "truth about", "nobody tells you", "harsh chemical"]):
        return {"formula_id": 2, "ig_code": "IG2/IG7", "formula_name": "Contrarian Truth / Myth-Buster (IG2/IG7)"}
    if any(w in low for w in ["step", "routine", "how i", "how to", "framework", "ways to use", "reset"]):
        return {"formula_id": 9, "ig_code": "IG8/IG10", "formula_name": "Routine Framework / Teardown (IG8/IG10)"}
    if any(c.isdigit() for c in low):
        return {"formula_id": 11, "ig_code": "IG1/IG5", "formula_name": "Number-First Result / Listicle (IG1/IG5)"}
    if "?" in low or any(w in low for w in ["when your", "that moment", "pov", "feels rough", "sticky"]):
        return {"formula_id": 16, "ig_code": "IG3", "formula_name": "Relatable Cold-Open Question (IG3)"}
    return {"formula_id": 24, "ig_code": "IG4/IG9", "formula_name": "Origin Story / Pattern-Interrupt (IG4/IG9)"}


def check_length(text: str) -> tuple[float, str]:
    w = words(text)
    n = len(w)
    secs = n / 2.75  # ~165 WPM spoken
    chars = len(text.strip())
    if 5 <= n <= 13:
        score = 100.0
    elif n < 5:
        score = clamp(100 - (5 - n) * 20)
    else:
        score = clamp(100 - (n - 13) * 10)
    if chars > 70:
        score -= 10
    return clamp(score), f"{n} words, {chars} chars, ~{secs:.1f}s spoken (ideal: 5-13 words / <2.8s)"


def check_specificity(text: str) -> tuple[float, str]:
    nums = [n.strip() for n in NUMBER_RE.findall(text) if n.strip()]
    propers = set(PROPER_RE.findall(text))
    low = [w.lower().strip("'’") for w in words(text)]
    spoken = [w for w in low if w in SPOKEN_NUMBERS or w in BRAND_MARKERS]
    hits = len(nums) + len(propers) + len(spoken)
    score = 15.0 if hits == 0 else clamp(45 + hits * 28)
    found = ", ".join((nums[:2] + sorted(set(spoken))[:3] + sorted(propers)[:2])[:4])
    return score, (f"{hits} concrete marker(s)" + (f": {found}" if found else " — add a number, ingredient, or timeframe"))


def check_stakes(text: str) -> tuple[float, str]:
    w = [x.lower().strip("'’") for x in words(text)]
    hits = [x for x in w if x in STAKES]
    markers = sorted(set(hits))
    if re.search(r"(?:₹|rs\.?|\$|€|£)\s?\d", text, re.IGNORECASE):
        markers.append("price_mention")
    n = len(markers)
    score = {0: 25.0, 1: 75.0}.get(n, 100.0)
    detail = f"{n} tension/problem marker(s)" + (f": {', '.join(markers[:4])}" if markers else " — no problem or tension named")
    return clamp(score), detail


def check_frontload(text: str) -> tuple[float, str]:
    w = words(text)
    if not w:
        return 0.0, "empty"
    low = [x.lower().strip("'’") for x in w]
    opener = " ".join(low[:2])
    penalty = 0
    hit_opener = None
    for weak in WEAK_OPENERS:
        if opener.startswith(weak) or low[0] == weak:
            penalty, hit_opener = 30, weak
            break
    payload = None
    for i, token in enumerate(low):
        if (token in STAKES or token in SPOKEN_NUMBERS or token in BRAND_MARKERS
                or NUMBER_RE.match(w[i]) or (i and PROPER_RE.match(w[i]))):
            payload = i
            break
    if payload is None:
        base, where = 30.0, "no payload word found"
    elif payload <= 3:
        base, where = 100.0, f"payload at word {payload + 1}"
    elif payload <= 6:
        base, where = 72.0, f"payload at word {payload + 1} (move to first 3 words)"
    else:
        base, where = 40.0, f"payload at word {payload + 1} (too late)"
    detail = where + (f"; weak opener '{hit_opener}'" if hit_opener else "")
    return clamp(base - penalty), detail


def check_address(text: str) -> tuple[float, str]:
    low = text.lower()
    w = [x.lower().strip("'’") for x in words(text)]
    if re.search(r"\b(you|your|you're|youre|yourself)\b", low):
        return 100.0, "speaks directly to viewer ('you/your')"
    if w and w[0] in IMPERATIVES:
        return 92.0, f"imperative opener ('{w[0]}')"
    if "?" in text:
        return 85.0, "direct question hook"
    if re.search(r"\b(i|my|me|we|our)\b", low):
        return 72.0, "first-person story hook"
    return 45.0, "third-person statement (add 'you/your' or an imperative)"


CHECKS = ["LENGTH", "SPECIFICITY", "STAKES", "FRONTLOAD", "ADDRESS"]


def score_hook(text: str) -> dict[str, Any]:
    clean = (text or "").strip().split("\n")[0][:180]
    if not clean:
        return {"overall": 0.0, "verdict": "WEAK", "checks": {}, "flags": ["Empty hook"], "formula": classify_hook_26("")}
    results = {
        "LENGTH": check_length(clean),
        "SPECIFICITY": check_specificity(clean),
        "STAKES": check_stakes(clean),
        "FRONTLOAD": check_frontload(clean),
        "ADDRESS": check_address(clean),
    }
    flags = [msg for pattern, msg in DEALBREAKERS if pattern.search(clean)]
    scores = [results[c][0] for c in CHECKS]
    overall = clamp(statistics.mean(scores) * 0.6 + min(scores) * 0.4 - len(flags) * 18)
    verdict = "STRONG" if overall >= 70 and min(scores) >= 55 and not flags else ("OK" if overall >= 50 else "WEAK")
    formula = classify_hook_26(clean)
    return {
        "hook": clean,
        "overall": round(overall, 1),
        "verdict": verdict,
        "formula": formula,
        "checks": {k: {"score": round(v[0], 1), "detail": v[1]} for k, v in results.items()},
        "flags": flags,
    }


def analyse_beats(raw_script: str, wpm: float = 165.0, target: Optional[float] = None) -> dict[str, Any]:
    """Turn a multi-line Reel script into a timecoded beat sheet (for human shoots or AI video)."""
    wps = wpm / 60.0
    lines = [l.strip() for l in raw_script.splitlines() if l.strip() and not l.strip().startswith("#")]
    if not lines:
        return {}
    rows = []
    clock = 0.0
    for i, text in enumerate(lines):
        w = words(text)
        n = len(w)
        dur = max(0.8, n / wps)
        spec_score, _ = check_specificity(text)
        rows.append({
            "beat": i + 1,
            "start_sec": round(clock, 2),
            "end_sec": round(clock + dur, 2),
            "duration_sec": round(dur, 2),
            "words": n,
            "text": text,
            "has_concrete_marker": spec_score > 15.0,
            "role": "HOOK" if (i == 0 or clock + dur <= 3.0) else "",
            "flags": [],
        })
        clock += dur

    total = round(clock, 2)
    rows[-1]["role"] = "CTA/LOOP" if rows[-1]["role"] != "HOOK" else "HOOK+CTA"
    half = total / 2.0
    for r in rows:
        if not r["role"] and r["start_sec"] <= half < r["end_sec"]:
            r["role"] = "MIDPOINT"

    notes = []
    if rows[0]["duration_sec"] > 3.0:
        rows[0]["flags"].append(f"Hook runs {rows[0]['duration_sec']}s (> 3.0s mark)")
        notes.append(f"Beat 1 takes {rows[0]['duration_sec']}s. Trim to <= {int(3.0 * wps)} words so the hook lands under 3 seconds.")
    if not rows[0]["has_concrete_marker"]:
        notes.append("Beat 1 has no concrete product, ingredient, or timeframe marker. Add a specific detail.")

    for r in rows:
        if r["duration_sec"] > 4.0:
            r["flags"].append(f"{r['duration_sec']}s static beat (> 4.0s)")
    long_beats = [r["beat"] for r in rows if r["duration_sec"] > 4.0]
    if long_beats:
        notes.append(f"Beat(s) {', '.join(map(str, long_beats))} exceed 4.0s. Split the line or insert a visual B-roll cut so viewers don't drop off.")

    first_tokens = {w.lower() for w in words(rows[0]["text"]) if w.lower() not in STOPWORDS}
    last_tokens = {w.lower() for w in words(rows[-1]["text"]) if w.lower() not in STOPWORDS}
    shared = sorted(first_tokens & last_tokens)
    if shared:
        notes.append(f"Seamless Loop PASS: Final beat echoes '{', '.join(shared[:3])}' from Beat 1 for replay reach.")
    else:
        notes.append("Seamless Loop TIP: Echo one keyword from Beat 1 in the final beat so replays loop smoothly.")

    if target:
        delta = round(total - target, 1)
        if abs(delta) <= target * 0.12:
            notes.append(f"Duration ON TARGET: {total}s (target {target}s).")
        elif delta > 0:
            notes.append(f"{delta}s OVER target ({total}s vs {target}s). Cut ~{int(delta * wps)} words.")
        else:
            notes.append(f"{-delta}s UNDER target ({total}s vs {target}s). Keep it tight or add ~{int(-delta * wps)} words.")

    hook_eval = score_hook(rows[0]["text"])
    return {
        "wpm": wpm,
        "target_seconds": target,
        "total_seconds": total,
        "total_words": sum(r["words"] for r in rows),
        "hook_evaluation": hook_eval,
        "beats": rows,
        "notes": notes,
    }


def main():
    ap = argparse.ArgumentParser(description="Score Reel hooks & generate timed beat sheets.")
    ap.add_argument("--hook", type=str, help="Score a single spoken or on-screen hook string")
    ap.add_argument("--hooks-file", type=str, help="Score and rank multiple hooks (one per line)")
    ap.add_argument("--beats", type=str, help="Path to multi-line Reel script to time into a beat sheet")
    ap.add_argument("--target", type=float, default=20.0, help="Target Reel duration in seconds (default 20s)")
    ap.add_argument("--wpm", type=float, default=165.0, help="Speaking rate in words per minute (default 165)")
    ap.add_argument("--json", action="store_true", help="Output JSON")
    args = ap.parse_args()

    if args.hook:
        res = score_hook(args.hook)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return

    if args.hooks_file:
        with open(args.hooks_file, encoding="utf-8") as f:
            lines = [l.strip() for l in f if l.strip() and not l.strip().startswith("#")]
        ranked = sorted([score_hook(l) for l in lines], key=lambda x: -x["overall"])
        print(json.dumps(ranked, indent=2, ensure_ascii=False))
        return

    if args.beats:
        with open(args.beats, encoding="utf-8") as f:
            raw = f.read()
        res = analyse_beats(raw, wpm=args.wpm, target=args.target)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return

    ap.print_help()


if __name__ == "__main__":
    main()
