---
name: claude-verify-loop
description: Enforce a mandatory verification loop (tests, typecheck, linter, build) before declaring any coding task complete.
---

# Claude Verify-Before-Done Loop

Never conclude a code modification task until you have empirically verified your changes:

1. **Detect Project Runners:** Check `CLAUDE.md`, `package.json`, `pyproject.toml`, `Makefile`, `Cargo.toml`, or `go.mod` for exact test, typecheck, lint, and build commands.
2. **Run Targeted Tests First:** Execute unit/integration tests covering the modified modules (`pytest`, `npm test`, `go test ./...`, `cargo test`, etc.).
3. **Run Static & Build Checks:** Run the project's typechecker (`tsc --noEmit`, `mypy`, `pyright`), linter (`ruff`, `eslint`), and build step if configured.
4. **Self-Heal on Failure:** If any check fails, inspect the trace, fix the root cause, and re-run until green.
5. **Report Proof:** Include the exact commands run and pass/fail summary in your final response.
