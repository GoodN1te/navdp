#!/usr/bin/env bash
set -euo pipefail

# NavDP 服务器启动脚本
# 用法: bash start_navdp_server.sh [port]

PORT=${1:-8888}
NAVDP_ROOT="${NAVDP_ROOT:-/home/zxs/hy/NavDP}"
CHECKPOINT="${CHECKPOINT:-${NAVDP_ROOT}/checkpoint/navdp-cross-modal.ckpt}"
CONDA_ENV="${CONDA_ENV:-navdp}"
CONDA_SH="${CONDA_SH:-}"

if [[ -z "${CONDA_SH}" ]]; then
  if [[ -f /home/zxs/anaconda3/etc/profile.d/conda.sh ]]; then
    CONDA_SH=/home/zxs/anaconda3/etc/profile.d/conda.sh
  elif [[ -f /home/zxs/miniconda3/etc/profile.d/conda.sh ]]; then
    CONDA_SH=/home/zxs/miniconda3/etc/profile.d/conda.sh
  elif [[ -f /home/hello/miniconda3/etc/profile.d/conda.sh ]]; then
    CONDA_SH=/home/hello/miniconda3/etc/profile.d/conda.sh
  else
    echo "Could not find conda.sh. Set CONDA_SH=/path/to/conda.sh." >&2
    exit 1
  fi
fi

echo "=========================================="
echo "启动 NavDP 服务器"
echo "端口: $PORT"
echo "NavDP root: $NAVDP_ROOT"
echo "Checkpoint: $CHECKPOINT"
echo "Conda env: $CONDA_ENV"
echo "=========================================="

source "$CONDA_SH"
conda activate "$CONDA_ENV"
cd "${NAVDP_ROOT}/baselines/navdp"

python navdp_server.py \
  --port "$PORT" \
  --checkpoint "$CHECKPOINT"

echo "NavDP 服务器已停止"
