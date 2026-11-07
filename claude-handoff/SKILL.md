---
name: claude-handoff
description: Save a compact, structured HANDOFF.md session snapshot before running /clear or hitting context limits so work resumes seamlessly.
---

# Claude Context Handoff Saver

Create or update `HANDOFF.md` in the project root before running `/clear`:

1. **Write `HANDOFF.md` (<80 lines) with these exact sections:**
   - **Objective:** What we are building or debugging.
   - **Completed Changes:** Bullet list of modified files (`path:line`) and what changed.
   - **Verified Status:** Which tests/checks currently pass or fail.
   - **Dead Ends / Do Not Repeat:** Approaches already tried that failed and why.
   - **Immediate Next Step:** The exact first action to take upon resuming.
2. **Prompt Next Action:** Tell the user `HANDOFF.md` is saved and they can run `/clear` followed by *"Resume from HANDOFF.md"*.
