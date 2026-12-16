"""The lint hook hands ruff findings back to the agent (exit 2) and stays quiet otherwise."""
import json
import pathlib
import subprocess

HOOK = pathlib.Path(__file__).resolve().parent.parent / ".claude" / "hooks" / "lint-feedback.sh"
BRANCHES = "".join(f"    if x == {i}:\n        return {i}\n" for i in range(12))
TOO_COMPLEX = "def f(x):\n" + BRANCHES + "    return 0\n"
SECURITY_SLIP = "import subprocess\n\n\ndef run(cmd):\n    return subprocess.run(cmd, shell=True)\n"


def run_hook(project, file_path):
    payload = json.dumps({"tool_input": {"file_path": str(file_path)}})
    return subprocess.run(
        ["bash", str(HOOK)],
        input=payload,
        capture_output=True,
        text=True,
        env={"PATH": __import__("os").environ["PATH"], "CLAUDE_PROJECT_DIR": str(project)},
        check=False,
    )


def write(tmp_path, name, body):
    path = tmp_path / name
    path.write_text(body)
    (tmp_path / "pyproject.toml").write_text(
        (HOOK.parent.parent.parent / "pyproject.toml").read_text()
    )
    return path


def test_clean_file_passes(tmp_path):
    result = run_hook(tmp_path, write(tmp_path, "ok.py", "def f(x):\n    return x + 1\n"))
    assert result.returncode == 0, result.stderr


def test_complex_function_is_sent_back_to_the_agent(tmp_path):
    result = run_hook(tmp_path, write(tmp_path, "big.py", TOO_COMPLEX))
    assert result.returncode == 2
    assert "C901" in result.stderr


def test_security_slip_is_sent_back_to_the_agent(tmp_path):
    result = run_hook(tmp_path, write(tmp_path, "sh.py", SECURITY_SLIP))
    assert result.returncode == 2
    assert "S602" in result.stderr


def test_non_python_files_are_ignored(tmp_path):
    result = run_hook(tmp_path, write(tmp_path, "notes.md", "def f(:\n"))
    assert result.returncode == 0
