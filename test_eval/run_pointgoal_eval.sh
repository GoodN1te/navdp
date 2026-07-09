#!/bin/bash

export ISAACSIM_ACCEPT_EULA=YES
cd /home/hello/data_generation/NavDP

# 激活 isaaclab 环境并运行评估
source /home/hello/miniconda3/etc/profile.d/conda.sh
conda activate isaaclab

# 通过管道输入 Yes
echo "Yes" | python eval_pointgoal_wheeled.py \
  --port 8888 \
  --scene_dir /home/hello/data_generation/NavDP/assets/scenes/cluttered_easy \
  --scene_index 0 \
  --scene_scale 1.0 \
  --num_episodes 1 \
  --num_envs 1
