---
name: claude-subagent-split
description: Delegate independent research, multi-module exploration, and parallel analysis tasks to isolated subagents so the main conversation context stays lean and sharp.
---

# Claude Subagent Parallel Runner

1. **Identify Parallelizable Work:** When investigating 2+ independent modules, services, logs, or doc trees, spawn parallel subagents (`Task` tool) instead of sequential main-thread searches.
2. **Bound Each Subagent:** Specify exact target folders (excluding vendor/cache), the concrete question to answer, and a concise output limit (e.g., *"Return only a 5-bullet summary with `file:line` references"*).
3. **Synthesize in Main Thread:** Combine the concise summaries in the main session to execute coordinated edits cleanly.
