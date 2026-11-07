import json
import re
import sys

BLOCKED_PATTERNS = [
    (r"\bgit\s+push\b.*(?:--force|-f\b|--force-with-lease)", "Force-pushing is blocked by claude-safe-git."),
    (r"\bgit\s+reset\s+--hard\b", "Hard reset (`git reset --hard`) is blocked by claude-safe-git to prevent uncommitted work loss."),
    (r"\bgit\s+clean\b.*-[a-zA-Z]*f", "Destructive `git clean -f` is blocked by claude-safe-git."),
    (r"\bgit\s+checkout\s+--\s+\.", "Discarding all working tree changes (`git checkout -- .`) is blocked by claude-safe-git."),
    (r"\bgit\s+add\b.*(?:\.env\b|\.pem\b|\.key\b|id_rsa|credentials)", "Staging potential secret/credential files is blocked by claude-safe-git."),
]

def main():
    try:
        payload = json.load(sys.stdin)
    except Exception:
        sys.exit(0)

    if payload.get("tool_name") != "Bash":
        sys.exit(0)

    cmd = (payload.get("tool_input") or {}).get("command") or ""
    for pattern, message in BLOCKED_PATTERNS:
        if re.search(pattern, cmd, re.IGNORECASE):
            print(f"[claude-safe-git] {message}", file=sys.stderr)
            sys.exit(2)

    sys.exit(0)

if __name__ == "__main__":
    main()
