#!/bin/bash

# 综合测试脚本 - 测试所有场景类型
# 用法: bash test_all_scenes.sh

PORT=8888
NAVDP_SERVER_CMD="bash /home/hello/data_generation/NavDP/test_eval/start_navdp_server.sh $PORT"

echo "=========================================="
echo "NavDP 综合测试"
echo "=========================================="

# 定义场景配置
declare -A SCENES=(
    ["cluttered_easy"]="/home/hello/data_generation/NavDP/assets/scenes/cluttered_easy:1.0:10"
    ["cluttered_hard"]="/home/hello/data_generation/NavDP/assets/scenes/cluttered_hard:1.0:10"
    ["internscenes_home"]="/home/hello/data_generation/NavDP/assets/scenes/internscenes_home:0.01:22"
    ["internscenes_commercial"]="/home/hello/data_generation/NavDP/assets/scenes/internscenes_commercial:0.01:22"
)

echo "可用的场景类型:"
for scene in "${!SCENES[@]}"; do
    IFS=':' read -r dir scale count <<< "${SCENES[$scene]}"
    echo "  - $scene (场景数: $count, 缩放: $scale)"
done

echo ""
echo "使用方法:"
echo "  1. 在终端1启动服务器: bash start_navdp_server.sh"
echo "  2. 在终端2运行评估: bash eval_pointgoal.sh [scene_index] [num_episodes]"
echo ""
echo "示例:"
echo "  bash eval_pointgoal.sh 0 5  # 测试cluttered_easy场景0，5个回合"
echo ""

# 快速测试选项
echo "=========================================="
echo "快速测试选项:"
echo "=========================================="
echo "1. 测试单个场景 (cluttered_easy, scene 0, 1 episode)"
echo "2. 测试所有场景类型 (各1个场景, 1 episode)"
echo "3. 完整测试 (所有场景, 5 episodes)"
echo "4. 自定义测试"
echo ""
read -p "请选择 (1/2/3/4): " choice

case $choice in
    1)
        echo ""
        echo "启动快速测试..."
        bash /home/hello/data_generation/NavDP/test_eval/eval_pointgoal.sh 0 1
        ;;
    2)
        echo ""
        echo "测试所有场景类型..."
        for scene in "${!SCENES[@]}"; do
            IFS=':' read -r dir scale count <<< "${SCENES[$scene]}"
            echo "测试场景: $scene"
            python eval_pointgoal_wheeled.py \
                --port $PORT \
                --scene_dir $dir \
                --scene_index 0 \
                --scene_scale $scale \
                --num_episodes 1 \
                --num_envs 1
        done
        ;;
    3)
        echo ""
        echo "完整测试 (需要较长时间)..."
        for scene in "${!SCENES[@]}"; do
            IFS=':' read -r dir scale count <<< "${SCENES[$scene]}"
            echo "测试场景: $scene"
            for ((i=0; i<$count; i++)); do
                echo "  场景索引: $i"
                python eval_pointgoal_wheeled.py \
                    --port $PORT \
                    --scene_dir $dir \
                    --scene_index $i \
                    --scene_scale $scale \
                    --num_episodes 5 \
                    --num_envs 1
            done
        done
        ;;
    4)
        echo ""
        echo "自定义测试"
        read -p "场景类型 (cluttered_easy/cluttered_hard/internscenes_home/internscenes_commercial): " scene_type
        read -p "场景索引: " scene_idx
        read -p "回合数: " num_eps

        if [[ -v SCENES[$scene_type] ]]; then
            IFS=':' read -r dir scale count <<< "${SCENES[$scene_type]}"
            python eval_pointgoal_wheeled.py \
                --port $PORT \
                --scene_dir $dir \
                --scene_index $scene_idx \
                --scene_scale $scale \
                --num_episodes $num_eps \
                --num_envs 1
        else
            echo "无效的场景类型"
        fi
        ;;
    *)
        echo "无效选择"
        ;;
esac

echo ""
echo "=========================================="
echo "测试完成！"
echo "=========================================="
