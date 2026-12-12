#!/usr/bin/env python3
"""Out-of-Band Human Approval Gate (`scripts/human_gate.py`).

Prevents an AI agent with non-interactive shell access from approving and firing
its own live WhatsApp broadcasts, organic social posts, or ad activations.

A live T4 action (`approve` / `--confirm-live`) is permitted ONLY when:
1. Approved by a human inside the running Local HQ browser UI (`hq_server.py`
   holds an in-memory per-boot secret + CSRF nonce never written to disk, and
   verifies approvals over `http://127.0.0.1:8765/api/verify-approval`), OR
2. Confirmed interactively by a human at a real TTY terminal (`sys.stdin.isatty()`
   is True and the user types `APPROVE <target_id>`). Non-interactive subprocesses
   spawned by AI tool runners have `isatty() == False` and are hard-blocked.
"""
from __future__ import annotations

import json
import os
import sys
import urllib.parse
import urllib.request


class HumanApprovalRequiredError(PermissionError):
    """Raised when a T4 live action lacks verified human interactive or HQ approval."""


def verify_via_live_hq(target_id: str, hq_url: str = "") -> bool:
    """Ask the running Local HQ server whether a human approved `target_id` in browser."""
    base = (hq_url or os.environ.get("BRAND_HQ_URL") or "http://127.0.0.1:8765").rstrip("/")
    url = f"{base}/api/verify-approval?target={urllib.parse.quote(target_id)}"
    try:
        req = urllib.request.Request(url, method="GET")
        with urllib.request.urlopen(req, timeout=1.5) as resp:
            if resp.status == 200:
                data = json.loads(resp.read().decode("utf-8"))
                return bool(data.get("verified") is True and data.get("target") == target_id)
    except Exception:
        return False
    return False


def require_human_approval(target_id: str, action_label: str, hq_url: str = "") -> str:
    """Verify human sign-off via live Local HQ browser session or interactive TTY prompt.

    Returns a short provenance string (`'HQ_BROWSER_VERIFIED'` or `'TTY_INTERACTIVE_VERIFIED'`).
    Raises `HumanApprovalRequiredError` in non-interactive AI agent subprocesses.
    """
    target_clean = (target_id or "").strip()
    if not target_clean:
        raise HumanApprovalRequiredError(f"Missing target ID for human approval on {action_label}.")

    # Path 1: Verified in-memory human click on running Local HQ server
    if verify_via_live_hq(target_clean, hq_url=hq_url):
        return "HQ_BROWSER_VERIFIED"

    # Path 2: Real human interactive TTY prompt (blocked in non-interactive AI shells)
    if not (sys.stdin and sys.stdin.isatty() and sys.stdout and sys.stdout.isatty()):
        raise HumanApprovalRequiredError(
            f"HUMAN GATE BLOCKED ({action_label} for '{target_clean}'): "
            f"Non-interactive shell/agent sessions cannot self-approve live T4 actions. "
            f"Either click Approve in Local HQ (http://localhost:8765) while hq_server.py is running, "
            f"or run this command yourself in an interactive terminal (`docker run -it ...`)."
        )

    expected = f"APPROVE {target_clean}"
    sys.stdout.write(
        f"\n[HUMAN T4 GATE] Confirm {action_label} for '{target_clean}'.\n"
        f"Type '{expected}' to proceed (anything else aborts): "
    )
    sys.stdout.flush()
    typed = sys.stdin.readline().strip()
    if typed != expected:
        raise HumanApprovalRequiredError(f"Aborted: confirmation did not match '{expected}'.")
    return "TTY_INTERACTIVE_VERIFIED"
