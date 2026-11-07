---
name: claude-minimal-diff
description: Enforce surgical, minimal-diff edits that touch only the lines required for the task and forbid unrequested reformatting or drive-by refactors.
---

# Claude Minimal Diff Guard

1. **Touch Only What Is Required:** Modify only the specific functions, lines, and files directly needed for the user's request.
2. **Preserve Existing Style:** Match the file's indentation, quotes, naming conventions, and import order; never reformat untouched blocks.
3. **No Drive-By Refactors:** Do not rename unrelated variables, extract unrequested helpers, or alter untouched docstrings/dependencies.
4. **Verify Diff Footprint:** Run `git diff --stat` afterward to confirm only expected files changed.
