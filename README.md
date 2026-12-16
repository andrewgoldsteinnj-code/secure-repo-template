# Secure repo template with an AI quality gate

A starting point for a small Python repo that an AI coding agent works in. It puts the checks where the agent sees them while it works, pins the prompts and model versions an app depends on, and keeps a human in front of every merge.

Built with Claude Code and reviewed by Andrew Goldstein. The model id and prompt in `ai/` are samples, labelled as samples.

## What you get

| Piece | Where | What it does |
|---|---|---|
| Lint and complexity feedback | `.claude/hooks/lint-feedback.sh`, `pyproject.toml` | After every edit to a `.py` file, ruff runs on it (style, security rules, McCabe complexity 8 or less). Findings go back to the agent as an error, so it fixes them in the same turn. |
| Test gate | `.claude/hooks/pytest-gate.sh` | The agent cannot finish while `pytest -q` fails. |
| Pinned prompts and models | `ai/pins.json`, `aipins/` | Each prompt file has a sha256. Each model is an exact id, never `latest`. `python -m aipins check` fails if either drifts. `load_prompt` refuses a prompt that no longer matches its hash. |
| Least-privilege CI | `.github/workflows/ci.yml`, `tests/test_repo_hygiene.py` | Read-only token, every action pinned to a commit SHA, no `pull_request_target`, no untrusted text in `run:` lines, checkout without stored credentials, a timeout on every job. Tests fail if a workflow loosens any of these. |
| Human gate on merges | `.github/CODEOWNERS`, `docs/main-ruleset.json` | The owner must review changes to the guardrail files (workflows, hooks, tests, pins, config). The ruleset file requires a pull request, one approval, code owner review, passing checks, and blocks force pushes. |
| Local check script | `scripts/check.sh` | Tests, secret scan, dependency scan and Semgrep on your machine, with the same pins as CI. |
| Agent permissions | `.claude/settings.json` | Denies reading `.env` and key files, pushing to `main`, and force pushes. |

`docs/CI-AGENT-GUARDRAILS.md` says how to add an agent to CI without giving it more than it needs.

## Use it

1. Make a new repo from this template (GitHub "Use this template", once the template repo exists).
2. Replace the owner in `.github/CODEOWNERS` and the rules in `CLAUDE.md`.
3. `pip install -r requirements-dev-lock.txt`, then `scripts/check.sh`.
4. Apply the ruleset (see `docs/main-ruleset.json` and DECISIONS D2 for the plan limit).
5. Replace the sample prompt and model id in `ai/`. Run `python -m aipins update` only when you changed a prompt on purpose, and say so in the PR.

## Known limits

- The ruleset file is a payload, not a setting. GitHub gives rulesets on private repos only on a paid plan, so it takes effect when the repo is public or the plan allows it (DECISIONS D2). Until then CODEOWNERS is advice, not enforcement.
- The required check names in the ruleset (`test`, `appsec / secret-scan`, and so on) follow the job names in `ci.yml` and the shared appsec workflow. They have not been confirmed against a real GitHub run yet.
- `scripts/check.sh` and the `appsec` CI job come from appsec-pipeline and need network access (and Docker for Semgrep).
- Pins prove a prompt did not change. They do not prove the prompt is good. A model id marked `sample` has not been checked against the provider's model list.
- The lint hook covers Python files edited through Claude Code's Edit, Write and MultiEdit tools. Changes made by a shell command are caught by the Stop hook's tests and by CI, not by the hook.
- Hygiene tests read workflows as plain text, with no YAML parser, so an unusual layout can slip past them. They are a net, not a proof.
- The tests only run what is in `tests/`. If an agent deletes a test, CODEOWNERS and review are what catch it.
- Python only. No runtime dependencies. Dev tools are `pytest` and `ruff`, pinned in `requirements-dev.txt` and locked in `requirements-dev-lock.txt`, without hashes.
