---
name: claude-api-tester
description: ALWAYS use immediately when asked to test an API endpoint, send an HTTP request (GET, POST, PUT, PATCH, DELETE), debug webhook payloads, or inspect HTTP response headers, latency, and status codes.
allowed-tools: Bash(python3 ~/.claude/skills/claude-api-tester/scripts/http_test.py *), Bash(python *http_test.py *)
---

# Fast API Endpoint Tester (Auto-Mode Safe)

**CRITICAL SPEED & AUTO-MODE RULE:** Run `http_test.py` directly on your first Bash call using scoped command arguments. Never use inline `python3 -c` or raw `curl` piping, and never pass raw secrets directly in CLI flags—use `--auth-env TOKEN` so Claude Code's auto-mode classifier approves the call without flagging secret exfiltration.

- **macOS / Linux:** `python3 ~/.claude/skills/claude-api-tester/scripts/http_test.py <URL> [OPTIONS]`
- **Windows:** `python "%USERPROFILE%\.claude\skills\claude-api-tester\scripts\http_test.py" <URL> [OPTIONS]`

## Common Operations

- **GET request (health check / inspect JSON):**
  `python3 ~/.claude/skills/claude-api-tester/scripts/http_test.py http://localhost:8000/api/health`
- **POST with inline JSON payload:**
  `python3 ~/.claude/skills/claude-api-tester/scripts/http_test.py http://localhost:8000/api/items -X POST -d '{"name":"widget","qty":3}'`
- **POST/PUT using a JSON file (avoids shell quote escaping):**
  `python3 ~/.claude/skills/claude-api-tester/scripts/http_test.py http://localhost:8000/api/webhook -X POST --body-file payload.json`
- **Authenticated request (reads Bearer token safely from `$TOKEN` or custom env var):**
  `python3 ~/.claude/skills/claude-api-tester/scripts/http_test.py https://api.example.com/v1/me --auth-env TOKEN`
- **Custom headers & local self-signed HTTPS (`-k`):**
  `python3 ~/.claude/skills/claude-api-tester/scripts/http_test.py https://localhost:8443/status -H "X-Request-ID: debug-1" -k`

## Auto-Mode & Security Guardrails
1. **Scoped `allowed-tools`:** Frontmatter pre-approves only `http_test.py` invocations for the active turn, avoiding broad unscoped `Bash` prompts.
2. **No Secrets in CLI Args:** Always reference credentials via `--auth-env VAR_NAME` instead of pasting raw tokens into `-H "Authorization: ..."` (which triggers auto-mode secret-exfiltration blocks and logs credentials in shell history).
3. **Context-Safe Truncation:** JSON and text responses automatically truncate at `--max-chars` (default `4000`) so large payloads never flood context.
