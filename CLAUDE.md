# Secure repo template: rules for Claude Code

Read DECISIONS.md before starting work. Log finished work in PROGRESS.md.

## Rules
- Build fresh. No code, configs or client details from any company or college. Samples are labelled as samples.
- No secrets ever. Never commit keys, tokens or .env files.
- Plain writing: no em dashes, no filler. `tests/test_content.py` checks the em dash rule.
- Standard library only at runtime. Dev tools are pinned in `requirements-dev.txt`. Ask Andrew before adding any dependency or anything that costs money.
- Never weaken a guardrail to get a change through. If a hygiene test, a ruff rule or a pin gets in the way, say so in the PR and let Andrew decide.
- `python -m aipins update` only when a prompt was changed on purpose. Say which prompt and what was re-tested.
- Model ids are exact versions. A model id is "sample" until Andrew has checked it against the provider's list.
- The README says it was built with Claude Code and reviewed by Andrew Goldstein, and lists known limits.
- Andrew reviews and merges every change. Small and done beats big. New ideas go in NEXT.md.

## Workflow
- Work on a feature branch and open a draft PR. Never push to main.
- Tests and ruff must pass before finishing (hooks run `ruff check` after each Python edit and `pytest -q` at the end).
- Dev tools: `pip install -r requirements-dev-lock.txt` (the lock of `requirements-dev.txt`).
- Before every push or PR, run `scripts/check.sh` and paste its summary block into the PR description. GitHub Actions may be unavailable, so don't rely on it. `scripts/check.sh --install-hook` runs it on every push.
