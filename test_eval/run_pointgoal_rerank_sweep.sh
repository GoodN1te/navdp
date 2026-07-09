#!/usr/bin/env bash
set -euo pipefail

NAVDP_ROOT="${NAVDP_ROOT:-/workspace/NavDP}"
cd "${NAVDP_ROOT}"

run_variant() {
    local lambda="$1"
    local margin="$2"
    local beta="${3:-0.0}"

    echo "############################################################"
    echo "Rerank variant start: $(date '+%Y-%m-%d %H:%M:%S')"
    echo "lambda=${lambda}, margin=${margin}, beta=${beta}"
    echo "############################################################"

    RERANK_LAMBDA="${lambda}" \
    RERANK_MARGIN="${margin}" \
    RERANK_BETA="${beta}" \
    bash test_eval/run_pointgoal_rerank_batch.sh
}

run_variant 2.0 0.50 0.0
run_variant 4.0 0.50 0.0

echo "############################################################"
echo "Rerank sweep finished: $(date '+%Y-%m-%d %H:%M:%S')"
echo "############################################################"
