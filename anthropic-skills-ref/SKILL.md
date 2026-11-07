---
name: anthropic-skills-ref
description: Fetch official Anthropic skill instructions/scripts (docx, pptx, xlsx, pdf, mcp-builder, claude-api, frontend-design, webapp-testing, skill-creator) from GitHub.
allowed-tools: Bash
effort: low
---

# Official Anthropic Skills Catalog
**CRITICAL: Never spawn subagents or run local discovery (`ls`, `pwd`, `which`). Fetch raw files in ONE `Bash` call (`timeout: 15000`).**

## Indexed Skills (19)
- **Office:** `pdf` (create/forms/tables), `docx` (Word/tracked changes), `pptx` (slides/charts), `xlsx` (Excel/formulas), `doc-coauthoring` (PRDs/RFCs)
- **Design/UI:** `frontend-design` (web UI), `web-artifacts-builder` (React/Tailwind bundle), `canvas-design` (posters), `algorithmic-art` (`p5.js`), `theme-factory` (10 palettes), `brand-guidelines` (Anthropic colors), `slack-gif-creator`
- **Dev/Test:** `mcp-builder` (MCP servers), `claude-api` (Anthropic SDK), `webapp-testing` (Playwright), `skill-creator` (skill authoring/evals)
- **Guides:** `internal-comms` (3P/FAQs), `academy-guide`, `discernment-nudge`

## Fetch Commands
- **Skill:** `curl -fsSL "https://raw.githubusercontent.com/anthropics/skills/main/skills/<name>/SKILL.md"`
- **Tree:** `curl -fsSL "https://api.github.com/repos/anthropics/skills/contents/skills/<name>"`
- **File:** `curl -fsSL "https://raw.githubusercontent.com/anthropics/skills/main/skills/<name>/<path>"`
