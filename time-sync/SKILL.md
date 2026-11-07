---
name: time-sync
description: Check live system date, time, day of week, or timezone before answering any time-sensitive or date-related question.
allowed-tools: Bash
effort: low
---

# System Clock Sync
**CRITICAL: Never guess current time/date or use PowerShell `Get-Date`. Run ONE `Bash` call (`timeout: 5000`).**

```bash
date "+%A, %Y-%m-%d %H:%M:%S %Z (%z)"
```
Report the exact output without rounding.
