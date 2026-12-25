#!/usr/bin/env bash
# Regression runs for the preliminar-c portal. No argument = full suite.
#
# Every file is independent: it prints "TOTAL n FAILURES m" and exits non-zero
# on failure. The previous vision's suite lives, intact and non-gating, in
# tests/legacy-preliminar-b/ — it asserted the superseded pages and is kept for
# recovery reference (tag preliminar-B.21), not for the current contract.
set -uo pipefail
cd "$(dirname "$0")/.." || exit 1

accept_tmp=$(mktemp "${TMPDIR:-/tmp}/arqux-aceptacion.XXXXXX.csv")
if [ -f tests/aceptacion.csv ]; then cp -p tests/aceptacion.csv "$accept_tmp"; fi
trap 'rm -f "$accept_tmp"' EXIT INT TERM
export ARQUX_ACEPTACION_CSV="$accept_tmp"

fail=0
run() { for t in "$@"; do printf '%-18s ' "$t"; python3 "tests/$t.py" || fail=1; done; }

case "${1:-full}" in
  kit)    run t30_portal_kit t31_acceptance t32_alignment t33_discurso validar_discurso t34_bateria t35_ediciones t36_analytics kit_verifier ;;     # ~90s  contract + acceptance walkthrough
  legacy) for f in tests/legacy-preliminar-b/t*.py; do printf '%-18s ' "$(basename "$f" .py)"; python3 "$f" || true; done ;;
  full)   run t30_portal_kit t31_acceptance t32_alignment t33_discurso validar_discurso t34_bateria t35_ediciones t36_analytics kit_verifier ;;     # ~90s  pre-push gate (default)
  *) cat <<'EOF'
usage: ./tests/run.sh [group]

  kit      t30                    ~4s    current contract (default in full)
  legacy   tests/legacy-*         ~108s  superseded vision, non-gating, for reference
  full     t30                    ~4s    pre-push gate (default)

Requires: python3 -m http.server 8137 in the portal root.
EOF
    exit 0 ;;
esac

exit "$fail"
