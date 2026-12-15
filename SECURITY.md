# Security

This is a template. Nothing here runs a service.

## Reporting a problem
Please don't open a public issue for a vulnerability. Once the repo is public, use GitHub's "Report a vulnerability" button on the Security tab.

## What CI blocks
The scans come from the shared [appsec-pipeline](https://github.com/andrewgoldsteinnj-code/appsec-pipeline) workflow, pinned to a commit. A secret in any commit blocks. A dependency finding rated high or critical with a fixed release blocks. A Semgrep finding rated ERROR, HIGH or CRITICAL blocks. Anything lower is listed below.

## Known issues
None recorded. No scan has run against a real GitHub run of this repo yet.

## Adding a dependency
Ask Andrew first (CLAUDE.md). Then: the exact package name exists on PyPI and links to its source repo, it had a release or commit in the last 12 months, its license is OSI-approved, it is pinned with `==`, and the OSV job passes. The pull request template has the same list.
