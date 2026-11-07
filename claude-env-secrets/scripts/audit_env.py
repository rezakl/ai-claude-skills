#!/usr/bin/env python3
"""Safe Environment & Secrets Auditor (zero external dependencies).

Audits .env files against .env.example, scans source files for environment variable
references and hardcoded secrets, checks .gitignore protection, and provides masked
previews without ever leaking raw secret values into LLM context.
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
from pathlib import Path

IGNORE_DIRS = {
    ".git", "node_modules", ".venv", "venv", "env", "__pycache__",
    "dist", "build", ".next", ".nuxt", "target", "vendor", ".idea", ".vscode"
}

CODE_EXTS = {
    ".py", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs",
    ".go", ".rs", ".java", ".kt", ".rb", ".php", ".cs", ".swift", ".sh", ".yaml", ".yml"
}

PLACEHOLDER_TOKENS = {
    "changeme", "change_me", "your_api_key", "your-api-key", "your_secret",
    "todo", "fixme", "replace_me", "example", "placeholder", "xxx", "xxxx", "<key>", "<secret>"
}

# Patterns matching env variable lookups across languages
ENV_REF_PATTERNS = [
    re.compile(r"\bprocess\.env\.([A-Z][A-Z0-9_]*)"),
    re.compile(r"\bprocess\.env\[(?:\"|\')([A-Z][A-Z0-9_]*)(?:\"|\')\]"),
    re.compile(r"\bimport\.meta\.env\.([A-Z][A-Z0-9_]*)"),
    re.compile(r"\bos\.environ\.get\((?:\"|\')([A-Z][A-Z0-9_]*)(?:\"|\')"),
    re.compile(r"\bos\.environ\[(?:\"|\')([A-Z][A-Z0-9_]*)(?:\"|\')\]"),
    re.compile(r"\bos\.getenv\((?:\"|\')([A-Z][A-Z0-9_]*)(?:\"|\')"),
    re.compile(r"\bos\.Getenv\((?:\"|\')([A-Z][A-Z0-9_]*)(?:\"|\')"),
    re.compile(r"\bstd::env::var\((?:\"|\')([A-Z][A-Z0-9_]*)(?:\"|\')"),
    re.compile(r"\bENV\[(?:\"|\')([A-Z][A-Z0-9_]*)(?:\"|\')\]"),
    re.compile(r"\bENV\.fetch\((?:\"|\')([A-Z][A-Z0-9_]*)(?:\"|\')"),
    re.compile(r"\bgetenv\((?:\"|\')([A-Z][A-Z0-9_]*)(?:\"|\')"),
]

# High-confidence hardcoded secret patterns
SECRET_PATTERNS = [
    ("AWS Access Key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("OpenAI / Stripe Secret Key", re.compile(r"\bsk-(?:proj-|live-|test-)?[A-Za-z0-9_-]{20,}\b")),
    ("GitHub Token", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{36,}\b")),
    ("Slack Token", re.compile(r"\bxox[baprs]-[0-9A-Za-z-]{10,}\b")),
    ("Google API Key", re.compile(r"\bAIza[0-9A-Za-z\-_]{35}\b")),
    ("Private Key Header", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----")),
    ("Database URL with Credentials", re.compile(r"\b(?:postgres|postgresql|mysql|mongodb(?:\+srv)?|redis)://[^:\s]+:[^@\s]+@[^\s]+")),
]


def parse_env(path: Path) -> dict[str, str]:
    if not path.is_file():
        return {}
    out: dict[str, str] = {}
    for raw in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        if line.startswith("export "):
            line = line[7:].strip()
        k, v = line.split("=", 1)
        key = k.strip()
        val = v.strip()
        # Strip inline comments if value is unquoted
        if val and val[0] not in ("\"", "'") and " #" in val:
            val = val.split(" #", 1)[0].strip()
        if len(val) >= 2 and val[0] == val[-1] and val[0] in ("\"", "'"):
            val = val[1:-1]
        if key:
            out[key] = val
    return out


def mask_value(val: str) -> str:
    if not val:
        return "<EMPTY>"
    low = val.lower().strip()
    if low in PLACEHOLDER_TOKENS or low.startswith("your_") or low.startswith("replace_"):
        return f"<PLACEHOLDER: {val[:16]}>"
    n = len(val)
    if n <= 8:
        return f"**** (len={n})"
    return f"{val[:4]}****{val[-4:]} (len={n})"


def check_gitignore(root: Path) -> list[str]:
    env_files = sorted(
        p.name for p in root.iterdir()
        if p.is_file() and (p.name == ".env" or p.name.startswith(".env."))
        and not p.name.endswith((".example", ".sample", ".template"))
    )
    if not env_files or not (root / ".git").exists():
        return []
    unignored = []
    for name in env_files:
        res = subprocess.run(
            ["git", "check-ignore", "-q", name],
            cwd=str(root),
            capture_output=True,
        )
        if res.returncode != 0:
            unignored.append(name)
    return unignored


def scan_codebase(root: Path):
    used_refs: dict[str, list[str]] = {}
    hardcoded_hits: list[str] = []

    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in IGNORE_DIRS]
        for fname in filenames:
            fpath = Path(dirpath) / fname
            if fpath.suffix.lower() not in CODE_EXTS:
                continue
            rel = fpath.relative_to(root).as_posix()
            try:
                lines = fpath.read_text(encoding="utf-8", errors="ignore").splitlines()
            except OSError:
                continue
            for idx, line in enumerate(lines, 1):
                for pat in ENV_REF_PATTERNS:
                    for m in pat.findall(line):
                        used_refs.setdefault(m, []).append(f"{rel}:{idx}")
                for label, spat in SECRET_PATTERNS:
                    if spat.search(line):
                        hardcoded_hits.append(f"{rel}:{idx} [{label}]")
    return used_refs, hardcoded_hits


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", default=".", help="Project root directory")
    p.add_argument("--env", default=".env", help="Target env file (default: .env)")
    p.add_argument("--example", default=".env.example", help="Reference example file (default: .env.example)")
    p.add_argument("--mask", action="store_true", help="Show safely masked previews of each key value")
    p.add_argument("--sync-example", action="store_true", help="Print sanitized .env.example template (keys only)")
    args = p.parse_args()

    root = Path(args.root).resolve()
    env_path = root / args.env
    ex_path = root / args.example

    env = parse_env(env_path)
    ex = parse_env(ex_path)

    if args.sync_example:
        if not env:
            print(f"# No keys found in {args.env}")
            return
        for k in env:
            print(f"{k}=")
        return

    print(f"=== Env & Secrets Audit ({root.name}) ===")
    print(f"Target: {args.env} ({'found' if env_path.is_file() else 'MISSING'}, {len(env)} keys) | "
          f"Reference: {args.example} ({'found' if ex_path.is_file() else 'MISSING'}, {len(ex)} keys)")

    unignored = check_gitignore(root)
    if unignored:
        print(f"\n[CRITICAL] Env files NOT ignored by .gitignore: {unignored}")

    missing_in_env = sorted(set(ex) - set(env))
    undocumented = sorted(set(env) - set(ex))
    empty_keys = sorted(k for k, v in env.items() if not v)
    placeholder_keys = sorted(
        k for k, v in env.items()
        if v and (v.lower().strip() in PLACEHOLDER_TOKENS or v.lower().startswith(("your_", "replace_")))
    )

    print(f"\nMissing in {args.env} (defined in {args.example}): {missing_in_env}")
    print(f"Undocumented in {args.example} (present in {args.env}): {undocumented}")
    print(f"Empty values in {args.env}: {empty_keys}")
    if placeholder_keys:
        print(f"Placeholder values in {args.env}: {placeholder_keys}")

    if args.mask and env:
        print(f"\n--- Masked Preview ({args.env}) ---")
        for k in sorted(env):
            print(f"  {k}={mask_value(env[k])}")

    used_refs, hardcoded_hits = scan_codebase(root)
    missing_from_code = sorted(set(used_refs) - set(env))
    print(f"\nReferenced in code but missing in {args.env}: {missing_from_code}")
    for k in missing_from_code[:20]:
        locs = ", ".join(used_refs[k][:3])
        more = f" (+{len(used_refs[k]) - 3} more)" if len(used_refs[k]) > 3 else ""
        print(f"  - {k}: {locs}{more}")

    if hardcoded_hits:
        print(f"\n[CRITICAL] Potential hardcoded secrets in source ({len(hardcoded_hits)}):")
        for hit in hardcoded_hits[:20]:
            print(f"  - {hit}")
    else:
        print("\nHardcoded secret scan: clean (0 matches)")


if __name__ == "__main__":
    main()
