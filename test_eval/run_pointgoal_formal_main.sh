#!/usr/bin/env bash
set -euo pipefail

PORT="${PORT:-8888}"
EPISODES="${EPISODES:-5}"
NUM_ENVS="${NUM_ENVS:-1}"
SCENE_SCALE="${SCENE_SCALE:-1.0}"
CAMERA_TYPE="${CAMERA_TYPE:-front_high}"
RESULT_SUFFIX="${RESULT_SUFFIX:-formal_hard10_e${EPISODES}}"
ISAACLAB_SH="${ISAACLAB_SH:-/workspace/IsaacLab/isaaclab.sh}"
NAVDP_ROOT="${NAVDP_ROOT:-/workspace/NavDP}"
PYTHON_BIN="${PYTHON_BIN:-/workspace/IsaacLab/_isaac_sim/python.sh}"

cd "${NAVDP_ROOT}"

run_eval() {
    local scene_name="$1"
    local method="$2"

    echo "============================================================"
    echo "Start: $(date '+%Y-%m-%d %H:%M:%S')"
    echo "Scene: cluttered_hard/${scene_name}"
    echo "Camera: ${CAMERA_TYPE}"
    echo "Episodes: ${EPISODES}"
    echo "Method: ${method}"
    echo "Result suffix: ${RESULT_SUFFIX}"
    echo "============================================================"

    local cmd=(
        "${ISAACLAB_SH}" -p eval_pointgoal_wheeled.py
        --port "${PORT}"
        --scene_dir "${NAVDP_ROOT}/assets/scenes/cluttered_hard"
        --scene_name "${scene_name}"
        --scene_scale "${SCENE_SCALE}"
        --num_episodes "${EPISODES}"
        --num_envs "${NUM_ENVS}"
        --camera_type "${CAMERA_TYPE}"
        --result_suffix "${RESULT_SUFFIX}"
    )

    if [[ "${method}" == "depth_rerank" ]]; then
        cmd+=(
            --use_depth_rerank
            --rerank_lambda 2.0
            --rerank_beta 0.0
            --rerank_collision_margin 0.50
        )
    fi

    "${cmd[@]}"
    echo "Done: $(date '+%Y-%m-%d %H:%M:%S')"
}

for scene in hard_0 hard_1 hard_2 hard_3 hard_4 hard_5 hard_6 hard_7 hard_8 hard_9; do
    run_eval "${scene}" baseline
    run_eval "${scene}" depth_rerank
done

echo "============================================================"
echo "Formal main experiment finished: $(date '+%Y-%m-%d %H:%M:%S')"
echo "Metric summary:"
"${PYTHON_BIN}" test_eval/summarize_pointgoal_metrics.py
