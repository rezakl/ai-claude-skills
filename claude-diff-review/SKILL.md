---
name: claude-diff-review
description: Switch into a skeptical, read-only senior code reviewer mode to audit current git diffs for bugs, edge cases, security flaws, and scope creep before committing.
---

# Claude Skeptical Diff & Security Reviewer

Audit uncommitted or branch changes in **read-only mode** (do not modify files during review):

1. **Inspect Diff:** Run `git status` and `git diff` (or `git diff main...HEAD`).
2. **Audit 4 Dimensions:**
   - **Correctness & Edge Cases:** Null handling, off-by-one errors, race conditions, unhandled exceptions.
   - **Security & Secrets:** Hardcoded tokens/keys, SQL/command injection, path traversal, XSS, missing auth checks.
   - **Scope Creep & Bloat:** Unrequested refactors, dead code, leftover debug prints.
   - **Test Coverage:** Missing tests for new branches or error paths.
3. **Report by Severity:** List findings under `[CRITICAL]`, `[WARNING]`, and `[NIT]` with `file:line` references, or state *"LGTM — no blocking issues found"*.
