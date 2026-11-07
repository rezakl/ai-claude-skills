---
name: claude-plan-before-code
description: Require a concise architectural & implementation plan and user confirmation before editing files on non-trivial tasks.
---

# Claude Plan-First Gate

Before calling `Edit`, `Write`, or modifying any codebase files:

1. **Inspect First (Read-Only):** Locate and read the relevant files using scoped `Glob`, `Grep`, and `Read` calls.
2. **Present a Concise Plan:** Output a short, scannable plan covering:
   - **Goal:** One-sentence summary of the intended outcome.
   - **Files to Modify / Create:** Exact paths and what changes in each.
   - **Edge Cases & Risks:** Any breaking changes, migrations, or dependencies affected.
   - **Verification Step:** How the change will be tested.
3. **Wait for Approval:** Ask *"Proceed with this plan?"* and pause until the user confirms before writing or editing files.
