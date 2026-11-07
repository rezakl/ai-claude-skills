---
name: claude-db-safe
description: Block destructive database commands (DROP, TRUNCATE, unfiltered DELETE/UPDATE, forced resets) via a PreToolUse Bash hook and enforce reversible schema migrations.
hooks:
  PreToolUse:
    - matcher: "Bash"
      hooks:
        - type: command
          command: "python ~/.claude/skills/claude-db-safe/db_guard.py"
---

# Claude Database & Schema Migration Guard

1. **Never run destructive DDL/DML** (`DROP TABLE`, `TRUNCATE`, `DELETE`/`UPDATE` without `WHERE`, or forced DB resets) without explicit user approval and a verified backup.
2. **Reversible Migrations:** Always write both `up` and `down` (rollback) migration steps and inspect generated SQL (`--dry-run` / `sqlmigrate` / `migrate diff`) before applying.
3. **Zero-Downtime Awareness:** Flag locking operations (e.g., adding `NOT NULL` columns without defaults or unindexed large-table alterations) before execution.
