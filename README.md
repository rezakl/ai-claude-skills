# Claude CLI Skills Collection

A personal collection of 25 reusable skills for Claude CLI — `SKILL.md` instruction packs plus small zero-dependency Python helper scripts and `PreToolUse` guard hooks. Drop a skill folder into `~/.claude/skills/` (or a project's `.claude/skills/`) and Claude picks it up automatically.

## Repository layout

```
<skill-name>/
├── SKILL.md            # frontmatter (name, description, allowed-tools, hooks) + instructions
└── scripts/            # (most skills) Python helpers invoked by the skill
```

A few older skills keep their helper script at the skill root instead of `scripts/` (`claude-agentic-search-workflow/guard.py`, `claude-db-safe/db_guard.py`, `claude-safe-git/git_guard.py`, `claude-skip-vendor-cache/guard.py`, `claude-sound-alert/play.py`, `claude-vision-analyze/analyze.py`).

## Requirements

- **Python 3.10+** (guard hooks use PEP 604 `str | None` annotations). All scripts are standard-library only except where noted.
- **Git** and **curl** on `PATH`.
- Optional: `ffmpeg` binary in `ffmpeg-image-editor/bin/` for the image editor skill.
- Optional: `Pillow` (auto-installed on first run by the vision skills) and `chime` (auto-installed by `claude-sound-alert`).

## Installation

Copy or symlink the skill folders into Claude's skills directory:

```bash
# macOS / Linux
cp -r <skill-name> ~/.claude/skills/

# Windows (Git Bash)
cp -r <skill-name> "$USERPROFILE/.claude/skills/"
```

Skills are invoked automatically by Claude when their `description` matches the task, or explicitly with `/<skill-name>`.

## Skill catalog

### Search, mapping & exploration

| Skill | What it does |
|-------|--------------|
| `claude-code-map` | Token-lean AST/regex symbol mapper (`scripts/mapper.py`) returning files, symbols, and `# L<start>-<end>` line ranges. Supports Python, JS/TS, Go, Rust, Java, C/C++, C#, Ruby, PHP, Swift. Flags: `--tree`, `--grep`, `--imports`, `--max-lines`. |
| `claude-agentic-search-workflow` | 5-step local search discipline (map → Glob → Grep → sliced Read → Explore subagent). Includes a `PreToolUse` hook on `Glob\|Grep\|Search\|Read` (`guard.py`). |
| `claude-skip-vendor-cache` | `PreToolUse` hook on `Glob\|Grep\|Search` (`guard.py`) that blocks searches inside vendor, dependency, build, cache, and virtual-env directories and rejects unfiltered root wildcards. |
| `claude-repo-map` | Generates/refreshes a concise (<120 line) `CLAUDE.md` codebase map. |
| `claude-subagent-split` | Delegates independent research to parallel subagents with bounded output. |

### Planning, implementation & quality workflow

| Skill | What it does |
|-------|--------------|
| `claude-plan-before-code` | Requires a concise plan and user confirmation before editing files on non-trivial tasks. |
| `claude-test-first` | Strict Red → Green → Refactor TDD discipline. |
| `claude-verify-loop` | Mandatory verification (tests, typecheck, lint, build) before declaring a task done. |
| `claude-minimal-diff` | Surgical, minimal-diff edits only; no drive-by refactors or reformatting. |
| `claude-root-cause-debug` | Reproduce → Isolate → Hypothesize → Fix → Regression-test debugging loop. |
| `claude-diff-review` | Read-only skeptical senior-reviewer audit of git diffs across correctness, security, scope, and tests. |
| `claude-pr-summary` | Generates a structured PR description, breaking-change checklist, and test plan from git log/diff. |

### Git & session management

| Skill | What it does |
|-------|--------------|
| `claude-safe-git` | `PreToolUse` Bash hook (`git_guard.py`) blocking force-push, hard reset, `git clean -f`, `git checkout -- .`, and staging of `.env`/key/credential files. Also enforces atomic Conventional Commits. |
| `claude-handoff` | Writes a compact `HANDOFF.md` snapshot before `/clear` or context exhaustion. |

### Safety guardrails

| Skill | What it does |
|-------|--------------|
| `claude-db-safe` | `PreToolUse` Bash hook (`db_guard.py`) blocking `DROP`, `TRUNCATE TABLE`, unfiltered `DELETE`/`UPDATE`, `prisma migrate reset --force`, and unattended `manage.py flush`. Also enforces reversible migrations. |
| `claude-deps-guard` | Requires checking stdlib/existing deps and user confirmation with trade-offs before adding third-party packages. |
| `claude-env-secrets` | Safe `.env` auditor (`scripts/audit_env.py`): compares `.env` vs `.env.example`, scans code for env references and hardcoded secrets, checks `.gitignore`, masked previews (`--mask`), and `--sync-example`. |
| `claude-loop-guard` | Circuit-breaker for repeated failing `Skill()`/`Bash()` calls; `scripts/diagnose_loop.py` inspects `SKILL.md` frontmatter and `settings.json` and prints the exact fix. |

### Integrations & utilities

| Skill | What it does |
|-------|--------------|
| `claude-api-tester` | Zero-dependency HTTP tester (`scripts/http_test.py`): GET/POST/PUT/PATCH/DELETE, JSON formatting, response truncation, key-header filtering, `--auth-env` for secrets, `-k` for local self-signed TLS. |
| `claude-sound-alert` | Plays `chime` alerts on `PreToolUse`, permission prompt, and completion (`play.py`). |
| `time-sync` | Reports the live system date/time/timezone with one `date` call. |
| `anthropic-skills-ref` | Fetches official Anthropic skill files from GitHub (`raw.githubusercontent.com/anthropics/skills`). |

### Media & vision

| Skill | What it does |
|-------|--------------|
| `ffmpeg-image-editor` | One-shot ffmpeg recipes: resize, crop, convert, compress, watermark, stack, GIF, EXIF strip, batch. Requires `ffmpeg`/`ffmpeg.exe` in `ffmpeg-image-editor/bin/`. |
| `claude-vision-analyze` | Sends a local image to a Vision LLM via `analyze.py`. Env: `VISION_API_KEY` / `PROXY_SHARED_API_KEY` / `OPENAI_API_KEY`, optional `VISION_BASE_URL`, `VISION_MODEL`. |
| `vision-analyze` | Newer, feature-complete variant of the vision helper: CLI flags, metadata output, HTTP error handling, PNG/JPEG MIME preservation. Same env vars. |

## Hooks

Hooks declared in `SKILL.md` frontmatter run as `PreToolUse` / `Notification` / `Stop` commands. They read the hook JSON payload on stdin and exit with code `2` to block the tool call.

| Skill | Hook event | Matcher | Script |
|-------|-----------|---------|--------|
| `claude-agentic-search-workflow` | `PreToolUse` | `Glob\|Grep\|Search\|Read` | `guard.py` |
| `claude-skip-vendor-cache` | `PreToolUse` | `Glob\|Grep\|Search` | `guard.py` |
| `claude-db-safe` | `PreToolUse` | `Bash` | `db_guard.py` |
| `claude-safe-git` | `PreToolUse` | `Bash` | `git_guard.py` |
| `claude-sound-alert` | `PreToolUse` / `Notification` / `Stop` | `Bash\|Edit\|Write` / `permission_prompt` / — | `play.py` |

## Environment variables

| Variable | Used by | Purpose |
|----------|---------|---------|
| `VISION_API_KEY` | vision skills | API key (falls back to `PROXY_SHARED_API_KEY`, then `OPENAI_API_KEY`) |
| `VISION_BASE_URL` | vision skills | API base URL (falls back to `OPENAI_BASE_URL`, defaults to `https://api.openai.com/v1`) |
| `VISION_MODEL` | vision skills | Model name (`claude-vision-analyze` defaults to `gpt-4o-mini`; `vision-analyze` defaults to `gpt-4o`) |

## Windows notes

- Use `python` (not `python3`) and `%USERPROFILE%` paths as documented in each `SKILL.md`.
- Hook commands use `~/...` paths; they rely on the shell used by Claude CLI expanding `~`.
- `ffmpeg-image-editor/bin/` is intentionally empty — place `ffmpeg.exe` there yourself (binaries are git-ignored).

## Status & known issues

- 2026-11-08: fixed a `SyntaxError` in `claude-code-map/scripts/mapper.py` (triple-quote escaping) and in `claude-db-safe/db_guard.py` (unescaped `"` inside regex character class) that prevented both scripts from running.
- `claude-vision-analyze` and `vision-analyze` overlap heavily and are candidates for consolidation (prefer `vision-analyze`).
- `claude-agentic-search-workflow` references a `claude-web-search` skill that is not part of this collection.
- `claude-subagent-split` references the legacy `Task` tool name; current Claude CLI exposes `Agent`.
