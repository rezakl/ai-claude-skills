---
name: claude-test-first
description: Enforce Test-Driven Development (Red -> Green -> Refactor) by writing failing tests covering happy paths, edge cases, and error paths BEFORE writing implementation code.
---

# Claude Test-First (TDD) Generator

Follow strict **Red → Green → Refactor** discipline for new features and bug fixes:

1. **Design Test Cases First:** Identify happy paths, boundary conditions (empty, zero, max, null/None), and failure/exception paths.
2. **Write Failing Tests (`Red`):** Add or update tests in the project's test suite **before** writing production implementation code.
3. **Verify Failure:** Run the test runner to confirm the new tests fail for the expected reason (not a syntax/import typo).
4. **Implement Minimum Passing Code (`Green`):** Write only the production code required to make the tests pass.
5. **Refactor & Re-Verify:** Clean up duplication while keeping all tests green.
