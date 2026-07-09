# NavDP 模型评测脚本

## 目录结构

```
test_eval/
├── start_navdp_server.sh      # 启动 NavDP 服务器
├── eval_pointgoal.sh           # PointGoal 导航评估
├── eval_imagegoal.sh           # ImageGoal 导航评估
├── eval_nogoal.sh              # NoGoal 探索评估
├── test_all_scenes.sh          # 综合测试脚本
└── README.md                   # 本文档
```

## 环境配置

### Conda 环境
- **navdp**: 运行 NavDP 模型服务器
- **isaaclab**: 运行仿真评估

### 场景数据
场景数据已解压并组织在:
```
/home/hello/data_generation/NavDP/assets/scenes/
├── cluttered_easy/    # 10个简单场景
├── cluttered_hard/    # 10个困难场景
├── internscenes_home/         # 22个家庭场景
├── internscenes_commercial/   # 22个商业场景
└── SkyTexture/        # 天空纹理
```

## 使用方法

### 第一步：启动 NavDP 服务器

在**终端1**中运行:

```bash
cd /home/hello/data_generation/NavDP/test_eval
bash start_navdp_server.sh
```

或者指定端口:
```bash
bash start_navdp_server.sh 9999
```

服务器会监听指定端口，等待评估脚本发送图像数据。

### 第二步：运行评估

在**终端2**中运行评估脚本:

#### 1. PointGoal 导航 (点到点导航)

```bash
cd /home/hello/data_generation/NavDP/test_eval

# 测试场景0，1个回合
bash eval_pointgoal.sh 0 1

# 测试场景5，10个回合
bash eval_pointgoal.sh 5 10
```

#### 2. ImageGoal 导航 (图像目标导航)

```bash
# 测试场景0，1个回合
bash eval_imagegoal.sh 0 1
```

#### 3. NoGoal 探索 (无目标探索)

```bash
# 测试场景0，1个回合
bash eval_nogoal.sh 0 1
```

#### 4. 综合测试

```bash
# 交互式测试菜单
bash test_all_scenes.sh
```

### 场景参数说明

#### Cluttered 场景
- **类型**: 随机杂乱环境
- **缩放**: 1.0
- **场景数**:
  - cluttered_easy: 10个场景 (easy_0 ~ easy_9)
  - cluttered_hard: 10个场景 (hard_0 ~ hard_9)
- **难度**: Easy 简单, Hard 困难

#### InternScenes 场景
- **类型**: 真实场景
- **缩放**: 0.01 (重要!)
- **场景数**:
  - internscenes_home: 22个家庭场景
  - internscenes_commercial: 22个商业场景
- **特点**: 高保真真实场景

### 手动运行评估脚本

如果需要更多控制，可以直接运行 Python 脚本:

```bash
conda activate isaaclab
cd /home/hello/data_generation/NavDP

# PointGoal
python eval_pointgoal_wheeled.py \
  --port 8888 \
  --scene_dir /home/hello/data_generation/NavDP/assets/scenes/cluttered_easy \
  --scene_index 0 \
  --scene_scale 1.0 \
  --num_episodes 10 \
  --num_envs 1 \
  --speed 0.5

# ImageGoal
python eval_imagegoal_wheeled.py \
  --port 8888 \
  --scene_dir /home/hello/data_generation/NavDP/assets/scenes/cluttered_easy \
  --scene_index 0 \
  --scene_scale 1.0 \
  --num_episodes 10 \
  --num_envs 1

# NoGoal
python eval_nogoal_wheeled.py \
  --port 8888 \
  --scene_dir /home/hello/data_generation/NavDP/assets/scenes/cluttered_easy \
  --scene_index 0 \
  --scene_scale 1.0 \
  --num_episodes 10 \
  --num_envs 1
```

### 参数说明

- `--port`: NavDP 服务器端口 (默认: 8888)
- `--scene_dir`: 场景目录的**绝对路径**
- `--scene_index`: 场景索引 (0 ~ 场景数-1)
- `--scene_scale`: 场景缩放因子
  - cluttered 场景: 1.0
  - internscenes 场景: 0.01
- `--num_episodes`: 评估回合数
- `--num_envs`: 并行环境数 (默认: 1)
- `--speed`: 机器人速度 (默认: 0.5 m/s)
- `--stop_threshold`: 停止阈值 (默认: -3.0)

## 输出结果

评估完成后会生成:

1. **CSV 文件**: 详细的评估指标
   - Success Rate (成功率)
   - SPL (Success weighted by Path Length)
   - Navigation Error (导航误差)
   - Collision Rate (碰撞率)

2. **视频文件**: 可视化轨迹
   - 格式: `{timestamp}_fps_pointgoal.mp4`
   - 包含: 机器人轨迹、目标点、观测图像

3. **日志输出**: 终端实时显示
   - 当前进度
   - 每回合的统计信息

## 任务类型说明

### 1. PointGoal Navigation (点到点导航)
- **目标**: 从起点导航到指定的二维坐标点
- **输入**: RGB-D 图像 + 目标坐标 (x, y)
- **输出**: 机器人运动轨迹
- **应用**: 室内移动机器人导航

### 2. ImageGoal Navigation (图像目标导航)
- **目标**: 导航到与目标图像相似的位置
- **输入**: RGB-D 图像 + 目标图像
- **输出**: 机器人运动轨迹
- **应用**: 视觉导航、物体寻找

### 3. NoGoal Exploration (无目标探索)
- **目标**: 在未知环境中自主探索
- **输入**: RGB-D 图像
- **输出**: 机器人运动轨迹
- **应用**: 环境探索、地图构建

## 常见问题

### Q1: NavDP 服务器无法启动?
**A**: 检查：
1. conda 环境是否激活: `conda activate navdp`
2. checkpoint 路径是否正确
3. 端口是否被占用: `lsof -i :8888`

### Q2: 评估脚本报错找不到场景?
**A**: 确保使用**绝对路径**，并且场景已正确解压:
```bash
ls /home/hello/data_generation/NavDP/assets/scenes/cluttered_easy/
```

### Q3: 评估过程中卡住?
**A**: 可能原因:
1. NavDP 服务器未启动或崩溃
2. 场景索引超出范围
3. IsaacSim 窗口未关闭 (headless=False)

### Q4: 如何使用真实场景数据?
**A**: 真实场景缩放是 0.01:
```bash
python eval_pointgoal_wheeled.py \
  --scene_dir /home/hello/data_generation/NavDP/assets/scenes/internscenes_home \
  --scene_index 0 \
  --scene_scale 0.01 \  # 重要!
  --num_episodes 10
```

## 性能优化

### 加速评估
1. 增加 `--num_envs` 并行环境数
2. 减少 `--num_episodes` 快速测试
3. 使用更简单的场景先测试

### 资源占用
- **GPU**: NavDP 模型推理 + IsaacSim 渲染
- **内存**: 约 8-16 GB (取决于场景复杂度)
- **磁盘**: 每个场景约 100-500 MB

## 下一步

1. **快速测试**: 运行 `bash eval_pointgoal.sh 0 1` 验证环境
2. **完整评估**: 增加场景数和回合数
3. **数据分析**: 查看生成的 CSV 和视频文件
4. **参数调优**: 调整速度、停止阈值等参数

## 联系方式

如有问题，请参考原项目 README:
https://github.com/InternRobotics/NavDP
