---
name: claude-agentic-search-workflow
description: Enforce a disciplined 5-step local codebase search workflow (CLAUDE.md/code-map -> scoped Glob -> exact Grep -> sliced Read -> Explore subagent). ONLY for local repository files—NEVER use for web or Internet searches.
hooks:
  PreToolUse:
    - matcher: "Glob|Grep|Search|Read"
      hooks:
        - type: command
          command: "python ~/.claude/skills/claude-agentic-search-workflow/guard.py"
---

# Claude Disciplined Local Codebase Search Workflow

**SCOPE RULE:** This workflow applies **strictly to local codebase and filesystem exploration**. For any web or Internet search, immediately use `claude-web-search` instead.

Follow this **5-step think → search → read → refine loop** for every local codebase task:

1. **Map & Memory (`CLAUDE.md` / `claude-code-map`):** Check `CLAUDE.md` first for project layout and commands, or run `claude-code-map` (`mapper.py`) to inspect file outlines and line ranges before reading files.
2. **Scoped File Discovery (`Glob`):** Locate candidate files by source path before reading contents; never run unfiltered `**/*` root scans.
3. **Exact Keyword & Regex Search (`Grep`):** Search exact function/class names, imports, or error strings with `type` or `glob` filters.
4. **Targeted File Reads (`Read`):** Read confirmed files using `offset` and `limit` slices around matched lines rather than dumping large files (>300 lines).
5. **Isolate Broad Exploration (`Explore` Subagent):** Delegate multi-directory or >3-round investigations to an isolated `Explore` subagent.
