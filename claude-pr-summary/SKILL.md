---
name: claude-pr-summary
description: Inspect git log and git diff against the base branch to generate a crisp, structured Pull Request description, breaking-change checklist, and test plan.
---

# Claude PR & Changelog Composer

Generate a clean, copy-pasteable Pull Request description from the current branch's commits and diff:

1. **Gather Branch Context:** Run `git status`, `git log main..HEAD --oneline` (or against the target base branch), and `git diff main...HEAD --stat`.
2. **Output Structured Markdown:** Format the PR description with these exact sections:
   - **Summary:** 2–3 bullet points explaining *what* changed and *why*.
   - **Key Changes:** Grouped by module/area with concise file references.
   - **Breaking Changes / Config / Migrations:** Explicit callouts for new `.env` variables, DB migrations, or API changes (or *"None"*).
   - **Verification & Test Plan:** Exact commands run and manual QA checklist.
