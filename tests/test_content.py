"""Plain writing check: no em dashes in any text file the repo tracks (CLAUDE.md)."""
import pathlib
import subprocess

ROOT = pathlib.Path(__file__).resolve().parent.parent
EM_DASH = chr(0x2014)
SKIP = {"LICENSE"}


def tracked_text_files():
    names = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard"],
        cwd=ROOT, capture_output=True, text=True, check=True,
    ).stdout.split("\n")
    for name in filter(None, names):
        path = ROOT / name
        if path.name not in SKIP and path.is_file():
            yield path


def test_no_em_dashes():
    bad = []
    for path in tracked_text_files():
        try:
            if EM_DASH in path.read_text(encoding="utf-8"):
                bad.append(str(path.relative_to(ROOT)))
        except UnicodeDecodeError:
            continue
    assert not bad, f"em dash found in: {bad}"
