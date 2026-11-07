---
name: claude-skip-vendor-cache
description: Skip vendor, third-party, dependency, virtual environment, build output, and cache directories across all programming languages ONLY when running searches (Glob, Grep, Search).
hooks:
  PreToolUse:
    - matcher: "Glob|Grep|Search"
      hooks:
        - type: command
          command: "python ~/.claude/skills/claude-skip-vendor-cache/guard.py"
---

# Claude Multi-Language Skip Vendor & Cache (Search-Only)

Apply directory exclusions **only during search operations** (`Glob`, `Grep`, `Search`)—`Read` and `Bash` remain unrestricted:
- Never run unfiltered root `**/*` searches without scoping `path` to source folders or passing negative globs (`!**/.venv/**`, `!**/node_modules/**`, `!**/vendor/**`, `!**/third_party/**`, `!**/__pycache__/**`, `!**/.git/**`, `!**/dist/**`, `!**/build/**`, `!**/target/**`).
