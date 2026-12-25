#!/usr/bin/env bash
# The short gate. Run it before every commit that touches the engine, the library, or a house.
#
# Usage: scripts/verify.sh [--full|--fast] [--baseline-dir DIR]
#   (default)       short tests (no `slow`, no `starter`; `catlin` only when houses/catlin
#                   changed), catlin's strict check, ruff, UI typecheck and geometry tests.
#                   The tests target two minutes.
#   --fast          alias for the default short gate.
#   --full          every test, both house check suites, builds, benchmark, Pyodide smoke,
#                   and UI build.
#                   Run manually and before a release.
#   --baseline-dir  with --full, diff house model.json files against DIR.
set -euo pipefail
cd "$(dirname "$0")/.."

HAUS=.venv/bin/haus
PY=.venv/bin/python

FAST=1
MODE_EXPLICIT=0
BASELINE_DIR=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --fast|--full)
      if [[ "$MODE_EXPLICIT" == "1" ]]; then
        echo "--fast and --full cannot be combined" >&2
        exit 2
      fi
      MODE_EXPLICIT=1
      [[ "$1" == "--fast" ]] && FAST=1 || FAST=0
      shift
      ;;
    --baseline-dir)
      [[ $# -ge 2 ]] || { echo "--baseline-dir requires a directory" >&2; exit 2; }
      BASELINE_DIR="$2"
      shift 2
      ;;
    *) echo "unknown argument: $1" >&2; exit 2 ;;
  esac
done

if [[ "$FAST" == "1" && -n "$BASELINE_DIR" ]]; then
  echo "--baseline-dir requires --full" >&2
  exit 2
fi

# First because it takes a second: a lint failure should not wait behind the tests.
echo "== ruff =="
.venv/bin/ruff check packages/engine/src

echo "== engine tests =="
# Flags come from [tool.pytest.ini_options] in the root pyproject (-n 6 --dist loadfile).
#
# Plain pytest is the default tier: it leaves out `slow` and `starter`, which run only here
# under --full and before a release (→ tests/_suite_selection.py). The `catlin` tier joins
# when houses/catlin differs from the merge base with main (on main: with origin/main),
# committed or not.
catlin_changed() {
  local base trunk=main
  [[ "$(git rev-parse HEAD)" == "$(git rev-parse -q --verify main)" ]] && trunk=origin/main
  base="$(git merge-base HEAD "$trunk" 2>/dev/null || git rev-parse HEAD)"
  [[ -n "$(git diff --name-only "$base" -- houses/catlin
           git ls-files --others --exclude-standard -- houses/catlin)" ]]
}
if [[ "$FAST" == "1" ]]; then
  if catlin_changed; then
    $PY -m pytest packages/engine/tests --catlin
  else
    $PY -m pytest packages/engine/tests
  fi
else
  $PY -m pytest packages/engine/tests --all-tests
fi

if [[ "$FAST" == "0" ]]; then
  echo "== starter house checks-as-tests =="
  # pytest_plugin.py is also registered as the `typehaus_checks` pytest11 entry point
  # (pyproject.toml), so passing it as a file argument too double-loads it — under pytest
  # 9.x that raises "duplicate parametrization of 'registered_check'" instead of the older,
  # silently-tolerant behavior. -p no:typehaus_checks disables the auto-load so only the
  # explicit file collection runs.
  TYPEHAUS_HOUSE=houses/starter $PY -m pytest -p no:typehaus_checks \
    -n0 packages/engine/src/typehaus/checks/pytest_plugin.py
fi

if [[ "$FAST" == "1" ]]; then
  echo "== catlin strict house check =="
  CATLIN_CHECK="$(mktemp -t catlin-check)"
  $HAUS check houses/catlin --json --exit-on none > "$CATLIN_CHECK"
  $PY - "$CATLIN_CHECK" <<'PYEOF'
import json, sys

payload = json.load(open(sys.argv[1]))
failures = {
    (f["check_id"], tuple(sorted(f["element_tags"] or ())))
    for f in payload["findings"] if f["result"] == "fail"
}
if failures:
    sys.exit(f"catlin FAILs: {sorted(failures)}")
print(f"{payload['pass']} pass, {payload['fail']} fail, "
      f"{payload['unknown']} not evaluable, "
      f"{payload['not_applicable']} not applicable")
PYEOF
  rm -f "$CATLIN_CHECK"
else
  echo "== catlin house checks-as-tests =="
  TYPEHAUS_HOUSE=houses/catlin \
    $PY -m pytest -p no:typehaus_checks \
    packages/engine/src/typehaus/checks/pytest_plugin.py
fi

# mypy is deliberately NOT a stage here, for the same reason it is not a CI gate: it reports
# 2781 errors under --strict and 1119 even heavily relaxed, and this script is `set -e`, so
# a blocking mypy meant stages 5-10 — every build, `haus check houses/catlin`, the full IFC
# build and the UI — were never reached by the script documented as the full gate. Losing
# ten real stages to keep a red one was the wrong trade. Run `.venv/bin/mypy
# packages/engine/src` by hand while working through it.

if [[ "$FAST" == "1" ]]; then
  echo "== ui: typecheck and geometry tests =="
  (cd ui && npm run typecheck && npm test)
  echo "== verify.sh: standard gates passed =="
  exit 0
fi

echo "== build: starter (json) =="
$HAUS build houses/starter --only json
if [[ -n "$BASELINE_DIR" ]]; then
  diff "$BASELINE_DIR/starter-model.json" houses/starter/out/model.json \
    && echo "starter model.json: byte-identical" \
    || echo "starter model.json: DIFFERS (verify this is an intended phase, e.g. Phase 5)"
fi

echo "== build: catlin (json) =="
$HAUS build houses/catlin --only json
if [[ -n "$BASELINE_DIR" ]]; then
  diff "$BASELINE_DIR/catlin-model.json" houses/catlin/out/model.json \
    && echo "catlin model.json: byte-identical" \
    || echo "catlin model.json: DIFFERS (verify this is an intended phase, e.g. Phase 5)"
fi

echo "== haus check: catlin =="
# Keep the check gate strict: every FAIL stops the build. `--exit-on none` lets the JSON
# assertion report all failures together instead of stopping at the first one.
#
# It spent 2026-08-23 on the looser `--exit-on error` while three `structural.deck_beam_span`
# advisories stood against BM-SG-BLW/BLC/BLE, and is back to the strict gate now that they
# are fixed rather than accepted — the beams are three-ply KDAT 2x12 and clear IRC Table
# R507.5(1) at the 10' joist-span row.
CATLIN_CHECK="$(mktemp -t catlin-check)"
$HAUS check houses/catlin --json --exit-on none > "$CATLIN_CHECK"
$PY - "$CATLIN_CHECK" <<'PYEOF'
import json, sys

payload = json.load(open(sys.argv[1]))
failures = {
    (f["check_id"], tuple(sorted(f["element_tags"] or ())))
    for f in payload["findings"] if f["result"] == "fail"
}
if failures:
    sys.exit(f"catlin FAILs: {sorted(failures)}")
print(f"{payload['pass']} pass, {payload['fail']} fail, "
      f"{payload['unknown']} not evaluable, "
      f"{payload['not_applicable']} not applicable")
PYEOF
rm -f "$CATLIN_CHECK"

# `build` emits model.json + model.ifc + the vocabulary manifest, and nothing else: GLB
# comes from `haus render`, the permit PDFs from `haus print`. The label here claimed all
# three for a long time.
echo "== full build: catlin (model.json + IFC) =="
$HAUS build houses/catlin --timing

# That test also runs inside the xdist suite above, where it reports overruns without gating:
# other workers distort wall-clock results. Run it once more without xdist so the local budget
# is measured after the suite's parallel load is gone.
echo "== rebuild budget: catlin (serial) =="
$PY -m pytest -n0 packages/engine/tests/test_resolve_perf_guard.py::test_rebuild_stays_inside_its_order_of_magnitude -q

# The published app runs the engine under Pyodide (Shapely 2.0.2 / GEOS 3.12.1), not .venv's
# 2.1 / 3.13. CI's pyodide-geos job runs this only on PRs and releases, never on a push to main.
echo "== pyodide smoke: starter, catlin =="
if [[ ! -d scripts/pyodide/node_modules/pyodide ]]; then
  echo "pinned Pyodide missing: run 'npm ci' in scripts/pyodide" >&2
  exit 1
fi
(cd scripts/pyodide && node smoke.mjs houses/starter && node smoke.mjs houses/catlin)

echo "== ui: typecheck, test, build =="
(cd ui && npm run typecheck && npm test && npm run build)

echo "== verify.sh: all gates passed =="
