#!/usr/bin/env bash
set -euo pipefail

PORT="${PORT:-8888}"
EPISODES="${EPISODES:-5}"
NUM_ENVS="${NUM_ENVS:-1}"
SCENE_SCALE="${SCENE_SCALE:-1.0}"
CAMERA_TYPE="${CAMERA_TYPE:-front_high}"
SCENES="${SCENES:-hard_2 hard_8 hard_9}"
METHODS="${METHODS:-v1_depth_rerank v1e_control}"
RESULT_SUFFIX="${RESULT_SUFFIX:-candidate_diag_e${EPISODES}}"
ISAACLAB_SH="${ISAACLAB_SH:-/workspace/IsaacLab/isaaclab.sh}"
NAVDP_ROOT="${NAVDP_ROOT:-/workspace/NavDP}"
PYTHON_BIN="${PYTHON_BIN:-/workspace/IsaacLab/_isaac_sim/python.sh}"
SKIP_COMPLETED="${SKIP_COMPLETED:-1}"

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

cd "${NAVDP_ROOT}"

"${PYTHON_BIN}" -c "import socket; s=socket.create_connection(('127.0.0.1', int('${PORT}')), timeout=2); s.close(); print('navdp server port ${PORT} ok')"

method_suffix() {
    local method="$1"
    printf '%s_%s' "${RESULT_SUFFIX}" "${method}"
}

result_dir_for() {
    local scene_name="$1"
    local method="$2"
    local suffix
    suffix="$(method_suffix "${method}")"
    local prefix="pointgoal_${CAMERA_TYPE}_cluttered_hard_${scene_name}"

    if [[ "${method}" == "v1_depth_rerank" ]]; then
        printf '%s/custom/output0.2step/%s_depth_rerank_l%.2f_b%.2f_m%.2f_%s' \
            "${NAVDP_ROOT}" "${prefix}" "${RERANK_LAMBDA}" "${RERANK_BETA}" "${RERANK_COLLISION_MARGIN}" "${suffix}"
    elif [[ "${method}" == "v1e_control" ]]; then
        printf '%s/custom/output0.2step/%s_depth_rerank_l%.2f_b%.2f_m%.2f_depth_emergency_n%.2f_fw%.2f_lw%.2f_emergency_control_v%.2f_w%.2f_%s' \
            "${NAVDP_ROOT}" "${prefix}" "${RERANK_LAMBDA}" "${RERANK_BETA}" "${RERANK_COLLISION_MARGIN}" \
            "${RERANK_EMERGENCY_NEAR_THRESHOLD}" "${RERANK_EMERGENCY_FORWARD_WEIGHT}" "${RERANK_EMERGENCY_LATERAL_WEIGHT}" \
            "${EMERGENCY_CONTROL_LINEAR}" "${EMERGENCY_CONTROL_ANGULAR}" "${suffix}"
    else
        echo "Unknown method for candidate diagnostics: ${method}" >&2
        return 1
    fi
}

completed_rows() {
    local metric_path="$1"
    if [[ ! -f "${metric_path}" ]]; then
        echo 0
        return
    fi
    "${PYTHON_BIN}" -c "import csv, sys; print(max(sum(1 for _ in csv.DictReader(open(sys.argv[1]))), 0))" "${metric_path}"
}

run_eval() {
    local scene_name="$1"
    local method="$2"
    local suffix
    suffix="$(method_suffix "${method}")"
    local result_dir
    result_dir="$(result_dir_for "${scene_name}" "${method}")"
    local metric_path="${result_dir}/metric.csv"
    local rows
    rows="$(completed_rows "${metric_path}")"

    if [[ "${SKIP_COMPLETED}" == "1" && "${rows}" -ge "${EPISODES}" ]]; then
        echo "============================================================"
        echo "Skip completed: ${method} cluttered_hard/${scene_name}, rows=${rows}, dir=${result_dir}"
        echo "============================================================"
        return
    fi

    echo "============================================================"
    echo "Start: $(date '+%Y-%m-%d %H:%M:%S')"
    echo "Scene: cluttered_hard/${scene_name}"
    echo "Camera: ${CAMERA_TYPE}"
    echo "Episodes: ${EPISODES}"
    echo "Method: ${method}"
    echo "Result suffix: ${suffix}"
    echo "Expected dir: ${result_dir}"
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
        --result_suffix "${suffix}"
        --expected_scene_name "${scene_name}"
        --expected_scene_dir_leaf cluttered_hard
        --use_depth_rerank
        --rerank_lambda "${RERANK_LAMBDA}"
        --rerank_beta "${RERANK_BETA}"
        --rerank_collision_margin "${RERANK_COLLISION_MARGIN}"
    )

    if [[ "${method}" == "v1e_control" ]]; then
        cmd+=(
            --rerank_mode depth_emergency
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
        )
    fi

    printf 'Command:'
    printf ' %q' "${cmd[@]}"
    printf '\n'
    "${cmd[@]}"
    echo "Done: $(date '+%Y-%m-%d %H:%M:%S')"
}

read -r -a METHOD_ARRAY <<< "${METHODS}"
read -r -a SCENE_ARRAY <<< "${SCENES}"

for scene in "${SCENE_ARRAY[@]}"; do
    for method in "${METHOD_ARRAY[@]}"; do
        run_eval "${scene}" "${method}"
    done
done

echo "============================================================"
echo "Candidate diagnostics finished: $(date '+%Y-%m-%d %H:%M:%S')"
"${PYTHON_BIN}" test_eval/analyze_candidate_set_diagnostics.py \
    --suffix "${RESULT_SUFFIX}" \
    --output "test_md/candidate_set_diagnostics_${RESULT_SUFFIX}.md" \
    --figure "test_md/figures/candidate_set_diagnostics_${RESULT_SUFFIX}.svg"
