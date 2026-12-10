"""Load and validate creative_copy.json against the studio's concise copy rules."""

import json
from typing import Any, Dict, List


MAX_CALLOUT_WORDS = 5


def _word_count(text: str) -> int:
    return len([w for w in text.replace("•", " ").replace("&", " ").split() if w.strip()])


def validate_copy(data: Dict[str, Any], strict: bool = True) -> List[str]:
    """Validate required fields and enforce <=5 words per callout/bullet."""
    errors: List[str] = []
    for key in ("headline", "subhead", "callouts", "cta"):
        if key not in data:
            errors.append(f"Missing required field: '{key}'")

    callouts = data.get("callouts", [])
    if len(callouts) != 4:
        errors.append(f"'callouts' must have exactly 4 items (got {len(callouts)})")
    for idx, c in enumerate(callouts):
        title = c.get("title", "")
        benefit = c.get("benefit", "")
        if _word_count(title) > MAX_CALLOUT_WORDS:
            errors.append(f"callouts[{idx}].title exceeds {MAX_CALLOUT_WORDS} words: '{title}'")
        if _word_count(benefit) > MAX_CALLOUT_WORDS:
            errors.append(f"callouts[{idx}].benefit exceeds {MAX_CALLOUT_WORDS} words: '{benefit}'")

    for side in ("mistake_left", "mistake_right"):
        items = data.get(side, [])
        for idx, item in enumerate(items):
            if _word_count(item) > MAX_CALLOUT_WORDS:
                errors.append(f"{side}[{idx}] exceeds {MAX_CALLOUT_WORDS} words: '{item}'")

    if strict and errors:
        raise ValueError("creative_copy.json validation failed:\n  - " + "\n  - ".join(errors))
    return errors


def load_copy(path: str, strict: bool = True) -> Dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    validate_copy(data, strict=strict)
    return data
