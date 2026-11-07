---
name: claude-loop-guard
description: CRITICAL PRIORITY GUARDRAIL — ALWAYS activate whenever any Skill(...) or Bash(...) call repeats 2+ times without progress, or when a skill fails due to missing allowed-tools permissions, path mismatches, or auto-mode blocks. Diagnoses the exact mismatch, outputs the required SKILL.md / settings.json configuration snippet, and stops execution immediately.
allowed-tools: Bash(*diagnose_loop.py*)
---

# Claude Skill Loop Guard & Auto-Config Advisor

**CRITICAL CIRCUIT-BREAKER RULE:** If you notice you have loaded the same `Skill(...)` twice in a row without running a tool, or retried a blocked/failing `Bash(...)` command more than twice:

1. **STOP LOOPING IMMEDIATELY.** Do **not** call `Skill(...)` again and do **not** keep guessing command variations.
2. **Diagnose in One Call:** Run `diagnose_loop.py` on the stalled skill name (or pass the attempted command) to inspect its `SKILL.md` frontmatter and `~/.claude/settings.json`:
   ```bash
   python ~/.claude/skills/claude-loop-guard/scripts/diagnose_loop.py <skill-name> "<attempted-command>"
   ```
   *(On macOS/Linux, use `python3` if `python` is unavailable.)*
3. **Output the Exact Configuration & Stop:** Present the diagnostic output and exact YAML/JSON snippet the user needs to add to `SKILL.md` or `~/.claude/settings.json`, then **halt your turn immediately** with the suggested status message below so the user can apply the fix.

---

## Suggested Stop Message Format (Output Verbatim & Halt Turn)

When halting a loop, end your response with this exact structure and **do not invoke any further tools**:

> **Execution Halted — Skill Loop / Permission Mismatch Detected**
> - **Stalled Skill / Tool:** `<skill-name>`
> - **Root Cause:** `<why the Skill() or Bash() call looped>`
> - **Required Configuration Fix:**
>   *(Paste exact `SKILL.md` frontmatter or `~/.claude/settings.json` snippet)*
> - **Next Step:** Apply the configuration snippet above, then retry your prompt.
