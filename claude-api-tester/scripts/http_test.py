#!/usr/bin/env python3
"""Zero-dependency HTTP endpoint tester designed for Claude Code CLI & Auto Mode."""
from __future__ import annotations

import argparse
import json
import os
import ssl
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

IMPORTANT_HEADERS = {
    "content-type", "cache-control", "set-cookie", "location",
    "x-request-id", "x-ratelimit-remaining", "retry-after", "www-authenticate"
}


def build_headers(raw_headers: list[str], auth_env: str | None, has_body: bool) -> dict[str, str]:
    headers: dict[str, str] = {"Accept": "application/json, text/plain;q=0.9, */*;q=0.8"}
    if has_body:
        headers["Content-Type"] = "application/json"

    for h in raw_headers:
        if ":" not in h:
            sys.exit(f"error: invalid header '{h}', expected 'Key: Value'")
        k, v = h.split(":", 1)
        headers[k.strip()] = v.strip()

    if auth_env:
        token = os.environ.get(auth_env, "").strip()
        if not token:
            sys.exit(f"error: environment variable '{auth_env}' is empty or unset")
        headers["Authorization"] = token if token.lower().startswith(("bearer ", "basic ")) else f"Bearer {token}"

    return headers


def format_body(raw: str, max_chars: int) -> str:
    try:
        parsed = json.loads(raw)
        formatted = json.dumps(parsed, indent=2, ensure_ascii=False)
    except Exception:
        formatted = raw

    if len(formatted) > max_chars:
        omitted = len(formatted) - max_chars
        return f"{formatted[:max_chars]}\n... [truncated {omitted} chars; pass --max-chars to expand]"
    return formatted


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("url", help="Target HTTP/HTTPS URL")
    p.add_argument("-X", "--method", default=None, help="HTTP method (default: GET, or POST if body provided)")
    p.add_argument("-d", "--data", default=None, help="Inline request body string (e.g., JSON)")
    p.add_argument("--body-file", default=None, help="Path to file containing request body")
    p.add_argument("-H", "--header", action="append", default=[], help="Custom header 'Key: Value' (repeatable)")
    p.add_argument("--auth-env", default=None, help="Env var name holding Bearer token (e.g., TOKEN)")
    p.add_argument("--timeout", type=float, default=15.0, help="Request timeout in seconds (default: 15)")
    p.add_argument("--max-chars", type=int, default=4000, help="Max response body characters (default: 4000)")
    p.add_argument("-k", "--insecure", action="store_true", help="Skip TLS certificate verification (local dev)")
    p.add_argument("--all-headers", action="store_true", help="Print all response headers instead of key headers")
    args = p.parse_args()

    body_bytes: bytes | None = None
    if args.body_file:
        bf = Path(args.body_file)
        if not bf.is_file():
            sys.exit(f"error: body file not found: {args.body_file}")
        body_bytes = bf.read_bytes()
    elif args.data is not None:
        body_bytes = args.data.encode("utf-8")

    method = (args.method or ("POST" if body_bytes is not None else "GET")).upper()
    headers = build_headers(args.header, args.auth_env, has_body=body_bytes is not None)

    ctx = ssl._create_unverified_context() if args.insecure else None
    req = urllib.request.Request(args.url, data=body_bytes, headers=headers, method=method)

    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=args.timeout, context=ctx) as resp:
            dt = (time.perf_counter() - t0) * 1000
            raw = resp.read().decode("utf-8", errors="replace")
            print(f"{method} {args.url} -> HTTP {resp.status} ({dt:.1f} ms)")
            for k, v in resp.headers.items():
                if args.all_headers or k.lower() in IMPORTANT_HEADERS:
                    print(f"{k}: {v}")
            print("---")
            print(format_body(raw, args.max_chars) if raw else "<empty body>")
    except urllib.error.HTTPError as e:
        dt = (time.perf_counter() - t0) * 1000
        raw = e.read().decode("utf-8", errors="replace")
        print(f"{method} {args.url} -> HTTP {e.code} {e.reason} ({dt:.1f} ms)")
        for k, v in e.headers.items():
            if args.all_headers or k.lower() in IMPORTANT_HEADERS:
                print(f"{k}: {v}")
        print("---")
        print(format_body(raw, args.max_chars) if raw else "<empty body>")
        sys.exit(1)
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        dt = (time.perf_counter() - t0) * 1000
        reason = getattr(e, "reason", e)
        print(f"{method} {args.url} -> CONNECTION ERROR: {reason} ({dt:.1f} ms)")
        sys.exit(2)


if __name__ == "__main__":
    main()
