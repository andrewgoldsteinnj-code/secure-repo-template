#!/usr/bin/env bash
# PostToolUse hook: after Claude edits a Python file, run ruff on it (style, security rules
# and complexity, see pyproject.toml) and hand the findings back so they get fixed while
# the agent is still working. Exit 0 = fine. Exit 2 = findings; stderr is shown to Claude.
# Reads the hook's JSON from stdin. Standard library python3 pulls out the file path.
cd "${CLAUDE_PROJECT_DIR:-.}" || exit 0

file=$(python3 -c 'import json,sys; print(json.load(sys.stdin).get("tool_input", {}).get("file_path", ""))' 2>/dev/null)
case "$file" in
  *.py) ;;
  *) exit 0 ;;
esac
[ -f "$file" ] || exit 0

if ! command -v ruff >/dev/null 2>&1; then
  echo "ruff not found. Run: pip install -r requirements-dev-lock.txt" >&2
  exit 2
fi

output=$(ruff check --output-format=concise "$file" 2>&1)
if [ $? -eq 0 ]; then
  exit 0
fi
echo "ruff found problems in $file. Fix them now (C901 and PLR codes mean the function is too complex, split it):" >&2
echo "$output" | head -n 30 >&2
exit 2
