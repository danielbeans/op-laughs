#!/usr/bin/env bash
# Deterministic quality gate. Every step is a make target, so each can be rerun alone.
#
#   ./check.sh        same as ./check.sh fast
#   ./check.sh fast   format, lint, types, generated files, tests without services
#                     (budget: < 25s, no Docker; the omp stop-hook gate runs it)
#   ./check.sh full   fast + lockfile, all tests with coverage floor, frontend build,
#                     production image (needs Docker)
#
# Steps run in parallel once dependencies are installed. Every step runs even if another fails,
# so one run shows every problem.
set -uo pipefail
cd "$(dirname "$0")"

mode="${1:-fast}"
failed=()
pids=()
logs="$(mktemp -d)"
trap 'rm -rf "$logs"' EXIT

step() {
	local target="$1" out start=$SECONDS
	if out="$(make --no-print-directory "$target" 2>&1)"; then
		printf 'ok    %-12s %3ss\n' "$target" "$((SECONDS - start))"
	else
		printf 'FAIL  %-12s %3ss\n%s\n\n' "$target" "$((SECONDS - start))" "$out"
		return 1
	fi
}

case "$mode" in
fast) targets=(fmt-check lint types gen-check test-fast) ;;
full) targets=(lock-check fmt-check lint types gen-check test build-web images) ;;
*)
	echo "usage: ./check.sh [fast|full]" >&2
	exit 2
	;;
esac

step setup || exit 1
for target in "${targets[@]}"; do
	step "$target" >"$logs/$target" &
	pids+=("$!")
done
for i in "${!targets[@]}"; do
	wait "${pids[i]}" || failed+=("${targets[i]}")
	cat "$logs/${targets[i]}"
done

if ((${#failed[@]})); then
	echo "check $mode FAILED: ${failed[*]}"
	exit 1
fi
echo "check $mode passed"
