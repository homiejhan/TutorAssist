#!/bin/bash
# Recompile + lint every lesson in parallel; prints a summary and every failure.
#   bash scripts/database/tools/relint_all.sh [JOBS]
JOBS=${1:-8}
TOOLS="$(cd "$(dirname "$0")" && pwd)"
DB="${DATABASE:-$TOOLS/../../../tutorassist/template/database}"
cd "$DB" || exit 1
TMP="$(mktemp -d)"
find . -name "*.txt" | grep -E "/[0-9]{2}-" | sort > "$TMP/lessons.txt"
one() {
  out=$(python3 "$TOOLS/lint_lessons.py" --compile "$1" 2>&1 | head -6)
  case "$out" in
    OK*) echo "OK $(echo "$out" | head -1 | grep -o '([0-9]* pp)') $1" ;;
    *)   echo "FAIL $1"; echo "$out" | sed 's/^/    /' ;;
  esac
}
export -f one
export TOOLS
xargs -P "$JOBS" -I{} bash -c 'one "$@"' _ {} < "$TMP/lessons.txt" > "$TMP/relint.txt"
echo "lessons: $(wc -l < "$TMP/lessons.txt")  OK: $(grep -c '^OK' "$TMP/relint.txt")  FAIL: $(grep -c '^FAIL' "$TMP/relint.txt")"
grep -A6 '^FAIL' "$TMP/relint.txt"
rm -rf "$TMP"
