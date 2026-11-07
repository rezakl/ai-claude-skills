#!/usr/bin/env python3
"""Inspect a Claude Code skill's SKILL.md frontmatter and settings.json to diagnose
repeated Skill() / Bash() loops and print exact configuration fixes.
"""
from __future__ import annotations

import fnmatch
import json
import re
import sys
from pathlib import Path


def _parse_frontmatter(skill_md: Path) -> dict[str, str]:
    if not skill_md.is_file():
        return {}
    text = skill_md.read_text(encoding="utf-8", errors="ignore")
    m = re.match(r"^---\s*\n(.*?)\n---", text, re.DOTALL)
    if not m:
        return {}
    meta: dict[str, str] = {}
    for line in m.group(1).splitlines():
        if ":" in line and not line.startswith((" ", "\t", "-")):
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
    return meta


def _extract_bash_patterns(allowed_tools: str) -> list[str]:
    return re.findall(r"Bash\(([^)]+)\)", allowed_tools)


def main() -> None:
    skill_name = sys.argv[1] if len(sys.argv) > 1 else ""
    attempted_cmd = sys.argv[2] if len(sys.argv) > 2 else ""

    home = Path.home()
    skills_root = home / ".claude" / "skills"
    settings_path = home / ".claude" / "settings.json"

    print("=== CLAUDE LOOP GUARD DIAGNOSTIC ===")
    if not skill_name:
        print("Usage: diagnose_loop.py <skill-name> [attempted-bash-command]")
        sys.exit(0)

    skill_md = skills_root / skill_name / "SKILL.md"
    if not skill_md.is_file():
        print(f"[!] Skill not found at: {skill_md}")
        sys.exit(0)

    meta = _parse_frontmatter(skill_md)
    desc = meta.get("description", "")
    allowed = meta.get("allowed-tools", "")
    patterns = _extract_bash_patterns(allowed)

    issues = []
    fixes_yaml = []
    fixes_json = []

    # Check 1: Recursive trigger phrasing in description
    if re.search(r"\bALWAYS\s+use\b", desc, re.I) or re.search(r"\bDo\s+not\s+call\s+native\b", desc, re.I):
        issues.append(
            "Aggressive 'ALWAYS use' / negative-tool phrasing in `description` can cause Claude to recursively re-invoke `Skill(...)` after loading."
        )
        clean_desc = re.sub(r"\bALWAYS\s+use\b", "Use", desc, flags=re.I)
        clean_desc = re.sub(r"\s*Do\s+not\s+call\s+native[^.]*\.", "", clean_desc, flags=re.I).strip()
        fixes_yaml.append(f"description: {clean_desc}")

    # Check 2: Narrow allowed-tools vs attempted command or scripts/
    scripts_dir = skills_root / skill_name / "scripts"
    script_files = [p.name for p in scripts_dir.glob("*")] if scripts_dir.is_dir() else []

    if patterns and attempted_cmd:
        matched = any(fnmatch.fnmatch(attempted_cmd, pat) for pat in patterns)
        if not matched:
            issues.append(
                f"Attempted command `{attempted_cmd}` did NOT match `allowed-tools` patterns: {patterns}"
            )
    elif not patterns and allowed != "Bash":
        issues.append(f"`allowed-tools` is missing or restrictive (`{allowed or 'none'}`).")

    if script_files:
        broad_patterns = ", ".join(f"Bash(*{name}*)" for name in sorted(script_files))
        fixes_yaml.append(f"allowed-tools: {broad_patterns}")
    else:
        fixes_yaml.append("allowed-tools: Bash")

    # Check 3: Local IP / external host in attempted command vs settings.json autoMode
    ip_match = re.search(r"\b(192\.168\.\d+\.\d+|10\.\d+\.\d+\.\d+|172\.(?:1[6-9]|2\d|3[01])\.\d+\.\d+)\b", attempted_cmd)
    if ip_match:
        ip_addr = ip_match.group(1)
        subnet = ".".join(ip_addr.split(".")[:3]) + ".0/24"
        issues.append(
            f"Private LAN IP `{ip_addr}` is treated as external by Claude Code Auto Mode unless whitelisted in `settings.json`."
        )
        fixes_json.append(f'"Trusted local LAN servers on {subnet}"')

    print(f"Skill: {skill_name} ({skill_md})")
    print(f"Issues Found: {len(issues)}")
    for idx, iss in enumerate(issues, 1):
        print(f"  {idx}. {iss}")

    if fixes_yaml:
        print("\n--- Suggested SKILL.md Frontmatter Fix ---")
        print("---")
        print(f"name: {skill_name}")
        for line in fixes_yaml:
            print(line)
        print("---")

    if fixes_json:
        print(f"\n--- Suggested {settings_path} Addition ---")
        print(json.dumps({"autoMode": {"environment": [json.loads(x) for x in fixes_json]}}, indent=2))


if __name__ == "__main__":
    main()
