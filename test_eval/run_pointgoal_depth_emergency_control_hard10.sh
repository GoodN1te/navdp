#!/usr/bin/env bash
set -euo pipefail

PORT="${PORT:-8888}"
EPISODES="${EPISODES:-5}"
NUM_ENVS="${NUM_ENVS:-1}"
SCENE_SCALE="${SCENE_SCALE:-1.0}"
CAMERA_TYPE="${CAMERA_TYPE:-front_high}"
SCENES="${SCENES:-hard_0 hard_1 hard_2 hard_3 hard_4 hard_5 hard_6 hard_7 hard_8 hard_9}"
RESULT_SUFFIX="${RESULT_SUFFIX:-formal_hard10_e${EPISODES}_v1e_control}"
ISAACLAB_SH="${ISAACLAB_SH:-/workspace/IsaacLab/isaaclab.sh}"
NAVDP_ROOT="${NAVDP_ROOT:-/workspace/NavDP}"
PYTHON_BIN="${PYTHON_BIN:-/workspace/IsaacLab/_isaac_sim/python.sh}"

RERANK_LAMBDA="${RERANK_LAMBDA:-2.0}"
RERANK_BETA="${RERANK_BETA:-0.0}"
RERANK_COLLISION_MARGIN="${RERANK_COLLISION_MARGIN:-0.50}"
RERANK_EMERGENCY_NEAR_THRESHOLD="${RERANK_EMERGENCY_NEAR_THRESHOLD:-0.80}"
RERANK_EMERGENCY_MIN_FRACTION="${RERANK_EMERGENCY_MIN_FRACTION:-0.03}"
RERANK_EMERGENCY_FORWARD_WEIGHT="${RERANK_EMERGENCY_FORWARD_WEIGHT:-8.0}"
RERANK_EMERGENCY_LATERAL_WEIGHT="${RERANK_EMERGENCY_LATERAL_WEIGHT:-2.0}"

EMERGENCY_CONTROL_NEAR_FRACTION="${EMERGENCY_CONTROL_NEAR_FRACTION:-0.10}"
EMERGENCY_CONTROL_MIN_DEPTH="${EMERGENCY_CONTROL_MIN_DEPTH:-0.45}"
EMERGENCY_CONTROL_LINEAR="${EMERGENCY_CONTROL_LINEAR:--0.15}"
EMERGENCY_CONTROL_ANGULAR="${EMERGENCY_CONTROL_ANGULAR:-0.80}"
EMERGENCY_CONTROL_HOLD_STEPS="${EMERGENCY_CONTROL_HOLD_STEPS:-12}"
EMERGENCY_CONTROL_TURN_SIGN="${EMERGENCY_CONTROL_TURN_SIGN:-1.0}"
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
    echo "Method: V1-E-Control"
    echo "Result suffix: ${RESULT_SUFFIX}"
    echo "Emergency control v/w/hold: ${EMERGENCY_CONTROL_LINEAR}/${EMERGENCY_CONTROL_ANGULAR}/${EMERGENCY_CONTROL_HOLD_STEPS}"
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
        --emergency_control
        --emergency_control_near_fraction "${EMERGENCY_CONTROL_NEAR_FRACTION}"
        --emergency_control_min_depth "${EMERGENCY_CONTROL_MIN_DEPTH}"
        --emergency_control_linear "${EMERGENCY_CONTROL_LINEAR}"
        --emergency_control_angular "${EMERGENCY_CONTROL_ANGULAR}"
        --emergency_control_hold_steps "${EMERGENCY_CONTROL_HOLD_STEPS}"
        --emergency_control_turn_sign "${EMERGENCY_CONTROL_TURN_SIGN}"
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
echo "V1-E-Control hard10 experiment finished: $(date '+%Y-%m-%d %H:%M:%S')"
echo "Metric summary:"
"${PYTHON_BIN}" test_eval/summarize_pointgoal_metrics.py --valid-only
