#!/usr/bin/env bash
set -euo pipefail

PORT="${PORT:-8888}"
EPISODES="${EPISODES:-3}"
NUM_ENVS="${NUM_ENVS:-1}"
SCENE_SCALE="${SCENE_SCALE:-1.0}"
CAMERA_TYPE="${CAMERA_TYPE:-front_high}"
RERANK_LAMBDA="${RERANK_LAMBDA:-1.0}"
RERANK_BETA="${RERANK_BETA:-0.0}"
RERANK_MARGIN="${RERANK_MARGIN:-0.35}"
RERANK_DEPTH_STRIDE="${RERANK_DEPTH_STRIDE:-6}"
RERANK_MAX_POINTS="${RERANK_MAX_POINTS:-4096}"
ISAACLAB_SH="${ISAACLAB_SH:-/workspace/IsaacLab/isaaclab.sh}"
NAVDP_ROOT="${NAVDP_ROOT:-/workspace/NavDP}"
PYTHON_BIN="${PYTHON_BIN:-/workspace/IsaacLab/_isaac_sim/python.sh}"

cd "${NAVDP_ROOT}"

run_eval() {
    local scene_dir="$1"
    local scene_name="$2"

    echo "============================================================"
    echo "Start: $(date '+%Y-%m-%d %H:%M:%S')"
    echo "Scene dir: ${scene_dir}"
    echo "Scene name: ${scene_name}"
    echo "Camera: ${CAMERA_TYPE}"
    echo "Episodes: ${EPISODES}"
    echo "Rerank lambda: ${RERANK_LAMBDA}"
    echo "Rerank beta: ${RERANK_BETA}"
    echo "Rerank margin: ${RERANK_MARGIN}"
    echo "============================================================"

    "${ISAACLAB_SH}" -p eval_pointgoal_wheeled.py \
        --port "${PORT}" \
        --scene_dir "${scene_dir}" \
        --scene_name "${scene_name}" \
        --scene_scale "${SCENE_SCALE}" \
        --num_episodes "${EPISODES}" \
        --num_envs "${NUM_ENVS}" \
        --camera_type "${CAMERA_TYPE}" \
        --use_depth_rerank \
        --rerank_lambda "${RERANK_LAMBDA}" \
        --rerank_beta "${RERANK_BETA}" \
        --rerank_collision_margin "${RERANK_MARGIN}" \
        --rerank_depth_stride "${RERANK_DEPTH_STRIDE}" \
        --rerank_max_obstacle_points "${RERANK_MAX_POINTS}"

    echo "Done: $(date '+%Y-%m-%d %H:%M:%S')"
}

run_eval "${NAVDP_ROOT}/assets/scenes/cluttered_easy" easy_7
run_eval "${NAVDP_ROOT}/assets/scenes/cluttered_hard" hard_2
run_eval "${NAVDP_ROOT}/assets/scenes/cluttered_hard" hard_6

echo "============================================================"
echo "Rerank batch finished: $(date '+%Y-%m-%d %H:%M:%S')"
echo "Metric summary:"
"${PYTHON_BIN}" test_eval/summarize_pointgoal_metrics.py
