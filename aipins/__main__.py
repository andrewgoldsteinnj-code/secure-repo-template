"""python -m aipins check   : exit 1 if any pin is broken.
python -m aipins update  : rewrite prompt hashes after you changed a prompt on purpose."""
import sys

from aipins.pins import MANIFEST, load_manifest, problems, update_hashes


def main(argv: list[str]) -> int:
    command = argv[0] if argv else "check"
    if command == "update":
        update_hashes()
        print("Hashes rewritten. Review the diff to ai/pins.json; the owner reviews it too.")
        return 0
    if command != "check":
        print(__doc__)
        return 2
    found = problems(load_manifest())
    for line in found:
        print(f"PIN PROBLEM: {line}")
    if not found:
        print(f"{MANIFEST.name}: every model and prompt pin checks out.")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
