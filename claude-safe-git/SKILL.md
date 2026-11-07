---
name: claude-safe-git
description: Block destructive git commands and accidental secret commits via a PreToolUse Bash hook, and enforce clean atomic git checkpoints.
hooks:
  PreToolUse:
    - matcher: "Bash"
      hooks:
        - type: command
          command: "python ~/.claude/skills/claude-safe-git/git_guard.py"
---

# Claude Safe Git Checkpoint

1. **Never run destructive git operations** (`git reset --hard`, `git push --force`, `git clean -fd`, `git checkout -- .`) without explicit user authorization.
2. **Protect secrets:** Never stage or commit `.env`, `*.pem`, `*.key`, `credentials*`, or API tokens.
3. **Atomic Checkpoints:** Stage only relevant source files (`git add <specific-files>`), write a clear Conventional Commit message (`feat:`, `fix:`, `refactor:`, `docs:`, `test:`), and summarize changes with `git diff --stat`.
