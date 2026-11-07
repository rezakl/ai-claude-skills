---
name: claude-root-cause-debug
description: Enforce a disciplined Reproduce -> Isolate -> Hypothesize -> Fix -> Regression-Test debugging loop so Claude traces root causes instead of guessing trial-and-error patches.
---

# Claude Systematic Root-Cause Debugger

Follow this strict 5-phase debugging sequence:

1. **Reproduce First:** Run the failing test, command, or minimal reproduction script to observe the exact error and stack trace before editing code.
2. **Isolate & Trace:** Trace inputs and state backward along the failing code path to find the true origin of the fault.
3. **State Root Cause Hypothesis:** Write out in 2–3 sentences: **what is failing** (`file:line`), **why it happens**, and **why the proposed fix resolves it**.
4. **Apply Minimal Fix:** Edit only the lines necessary to resolve the root cause and clean up temporary debug logs.
5. **Regression-Test:** Re-run the failing reproduction case, add a permanent unit test if missing, and verify the test suite passes.
