#!/usr/bin/env bash
set -euo pipefail

PORT="${PORT:-8888}"
EPISODES="${EPISODES:-3}"
NUM_ENVS="${NUM_ENVS:-1}"
SCENE_SCALE="${SCENE_SCALE:-1.0}"
CAMERA_TYPE="${CAMERA_TYPE:-front_high}"
ISAACLAB_SH="${ISAACLAB_SH:-/workspace/IsaacLab/isaaclab.sh}"
NAVDP_ROOT="${NAVDP_ROOT:-/workspace/NavDP}"
PYTHON_BIN="${PYTHON_BIN:-/workspace/IsaacLab/_isaac_sim/python.sh}"

cd "${NAVDP_ROOT}"

run_eval() {
    local scene_name="$1"

    echo "============================================================"
    echo "Start: $(date '+%Y-%m-%d %H:%M:%S')"
    echo "Scene: cluttered_hard/${scene_name}"
    echo "Camera: ${CAMERA_TYPE}"
    echo "Episodes: ${EPISODES}"
    echo "Method: depth_rerank, lambda=2.0, margin=0.50"
    echo "============================================================"

    "${ISAACLAB_SH}" -p eval_pointgoal_wheeled.py \
        --port "${PORT}" \
        --scene_dir "${NAVDP_ROOT}/assets/scenes/cluttered_hard" \
        --scene_name "${scene_name}" \
        --scene_scale "${SCENE_SCALE}" \
        --num_episodes "${EPISODES}" \
        --num_envs "${NUM_ENVS}" \
        --camera_type "${CAMERA_TYPE}" \
        --use_depth_rerank \
        --rerank_lambda 2.0 \
        --rerank_beta 0.0 \
        --rerank_collision_margin 0.50

    echo "Done: $(date '+%Y-%m-%d %H:%M:%S')"
}

run_eval hard_0
run_eval hard_1

echo "============================================================"
echo "Best-rerank extra batch finished: $(date '+%Y-%m-%d %H:%M:%S')"
echo "Metric summary:"
"${PYTHON_BIN}" test_eval/summarize_pointgoal_metrics.py
