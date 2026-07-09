# NavDP 小论文实验计划：深度感知轨迹重排序

## 0. 当前进度与固定运行方式

当前环境已经跑通：

- 宿主机使用 `navdp` conda 环境启动 `navdp_server.py`。
- Docker 容器 `navdp_isaac` 中使用 IsaacSim 4.2.0 + IsaacLab 1.2.0 运行评测脚本。
- 已成功生成 `metric.csv` 和 `fps_*.mp4`。

进入 IsaacSim/IsaacLab 容器：

```bash
docker start -ai navdp_isaac
```

如果容器已经在后台运行：

```bash
docker exec -it navdp_isaac bash
```

启动 NavDP server：

```bash
conda activate navdp
cd /home/zxs/hy/NavDP/baselines/navdp
python3 navdp_server.py \
  --port 8888 \
  --checkpoint /home/zxs/hy/NavDP/checkpoint/navdp-cross-modal.ckpt
```

在容器中运行 PointGoal baseline：

```bash
cd /workspace/NavDP
/workspace/IsaacLab/isaaclab.sh -p eval_pointgoal_wheeled.py \
  --port 8888 \
  --scene_dir /workspace/NavDP/assets/scenes/cluttered_easy \
  --scene_name easy_7 \
  --scene_scale 1.0 \
  --num_episodes 3 \
  --num_envs 1 \
  --camera_type front_high
```

注意：评测脚本已经支持 `--scene_name easy_7` / `--scene_name hard_2`，正式实验优先使用 `--scene_name`，避免 `scene_index` 由于目录顺序导致场景对不上。

运行 Depth-aware Rerank 方法实验：

```bash
cd /workspace/NavDP
mkdir -p test_eval/logs
bash test_eval/run_pointgoal_rerank_batch.sh 2>&1 | tee test_eval/logs/rerank_batch_$(date +%Y%m%d_%H%M%S).log
```

默认会跑：

```text
easy_7 front_high
hard_2 front_high
hard_6 front_high
```

默认参数：

```text
RERANK_LAMBDA=1.0
RERANK_BETA=0.0
RERANK_MARGIN=0.35
EPISODES=3
```

如果要换 lambda：

```bash
RERANK_LAMBDA=2.0 bash test_eval/run_pointgoal_rerank_batch.sh
```

## 1. 目标

在师兄已经复现好的 NavDP 项目基础上，做一个低风险、可实验验证的小创新，目标是形成一篇满足毕业要求的小论文。

推荐方向：

**相机位姿变化下 NavDP 的鲁棒性分析与深度感知轨迹重排序**

英文题目可以暂定为：

**Depth-aware Test-time Trajectory Re-ranking for Robust Navigation Diffusion Policy**

核心想法：

NavDP 会基于 RGB-D 和目标生成多条候选轨迹，并用模型自己的 critic 分数选择一条执行。我们在测试阶段额外加入一个基于深度图的几何安全评分，对候选轨迹重新排序，从而提升复杂障碍场景或相机安装位置变化时的安全性和鲁棒性。

原始流程：

```text
RGB-D + goal -> NavDP -> 多条候选轨迹 -> critic 选一条 -> MPC 跟踪
```

目标流程：

```text
RGB-D + goal -> NavDP -> 多条候选轨迹
                  ↓
          深度图安全评分
                  ↓
       critic 分数 + depth safety score
                  ↓
          重排序后选择轨迹 -> MPC 跟踪
```

## 2. 为什么这个方向适合当前项目

- 不需要从零训练大模型。
- 不需要真实机器人。
- 不需要重新采大规模数据。
- 项目已经有 NavDP server、IsaacSim/IsaacLab 评测脚本、场景、指标输出。
- 当前代码里已经存在 `front` 和 `front_high` 两种相机配置，可以自然形成“相机位姿变化”的实验设置。
- NavDP 本身返回 `all_trajectories` 和 `all_values`，很适合做候选轨迹重排序。

## 3. 论文故事

可以这样讲：

现有视觉导航扩散策略通常依赖学习到的 critic 对候选轨迹进行选择。但在相机安装高度、视角或复杂障碍物发生变化时，critic 可能选择视觉上合理但几何上不安全的轨迹。本文提出一种无需训练的深度感知测试时轨迹重排序方法，利用当前深度图估计候选轨迹的局部碰撞风险，并与模型 critic 分数融合，从而提升复杂场景和相机变化下的导航鲁棒性。

## 4. 最小可行实验范围

先只做 **PointGoal Navigation**，不要一开始同时做 ImageGoal 和 NoGoal。

建议场景：

```text
cluttered_easy: easy_0, easy_1, easy_2
cluttered_hard: hard_0, hard_1, hard_2
```

建议相机：

```text
front
front_high
```

建议 episode 数：

```text
每个场景先跑 3 个 episode
```

如果时间充足，再扩展到：

```text
cluttered_easy: easy_0 ~ easy_9
cluttered_hard: hard_0 ~ hard_9
internscenes_home: 选 3 到 5 个
internscenes_commercial: 选 3 到 5 个
```

## 5. Baseline 实验

第一步先跑原始 NavDP，不加任何改动。

示例命令：

```bash
python eval_pointgoal_wheeled.py \
  --port 8888 \
  --scene_dir /home/zxs/hy/NavDP/assets/scenes/cluttered_easy \
  --scene_index 0 \
  --scene_scale 1.0 \
  --num_episodes 3 \
  --num_envs 1 \
  --camera_type front
```

再跑高位相机：

```bash
python eval_pointgoal_wheeled.py \
  --port 8888 \
  --scene_dir /home/zxs/hy/NavDP/assets/scenes/cluttered_easy \
  --scene_index 0 \
  --scene_scale 1.0 \
  --num_episodes 3 \
  --num_envs 1 \
  --camera_type front_high
```

目标是先得到类似下面的表：

| Method | Camera | Scene Type | Scene Index | Success | SPL | Collision | Nav Error |
|---|---|---|---|---:|---:|---:|---:|
| NavDP | front | cluttered_easy | 0 | TBD | TBD | TBD | TBD |
| NavDP | front_high | cluttered_easy | 0 | TBD | TBD | TBD | TBD |
| NavDP | front | cluttered_hard | 0 | TBD | TBD | TBD | TBD |
| NavDP | front_high | cluttered_hard | 0 | TBD | TBD | TBD | TBD |

## 6. 方法设计

NavDP server 返回：

```text
trajectory_points_camera
all_trajectories_camera
all_values_camera
```

其中：

- `trajectory_points_camera` 是原模型选中的轨迹。
- `all_trajectories_camera` 是所有候选轨迹。
- `all_values_camera` 是 NavDP critic 对候选轨迹的评分。

我们的方法是不直接使用 `trajectory_points_camera`，而是在评测端从 `all_trajectories_camera` 中重新选择一条。

建议评分公式：

```text
final_score = critic_score - lambda * collision_risk - beta * unknown_depth_risk
```

其中：

- `critic_score`：NavDP 原始 critic 分数。
- `collision_risk`：候选轨迹靠近障碍物的风险。
- `unknown_depth_risk`：深度无效、过近、过远区域的风险。
- `lambda`：碰撞风险权重。
- `beta`：未知区域风险权重。

最开始可以只做简化版：

```text
final_score = critic_score - lambda * collision_risk
```

## 7. 代码落点

主要修改：

```text
eval_pointgoal_wheeled.py
```

建议新增工具文件：

```text
utils_tasks/trajectory_reranker.py
```

评测脚本中当前大致逻辑是：

```python
trajectory_points_camera, all_trajectories_camera, all_values_camera = pointgoal_step(...)
```

目标改成：

```python
trajectory_points_camera, all_trajectories_camera, all_values_camera = pointgoal_step(...)

if args_cli.use_depth_rerank:
    trajectory_points_camera = depth_aware_rerank(
        all_trajectories_camera,
        all_values_camera,
        depth,
        camera_intrinsic,
        lambda_collision=args_cli.rerank_lambda,
    )
```

命令行参数建议新增：

```text
--use_depth_rerank
--rerank_lambda
--rerank_beta
```

## 8. 对比实验

至少做这些：

| Method | Description |
|---|---|
| NavDP | 原始方法 |
| NavDP + Rerank-0.5 | `lambda=0.5` |
| NavDP + Rerank-1.0 | `lambda=1.0` |
| NavDP + Rerank-2.0 | `lambda=2.0` |

如果实验时间有限，可以只做：

```text
NavDP
NavDP + Rerank-1.0
```

## 9. 评价指标

优先使用项目已有指标：

- Success Rate
- SPL
- Navigation Error
- Collision Rate
- Trajectory Length

如果已有代码没有直接输出 Collision Rate，可以先查看评测脚本中 contact sensor 或 done 信息是如何处理的，再决定是否补充。

## 10. 预期结果与论文写法

理想结果：

```text
Ours 在 cluttered_hard 或 front_high 设置下提升 Success Rate，并降低 Collision Rate。
```

次优但仍可写的结果：

```text
Ours Success Rate 与 NavDP 接近，但 Collision Rate 更低，说明安全性更好。
```

如果提升不明显：

```text
转向写成鲁棒性分析 + failure case study，并尝试调整 lambda 或只在高风险场景触发 rerank。
```

## 11. 论文贡献点

可以写成三点：

1. 提出一种无需重新训练的深度感知测试时候选轨迹重排序方法。
2. 构建相机位姿变化下的 NavDP 鲁棒性评测设置，包括 `front` 和 `front_high` 两种相机。
3. 在 IsaacSim 多场景 PointGoal 导航任务上验证该方法对安全性和鲁棒性的影响。

## 12. 相关工作关键词

后续写论文时需要看的方向：

- NavDP
- Diffusion Policy
- NoMaD
- ViNT
- GNM
- ViPlanner
- visual navigation
- test-time trajectory selection
- depth-based collision checking
- sim-to-real navigation

参考链接：

- NavDP: https://arxiv.org/abs/2505.08712
- Diffusion Policy: https://arxiv.org/abs/2303.04137
- NoMaD: https://arxiv.org/abs/2310.07896
- ViNT: https://arxiv.org/abs/2306.14846
- GNM: https://arxiv.org/abs/2210.03370
- ViPlanner: https://arxiv.org/abs/2310.00982

## 13. 近期任务清单

### 阶段 1：确认 baseline

- [ ] 确认 NavDP server 能正常启动。
- [ ] 跑通 `PointGoal + cluttered_easy + front`。
- [ ] 跑通 `PointGoal + cluttered_easy + front_high`。
- [ ] 找到输出的 `metric.csv` 路径。
- [ ] 确认指标里有哪些字段。
- [ ] 整理第一张 baseline 表。

### 阶段 2：确认代码落点

- [ ] 阅读 `eval_pointgoal_wheeled.py` 中 `planning_thread` 的轨迹处理逻辑。
- [ ] 确认 `all_trajectories_camera` 和 `all_values_camera` 的 shape。
- [ ] 确认 depth 图的 shape 和单位。
- [ ] 确认 camera intrinsic 是否能传给 reranker。

### 阶段 3：实现最小 reranker

- [ ] 新建 `utils_tasks/trajectory_reranker.py`。
- [ ] 实现 `depth_aware_rerank(...)`。
- [ ] 在 `eval_pointgoal_wheeled.py` 中加入 `--use_depth_rerank` 参数。
- [ ] 跑一个场景确认代码不崩。
- [ ] 保存可视化视频和 metric。

### 阶段 4：正式实验

- [ ] 跑 NavDP baseline。
- [ ] 跑 NavDP + rerank。
- [ ] 比较 `front` 和 `front_high`。
- [ ] 比较 `cluttered_easy` 和 `cluttered_hard`。
- [ ] 做 lambda 消融实验。
- [ ] 选 2 到 3 个成功/失败案例截图。

### 阶段 5：写论文

- [ ] 写 Introduction。
- [ ] 写 Related Work。
- [ ] 写 Method。
- [ ] 写 Experiments。
- [ ] 写 Conclusion。
- [ ] 整理表格和图。

## 14. 下一步马上做什么

下一步不要急着改模型。

先做：

```text
检查 eval_pointgoal_wheeled.py 当前如何保存 metric.csv，并跑一个最小 baseline。
```

目标：

```text
拿到第一行 baseline 结果：NavDP + PointGoal + cluttered_easy/easy_0 + front。
```

只要这一行结果跑出来，后面就可以围绕它扩展实验。
