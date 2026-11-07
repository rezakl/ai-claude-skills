---
name: claude-sound-alert
description: Play built-in Python chime alerts during processing, permission prompts, and completion (auto-installing chime on first run).
hooks:
  PreToolUse:
    - matcher: "Bash|Edit|Write"
      hooks:
        - type: command
          command: "python ~/.claude/skills/claude-sound-alert/play.py info"
  Notification:
    - matcher: "permission_prompt"
      hooks:
        - type: command
          command: "python ~/.claude/skills/claude-sound-alert/play.py warning"
  Stop:
    - matcher: ""
      hooks:
        - type: command
          command: "python ~/.claude/skills/claude-sound-alert/play.py success"
---

# Claude Sound Alert Mode

`chime` audio alerts are active for this session (auto-installing `chime` on first trigger if missing):
- **Processing (`PreToolUse`)**: `chime.info()`
- **Permission Prompt (`Notification`)**: `chime.warning()`
- **Completed (`Stop`)**: `chime.success()`
