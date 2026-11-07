---
name: claude-code-map
description: ALWAYS use immediately when exploring a new codebase, mapping project architecture, tracing imports, or finding where classes/functions/types are defined before reading full files.
allowed-tools: Bash
---

# Claude Code Map

**CRITICAL SPEED RULE:** Run `mapper.py` directly on your very first Bash call before using `Read` or `Grep` to explore unfamiliar code.

- **macOS / Linux:** `python3 ~/.claude/skills/claude-code-map/scripts/mapper.py <target_dir_or_file>`
- **Windows:** `python "%USERPROFILE%\.claude\skills\claude-code-map\scripts\mapper.py" <target_dir_or_file>`

## Workflow Rules
1. **Map First, Read Second:** Run `mapper.py` on the target directory (e.g., `src/`) to get file outlines, imports, classes, functions, and exact `# L<start>-<end>` line ranges.
2. **Targeted Reads Only:** Use `Read` with `offset` and `limit` on the exact line range returned by `mapper.py` instead of reading entire files.
3. **Avoid Context Flooding:** `mapper.py` caps output at 300 lines by default (`--max-lines N`). If truncated, narrow your target to a specific subdirectory or pass `--grep <symbol>`.

## Useful Flags
- **Map specific folder:** `python3 ~/.claude/skills/claude-code-map/scripts/mapper.py src/`
- **Search for a symbol/class/function name:** `python3 ~/.claude/skills/claude-code-map/scripts/mapper.py . --grep AuthService`
- **Include local/project imports:** `python3 ~/.claude/skills/claude-code-map/scripts/mapper.py src/ --imports`
- **Directory tree overview only (no symbols):** `python3 ~/.claude/skills/claude-code-map/scripts/mapper.py . --tree`
- **Adjust output cap:** `python3 ~/.claude/skills/claude-code-map/scripts/mapper.py src/ --max-lines 500`
