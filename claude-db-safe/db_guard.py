import json
import re
import sys

BLOCKED_PATTERNS = [
    (r"\bDROP\s+(?:TABLE|DATABASE|SCHEMA|INDEX)\b", "Destructive `DROP` statement blocked by claude-db-safe."),
    (r"\bTRUNCATE\s+TABLE\b", "Destructive `TRUNCATE TABLE` blocked by claude-db-safe."),
    (r"\bDELETE\s+FROM\s+[a-zA-Z0-9_.\"`]+\s*(?:;|\Z)", "Unfiltered `DELETE FROM` without a `WHERE` clause is blocked by claude-db-safe."),
    (r"\bUPDATE\s+[a-zA-Z0-9_.\"`]+\s+SET\b(?:(?!\bWHERE\b).)*$", "Unfiltered `UPDATE ... SET` without a `WHERE` clause is blocked by claude-db-safe."),
    (r"\bprisma\s+migrate\s+reset\b.*--force", "Forced database reset (`prisma migrate reset --force`) is blocked by claude-db-safe."),
    (r"\bmanage\.py\s+flush\b.*--no-input", "Unattended `manage.py flush --no-input` is blocked by claude-db-safe."),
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
        if re.search(pattern, cmd, re.IGNORECASE | re.DOTALL):
            print(f"[claude-db-safe] {message}", file=sys.stderr)
            sys.exit(2)

    sys.exit(0)

if __name__ == "__main__":
    main()
