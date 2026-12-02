#!/usr/bin/env bash
# Markdown gate (AGENTS.md §Gates): markdownlint over the given .md files.
# Structure only — it never rewrites layout, so prose, tables and diagrams stay
# as written. Rules that fight this repo are off in .markdownlint.jsonc (line
# length, inline HTML, bold lead-ins, numbered lists that run across
# sub-headings, heading-less agent prompt files); emphasis is asterisk-only.
#
# Usage:
#   ./scripts/markdown-lint.sh [FILE...]     (no FILE: every tracked .md)
# Exit: 0 clean · 1 violations · 2 linter unavailable
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

files=("$@")
if [[ ${#files[@]} -eq 0 ]]; then
  while IFS= read -r f; do files+=("$f"); done < <(git ls-files '*.md')
fi
if [[ ${#files[@]} -eq 0 ]]; then
  echo "markdown-lint: no .md file to check"
  exit 0
fi

linter=(markdownlint-cli2)
if ! command -v markdownlint-cli2 >/dev/null; then
  if ! command -v npx >/dev/null; then
    echo "markdown-lint: markdownlint-cli2 and npx not found (npm i -g markdownlint-cli2)" >&2
    exit 2
  fi
  linter=(npx --yes markdownlint-cli2@0.14.0)   # pinned: same rules on Mac and in CI
fi

# Config comes from .markdownlint.jsonc in the repo root; --no-globs keeps the
# file list to exactly what was passed.
"${linter[@]}" --no-globs "${files[@]}"
