"""Guardrail checks for the repo itself (DECISIONS D2). Plain text parsing, no YAML dependency.

These tests are the human gate's safety net: an agent that loosens a workflow or drops a
CODEOWNERS line fails here, and tests/ and .github/ need the owner's review.
"""
import json
import pathlib
import re

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
WORKFLOWS = sorted((ROOT / ".github" / "workflows").glob("*.y*ml"))
SHA_PIN = re.compile(r"^[\w.-]+/[\w./-]+@[0-9a-f]{40}$")
GUARDED = {
    "/.github/", "/.claude/", "/ai/", "/aipins/", "/tests/", "/scripts/",
    "/pyproject.toml", "/CLAUDE.md",
}
# Attacker-controlled text. Never put these directly in a run: line (script injection).
UNTRUSTED = re.compile(
    r"\$\{\{\s*github\.(event\.(issue|pull_request|comment|review|head_commit|commits)|head_ref)"
)


def requirement_pins(path):
    pins = {}
    for raw in path.read_text().splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        name, sep, version = line.partition("==")
        assert sep, f"{path.name}: '{line}' is not pinned with =="
        pins[re.sub(r"[-_.]+", "-", name).lower()] = version.strip()
    return pins


def test_there_are_workflows():
    assert WORKFLOWS


@pytest.mark.parametrize("wf", WORKFLOWS, ids=lambda p: p.name)
def test_every_action_is_pinned_to_a_commit_sha(wf):
    for line in wf.read_text().splitlines():
        m = re.match(r"^\s*(?:-\s*)?uses:\s*([^\s#]+)", line)
        if m and not m.group(1).startswith("./"):
            assert SHA_PIN.match(m.group(1)), f"{wf.name}: not pinned to a full SHA: {m.group(1)}"


@pytest.mark.parametrize("wf", WORKFLOWS, ids=lambda p: p.name)
def test_workflow_token_is_read_only(wf):
    text = wf.read_text()
    assert re.search(r"^permissions:\s*$\n\s+contents:\s*read\s*$", text, re.M), (
        f"{wf.name}: needs a top-level 'permissions: contents: read'"
    )
    assert not re.search(r":\s*write\b", text), f"{wf.name}: grants a write permission"
    assert "write-all" not in text and "pull_request_target" not in text


@pytest.mark.parametrize("wf", WORKFLOWS, ids=lambda p: p.name)
def test_no_untrusted_text_in_run_lines(wf):
    for line in wf.read_text().splitlines():
        if re.match(r"^\s*(?:-\s*)?run:", line):
            found = UNTRUSTED.search(line)
            assert not found, f"{wf.name}: untrusted input in a run line: {line.strip()}"


@pytest.mark.parametrize("wf", WORKFLOWS, ids=lambda p: p.name)
def test_checkout_does_not_keep_the_token(wf):
    text = wf.read_text()
    for block in re.findall(r"actions/checkout@[^\n]*\n((?:\s+[^\n]+\n)*)", text):
        assert "persist-credentials: false" in block, f"{wf.name}: checkout keeps credentials"


@pytest.mark.parametrize("wf", WORKFLOWS, ids=lambda p: p.name)
def test_jobs_that_run_steps_have_a_timeout(wf):
    text = wf.read_text()
    # A job with `runs-on` runs steps here. Reusable-workflow jobs (`uses:` at job level) don't.
    assert text.count("runs-on:") == text.count("timeout-minutes:"), (
        f"{wf.name}: every job with runs-on needs timeout-minutes"
    )


def test_dependabot_watches_pip_and_actions():
    text = (ROOT / ".github" / "dependabot.yml").read_text()
    for eco in ("pip", "github-actions"):
        assert re.search(rf'package-ecosystem:\s*"?{eco}"?', text), eco


def test_codeowners_covers_the_guardrail_paths():
    text = (ROOT / ".github" / "CODEOWNERS").read_text()
    lines = [ln for ln in text.splitlines() if ln.strip() and not ln.startswith("#")]
    owned = {ln.split()[0] for ln in lines}
    assert owned >= GUARDED, f"not owned: {sorted(GUARDED - owned)}"


def test_ruleset_requires_review_code_owners_and_checks_and_blocks_force_push():
    ruleset = json.loads((ROOT / "docs" / "main-ruleset.json").read_text())
    kinds = {rule["type"] for rule in ruleset["rules"]}
    assert {"pull_request", "required_status_checks", "non_fast_forward", "deletion"} <= kinds
    pr = next(r for r in ruleset["rules"] if r["type"] == "pull_request")["parameters"]
    assert pr["require_code_owner_review"] is True
    assert pr["required_approving_review_count"] >= 1
    assert ruleset["bypass_actors"] == []
    status = next(r for r in ruleset["rules"] if r["type"] == "required_status_checks")
    contexts = {c["context"] for c in status["parameters"]["required_status_checks"]}
    assert "test" in contexts


def test_dev_requirements_are_pinned():
    assert requirement_pins(ROOT / "requirements-dev.txt")


def test_every_dev_requirement_is_in_the_lockfile_at_the_same_version():
    direct = requirement_pins(ROOT / "requirements-dev.txt")
    locked = requirement_pins(ROOT / "requirements-dev-lock.txt")
    for name, version in direct.items():
        assert locked.get(name) == version, f"{name}=={version} missing or different in the lockfile"


def test_ci_installs_pinned_dev_tools_and_runs_every_gate():
    ci = (ROOT / ".github" / "workflows" / "ci.yml").read_text()
    commands = (
        "pip install -r requirements-dev-lock.txt", "ruff check .",
        "python -m aipins check", "pytest -q",
    )
    for command in commands:
        assert command in ci, f"ci.yml is missing: {command}"
    shared = (
        r"uses: andrewgoldsteinnj-code/appsec-pipeline/\.github/workflows/appsec\.yml"
        r"@[0-9a-f]{40}\b"
    )
    assert re.search(shared, ci)
    for off in ("secret-scan: false", "dependency-scan: false", "sast: false"):
        assert off not in ci, f"CI turns off a scan: {off}"


def test_claude_settings_deny_pushes_to_main_and_force_pushes():
    deny = json.loads((ROOT / ".claude" / "settings.json").read_text())["permissions"]["deny"]
    assert "Bash(git push origin main)" in deny
    assert any("--force" in rule for rule in deny)
    assert "Read(**/.env*)" in deny


def test_claude_hooks_are_wired_to_scripts_that_exist():
    hooks = json.loads((ROOT / ".claude" / "settings.json").read_text())["hooks"]
    assert {"PostToolUse", "Stop"} <= set(hooks)
    for event in hooks.values():
        for entry in event:
            for hook in entry["hooks"]:
                script = re.search(r'hooks/([\w.-]+\.sh)', hook["command"]).group(1)
                assert (ROOT / ".claude" / "hooks" / script).is_file(), script


def test_ruff_config_keeps_complexity_and_security_rules_on():
    text = (ROOT / "pyproject.toml").read_text()
    select = re.search(r"select\s*=\s*\[([^\]]*)\]", text).group(1)
    for family in ('"C90"', '"S"', '"PL"'):
        assert family in select, f"ruff select dropped {family}"
    assert int(re.search(r"max-complexity\s*=\s*(\d+)", text).group(1)) <= 10
