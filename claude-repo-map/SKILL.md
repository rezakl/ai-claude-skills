---
name: claude-repo-map
description: Scan the clean project tree (skipping vendor/cache folders) and generate or update a concise, high-signal CLAUDE.md codebase map.
---

# Claude Repo Map Generator

Generate or refresh a concise `CLAUDE.md` file in the repository root so future sessions orient immediately:

1. **Inspect Clean Structure:** Scan top-level and `src/`/`app/` directories while excluding `.git`, `node_modules`, `vendor`, `third_party`, `.venv`, `__pycache__`, `target`, `dist`, and `build`.
2. **Extract Key Facts:** Read `package.json`, `pyproject.toml`, `Cargo.toml`, `go.mod`, `Makefile`, or existing `CLAUDE.md` for tech stack, directory map, entry points, exact **dev/test/lint/build** commands, and repo conventions.
3. **Write/Update `CLAUDE.md`:** Keep it under **120 lines**—dense, scannable, and free of filler prose.
