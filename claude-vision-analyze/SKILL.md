---
name: claude-vision-analyze
description: Analyze local images, UI screenshots, diagrams, or error captures using a Python Vision LLM helper script (auto-installing Pillow on first run).
---

# Claude Vision Image Analyzer

Whenever the user asks to inspect, OCR, or analyze a local image or screenshot:

1. Run the bundled Python helper script:
   ```bash
   python ~/.claude/skills/claude-vision-analyze/analyze.py "<image_path>" "<focused_prompt>"
   ```
2. Pass a specific prompt tailored to the user's goal (e.g., UI layout bugs, stack trace OCR, diagram extraction).
3. Summarize the returned findings concisely and act on any discovered issues.
