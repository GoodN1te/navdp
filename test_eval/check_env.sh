#!/bin/bash

# 环境检查脚本

echo "=========================================="
echo "NavDP 环境检查"
echo "=========================================="
echo ""

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 检查函数
check_pass() {
    echo -e "${GREEN}✓${NC} $1"
}

check_fail() {
    echo -e "${RED}✗${NC} $1"
}

check_warn() {
    echo -e "${YELLOW}⚠${NC} $1"
}

echo "1. 检查 Conda 环境"
echo "----------------------------------------"

# 检查 navdp 环境
if conda env list | grep -q "navdp"; then
    check_pass "navdp 环境存在"
else
    check_fail "navdp 环境不存在"
fi

# 检查 isaaclab 环境
if conda env list | grep -q "isaaclab"; then
    check_pass "isaaclab 环境存在"
else
    check_fail "isaaclab 环境不存在"
fi

echo ""
echo "2. 检查 NavDP Checkpoint"
echo "----------------------------------------"

CHECKPOINT="/home/hello/data_generation/NavDP/checkpoint/navdp-cross-modal.ckpt"
if [ -f "$CHECKPOINT" ]; then
    SIZE=$(du -h $CHECKPOINT | cut -f1)
    check_pass "Checkpoint 存在 ($SIZE)"
else
    check_fail "Checkpoint 不存在: $CHECKPOINT"
fi

echo ""
echo "3. 检查场景数据"
echo "----------------------------------------"

SCENE_BASE="/home/hello/data_generation/NavDP/assets/scenes"

# 检查各个场景目录
SCENES=("cluttered_easy" "cluttered_hard" "internscenes_home" "internscenes_commercial" "SkyTexture")

for scene in "${SCENES[@]}"; do
    SCENE_PATH="$SCENE_BASE/$scene"
    if [ -d "$SCENE_PATH" ]; then
        COUNT=$(find $SCENE_PATH -maxdepth 1 -type d | wc -l)
        check_pass "$scene 存在 (包含 $COUNT 个目录)"
    else
        check_fail "$scene 不存在"
    fi
done

echo ""
echo "4. 检查 Python 包"
echo "----------------------------------------"

# 检查 navdp 环境
echo "检查 navdp 环境..."
conda run -n navdp python -c "import torch; print(f'  PyTorch: {torch.__version__}')" 2>/dev/null || check_fail "navdp 环境检查失败"

# 检查 isaaclab 环境
echo "检查 isaaclab 环境..."
conda run -n isaaclab python -c "import omni.isaac.lab; print('  IsaacLab: OK')" 2>/dev/null || check_fail "isaaclab 环境检查失败"

echo ""
echo "5. 检查测试脚本"
echo "----------------------------------------"

SCRIPTS=("start_navdp_server.sh" "eval_pointgoal.sh" "eval_imagegoal.sh" "eval_nogoal.sh")

for script in "${SCRIPTS[@]}"; do
    SCRIPT_PATH="/home/hello/data_generation/NavDP/test_eval/$script"
    if [ -f "$SCRIPT_PATH" ]; then
        if [ -x "$SCRIPT_PATH" ]; then
            check_pass "$script 存在且可执行"
        else
            check_warn "$script 存在但不可执行 (运行: chmod +x $script)"
        fi
    else
        check_fail "$script 不存在"
    fi
done

echo ""
echo "6. 端口检查"
echo "----------------------------------------"

PORT=8888
if lsof -i :$PORT > /dev/null 2>&1; then
    check_warn "端口 $PORT 已被占用"
    echo "  占用进程:"
    lsof -i :$PORT | tail -n +2
else
    check_pass "端口 $PORT 可用"
fi

echo ""
echo "7. 磁盘空间"
echo "----------------------------------------"

DISK_USAGE=$(df -h /home/hello/data_generation | tail -1 | awk '{print $5}' | sed 's/%//')
if [ $DISK_USAGE -lt 80 ]; then
    check_pass "磁盘使用率: ${DISK_USAGE}%"
elif [ $DISK_USAGE -lt 90 ]; then
    check_warn "磁盘使用率: ${DISK_USAGE}%"
else
    check_fail "磁盘使用率: ${DISK_USAGE}% (空间不足)"
fi

echo ""
echo "8. 场景文件完整性检查"
echo "----------------------------------------"

# 检查 cluttered_easy 场景
EASY_SCENE="$SCENE_BASE/cluttered_easy/easy_0"
if [ -d "$EASY_SCENE" ]; then
    if [ -f "$EASY_SCENE/pointgoal_start_goal_pairs.npy" ] && [ -f "$EASY_SCENE/imagegoal_start_goal_pairs.npy" ]; then
        check_pass "easy_0 场景文件完整"
    else
        check_warn "easy_0 场景文件不完整"
    fi
else
    check_fail "easy_0 场景不存在"
fi

echo ""
echo "=========================================="
echo "检查完成"
echo "=========================================="
echo ""
echo "如果所有检查都通过，可以开始测试:"
echo ""
echo "  终端 1: bash start_navdp_server.sh"
echo "  终端 2: bash eval_pointgoal.sh 0 1"
echo ""
