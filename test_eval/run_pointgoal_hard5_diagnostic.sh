#!/usr/bin/env bash
set -euo pipefail

PORT="${PORT:-8888}"
EPISODES="${EPISODES:-5}"
NUM_ENVS="${NUM_ENVS:-1}"
SCENE_SCALE="${SCENE_SCALE:-1.0}"
CAMERA_TYPE="${CAMERA_TYPE:-front_high}"
RESULT_SUFFIX="${RESULT_SUFFIX:-diagnostic_hard5}"
ISAACLAB_SH="${ISAACLAB_SH:-/workspace/IsaacLab/isaaclab.sh}"
NAVDP_ROOT="${NAVDP_ROOT:-/workspace/NavDP}"
PYTHON_BIN="${PYTHON_BIN:-/workspace/IsaacLab/_isaac_sim/python.sh}"

cd "${NAVDP_ROOT}"

run_eval() {
    local method="$1"

    echo "============================================================"
    echo "Start: $(date '+%Y-%m-%d %H:%M:%S')"
    echo "Scene: cluttered_hard/hard_5"
    echo "Camera: ${CAMERA_TYPE}"
    echo "Episodes: ${EPISODES}"
    echo "Method: ${method}"
    echo "Result suffix: ${RESULT_SUFFIX}"
    echo "============================================================"

    local cmd=(
        "${ISAACLAB_SH}" -p eval_pointgoal_wheeled.py
        --port "${PORT}"
        --scene_dir "${NAVDP_ROOT}/assets/scenes/cluttered_hard"
        --scene_name hard_5
        --scene_scale "${SCENE_SCALE}"
        --num_episodes "${EPISODES}"
        --num_envs "${NUM_ENVS}"
        --camera_type "${CAMERA_TYPE}"
        --result_suffix "${RESULT_SUFFIX}"
        --expected_scene_name hard_5
        --expected_scene_dir_leaf cluttered_hard
    )

    if [[ "${method}" == "v1_depth_rerank" ]]; then
        cmd+=(
            --use_depth_rerank
            --rerank_lambda 2.0
            --rerank_beta 0.0
            --rerank_collision_margin 0.50
        )
    fi

    printf 'Command:'
    printf ' %q' "${cmd[@]}"
    printf '\n'
    "${cmd[@]}"
    echo "Done: $(date '+%Y-%m-%d %H:%M:%S')"
}

run_eval baseline
run_eval v1_depth_rerank

echo "============================================================"
echo "Hard5 diagnostic experiment finished: $(date '+%Y-%m-%d %H:%M:%S')"
echo "Metric summary:"
"${PYTHON_BIN}" test_eval/summarize_pointgoal_metrics.py --valid-only
