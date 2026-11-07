---
name: vision-analyze
description: Analyze, inspect, or extract text (OCR) from local images and screenshots using Python and a Vision LLM endpoint. Use whenever the user shares an image path or asks to inspect a screenshot, UI mockup, diagram, or photo.
allowed-tools: Bash(python3 *), Bash(python *)
---

# Vision Analysis Skill

When the user asks you to inspect, read, OCR, or analyze an image file:

1. Run the helper script via Bash:
   ```bash
   python3 ~/.claude/skills/vision-analyze/analyze.py "<image_path>" "<specific_question_or_instruction>"
   ```
   *(On Windows, use `python` instead of `python3`.)*

2. Tailor the prompt passed to `analyze.py` to match the user's goal (e.g., `"Extract all visible text verbatim"`, `"Identify any UI layout bugs or error messages"`, or `"Summarize this architecture diagram"`).

3. Present the extracted visual findings clearly in your response.

## Environment Variables
- `VISION_API_KEY` (falls back to `PROXY_SHARED_API_KEY` or `OPENAI_API_KEY`)
- `VISION_BASE_URL` (falls back to `OPENAI_BASE_URL` or `https://api.openai.com/v1`)
- `VISION_MODEL` (defaults to `gpt-4o`)
