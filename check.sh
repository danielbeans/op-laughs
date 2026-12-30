#!/usr/bin/env bash
# Deterministic quality gate. Every step is a make target, so each can be rerun alone.
#
#   ./check.sh        same as ./check.sh fast
#   ./check.sh fast   format, lint, types, API schema, tests without services
#                     (budget: < 25s, no Docker; the omp stop-hook gate runs it)
#   ./check.sh full   fast + lockfile, all tests with coverage floor, production image (needs Docker)
#
# Every step runs even if an earlier one fails, so one run shows every problem.
set -uo pipefail
cd "$(dirname "$0")"

mode="${1:-fast}"
failed=()

step() {
	local target="$1" out start=$SECONDS
	if out="$(make --no-print-directory "$target" 2>&1)"; then
		printf 'ok    %-12s %3ss\n' "$target" "$((SECONDS - start))"
	else
		printf 'FAIL  %-12s %3ss\n%s\n\n' "$target" "$((SECONDS - start))" "$out"
		failed+=("$target")
	fi
}

case "$mode" in
fast) targets=(fmt-check lint types gen-check test-fast) ;;
full) targets=(lock-check fmt-check lint types gen-check test images) ;;
*)
	echo "usage: ./check.sh [fast|full]" >&2
	exit 2
	;;
esac

for target in "${targets[@]}"; do step "$target"; done

if ((${#failed[@]})); then
	echo "check $mode FAILED: ${failed[*]}"
	exit 1
fi
echo "check $mode passed"
