#!/bin/bash
# Runs every test, in parallel groups. Usage: tests/run.sh
cd "$(dirname "$0")/.." || exit 1
T=$(mktemp -d); PY="$PWD/.venv/bin/python"; export PYTHONPATH="$PWD" PYTHONDONTWRITEBYTECODE=1
flow=$(sed -n '/^class FlowTest/,/^class RulesTest/p' tests/test_tool.py | grep -oE "def test_[a-z_]+" | sed 's/def //')
cd tests || exit 1
("$PY" -m unittest test_tool.RulesTest >"$T/rules" 2>&1; echo "exit $?" >>"$T/rules") &
for g in 0 1 2 3; do
  i=0; l=""; for t in $flow; do [ $((i % 4)) = $g ] && l="$l test_tool.FlowTest.$t"; i=$((i + 1)); done
  ("$PY" -m unittest $l >"$T/flow$g" 2>&1; echo "exit $?" >>"$T/flow$g") &
done
wait
cat "$T"/*
[ "$(cat "$T"/* | grep -c '^exit 0$')" = 5 ] && echo "ALL TESTS PASSED" || { echo "TESTS FAILED"; exit 1; }
