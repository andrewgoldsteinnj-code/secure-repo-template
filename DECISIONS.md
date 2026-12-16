# Decisions

## D1: the template packages what the other repos already do (Dec 15)
The repo hygiene rules come from the Agent Identity Lab's D13 and D14 (CODEOWNERS, SHA-pinned actions, read-only token, Dependabot, hygiene tests), already carried into three other repos. This template collects them in one place and adds three things: ruff feedback inside the agent's loop, pinned prompts and models, and CI agent guardrails. `scripts/check.sh` is the rendered file from appsec-pipeline, copied as that repo says to.

## D2: the human gate is a ruleset payload that waits for the plan (Dec 15)
GitHub refuses rulesets and branch protection on a private repo without a paid plan (Identity Lab D15, where Andrew chose to wait rather than pay). So `docs/main-ruleset.json` is written and tested but not applied. Until it is, the human gate is CODEOWNERS plus Andrew merging by hand plus the push deny rules in `.claude/settings.json`. No bypass actors.

## D3: prompts and models are pinned by hash and exact id, stdlib only (Dec 15)
`ai/pins.json` holds a sha256 per prompt file and an exact id per model. `aipins check` runs in CI and in tests. Model ids containing `latest`, `default`, `current` or `stable` fail. Each model has an `entered` date and a `status` of `sample` or `checked`, so nothing claims a model id was verified when it was typed from memory. The shipped id is `sample`.

## D4: ruff rules and the complexity ceiling (Dec 15)
Ruff selects E, F, I, B, S (security), C90, PL, UP, SIM and RUF. McCabe complexity is capped at 8 and a function may have at most 5 arguments and 8 branches. These are starting values chosen to be strict enough that the hook is useful on small code. Change them in `pyproject.toml` with a reason here; a test keeps C90, S and PL on and the cap at 10 or lower.

## D5: ruff and pytest are the only dev dependencies (Dec 15)
Both are already used across Andrew's repos. Versions are the ones installed and run when this was built (ruff 0.16.9, pytest 9.1.1). They have a lockfile, `requirements-dev-lock.txt`, made with `pip freeze` in a clean Python 3.13 venv (the Identity Lab's way, no new tool). CI installs from it and OSV-Scanner checks it. This matters: OSV resolved pytest's loose `pygments>=2.7.2` to 2.9.0 (two known advisories) when it scanned only `requirements-dev.txt`, while a real install gets 2.21.0. Scanning the lockfile checks what is installed. No hashes yet; see NEXT.md.
