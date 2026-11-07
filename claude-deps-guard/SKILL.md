---
name: claude-deps-guard
description: Prevent dependency bloat by requiring Claude to check existing libraries/stdlib first and ask confirmation with trade-offs before installing new third-party packages.
---

# Claude Dependency & Lockfile Hygiene

Before running any package installation command (`npm install`, `yarn add`, `pnpm add`, `pip install`, `uv add`, `cargo add`, `go get`, `composer require`):

1. **Check Existing Stack First:** Inspect `package.json`, `pyproject.toml`, `Cargo.toml`, `go.mod`, or `composer.json` to see if an installed library or the language's standard library already solves the need cleanly.
2. **Pause & Justify New Packages:** If a new external dependency is genuinely warranted, present a 3-line summary before installing:
   - **Package & Version**
   - **Why stdlib / existing deps aren't sufficient**
   - **Maintenance & footprint check** (active maintenance, transitive bloat, license)
3. **Wait for Confirmation:** Ask the user before modifying manifest or lockfiles.
