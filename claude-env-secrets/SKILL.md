---
name: claude-env-secrets
description: ALWAYS use immediately when asked to check .env files, compare .env vs .env.example, find missing or undocumented environment variables, check .gitignore protection, or audit env/secret usage in code without leaking raw secret values.
allowed-tools: Bash
---

# Safe Environment & Secrets Auditor

**CRITICAL SPEED RULE:** Run `audit_env.py` directly on your very first Bash call. Never `cat .env` directly (which exposes raw secrets in logs and context).

- **macOS / Linux:** `python3 ~/.claude/skills/claude-env-secrets/scripts/audit_env.py`
- **Windows:** `python "%USERPROFILE%\.claude\skills\claude-env-secrets\scripts\audit_env.py"`

## Common Operations

- **Full Audit (compare `.env` vs `.env.example`, scan code references, check `.gitignore`, detect hardcoded secrets):**
  `python3 ~/.claude/skills/claude-env-secrets/scripts/audit_env.py`
- **Masked Preview Mode (inspect key formats/lengths safely without exposing raw secrets):**
  `python3 ~/.claude/skills/claude-env-secrets/scripts/audit_env.py --mask`
- **Compare Specific Env Files (e.g., `.env.production` vs `.env.staging`):**
  `python3 ~/.claude/skills/claude-env-secrets/scripts/audit_env.py --env .env.production --example .env.staging --mask`
- **Generate/Update Safe `.env.example` Template (keys only, values stripped):**
  `python3 ~/.claude/skills/claude-env-secrets/scripts/audit_env.py --sync-example`

## Security Rules
1. Never print, echo, or `cat` raw secret values from `.env*` files.
2. Only report key names, presence/emptiness status, masked previews (`--mask`), and `file:line` locations.
