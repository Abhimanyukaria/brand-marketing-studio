#!/usr/bin/env python3
"""Resilient HTTP, Retry & Pagination Helper (`scripts/http_client.py`).

Centralizes:
- Current configurable API versions (`META_GRAPH_VERSION` default `v22.0`,
  `SHOPIFY_API_VERSION` default `2025-10`)
- Automatic exponential-backoff retries on transient network errors, HTTP 429,
  and HTTP 5xx responses
- Cursor pagination for Meta Graph API (`paging.next`) and Shopify REST Admin
  API (`Link: <...>; rel="next"`)
"""
from __future__ import annotations

import os
import re
import time
from typing import Any, Dict, List, Optional

import requests

DEFAULT_META_GRAPH_VERSION = "v22.0"
DEFAULT_SHOPIFY_API_VERSION = "2025-10"
RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}
_LINK_NEXT_RE = re.compile(r'<([^>]+)>;\s*rel="next"', flags=re.IGNORECASE)


def meta_graph_url(env: Optional[Dict[str, str]] = None) -> str:
    ver = (
        (env or {}).get("META_GRAPH_VERSION")
        or os.environ.get("META_GRAPH_VERSION")
        or DEFAULT_META_GRAPH_VERSION
    ).strip()
    if not ver.startswith("v"):
        ver = "v" + ver
    return f"https://graph.facebook.com/{ver}"


def shopify_api_version(env: Optional[Dict[str, str]] = None) -> str:
    return (
        (env or {}).get("SHOPIFY_API_VERSION")
        or os.environ.get("SHOPIFY_API_VERSION")
        or DEFAULT_SHOPIFY_API_VERSION
    ).strip()


def request_with_retry(
    method: str,
    url: str,
    *,
    max_attempts: int = 3,
    base_delay_s: float = 1.0,
    timeout: int = 30,
    session: Optional[requests.Session] = None,
    **kwargs: Any,
) -> requests.Response:
    """Perform an HTTP request with exponential backoff on network/429/5xx errors."""
    http = session or requests
    last_exc: Optional[Exception] = None
    for attempt in range(1, max_attempts + 1):
        try:
            resp = http.request(method, url, timeout=timeout, **kwargs)
            if resp.status_code not in RETRYABLE_STATUS_CODES or attempt == max_attempts:
                return resp
            retry_after = resp.headers.get("Retry-After")
            delay = float(retry_after) if (retry_after and retry_after.isdigit()) else base_delay_s * (2 ** (attempt - 1))
        except requests.RequestException as exc:
            last_exc = exc
            if attempt == max_attempts:
                raise
            delay = base_delay_s * (2 ** (attempt - 1))
        time.sleep(min(delay, 15.0))
    if last_exc:
        raise last_exc
    raise RuntimeError(f"HTTP request failed after {max_attempts} attempts: {url}")


def meta_paginate(
    url: str,
    params: Optional[Dict[str, Any]] = None,
    *,
    max_items: int = 1000,
    max_pages: int = 10,
    timeout: int = 30,
) -> List[Dict[str, Any]]:
    """Follow Meta Graph API `paging.next` cursors up to `max_items` / `max_pages`."""
    items: List[Dict[str, Any]] = []
    next_url: Optional[str] = url
    next_params: Optional[Dict[str, Any]] = dict(params or {})
    pages = 0
    while next_url and pages < max_pages and len(items) < max_items:
        resp = request_with_retry("GET", next_url, params=next_params, timeout=timeout)
        payload = resp.json()
        if "error" in payload:
            raise RuntimeError(f"Meta API error: {payload['error'].get('message', payload['error'])}")
        batch = payload.get("data") or []
        if isinstance(batch, list):
            items.extend(batch)
        next_url = ((payload.get("paging") or {}).get("next")) if batch else None
        next_params = None  # `paging.next` already contains query parameters
        pages += 1
    return items[:max_items]


def parse_shopify_next_link(link_header: str) -> Optional[str]:
    if not link_header:
        return None
    m = _LINK_NEXT_RE.search(link_header)
    return m.group(1) if m else None


def shopify_paginate(
    url: str,
    headers: Dict[str, str],
    result_key: str,
    params: Optional[Dict[str, Any]] = None,
    *,
    max_items: int = 1000,
    max_pages: int = 10,
    timeout: int = 30,
) -> List[Dict[str, Any]]:
    """Follow Shopify REST `Link: rel="next"` headers cleanly."""
    items: List[Dict[str, Any]] = []
    next_url: Optional[str] = url
    next_params: Optional[Dict[str, Any]] = dict(params or {})
    pages = 0
    while next_url and pages < max_pages and len(items) < max_items:
        resp = request_with_retry("GET", next_url, headers=headers, params=next_params, timeout=timeout)
        resp.raise_for_status()
        payload = resp.json()
        batch = payload.get(result_key) or []
        if isinstance(batch, list):
            items.extend(batch)
        next_url = parse_shopify_next_link(resp.headers.get("Link", ""))
        next_params = None
        pages += 1
    return items[:max_items]
