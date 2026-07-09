#!/usr/bin/env bash
set -euo pipefail

PORT="${PORT:-8888}"
EPISODES="${EPISODES:-5}"
NUM_ENVS="${NUM_ENVS:-1}"
SCENE_SCALE="${SCENE_SCALE:-1.0}"
CAMERA_TYPE="${CAMERA_TYPE:-front_high}"
SCENES="${SCENES:-hard_2 hard_8 hard_9}"
RESULT_SUFFIX="${RESULT_SUFFIX:-review_sensitivity_e${EPISODES}}"
ISAACLAB_SH="${ISAACLAB_SH:-/workspace/IsaacLab/isaaclab.sh}"
NAVDP_ROOT="${NAVDP_ROOT:-/workspace/NavDP}"
PYTHON_BIN="${PYTHON_BIN:-/workspace/IsaacLab/_isaac_sim/python.sh}"
SKIP_COMPLETED="${SKIP_COMPLETED:-1}"

RERANK_BETA="${RERANK_BETA:-0.0}"
RERANK_EMERGENCY_NEAR_THRESHOLD="${RERANK_EMERGENCY_NEAR_THRESHOLD:-0.80}"
RERANK_EMERGENCY_MIN_FRACTION="${RERANK_EMERGENCY_MIN_FRACTION:-0.03}"
RERANK_EMERGENCY_FORWARD_WEIGHT="${RERANK_EMERGENCY_FORWARD_WEIGHT:-8.0}"
RERANK_EMERGENCY_LATERAL_WEIGHT="${RERANK_EMERGENCY_LATERAL_WEIGHT:-2.0}"
EMERGENCY_CONTROL_NEAR_FRACTION="${EMERGENCY_CONTROL_NEAR_FRACTION:-0.10}"
EMERGENCY_CONTROL_LINEAR="${EMERGENCY_CONTROL_LINEAR:--0.15}"
EMERGENCY_CONTROL_ANGULAR="${EMERGENCY_CONTROL_ANGULAR:-0.80}"
EMERGENCY_CONTROL_HOLD_STEPS="${EMERGENCY_CONTROL_HOLD_STEPS:-12}"
EMERGENCY_CONTROL_TURN_SIGN="${EMERGENCY_CONTROL_TURN_SIGN:-1.0}"

cd "${NAVDP_ROOT}"

"${PYTHON_BIN}" -c "import socket; s=socket.create_connection(('127.0.0.1', int('${PORT}')), timeout=2); s.close(); print('navdp server port ${PORT} ok')"

result_dir_for() {
    local scene_name="$1"
    local method="$2"
    local lambda="$3"
    local margin="$4"
    local dctrl="$5"
    local suffix="$6"
    local prefix="pointgoal_${CAMERA_TYPE}_cluttered_hard_${scene_name}"

    if [[ "${method}" == "v1_depth_rerank" ]]; then
        printf '%s/custom/output0.2step/%s_depth_rerank_l%.2f_b%.2f_m%.2f_%s' \
            "${NAVDP_ROOT}" "${prefix}" "${lambda}" "${RERANK_BETA}" "${margin}" "${suffix}"
    elif [[ "${method}" == "v1e_control" ]]; then
        printf '%s/custom/output0.2step/%s_depth_rerank_l%.2f_b%.2f_m%.2f_depth_emergency_n%.2f_fw%.2f_lw%.2f_emergency_control_v%.2f_w%.2f_%s' \
            "${NAVDP_ROOT}" "${prefix}" "${lambda}" "${RERANK_BETA}" "${margin}" \
            "${RERANK_EMERGENCY_NEAR_THRESHOLD}" "${RERANK_EMERGENCY_FORWARD_WEIGHT}" "${RERANK_EMERGENCY_LATERAL_WEIGHT}" \
            "${EMERGENCY_CONTROL_LINEAR}" "${EMERGENCY_CONTROL_ANGULAR}" "${suffix}"
    else
        echo "Unknown method: ${method}" >&2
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
    local lambda="$3"
    local margin="$4"
    local dctrl="$5"
    local suffix="$6"
    local result_dir
    result_dir="$(result_dir_for "${scene_name}" "${method}" "${lambda}" "${margin}" "${dctrl}" "${suffix}")"
    local metric_path="${result_dir}/metric.csv"
    local rows
    rows="$(completed_rows "${metric_path}")"

    if [[ "${SKIP_COMPLETED}" == "1" && "${rows}" -ge "${EPISODES}" ]]; then
        echo "============================================================"
        echo "Skip completed: ${suffix} cluttered_hard/${scene_name}, rows=${rows}, dir=${result_dir}"
        echo "============================================================"
        return
    fi

    echo "============================================================"
    echo "Start: $(date '+%Y-%m-%d %H:%M:%S')"
    echo "Scene: cluttered_hard/${scene_name}"
    echo "Variant: ${suffix}"
    echo "Method: ${method}, lambda=${lambda}, margin=${margin}, d_ctrl=${dctrl}"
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
        --rerank_lambda "${lambda}"
        --rerank_beta "${RERANK_BETA}"
        --rerank_collision_margin "${margin}"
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
            --emergency_control_min_depth "${dctrl}"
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

read -r -a SCENE_ARRAY <<< "${SCENES}"

run_variant() {
    local method="$1"
    local lambda="$2"
    local margin="$3"
    local dctrl="$4"
    local label="$5"
    local suffix="${RESULT_SUFFIX}_${label}"

    for scene in "${SCENE_ARRAY[@]}"; do
        run_eval "${scene}" "${method}" "${lambda}" "${margin}" "${dctrl}" "${suffix}"
    done
}

run_variant v1_depth_rerank 0.0 0.50 0.45 "lambda0.00_m0.50"
run_variant v1_depth_rerank 1.0 0.50 0.45 "lambda1.00_m0.50"
run_variant v1_depth_rerank 2.0 0.50 0.45 "lambda2.00_m0.50"
run_variant v1_depth_rerank 3.0 0.50 0.45 "lambda3.00_m0.50"
run_variant v1_depth_rerank 5.0 0.50 0.45 "lambda5.00_m0.50"
run_variant v1_depth_rerank 2.0 0.35 0.45 "lambda2.00_m0.35"
run_variant v1_depth_rerank 2.0 0.70 0.45 "lambda2.00_m0.70"
run_variant v1e_control 2.0 0.50 0.35 "v1e_dctrl0.35"
run_variant v1e_control 2.0 0.50 0.45 "v1e_dctrl0.45"
run_variant v1e_control 2.0 0.50 0.55 "v1e_dctrl0.55"

echo "============================================================"
echo "Review sensitivity experiments finished: $(date '+%Y-%m-%d %H:%M:%S')"
"${PYTHON_BIN}" test_eval/analyze_review_sensitivity.py \
    --suffix "${RESULT_SUFFIX}" \
    --output "test_md/review_sensitivity_${RESULT_SUFFIX}.md"
