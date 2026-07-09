#!/usr/bin/env bash
set -euo pipefail

PORT="${PORT:-8888}"
EPISODES="${EPISODES:-3}"
NUM_ENVS="${NUM_ENVS:-1}"
SCENE_SCALE="${SCENE_SCALE:-1.0}"
CAMERA_TYPE="${CAMERA_TYPE:-front_high}"
SCENES="${SCENES:-hard_8}"
RESULT_SUFFIX="${RESULT_SUFFIX:-depth_emergency_pilot_e${EPISODES}}"
ISAACLAB_SH="${ISAACLAB_SH:-/workspace/IsaacLab/isaaclab.sh}"
NAVDP_ROOT="${NAVDP_ROOT:-/workspace/NavDP}"
PYTHON_BIN="${PYTHON_BIN:-/workspace/IsaacLab/_isaac_sim/python.sh}"

RERANK_LAMBDA="${RERANK_LAMBDA:-2.0}"
RERANK_BETA="${RERANK_BETA:-0.0}"
RERANK_COLLISION_MARGIN="${RERANK_COLLISION_MARGIN:-0.50}"
RERANK_EMERGENCY_NEAR_THRESHOLD="${RERANK_EMERGENCY_NEAR_THRESHOLD:-0.80}"
RERANK_EMERGENCY_MIN_FRACTION="${RERANK_EMERGENCY_MIN_FRACTION:-0.03}"
RERANK_EMERGENCY_FORWARD_WEIGHT="${RERANK_EMERGENCY_FORWARD_WEIGHT:-2.0}"
RERANK_EMERGENCY_LATERAL_WEIGHT="${RERANK_EMERGENCY_LATERAL_WEIGHT:-0.8}"
RERANK_EMERGENCY_EARLY_HORIZON="${RERANK_EMERGENCY_EARLY_HORIZON:-4}"
RERANK_EMERGENCY_FORWARD_LIMIT="${RERANK_EMERGENCY_FORWARD_LIMIT:-1.20}"
RERANK_EMERGENCY_CENTER_WIDTH="${RERANK_EMERGENCY_CENTER_WIDTH:-0.35}"
RERANK_EMERGENCY_LATERAL_TARGET="${RERANK_EMERGENCY_LATERAL_TARGET:-0.55}"
RERANK_DEBUG="${RERANK_DEBUG:-0}"

cd "${NAVDP_ROOT}"

"${PYTHON_BIN}" -c "import socket; s=socket.create_connection(('127.0.0.1', int('${PORT}')), timeout=2); s.close(); print('navdp server port ${PORT} ok')"

run_eval() {
    local scene_name="$1"

    echo "============================================================"
    echo "Start: $(date '+%Y-%m-%d %H:%M:%S')"
    echo "Scene: cluttered_hard/${scene_name}"
    echo "Camera: ${CAMERA_TYPE}"
    echo "Episodes: ${EPISODES}"
    echo "Method: depth_emergency"
    echo "Result suffix: ${RESULT_SUFFIX}"
    echo "Emergency near threshold: ${RERANK_EMERGENCY_NEAR_THRESHOLD}"
    echo "Emergency forward/lateral weights: ${RERANK_EMERGENCY_FORWARD_WEIGHT}/${RERANK_EMERGENCY_LATERAL_WEIGHT}"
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
        --use_depth_rerank
        --rerank_mode depth_emergency
        --rerank_lambda "${RERANK_LAMBDA}"
        --rerank_beta "${RERANK_BETA}"
        --rerank_collision_margin "${RERANK_COLLISION_MARGIN}"
        --rerank_emergency_near_threshold "${RERANK_EMERGENCY_NEAR_THRESHOLD}"
        --rerank_emergency_min_fraction "${RERANK_EMERGENCY_MIN_FRACTION}"
        --rerank_emergency_forward_weight "${RERANK_EMERGENCY_FORWARD_WEIGHT}"
        --rerank_emergency_lateral_weight "${RERANK_EMERGENCY_LATERAL_WEIGHT}"
        --rerank_emergency_early_horizon "${RERANK_EMERGENCY_EARLY_HORIZON}"
        --rerank_emergency_forward_limit "${RERANK_EMERGENCY_FORWARD_LIMIT}"
        --rerank_emergency_center_width "${RERANK_EMERGENCY_CENTER_WIDTH}"
        --rerank_emergency_lateral_target "${RERANK_EMERGENCY_LATERAL_TARGET}"
        --result_suffix "${RESULT_SUFFIX}"
        --expected_scene_name "${scene_name}"
        --expected_scene_dir_leaf cluttered_hard
    )

    if [[ "${RERANK_DEBUG}" == "1" ]]; then
        cmd+=(--rerank_debug)
    fi

    printf 'Command:'
    printf ' %q' "${cmd[@]}"
    printf '\n'
    "${cmd[@]}"
    echo "Done: $(date '+%Y-%m-%d %H:%M:%S')"
}

read -r -a SCENE_ARRAY <<< "${SCENES}"
for scene in "${SCENE_ARRAY[@]}"; do
    run_eval "${scene}"
done

echo "============================================================"
echo "Depth-emergency pilot finished: $(date '+%Y-%m-%d %H:%M:%S')"
echo "Metric summary:"
"${PYTHON_BIN}" test_eval/summarize_pointgoal_metrics.py --valid-only
