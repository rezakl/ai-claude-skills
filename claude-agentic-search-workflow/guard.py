#!/usr/bin/env python3
import json
import sys
from pathlib import Path

IGNORED_SEGMENTS = {
    ".git", ".svn", ".hg",
    "node_modules", "vendor", "vendors", "third_party", "third-party", "thirdparty", "3rdparty",
    "__pycache__", ".venv", "venv", "env", "virtualenv", ".pytest_cache", ".mypy_cache", ".ruff_cache",
    ".cache", "cache", "dist", "build", "out", "target", "coverage", ".next", ".nuxt", ".turbo", ".vite",
    ".gradle", ".m2", "bin", "obj", ".nuget", "Pods", "DerivedData", ".dart_tool", ".pub-cache",
    "_build", ".terraform", ".idea", ".vscode", ".packages"
}


def has_ignored_segment(text: str) -> str | None:
    if not text:
        return None
    normalized = text.replace("\\", "/")
    parts = [p for p in normalized.split("/") if p and p != "."]
    for part in parts:
        if part in IGNORED_SEGMENTS or part.endswith(".egg-info") or part.endswith(".dist-info"):
            return part
    return None


def has_exclusions(tool_input: dict) -> bool:
    glob_val = str(tool_input.get("glob") or "")
    pattern_val = str(tool_input.get("pattern") or "")
    combined = f"{glob_val} {pattern_val}"
    return ("!" in combined) and any(
        d in combined for d in ("node_modules", "vendor", "third_party", ".venv", "__pycache__", ".git", "dist", "build", "target")
    )


def main() -> None:
    try:
        payload = json.load(sys.stdin)
    except Exception:
        sys.exit(0)

    tool_name = payload.get("tool_name", "")
    tool_input = payload.get("tool_input") or {}

    if tool_name in ("Glob", "Grep", "Search"):
        target_path = tool_input.get("path") or ""
        pattern = tool_input.get("pattern") or ""

        matched = has_ignored_segment(target_path) or has_ignored_segment(pattern)
        if matched:
            print(
                f"[claude-agentic-search-workflow] Blocked search inside '{matched}'. Follow Step 2/3: search source paths instead.",
                file=sys.stderr,
            )
            sys.exit(2)

        if pattern in ("**/*", "**", "*") and not target_path and not has_exclusions(tool_input):
            print(
                "[claude-agentic-search-workflow] Blocked unfiltered root wildcard ('**/*'). Follow Step 1 & 2: check CLAUDE.md/claude-code-map first, then scope `Glob` to source folders.",
                file=sys.stderr,
            )
            sys.exit(2)

    elif tool_name == "Read":
        file_path = tool_input.get("file_path") or ""
        if file_path and tool_input.get("offset") is None and tool_input.get("limit") is None:
            p = Path(file_path)
            if p.is_file() and p.stat().st_size > 12_000:
                print("[claude-agentic-search-workflow] Tip: File is >300 lines; prefer targeted `offset`/`limit` reads (Step 4).")

    sys.exit(0)


if __name__ == "__main__":
    main()
