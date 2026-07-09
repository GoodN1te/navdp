#!/usr/bin/env bash
set -euo pipefail

PORT="${PORT:-8888}"
EPISODES="${EPISODES:-5}"
NUM_ENVS="${NUM_ENVS:-1}"
SCENE_SCALE="${SCENE_SCALE:-1.0}"
CAMERA_TYPE="${CAMERA_TYPE:-front_high}"
SCENES="${SCENES:-hard_2 hard_5 hard_8 hard_9}"
RESULT_SUFFIX="${RESULT_SUFFIX:-v15_safety_e${EPISODES}}"
ISAACLAB_SH="${ISAACLAB_SH:-/workspace/IsaacLab/isaaclab.sh}"
NAVDP_ROOT="${NAVDP_ROOT:-/workspace/NavDP}"
PYTHON_BIN="${PYTHON_BIN:-/workspace/IsaacLab/_isaac_sim/python.sh}"

RERANK_LAMBDA="${RERANK_LAMBDA:-2.0}"
RERANK_BETA="${RERANK_BETA:-0.0}"
RERANK_COLLISION_MARGIN="${RERANK_COLLISION_MARGIN:-0.50}"
RERANK_SAFETY_COLLISION_THRESHOLD="${RERANK_SAFETY_COLLISION_THRESHOLD:-0.20}"
RERANK_SAFETY_UNKNOWN_THRESHOLD="${RERANK_SAFETY_UNKNOWN_THRESHOLD:-1.0}"
RERANK_SAFETY_FALLBACK_CRITIC_WEIGHT="${RERANK_SAFETY_FALLBACK_CRITIC_WEIGHT:-0.05}"

cd "${NAVDP_ROOT}"

run_eval() {
    local scene_name="$1"

    echo "============================================================"
    echo "Start: $(date '+%Y-%m-%d %H:%M:%S')"
    echo "Scene: cluttered_hard/${scene_name}"
    echo "Camera: ${CAMERA_TYPE}"
    echo "Episodes: ${EPISODES}"
    echo "Method: safety_filter_rerank_v1.5"
    echo "Result suffix: ${RESULT_SUFFIX}"
    echo "Safety collision threshold: ${RERANK_SAFETY_COLLISION_THRESHOLD}"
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
        --rerank_mode safety_filter \
        --rerank_lambda "${RERANK_LAMBDA}" \
        --rerank_beta "${RERANK_BETA}" \
        --rerank_collision_margin "${RERANK_COLLISION_MARGIN}" \
        --rerank_safety_collision_threshold "${RERANK_SAFETY_COLLISION_THRESHOLD}" \
        --rerank_safety_unknown_threshold "${RERANK_SAFETY_UNKNOWN_THRESHOLD}" \
        --rerank_safety_fallback_critic_weight "${RERANK_SAFETY_FALLBACK_CRITIC_WEIGHT}" \
        --result_suffix "${RESULT_SUFFIX}"

    echo "Done: $(date '+%Y-%m-%d %H:%M:%S')"
}

read -r -a SCENE_ARRAY <<< "${SCENES}"
for scene in "${SCENE_ARRAY[@]}"; do
    run_eval "${scene}"
done

echo "============================================================"
echo "Rerank V1.5 safety-filter experiment finished: $(date '+%Y-%m-%d %H:%M:%S')"
echo "Metric summary:"
"${PYTHON_BIN}" test_eval/summarize_pointgoal_metrics.py
