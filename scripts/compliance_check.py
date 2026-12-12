#!/usr/bin/env python3
"""Deterministic Ad/Copy Compliance & Placeholder URL Guard (`scripts/compliance_check.py`).

Enforces `brand/compliance_rules.json` in code so banned regulatory claims and
placeholder URLs (`example-brand.com`, `your-store.myshopify.com`, etc.) cannot
reach live Meta Ads, social posts, or WhatsApp messages.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any, Dict, Iterable, List, Union
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_RULES_PATH = ROOT / "brand" / "compliance_rules.json"


class ComplianceError(ValueError):
    """Raised when copy or URLs violate deterministic compliance or placeholder guards."""


def _as_str_list(items: Union[str, Iterable[str], None]) -> List[str]:
    if items is None:
        return []
    if isinstance(items, str):
        return [items]
    return [str(x) for x in items if x is not None]


def load_compliance_rules(rules_path: Path = DEFAULT_RULES_PATH) -> Dict[str, Any]:
    if rules_path.exists():
        return json.loads(rules_path.read_text(encoding="utf-8"))
    return {
        "forbidden_regexes": [],
        "banned_phrases": [],
        "placeholder_domains": ["example-brand.com", "example.com", "your-store.myshopify.com", "localhost", "127.0.0.1"],
        "placeholder_tokens": ["Hero Product A", "Daily Essential B", "Your Brand"],
    }


def check_copy_compliance(texts: Union[str, Iterable[str]], rules_path: Path = DEFAULT_RULES_PATH) -> List[Dict[str, str]]:
    """Return a list of compliance violations found across `texts`."""
    rules = load_compliance_rules(rules_path)
    violations: List[Dict[str, str]] = []
    for raw in _as_str_list(texts):
        txt = (raw or "").strip()
        if not txt:
            continue
        for item in rules.get("forbidden_regexes", []):
            pat = item.get("pattern", "")
            if pat and re.search(pat, txt, flags=re.IGNORECASE):
                violations.append(
                    {
                        "id": item.get("id", "REGEX_RULE"),
                        "reason": item.get("reason", "Matched forbidden compliance pattern"),
                        "snippet": txt[:140],
                    }
                )
        low = txt.lower()
        for phrase in rules.get("banned_phrases", []):
            p_clean = (phrase or "").strip()
            if p_clean and p_clean.lower() in low:
                violations.append(
                    {
                        "id": "BANNED_PHRASE",
                        "reason": f"Contains banned phrase: '{p_clean}'",
                        "snippet": txt[:140],
                    }
                )
    return violations


def assert_copy_compliant(
    texts: Union[str, Iterable[str]],
    context: str = "content",
    allow_waiver: bool = False,
    waiver_reason: str = "",
) -> Dict[str, Any]:
    violations = check_copy_compliance(texts)
    if not violations:
        return {"ok": True, "waived": False, "violations": []}
    if allow_waiver and waiver_reason.strip():
        print(f"[COMPLIANCE WAIVER] Proceeding on {context} with logged waiver: {waiver_reason.strip()}")
        return {"ok": True, "waived": True, "waiver_reason": waiver_reason.strip(), "violations": violations}
    details = "; ".join(f"[{v['id']}] {v['reason']} ('{v['snippet']}')" for v in violations)
    raise ComplianceError(
        f"Compliance check failed for {context}: {details}. "
        f"Edit the copy to comply with brand/COMPLIANCE.md & brand/compliance_rules.json."
    )


def check_urls_not_placeholder(
    urls: Union[str, Iterable[str]],
    rules_path: Path = DEFAULT_RULES_PATH,
    require_https: bool = True,
) -> List[str]:
    """Return a list of placeholder/invalid URL error messages."""
    rules = load_compliance_rules(rules_path)
    bad_domains = tuple(d.lower() for d in rules.get("placeholder_domains", []))
    errors: List[str] = []
    for raw in _as_str_list(urls):
        u = (raw or "").strip()
        if not u:
            continue
        if "<" in u or ">" in u or "YOUR_" in u.upper():
            errors.append(f"Unresolved template placeholder in URL: '{u}'")
            continue
        parsed = urlparse(u)
        if require_https and parsed.scheme.lower() != "https":
            errors.append(f"URL must use https:// for live campaigns/messages: '{u}'")
            continue
        host = (parsed.hostname or "").lower()
        if not host or "." not in host:
            errors.append(f"Invalid hostname in URL: '{u}'")
            continue
        if any(host == bd or host.endswith("." + bd) for bd in bad_domains):
            errors.append(
                f"Placeholder domain '{host}' in URL '{u}' — update brand/products.json or pass your real store URL."
            )
    return errors


def check_placeholder_tokens(texts: Union[str, Iterable[str]], rules_path: Path = DEFAULT_RULES_PATH) -> List[str]:
    rules = load_compliance_rules(rules_path)
    errors: List[str] = []
    tokens = [t for t in rules.get("placeholder_tokens", []) if t]
    for raw in _as_str_list(texts):
        txt = raw or ""
        for tok in tokens:
            if tok.lower() in txt.lower():
                errors.append(f"Placeholder text '{tok}' detected in live payload: '{txt[:100]}'")
    return errors


def check_placeholder_value(
    value: str,
    *,
    field_name: str = "value",
    expect_url: bool = False,
    require_https: bool = True,
) -> List[str]:
    if expect_url:
        return [f"{field_name}: {e}" for e in check_urls_not_placeholder([value], require_https=require_https)]
    return [f"{field_name}: {e}" for e in check_placeholder_tokens([value])]


def assert_not_placeholder(
    value: Union[str, Iterable[str], None] = None,
    *,
    urls: Union[str, Iterable[str]] = (),
    texts: Union[str, Iterable[str]] = (),
    field_name: str = "",
    expect_url: bool = False,
    context: str = "live payload",
    require_https: bool = True,
) -> None:
    url_list = _as_str_list(urls)
    txt_list = _as_str_list(texts)
    if value is not None:
        if expect_url:
            url_list.extend(_as_str_list(value))
        else:
            txt_list.extend(_as_str_list(value))
    ctx = f"{context} ({field_name})" if field_name else context
    errs = check_urls_not_placeholder(url_list, require_https=require_https) + check_placeholder_tokens(txt_list)
    if errs:
        raise ComplianceError(f"Placeholder guard blocked {ctx}: " + " | ".join(errs))


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate copy compliance and URLs against brand/compliance_rules.json")
    parser.add_argument("--text", action="append", default=[], help="Copy text to validate (repeatable)")
    parser.add_argument("--url", action="append", default=[], help="Destination URL to validate (repeatable)")
    parser.add_argument("--check-placeholders", action="store_true", help="Also block template product/brand names")
    args = parser.parse_args()

    violations = check_copy_compliance(args.text)
    url_errors = check_urls_not_placeholder(args.url)
    tok_errors = check_placeholder_tokens(args.text) if args.check_placeholders else []
    ok = not (violations or url_errors or tok_errors)
    print(
        json.dumps(
            {
                "ok": ok,
                "compliance_violations": violations,
                "url_errors": url_errors,
                "placeholder_errors": tok_errors,
            },
            indent=2,
        )
    )
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
