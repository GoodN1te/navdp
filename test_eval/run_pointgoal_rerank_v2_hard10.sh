#!/usr/bin/env bash
set -euo pipefail

PORT="${PORT:-8888}"
EPISODES="${EPISODES:-5}"
NUM_ENVS="${NUM_ENVS:-1}"
SCENE_SCALE="${SCENE_SCALE:-1.0}"
CAMERA_TYPE="${CAMERA_TYPE:-front_high}"
SCENES="${SCENES:-hard_0 hard_1 hard_2 hard_3 hard_4 hard_5 hard_6 hard_7 hard_8 hard_9}"
RESULT_SUFFIX="${RESULT_SUFFIX:-formal_hard10_e${EPISODES}_v2}"
ISAACLAB_SH="${ISAACLAB_SH:-/workspace/IsaacLab/isaaclab.sh}"
NAVDP_ROOT="${NAVDP_ROOT:-/workspace/NavDP}"
PYTHON_BIN="${PYTHON_BIN:-/workspace/IsaacLab/_isaac_sim/python.sh}"

RERANK_LAMBDA="${RERANK_LAMBDA:-2.0}"
RERANK_BETA="${RERANK_BETA:-0.0}"
RERANK_COLLISION_MARGIN="${RERANK_COLLISION_MARGIN:-0.50}"
RERANK_GOAL_WEIGHT="${RERANK_GOAL_WEIGHT:-0.30}"
RERANK_PATH_WEIGHT="${RERANK_PATH_WEIGHT:-0.05}"
RERANK_SMOOTHNESS_WEIGHT="${RERANK_SMOOTHNESS_WEIGHT:-0.05}"
RERANK_SWITCH_MARGIN="${RERANK_SWITCH_MARGIN:-0.02}"
RERANK_SWITCH_MIN_COLLISION_DROP="${RERANK_SWITCH_MIN_COLLISION_DROP:-0.05}"
RERANK_TRIGGER_COLLISION="${RERANK_TRIGGER_COLLISION:-0.10}"
RERANK_MAX_PROGRESS_DROP="${RERANK_MAX_PROGRESS_DROP:-0.35}"

cd "${NAVDP_ROOT}"

run_eval() {
    local scene_name="$1"

    echo "============================================================"
    echo "Start: $(date '+%Y-%m-%d %H:%M:%S')"
    echo "Scene: cluttered_hard/${scene_name}"
    echo "Camera: ${CAMERA_TYPE}"
    echo "Episodes: ${EPISODES}"
    echo "Method: gated_progress_rerank_v2"
    echo "Result suffix: ${RESULT_SUFFIX}"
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
        --rerank_mode gated_progress \
        --rerank_lambda "${RERANK_LAMBDA}" \
        --rerank_beta "${RERANK_BETA}" \
        --rerank_collision_margin "${RERANK_COLLISION_MARGIN}" \
        --rerank_goal_weight "${RERANK_GOAL_WEIGHT}" \
        --rerank_path_weight "${RERANK_PATH_WEIGHT}" \
        --rerank_smoothness_weight "${RERANK_SMOOTHNESS_WEIGHT}" \
        --rerank_switch_margin "${RERANK_SWITCH_MARGIN}" \
        --rerank_switch_min_collision_drop "${RERANK_SWITCH_MIN_COLLISION_DROP}" \
        --rerank_trigger_collision "${RERANK_TRIGGER_COLLISION}" \
        --rerank_max_progress_drop "${RERANK_MAX_PROGRESS_DROP}" \
        --result_suffix "${RESULT_SUFFIX}"

    echo "Done: $(date '+%Y-%m-%d %H:%M:%S')"
}

read -r -a SCENE_ARRAY <<< "${SCENES}"
for scene in "${SCENE_ARRAY[@]}"; do
    run_eval "${scene}"
done

echo "============================================================"
echo "Rerank v2 experiment finished: $(date '+%Y-%m-%d %H:%M:%S')"
echo "Metric summary:"
"${PYTHON_BIN}" test_eval/summarize_pointgoal_metrics.py
