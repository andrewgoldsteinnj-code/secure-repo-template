# Next

- Create the private repo, mark it as a template, push, and watch the first CI run to confirm the required check names in `docs/main-ruleset.json`.
- Hash-pinned lockfile for dev tools (`pip-compile --generate-hashes` would be a new tool, so ask first).
- An example agent job (a PR reviewer that only comments) behind an approval environment. Needs a model API key and a spend cap, so it waits for Andrew.
- A `--strict` mode for `aipins` that fails when a model's status is still `sample`.
- Optional second language (Node) variant.
