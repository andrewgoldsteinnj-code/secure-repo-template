# Security

This is a template. Nothing here runs a service.

## Reporting a problem
Please don't open a public issue for a vulnerability. Once the repo is public, use GitHub's "Report a vulnerability" button on the Security tab.

## What CI blocks
The scans come from the shared [appsec-pipeline](https://github.com/andrewgoldsteinnj-code/appsec-pipeline) workflow, pinned to a commit. A secret in any commit blocks. A dependency finding rated high or critical with a fixed release blocks. A Semgrep finding rated ERROR, HIGH or CRITICAL blocks. Anything lower is listed below.

## Known issues
OSV-Scanner reports two non-blocking findings (pygments 2.9.0, GHSA-5239-wwwm-4pmq LOW and GHSA-mrwq-x4v8-fh7p MEDIUM) in a first local run that read `requirements-dev.txt` alone. That is how it resolved pytest's loose `pygments>=2.7.2`. The lockfile pins pygments 2.21.0, past both fixes, and that is what CI installs. CI and `scripts/check.sh` now scan the lockfile only (`requirements.txt:requirements-dev-lock.txt` tells OSV-Scanner to read it as a requirements file), and that run has no findings. Status: fixed. No scan has run against a real GitHub run of this repo yet.

## Adding a dependency
Ask Andrew first (CLAUDE.md). Then: the exact package name exists on PyPI and links to its source repo, it had a release or commit in the last 12 months, its license is OSI-approved, it is pinned with `==`, and the OSV job passes. The pull request template has the same list.
