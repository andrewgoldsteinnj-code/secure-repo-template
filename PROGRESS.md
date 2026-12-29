# Progress

## Dec 15, 2026: first build
- Lint feedback hook, test gate hook, ruff config with complexity cap.
- Pinned prompts and models (`aipins`), with tests.
- Hygiene tests for workflows, CODEOWNERS, ruleset payload, settings and hooks.
- CI workflow, local check script, docs on agent guardrails in CI.
- Local check (`scripts/check.sh`, Dec 15, commit 533e0ff): tests PASS, secrets PASS, deps PASS, sast PASS. 35 tests. Semgrep ran in Docker with the sandbox proxy's CA added by a shim outside the repo.
- Not done: creating the GitHub repo, marking it as a template, applying the ruleset. Each needs Andrew's OK or a plan change.

## Dec 29, 2026: wording before going public
- Cut the "reviewed by" line from the README and from the matching rule in `CLAUDE.md`. Dropped an issue number from the Dec 15 heading above.
- No change to hooks, tests, prompts or workflows.
