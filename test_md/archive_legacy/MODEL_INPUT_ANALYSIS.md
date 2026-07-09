# NavDP 模型输入详解

**生成时间**: 2026-05-13

---

## 📥 模型输入总览

NavDP (Navigation Diffusion Policy) 模型接受**多模态输入**，包括RGB图像、深度图和目标信息。

### 输入数据流

```
IsaacSim环境
    ↓
观测数据提取 (eval_pointgoal_wheeled.py)
    ↓
数据预处理 (policy_agent.py)
    ↓
模型推理 (navdp_server.py → policy_network.py)
    ↓
轨迹输出
```

---

## 🔍 详细输入格式

### 1. RGB 图像

#### 原始数据（从环境获取）

```python
# 位置: eval_pointgoal_wheeled.py
images = obs['rgb'].cpu().numpy()[:,:,:,0:3]
```

**格式**:
- **类型**: `numpy.ndarray`
- **形状**: `(batch_size, height, width, 3)`
- **数据类型**: `uint8`
- **值域**: `[0, 255]`
- **颜色空间**: BGR (OpenCV格式)

**当前配置**:
```
batch_size: 1
height: 360
width: 640
channels: 3
```

**示例**:
```python
# 单个环境
image.shape = (360, 640, 3)
image[0, 0, :] = [B, G, R]  # 左上角像素
```

#### 预处理后数据（输入模型）

```python
# 位置: policy_agent.py → process_image()
processed_image = process_image(images)
```

**处理步骤**:

1. **Resize** (保持宽高比)
   ```python
   prop = image_size / max(H, W)  # 224 / 640 = 0.35
   resize_image = cv2.resize(img, (-1, -1), fx=prop, fy=prop)
   # 结果: 126×224
   ```

2. **Padding** (居中填充)
   ```python
   pad_width = (image_size - resize_image.shape[1]) // 2
   pad_height = (image_size - resize_image.shape[0]) // 2
   pad_image = np.pad(resize_image, ((pad_height, pad_height), ...))
   # 结果: 224×224 (黑色填充)
   ```

3. **再次Resize** (强制224×224)
   ```python
   resize_image = cv2.resize(pad_image, (image_size, image_size))
   # 结果: 224×224
   ```

4. **归一化**
   ```python
   resize_image = resize_image.astype(np.float32) / 255.0
   # 值域: [0.0, 1.0]
   ```

**最终格式**:
```python
processed_image.shape = (batch_size, 224, 224, 3)
dtype: float32
value_range: [0.0, 1.0]
```

---

### 2. 深度图

#### 原始数据（从环境获取）

```python
# 位置: eval_pointgoal_wheeled.py
depths = obs['depth'].cpu().numpy()[:,:,:]
```

**格式**:
- **类型**: `numpy.ndarray`
- **形状**: `(batch_size, height, width, 1)`
- **数据类型**: `float32`
- **值域**: `[0.01, 100.0]` (米)
- **含义**: 点到相机平面的距离

**当前配置**:
```
shape: (1, 360, 640, 1)
units: 米 (meters)
range: 0.01m - 100.0m
```

#### 预处理后数据（输入模型）

```python
# 位置: policy_agent.py → process_depth()
processed_depth = process_depth(depths)
```

**处理步骤**:

1. **去除无穷值**
   ```python
   depths[depths == np.inf] = 0
   ```

2. **Resize** (保持宽高比，同RGB)
   ```python
   resize_depth = cv2.resize(depth, (-1, -1), fx=prop, fy=prop)
   ```

3. **Padding** (同RGB)
   ```python
   pad_depth = np.pad(resize_depth, ((pad_height, pad_height), ...))
   ```

4. **再次Resize** (强制224×224)
   ```python
   resize_depth = cv2.resize(pad_depth, (image_size, image_size))
   ```

5. **裁剪异常值**
   ```python
   resize_depth[resize_depth > 5.0] = 0  # 超过5米视为无效
   resize_depth[resize_depth < 0.1] = 0  # 小于0.1米视为无效
   ```

**最终格式**:
```python
processed_depth.shape = (batch_size, 224, 224, 1)
dtype: float32
value_range: [0.0, 5.0]  # 有效深度范围
```

---

### 3. 目标位置 (PointGoal)

#### 原始数据（从环境获取）

```python
# 位置: eval_pointgoal_wheeled.py
goals = obs['goal_pose'].cpu().numpy()[:, 0:2]
```

**格式**:
- **类型**: `numpy.ndarray`
- **形状**: `(batch_size, 2)`
- **数据类型**: `float32`
- **坐标系**: 相对于机器人的相机坐标系

**坐标定义**:
```python
goal = [goal_x, goal_y]
goal_x: 目标在相机坐标系中的X坐标（米）
goal_y: 目标在相机坐标系中的Y坐标（米）
```

**当前配置**:
```
shape: (1, 2)
units: 米 (meters)
example: [2.5, 1.3]  # 目标在前方2.5m，左侧1.3m
```

#### 预处理后数据（输入模型）

```python
# 位置: policy_agent.py → process_pointgoal()
processed_goal = process_pointgoal(goals)
```

**处理步骤**:

1. **裁剪到合理范围**
   ```python
   clip_goals = goals.clip(-10, 10)  # 限制在±10米内
   ```

2. **处理X坐标（前后）**
   ```python
   clip_goals[:, 0] = np.clip(clip_goals[:, 0], 0, 10)  # 只能前方
   ```

**最终格式**:
```python
processed_goal.shape = (batch_size, 2)
dtype: float32
value_range:
    goal_x: [0.0, 10.0]  # 仅前方
    goal_y: [-10.0, 10.0]  # 左右不限
```

---

### 4. 历史记忆 (Memory)

#### 机制

模型维护一个**图像记忆队列**，用于捕捉时序信息。

```python
# 位置: policy_agent.py
memory_size = 8  # 记忆最近8帧图像
memory_queue = [[] for i in range(batch_size)]
```

#### 历史构建

**初始阶段** (帧数 < memory_size):
```python
if len(memory_queue[i]) < memory_size:
    memory_queue[i].append(process_images[i])
    input_image = np.array(memory_queue[i])
    # 填充0到memory_size
    input_image = np.pad(input_image, (
        (memory_size - input_image.shape[0], 0),
        (0, 0), (0, 0), (0, 0)
    ))
```

**稳定阶段** (帧数 >= memory_size):
```python
else:
    del memory_queue[i][0]  # 删除最旧的帧
    memory_queue[i].append(process_images[i])  # 添加新帧
    input_image = np.array(memory_queue[i])
```

**最终格式**:
```python
input_image.shape = (batch_size, memory_size, 224, 224, 3)
                  = (batch_size, 8, 224, 224, 3)

# 相当于8帧的图像序列
input_image[0]  # batch 0
    = [
        frame_t-7,  # 最旧的帧
        frame_t-6,
        frame_t-5,
        frame_t-4,
        frame_t-3,
        frame_t-2,
        frame_t-1,
        frame_t,    # 当前帧
    ]
```

---

## 🎯 不同任务的输入差异

### PointGoal 任务

**输入**:
- RGB图像序列: `(batch, 8, 224, 224, 3)`
- 深度图: `(batch, 224, 224, 1)`
- 目标坐标: `(batch, 2)` - `[x, y]` (米)

**代码示例**:
```python
# 位置: policy_agent.py → step_pointgoal()
def step_pointgoal(self, goals, images, depths):
    process_images = self.process_image(images)      # (batch, 224, 224, 3)
    process_depths = self.process_depth(depths)      # (batch, 224, 224, 1)
    input_goals = self.process_pointgoal(goals)      # (batch, 2)

    # 构建历史记忆
    input_images = build_memory(process_images)      # (batch, 8, 224, 224, 3)

    # 模型推理
    all_trajectory, all_values, good_trajectory, bad_trajectory = \
        self.navi_former.predict_pointgoal_action(
            input_goals,    # 目标坐标
            input_images,   # RGB历史
            input_depth     # 当前深度
        )
```

### NoGoal 任务

**输入**:
- RGB图像序列: `(batch, 8, 224, 224, 3)`
- 深度图: `(batch, 224, 224, 1)`
- **无目标输入**

**代码示例**:
```python
# 位置: policy_agent.py → step_nogoal()
def step_nogoal(self, images, depths):
    process_images = self.process_image(images)
    process_depths = self.process_depth(depths)
    input_images = build_memory(process_images)

    # 不需要目标，纯探索
    all_trajectory, all_values, good_trajectory, bad_trajectory = \
        self.navi_former.predict_nogoal_action(
            input_images,   # RGB历史
            input_depth     # 当前深度
        )
```

### ImageGoal 任务

**输入**:
- RGB图像序列: `(batch, 8, 224, 224, 3)`
- 深度图: `(batch, 224, 224, 1)`
- 目标图像: `(batch, 224, 224, 3)` - 目标位置的照片

**代码示例**:
```python
# 位置: policy_agent.py → step_imagegoal()
def step_imagegoal(self, goals, images, depths):
    process_images = self.process_image(images)
    process_depths = self.process_depth(depths)
    process_goals = self.process_image(goals)  # 目标图像
    input_images = build_memory(process_images)

    # 目标是图像而非坐标
    all_trajectory, all_values, good_trajectory, bad_trajectory = \
        self.navi_former.predict_imagegoal_action(
            process_goals,  # 目标图像
            input_images,   # RGB历史
            input_depth     # 当前深度
        )
```

---

## 📊 模型输出

### 轨候选项

**格式**:
```python
trajectory.shape = (batch, predict_size, 2)
                 = (batch, 24, 2)

trajectory[0] = [
    [x1, y1],  # 0.1秒后的位置
    [x2, y2],  # 0.2秒后的位置
    ...
    [x24, y24], # 2.4秒后的位置
]
```

**说明**:
- `predict_size = 24` (预测未来24步)
- 每步0.1秒，总共2.4秒
- 坐标系: 相机坐标系（米）

### 多轨迹采样

模型生成多个轨迹候选项：

```python
all_trajectory.shape = (batch, num_samples, predict_size, 2)
all_values.shape = (batch, num_samples)  # 每个轨迹的评分
```

**选择策略**:
```python
# 根据critic评分选择最佳轨迹
best_idx = np.argmax(all_values)
best_trajectory = all_trajectory[:, best_idx, :, :]
```

---

## 🔄 完整数据流

### 评估循环 (eval_pointgoal_wheeled.py)

```python
# 1. 环境步进
obs, rewards, dones, truncated, infos = env.step(action)

# 2. 提取观测
goals = obs['goal_pose'].cpu().numpy()[:, 0:2]      # (1, 2)
images = obs['rgb'].cpu().numpy()[:, :, :, 0:3]     # (1, 360, 640, 3)
depths = obs['depth'].cpu().numpy()[:, :, :]        # (1, 360, 640, 1)

# 3. 更新共享状态
with input_lock:
    planning_input.current_goal = goals.copy()
    planning_input.current_image = images.copy()
    planning_input.current_depth = depths.copy()

# 4. 规划线程调用模型
trajectory_points_camera, all_trajectories, all_values = \
    pointgoal_step(goal, image, depth, port=8888)
```

### 模型推理 (navdp_server.py)

```python
# 1. 接收HTTP请求
@app.route("/pointgoal_step", methods=['POST'])
def navdp_step_xy():
    # 2. 提取数据
    image_file = request.files['image']
    depth_file = request.files['depth']
    goal_data = json.loads(request.form.get('goal_data'))

    # 3. 解码图像
    image = Image.open(image_file.stream)
    image = np.asarray(image)  # (360, 640, 3)

    depth = Image.open(depth_file.stream)
    depth = np.asarray(depth) / 10000.0  # (360, 640, 1)

    # 4. 提取目标
    goal = np.stack((goal_x, goal_y), axis=1)  # (batch, 2)

    # 5. 调用策略
    execute_trajectory, all_trajectory, all_values = \
        navdp_navigator.step_pointgoal(goal, image, depth)

    # 6. 返回结果
    return jsonify({
        'trajectory': execute_trajectory.tolist(),
        'all_trajectory': all_trajectory.tolist(),
        'all_values': all_values.tolist()
    })
```

### 策略处理 (policy_agent.py)

```python
def step_pointgoal(self, goals, images, depths):
    # 1. 预处理
    process_images = self.process_image(images)    # (batch, 224, 224, 3)
    process_depths = self.process_depth(depths)    # (batch, 224, 224, 1)
    input_goals = self.process_pointgoal(goals)    # (batch, 2)

    # 2. 构建历史记忆
    for i in range(batch_size):
        memory_queue[i].append(process_images[i])
    input_images = build_memory(memory_queue)      # (batch, 8, 224, 224, 3)

    # 3. 模型推理
    all_trajectory, all_values, good_trajectory, bad_trajectory = \
        self.navi_former.predict_pointgoal_action(
            input_goals,    # (batch, 2)
            input_images,   # (batch, 8, 224, 224, 3)
            input_depth     # (batch, 224, 224, 1)
        )

    # 4. 停止条件检查
    if all_values.max() < self.stop_threshold:
        # 到达目标，停止运动
        good_trajectory[:, :, :, 0] *= 0.0
        good_trajectory[:, :, :, 1] = np.sign(...)

    # 5. 返回结果
    return good_trajectory[:, 0], all_trajectory, all_values, trajectory_mask
```

---

## 🔧 关键参数配置

### 模型结构参数

```python
# 位置: policy_agent.py
image_size = 224        # 输入图像尺寸
memory_size = 8         # 历史帧数
predict_size = 24       # 预测轨迹长度
temporal_depth = 16     # Transformer时序深度
heads = 8               # 注意力头数
token_dim = 384         # Token维度
```

### 预处理参数

```python
# 深度裁剪
depth_min = 0.1         # 最小有效深度 (米)
depth_max = 5.0         # 最大有效深度 (米)

# 目标裁剪
goal_min = -10.0        # 最小目标坐标 (米)
goal_max = 10.0         # 最大目标坐标 (米)
goal_x_min = 0.0        # X方向最小值（仅前方）

# 归一化
image_norm = 1.0 / 255.0  # RGB归一化系数
```

---

## 📐 输入尺寸总结

### 原始输入（从环境）

| 数据 | 形状 | 类型 | 值域 |
|------|------|------|------|
| RGB图像 | `(1, 360, 640, 3)` | uint8 | `[0, 255]` |
| 深度图 | `(1, 360, 640, 1)` | float32 | `[0.01, 100]` 米 |
| 目标坐标 | `(1, 2)` | float32 | `[-10, 10]` 米 |

### 预处理后（输入模型）

| 数据 | 形状 | 类型 | 值域 |
|------|------|------|------|
| RGB历史 | `(1, 8, 224, 224, 3)` | float32 | `[0.0, 1.0]` |
| 当前深度 | `(1, 224, 224, 1)` | float32 | `[0.0, 5.0]` 米 |
| 目标坐标 | `(1, 2)` | float32 | `[0.0, 10.0]` 米 |

### 模型输出

| 数据 | 形状 | 类型 | 说明 |
|------|------|------|------|
| 最优轨迹 | `(1, 24, 2)` | float32 | 24步轨迹（米） |
| 所有轨迹 | `(1, N, 24, 2)` | float32 | N个候选项 |
| 轨迹评分 | `(1, N)` | float32 | Critic评分 |

---

## 🎓 总结

### NavDP模型的输入特点

1. **多模态**: RGB + 深度 + 目标
2. **时序记忆**: 8帧历史（当前+过去7帧）
3. **固定分辨率**: 统一resize到224×224
4. **归一化**: RGB [0,1], 深度裁剪到[0,5]米
5. **目标编码**: PointGoal用坐标，ImageGoal用图像

### 设计优势

- ✅ **时序信息**: 历史记忆帮助理解运动趋势
- ✅ **多模态**: RGB提供语义，深度提供几何
- ✅ **固定输入**: 统一尺寸简化模型设计
- ✅ **目标引导**: 明确的目标信息指导规划

### 关键注意事项

1. **坐标系统**: 目标坐标相对于相机，不是世界坐标
2. **深度单位**: 输入是米，不是毫米
3. **颜色顺序**: OpenCV使用BGR，不是RGB
4. **历史填充**: 初始阶段用0填充历史
5. **目标限制**: PointGoal任务只接受前方目标（x >= 0）

---

**相关文件**:
- 评估脚本: `/home/hello/data_generation/NavDP/eval_pointgoal_wheeled.py`
- 模型服务器: `/home/hello/data_generation/NavDP/baselines/navdp/navdp_server.py`
- 策略Agent: `/home/hello/data_generation/NavDP/baselines/navdp/policy_agent.py`
- 客户端工具: `/home/hello/data_generation/NavDP/utils_tasks/client_utils.py`

**最后更新**: 2026-05-13
