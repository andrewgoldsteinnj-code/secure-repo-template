"""Pin the prompts and model versions an app uses, so a change shows up in review.

ai/pins.json lists each model (an exact id, never an alias) and each prompt file with its
sha256. `load_prompt` refuses to return a prompt whose file no longer matches its hash.
Standard library only.
"""
import datetime
import hashlib
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "ai" / "pins.json"
PROMPT_DIR = "ai/prompts"
FLOATING = re.compile(r"latest|default|current|stable", re.IGNORECASE)
STATUSES = {"sample", "checked"}


class PinError(Exception):
    """A prompt or model pin does not hold."""


def sha256_of(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_manifest(path: pathlib.Path = MANIFEST) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _is_iso_date(value: object) -> bool:
    try:
        datetime.date.fromisoformat(str(value))
    except ValueError:
        return False
    return True


def _model_problems(name: str, model: dict) -> list[str]:
    out = []
    model_id = str(model.get("id", ""))
    if not model_id:
        out.append(f"model '{name}' has no id")
    elif FLOATING.search(model_id):
        out.append(f"model '{name}' uses a floating id '{model_id}'; pin an exact version")
    if not _is_iso_date(model.get("entered")):
        out.append(f"model '{name}' needs an 'entered' date (YYYY-MM-DD)")
    if model.get("status") not in STATUSES:
        out.append(f"model '{name}' status must be one of {sorted(STATUSES)}")
    return out


def _resolve_prompt(rel: str, root: pathlib.Path) -> pathlib.Path | None:
    """The prompt file, or None if the path leaves ai/prompts."""
    base = (root / PROMPT_DIR).resolve()
    target = (root / rel).resolve()
    return target if target.is_relative_to(base) else None


def _prompt_problems(name: str, prompt: dict, root: pathlib.Path) -> list[str]:
    target = _resolve_prompt(str(prompt.get("path", "")), root)
    if target is None:
        return [f"prompt '{name}' path must be inside {PROMPT_DIR}/"]
    if not target.is_file():
        return [f"prompt '{name}' file is missing: {prompt.get('path')}"]
    if sha256_of(target) != prompt.get("sha256"):
        return [f"prompt '{name}' changed since it was pinned: {prompt.get('path')}"]
    return []


def _unlisted_prompts(manifest: dict, root: pathlib.Path) -> list[str]:
    listed = {
        _resolve_prompt(str(p.get("path", "")), root) for p in manifest.get("prompts", {}).values()
    }
    folder = root / PROMPT_DIR
    files = sorted(folder.glob("*.md")) if folder.is_dir() else []
    return [
        f"{f.name} is in {PROMPT_DIR}/ but not pinned" for f in files if f.resolve() not in listed
    ]


def problems(manifest: dict, root: pathlib.Path = ROOT) -> list[str]:
    out: list[str] = []
    for name, model in manifest.get("models", {}).items():
        out += _model_problems(name, model)
    for name, prompt in manifest.get("prompts", {}).items():
        out += _prompt_problems(name, prompt, root)
    return out + _unlisted_prompts(manifest, root)


def load_prompt(name: str, root: pathlib.Path = ROOT) -> str:
    """Return a pinned prompt's text, or raise PinError if it does not match its hash."""
    manifest = load_manifest(root / "ai" / "pins.json")
    prompt = manifest.get("prompts", {}).get(name)
    if prompt is None:
        raise PinError(f"no pinned prompt named '{name}'")
    found = _prompt_problems(name, prompt, root)
    if found:
        raise PinError(found[0])
    return _resolve_prompt(prompt["path"], root).read_text(encoding="utf-8")


def update_hashes(root: pathlib.Path = ROOT) -> None:
    """Rewrite each listed prompt's hash. Files that are missing or outside ai/prompts raise."""
    path = root / "ai" / "pins.json"
    manifest = load_manifest(path)
    for name, prompt in manifest.get("prompts", {}).items():
        target = _resolve_prompt(str(prompt.get("path", "")), root)
        if target is None or not target.is_file():
            raise PinError(f"prompt '{name}' cannot be hashed: {prompt.get('path')}")
        prompt["sha256"] = sha256_of(target)
    path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
