# Running an agent in CI without trusting it

Rules this template follows, and the tests that hold them. If you add an agent job (a code reviewer, a triage bot), keep to them.

1. **Read-only by default.** Top-level `permissions: contents: read`. A job that needs more asks on the job, for the one scope it needs (for example `pull-requests: write` to comment). `test_workflow_token_is_read_only` blocks any `write` in `.github/workflows/`, so adding one means changing that test, and `tests/` needs the owner's review. That is the point.
2. **The agent comments. A human merges.** Give the agent no scope that can approve, merge or push. Branch ruleset (`docs/main-ruleset.json`) needs one approving review and code owner review, and nobody bypasses it.
3. **No secrets on untrusted code.** Do not use `pull_request_target`, and do not hand a model API key to a job that runs a fork's code. Run the agent on `pull_request` events only, or on a trusted branch behind an environment that needs approval.
4. **Treat PR text as data.** Titles, bodies, branch names and comments are written by whoever opens the PR. Never put `${{ github.event.pull_request.title }}` and the like in a `run:` line. Pass them through `env:` and quote them. `test_no_untrusted_text_in_run_lines` checks this.
5. **Pin everything the agent runs.** Actions to a full commit SHA, tools to a version, the prompt to a hash, the model to an exact id (`ai/pins.json`).
6. **Limit the blast radius.** `timeout-minutes` on every job, `persist-credentials: false` on checkout, and no cloud credentials unless the job cannot work without them.
7. **The agent cannot edit its own guardrails unreviewed.** CODEOWNERS covers `.github/`, `.claude/`, `ai/`, `tests/`, `scripts/` and `pyproject.toml`.

What this does not cover: an agent job that needs a paid API key, cloud credentials or a write token. Those need the owner's decision first, and a spend cap for the key.
