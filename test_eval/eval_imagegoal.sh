#!/bin/bash

# ImageGoal 导航评估脚本
# 用法: bash eval_imagegoal.sh [scene_index] [num_episodes]

SCENE_INDEX=${1:-0}
NUM_EPISODES=${2:-1}
PORT=8888
SCENE_DIR="/home/hello/data_generation/NavDP/assets/scenes/cluttered_easy"
SCENE_SCALE=1.0

echo "=========================================="
echo "ImageGoal 导航评估"
echo "场景索引: $SCENE_INDEX"
echo "回合数: $NUM_EPISODES"
echo "场景目录: $SCENE_DIR"
echo "=========================================="

conda activate isaaclab
cd /home/hello/data_generation/NavDP

python eval_imagegoal_wheeled.py \
  --port $PORT \
  --scene_dir $SCENE_DIR \
  --scene_index $SCENE_INDEX \
  --scene_scale $SCENE_SCALE \
  --num_episodes $NUM_EPISODES \
  --num_envs 1

echo "=========================================="
echo "评估完成！"
echo "=========================================="
