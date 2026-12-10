#!/usr/bin/env python3
"""Generic Secret & Personal-Data Audit (`scripts/tests/test_sanitization.py`).

Verifies that no `.env` file, personal OS user paths, real email addresses,
or live API keys/tokens are accidentally committed to Git.
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent

TEXT_EXTS = {
    ".md", ".py", ".json", ".jsonl", ".csv", ".txt", ".html", ".svg",
    ".yml", ".yaml", ".ps1", ".sh", ".mjs", ".js", ".css", ".example",
}

FORBIDDEN_PATTERNS = [
    (r"C:[\\/]Users[\\/][A-Za-z0-9._\-]+", "Personal Windows user path"),
    (r"/Users/[A-Za-z0-9._\-]+", "Personal macOS user path"),
    (r"EAAG[A-Za-z0-9]{20,}", "Possible live Meta access token"),
    (r"shpat_[A-Za-z0-9]{20,}", "Possible live Shopify Admin token"),
    (r"apify_api_[A-Za-z0-9]{25,}", "Possible live Apify API token"),
    (r"AIza[0-9A-Za-z\-_]{35}", "Possible live Google API key"),
    (r"sk-[A-Za-z0-9]{20,}", "Possible live OpenAI/Anthropic key"),
    (r"ghp_[A-Za-z0-9]{20,}", "Possible live GitHub PAT"),
    (r"\+91[\s\-]?[6-9]\d{9}", "Possible real mobile number"),
]

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")
ALLOWED_EMAIL_DOMAINS = (
    "example.com", "example-brand.com", "yourbrand.com", "your-brand.com",
    "acme.example", "domain.com", "company.com", "users.noreply.github.com",
)


def main() -> int:
    failures = []
    if (ROOT / ".env").exists():
        failures.append("CRITICAL: .env file exists inside repository root! Remove before pushing to GitHub.")

    scanned = 0
    for p in ROOT.rglob("*"):
        if not p.is_file():
            continue
        rel = str(p.relative_to(ROOT)).replace("\\", "/")
        if rel.startswith(".git/") or rel == "scripts/tests/test_sanitization.py":
            continue
        if p.suffix.lower() not in TEXT_EXTS and p.name not in {"Dockerfile", "LICENSE"}:
            continue
        scanned += 1
        text = p.read_text(encoding="utf-8", errors="ignore")
        for pat, label in FORBIDDEN_PATTERNS:
            if re.search(pat, text, flags=re.IGNORECASE):
                failures.append(f"{rel}: matched [{label}] ({pat})")
        if not rel.startswith((".agents/skills/hallmark/", "engines/video/effects/fonts/")):
            for em in EMAIL_RE.findall(text):
                dom = em.split("@", 1)[1].lower()
                if not any(dom == a or dom.endswith("." + a) for a in ALLOWED_EMAIL_DOMAINS):
                    failures.append(f"{rel}: unexpected email address '{em}'")

    if failures:
        print("SECRET & PII AUDIT FAILED:")
        for f in failures:
            print("  -", f)
        return 1
    print(f"[OK] Secret & PII audit passed across {scanned} files.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
