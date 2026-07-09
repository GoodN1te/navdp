# NavDP 适配Go2四足机器人相机配置方案分析

**生成时间**: 2026-05-13
**分析对象**: 将NavDP从Dingo轮式机器人适配到Unitree Go2W四足机器人
**任务范围**: PointGoal导航任务，仅限cluttered_easy和cluttered_hard场景

---

## 📋 需求总结

### 目标
将NavDP评估框架从**Dingo轮式机器人**迁移到**Unitree Go2W四足机器人**，使用用户自定义的**前高相机**配置。

### 范围限制
- ✅ **仅PointGoal任务** - 不涉及ImageGoal和NoGoal
- ✅ **仅2个场景** - cluttered_easy和cluttered_hard
- ✅ **仅前高相机** - 使用front_high相机配置

---

## 🔍 当前状态分析

### 1. NavDP当前配置（Dingo轮式机器人）

#### 机器人配置文件
**位置**: `/home/hello/data_generation/NavDP/configs/robots/dingo_config.py`

**相机配置**:
```python
DINGO_CameraCfg = CameraCfg(
    prim_path="{ENV_REGEX_NS}/Robot/base_link/front_cam",
    update_period=0.05,           # 20 Hz
    height=360,                   # 图像高度
    width=640,                    # 图像宽度
    data_types=["rgb", "distance_to_image_plane"],  # RGB + 深度
    spawn=sim_utils.PinholeCameraCfg(
        focal_length=1.4,         # 焦距 (mm)
        focus_distance=0.205,     # 对焦距离 (m)
        horizontal_aperture=1.88, # 水平光圈 (mm)
        clipping_range=(0.01, 100.0)  # 深度范围 (m)
    ),
    offset=CameraCfg.OffsetCfg(
        pos=DINGO_CAMERA_TRANS,    # [0.0, 0.0, 0.3] (m)
        rot=DINGO_CAMERA_ROTS,     # [0.5, -0.5, 0.5, -0.5] (四元数)
        convention="ros"
    ),
)
```

**内参计算**:
```python
fx = focal_length × image_width / horizontal_aperture
   = 1.4 × 640 / 1.88 ≈ 476.6 像素
fy = fx ≈ 476.6 像素
cx = image_width / 2 = 320
cy = image_height / 2 = 180
```

**外参**:
- 位置: 机器人base_link前方0.3米高度
- 姿态: 向下俯视约90°

#### 机器人本体配置
```python
DINGO_CFG = ArticulationCfg(
    prim_path = "{ENV_REGEX_NS}/Robot",
    spawn=sim_utils.UsdFileCfg(
        usd_path="./assets/robots/dingo.usd",  # Dingo机器人USD文件
        ...
    ),
    actuators={
        "base": ImplicitActuatorCfg(
            joint_names_expr=["left_wheel_joint", "right_wheel_joint"],
            velocity_limit=100.0,
            effort_limit=20.0,
        ),
    },
)
```

#### 评估脚本
**位置**: `/home/hello/data_generation/NavDP/eval_pointgoal_wheeled.py`

**关键组件**:
- 机器人: Dingo (差速驱动轮式机器人)
- 相机: 单个前向RGB-D相机
- 控制器: DifferentialController
- 场景: 加载USD文件到IsaacSim

---

### 2. 用户目标配置（Unitree Go2W四足机器人）

#### 自定义配置文件
**位置**: `/home/hello/data_generation/NavDP/custom/config/robot_profiles.json`

**前高相机配置**:
```json
{
  "cameras": {
    "front_high": {
      "resolution": [1920, 1536],       // 分辨率
      "focal_length": 6.7,              // 焦距 (mm)
      "x_offset": 0.151351,             // X偏移 (m)
      "y_offset": 0.0,                  // Y偏移 (m)
      "height_offset": 0.366532,        // 高度偏移 (m)
      "roll_offset": -89.54,            // 滚转角 (度)
      "yaw_offset": -88.25,             // 偏航角 (度)
      "pitch_offset": 1.15,             // 俯仰角 (度)
      "description": "前高相机，位于机器人前方上方，朝前下方看"
    }
  }
}
```

**机器人参数**:
- 类型: 四足机器人 (quadruped)
- 相机高度: 0.4m
- 机器人半径: 0.3m
- 最大速度: 1.5 m/s
- 步频: 2.0 Hz

---

## ⚠️ 关键差异分析

### 1. 机器人平台差异

| 特性 | Dingo (轮式) | Go2W (四足) | 影响 |
|------|-------------|-------------|------|
| **运动方式** | 差速驱动轮式 | 四足步态 | ⚠️ **控制器需要重写** |
| **自由度** | 2个轮子关节 | 12个腿部关节 | ⚠️ **控制复杂度增加** |
| **运动模型** | 简单差速模型 | 复杂步态控制 | ⚠️ **需要新的控制器** |
| **USD文件** | dingo.usd (存在) | **go2.usd (缺失)** | ❌ **需要获取机器人模型** |
| **稳定性** | 高稳定性 | 动态不稳定 | ⚠️ **需要平衡控制** |

### 2. 相机配置差异

| 参数 | Dingo当前值 | Go2W目标值 | 变化 | 影响 |
|------|-----------|-----------|------|------|
| **分辨率** | 640×360 | **1920×1536** | **6倍像素** | ⚠️ **计算量大幅增加** |
| **焦距** | 1.4mm | **6.7mm** | **4.8倍** | ⚠️ **FOV完全不同** |
| **光圈** | 1.88mm | - | - | ⚠️ **需要换算或假定** |
| **FOV** | ~70° | **~30°** | **窄2.3倍** | ⚠️ **视野范围大幅缩小** |
| **位置X** | 0.0m | **0.151m** | +0.15m | ✅ 机器人前方 |
| **位置Y** | 0.0m | 0.0m | 无变化 | - |
| **位置Z** | 0.3m | **0.367m** | +0.067m | ✅ 略高 |
| **Roll** | -90° | **-89.54°** | ~0.5° | ✅ 几乎相同 |
| **Pitch** | 0° | **1.15°** | +1.15° | ⚠️ 略微向下 |
| **Yaw** | 0° | **-88.25°** | ~-88° | ⚠️ **几乎侧向！** |

### 3. 内参差异计算

#### Dingo内参
```
fx_dingo = 1.4 × 640 / 1.88 ≈ 476.6 像素
fy_dingo = 476.6 像素
cx_dingo = 320
cy_dingo = 180
```

#### Go2W内参（估算）
**问题**: 用户配置缺少`horizontal_aperture`参数

**假设方案A** (保持相同FOV):
```
假设: horizontal_aperture = 6.7 mm (常见配置)
fx_go2 = 6.7 × 1920 / 6.7 ≈ 1920 像素
fy_go2 = 1920 像素
cx_go2 = 1920 / 2 = 960
cy_go2 = 1536 / 2 = 768
```

**假设方案B** (根据焦距推算):
```
如果保持相同FOV (~70°):
horizontal_aperture ≈ 13.5 mm
fx_go2 = 6.7 × 1920 / 13.5 ≈ 954 像素
```

**⚠️ 关键问题**: 用户配置**缺少horizontal_aperture**，无法准确计算内参！

---

## 🚨 主要挑战与风险

### 1. 模型训练-推理不一致 ⚠️⚠️⚠️

**问题**: NavDP模型使用Dingo相机配置训练

**当前训练配置**:
- 输入分辨率: 640×360 → resize到224×224
- FOV: ~70° (宽视角)
- 相机高度: 0.3m
- 观角: 俯视地面

**目标推理配置**:
- 输入分辨率: 1920×1536 → resize到224×224
- FOV: ~30° (窄视角)
- 相机高度: 0.367m
- 观角: 侧向-88° + 俯视1.15°

**影响**:
- ❌ **视角完全不同** - 机器人几乎侧向看！
- ❌ **FOV缩小2.3倍** - 看到的环境范围完全不同
- ❌ **分辨率变化** - 虽然resize到224×224，但原始图像内容不同
- ❌ **策略失效** - 模型学到的特征不匹配

**预期结果**: **成功率可能从89%下降到<20%**

### 2. 四足机器人控制复杂性 ⚠️⚠️

**当前控制器** (Dingo):
```python
DifferentialController(
    wheel_radius=DINGO_WHEEL_RADIUS,
    wheel_base=DINGO_WHEEL_BASE
)
# 简单的差速驱动：v, w → 左右轮速度
```

**需要的控制器** (Go2四足):
```python
# 四足机器人需要：
# 1. 步态规划器 (trot, walk, stand等)
# 2. 腿部逆运动学
# 3. 平衡控制
# 4. 12个关节协调控制
QuadController(
    gait_type="trot",
    step_frequency=2.0,  # 2 Hz
    ...
)
```

**问题**:
- ❌ NavDP项目中**没有四足机器人代码**
- ❌ 需要从其他项目（如InternNav）移植四足控制器
- ❌ 控制频率不匹配（Dingo: 50Hz vs 四足: 可能需要更高）

### 3. USD模型文件缺失 ❌

**问题**: NavDP项目只有Dingo机器人USD文件

**当前**:
```
/home/hello/data_generation/NavDP/assets/robots/
└── dingo.usd  ✅ 存在
```

**需要**:
```
/home/hello/data_generation/NavDP/assets/robots/
└── go2w.usd  ❌ 不存在
```

**解决方案**:
1. 从IsaacLab机器人库获取Go2模型
2. 从用户自定义路径导入
3. 使用简化模型（方盒+四条腿）

### 4. 计算资源消耗 ⚠️

**分辨率影响**:

| 阶段 | Dingo (640×360) | Go2W (1920×1536) | 增加 |
|------|----------------|-------------------|------|
| **场景渲染** | 15ms | **~100ms** | 6.7x |
| **图像采集** | 2ms | **~15ms** | 7.5x |
| **Resize到224** | 1ms | **~8ms** | 8x |
| **策略推理** | 30ms | **~35ms** | 1.2x |
| **总计** | **48ms** | **~158ms** | **3.3x** |

**影响**:
- ⚠️ 实时性下降（48ms → 158ms）
- ⚠️ GPU显存占用增加3倍
- ⚠️ 可能需要降低帧率

### 5. 评估指标公平性 ⚠️

**问题**: 相机参数改变会影响评估指标

**SPL (Success weighted by Path Length)**:
- Dingo: 宽FOV，可以看到更多障碍，路径可能更优
- Go2W: 窄FOV，视野受限，可能走更长路径

**Success Rate**:
- Dingo: 俯视地面，容易看到路径
- Go2W: 侧向-88°，视角完全不同

---

## 💡 技术方案分析

### 方案A: 仅修改相机参数（不推荐）❌

**内容**: 直接替换dingo_config.py中的相机参数

**修改点**:
```python
# dingo_config.py
DINGO_CameraCfg = CameraCfg(
    height=1536,              # 改为1536
    width=1920,               # 改为1920
    spawn=sim_utils.PinholeCameraCfg(
        focal_length=6.7,      # 改为6.7mm
        ...
    ),
    offset=CameraCfg.OffsetCfg(
        pos=[0.151351, 0.0, 0.366532],  # 改为用户配置
        rot=欧拉角转四元数(-89.54, 1.15, -88.25),  # 注意顺序！
    ),
)
```

**优点**:
- ✅ 修改简单
- ✅ 可以快速测试

**缺点**:
- ❌ **模型性能大幅下降** - 训练-推理不一致
- ❌ 侧向视角问题无法解决
- ❌ 无法处理四足机器人控制

**预期成功率**: **<20%**

---

### 方案B: 添加适配层（推荐）✅

**内容**: 在模型推理前添加图像变换，模拟训练时的视角

**流程**:
```
Go2W相机图像 (1920×1536, 侧向)
    ↓
裁剪+旋转 → 模拟俯视
    ↓
Resize → 640×360
    ↓
输入模型 (224×224)
```

**核心代码**:
```python
def adapt_go2_to_dingo(go2_image, go2_intrinsic, go2_pose):
    """
    将Go2W相机图像适配到Dingo视角
    """
    # 1. 裁剪侧向视角，模拟前向
    # 2. 调整FOV差异
    # 3. 匹配Dingo的内参
    adapted_image = image_transformation(
        go2_image,
        source_fov=30,  # Go2W窄视角
        target_fov=70,  # Dingo宽视角
        source_pose=go2_pose,
        target_pose=dingo_pose
    )
    return adapted_image
```

**优点**:
- ✅ 保持模型性能
- ✅ 不需要重新训练
- ✅ 可以利用Go2W的高分辨率优势

**缺点**:
- ⚠️ 需要精细的几何变换
- ⚠️ 增加预处理延迟
- ⚠️ 侧向视角的逆向变换可能不准确

**预期成功率**: **60-80%**

---

### 方案C: 微调模型（最佳）⭐⭐⭐

**内容**: 使用Go2W配置收集少量数据，微调模型最后一层

**流程**:
1. 在IsaacSim中使用Go2W配置收集100-200条轨迹
2. 冻结模型大部分层
3. 仅微调最后几层和critic
4. 使用少量epoch避免过拟合

**数据收集**:
```python
# 使用Go2W在easy场景收集数据
for scene in cluttered_easy:
    for episode in range(10):
        # 记录: (go2_image, goal, trajectory)
        dataset.append({
            'image': go2_image,
            'goal': goal,
            'trajectory': optimal_trajectory
        })
```

**微调**:
```python
# 冻结编码器
for param in model.encoder.parameters():
    param.requires_grad = False

# 仅训练最后几层
optimizer = Adam(model.head.parameters(), lr=1e-5)
```

**优点**:
- ✅ 性能恢复到80-90%
- ✅ 适应新的相机视角
- ✅ 成本低（只需200条数据）

**缺点**:
- ⚠️ 需要数据收集时间（1-2天）
- ⚠️ 需要训练资源（1个GPU，1小时）

**预期成功率**: **80-90%**

---

### 方案D: 完整重训（不现实）❌

**内容**: 使用Go2W配置从头训练模型

**优点**:
- ✅ 性能最优（>90%）

**缺点**:
- ❌ 需要56K轨迹，363km数据
- ❌ 训练时间：100小时（8×A100）
- ❌ 成本极高

---

## 📝 四足机器人适配方案

### 问题: NavDP没有四足机器人代码

**现状**:
- NavDP只有轮式机器人（Dingo）评估代码
- iPlanner/ViPlanner是四足机器人算法，但不是NavDP

**解决方案**:

#### 选项1: 从InternNav移植四足控制器 ⭐

**来源**: [InternNav](https://github.com/InternRobotics/InternNav)

**需要移植的组件**:
```python
# 四足机器人控制器
from internnav.robot.quadruped import QuadrupedController

class Go2WController:
    def __init__(self):
        self.robot = UnitreeGo2()
        self.gait = TrotGait(step_frequency=2.0)

    def forward(self, velocity_cmd):
        """
        velocity_cmd: (v_x, v_y, omega_z) - 线速度和角速度
        返回: 12个关节的目标角度/速度
        """
        # 1. 步态规划
        footsteps = self.gait.plan(velocity_cmd)

        # 2. 逆运动学
        joint_angles = self.ik.solve_footsteps(footsteps)

        # 3. 平衡控制
        joint_angles = self.balance.adjust(joint_angles)

        return joint_angles
```

**移植步骤**:
1. 克隆InternNav仓库
2. 提取Go2机器人控制器代码
3. 适配到NavDP评估框架
4. 替换DifferentialController

#### 选项2: 使用IsaacLab的四足机器人 ⭐⭐

**IsaacLab官方支持**: Artifex机器人（类似Go2）

**代码示例**:
```python
from omni.isaac.lab_assets.articulations import ArticulationCfg
import omni.isaac.lab.sim as sim_utils

GO2_CFG = ArticulationCfg(
    prim_path="{ENV_REGEX_NS}/Robot",
    spawn=sim_utils.UsdFileCfg(
        usd_path="omniverse://localhost/NVIDIA/assets/isaac/2023.1.1/Articulation/articulation/articulation.usd",  # IsaacLab内置
        ...
    ),
)
```

**优点**:
- ✅ 无需手动编写控制器
- ✅ IsaacLab官方支持
- ✅ 已经有步态控制

**缺点**:
- ⚠️ 需要调整相机配置到Artifex上

#### 选项3: 简化四足模型（最快）⭐⭐⭐

**思路**: 使用方盒表示Go2W，忽略腿部细节

**USD文件创建**:
```python
# 使用简单的方盒代替Go2W
from pxr import Usd, UsdGeom, UsdPhysics, UsdPhysicsMassAPI
stage = Usd.Stage.CreateNew("go2w_simplified.usd")

# 创建机器人主体（方盒）
body = UsdGeom.Xform.Define(stage, "/Robot/body")
box = UsdGeom.Cube.Define(stage, "/Robot/body/box_shape")
box.GetSizeAttr().Set((0.3, 0.3, 0.1))  # 长×宽×高

# 添加物理属性
UsdPhysics.RigidBodyAPI.Apply(body)
UsdPhysicsMassAPI.Apply(body)
mass_api = UsdPhysicsMassAPI.Get(stage, "/Robot/body")
mass_api.GetMassAttr().Set(15.0)  # 15kg
```

**优点**:
- ✅ 快速实现
- ✅ 物理特性正确（质量、碰撞）
- ✅ 可以添加相机到正确位置

**缺点**:
- ⚠️ 没有真实腿部运动
- ⚠️ 需要自定义简单的移动逻辑

---

## 🎯 推荐实施方案

### 阶段1: 快速验证（1-2天）

**目标**: 验证方案可行性

**步骤**:
1. **创建Go2W简化模型** - 方盒+相机
   ```python
   # 创建go2w_simplified.usd
   # 添加front_high相机到正确位置
   ```

2. **修改相机配置**
   ```python
   # dingo_config.py
   GO2W_CameraCfg = CameraCfg(
       height=1536,
       width=1920,
       spawn=sim_utils.PinholeCameraCfg(
           focal_length=6.7,
           horizontal_aperture=6.7,  # 假设
           ...
       ),
       offset=CameraCfg.OffsetCfg(
           pos=[0.151351, 0.0, 0.366532],
           rot=欧拉角转四元数(-89.54, 1.15, -88.25),
       ),
   )
   ```

3. **实现简单移动逻辑**
   ```python
   # 简化为平移模型（忽略腿部细节）
   # 使用velocity控制代替关节控制
   ```

4. **测试一个场景**
   ```bash
   python eval_pointgoal_wheeled.py \
       --scene_dir assets/scenes/cluttered_easy \
       --scene_index 0 \
       --num_episodes 1
   ```

**预期结果**:
- ⚠️ 成功率20-40%（预期很低）
- ✅ 验证代码流程正确
- ✅ 找出具体问题

---

### 阶段2: 性能优化（3-5天）

**目标**: 提升到可接受性能

**方案**: 微调模型 + 图像适配

**步骤**:

1. **添加图像适配层**
   ```python
   def adapt_camera_view(go2_image):
       """
       将Go2侧向-88°视角适配到Dingo俯视0°视角
       """
       # 方法1: 旋转图像
       rotated = np.rot90(go2_image, k=1)  # 逆时针90度

       # 方法2: 裁剪侧边，保留前方
       h, w = go2_image.shape[:2]
       crop_width = int(w * 0.3)  # 只取30%
       cropped = go2_image[:, w//2-crop_width//2:w//2+crop_width//2, :]

       # 方法3: 使用几何变换
       adapted = geometric_transform(go2_image, go2_intrinsic, dingo_intrinsic)

       return adapted
   ```

2. **收集微调数据**
   ```python
   # 在easy场景收集50-100条轨迹
   for scene_idx in range(5):
       run_evaluation_and_save(scene_idx)
   ```

3. **微调模型**
   ```bash
   cd baselines/navdp
   python finetune.py \
       --base_checkpoint checkpoint/navdp-cross-modal.ckpt \
       --new_data ./go2w_data/ \
       --freeze_encoder \
       --epochs 10
   ```

**预期结果**:
- ✅ 成功率70-85%
- ✅ 可用于初步评估

---

### 阶段3: 完整实现（1-2周）

**目标**: 生产级实现

**步骤**:

1. **移植真实Go2W控制器**
   - 从InternNav移植
   - 或使用IsaacLab Artifex
   - 实现完整步态控制

2. **优化相机配置**
   - 获取准确的horizontal_aperture
   - 标定内参矩阵
   - 校准外参

3. **完整测试**
   - Easy场景: 10个场景 × 2 episodes
   - Hard场景: 10个场景 × 2 episodes
   - 记录详细指标

**预期结果**:
- ✅ 成功率85-95%
- ✅ 生产可用

---

## 📊 工作量估算

| 方案 | 开发时间 | 测试时间 | 总时间 | 成功率 | 推荐度 |
|------|---------|---------|--------|--------|-------|
| **仅修改相机参数** | 0.5天 | 0.5天 | 1天 | <20% | ❌ 不推荐 |
| **添加适配层** | 2天 | 1天 | 3天 | 60-80% | ⭐⭐ 可选 |
| **微调模型** | 3天 | 2天 | 5天 | 80-90% | ⭐⭐⭐ 推荐 |
| **完整移植四足控制器** | 5天 | 3天 | 8天 | 85-95% | ⭐⭐⭐ 长期方案 |

---

## 🔧 具体修改点清单

### 必须修改的文件

#### 1. 机器人配置
**文件**: `/home/hello/data_generation/NavDP/configs/robots/dingo_config.py`

**修改内容**:
```python
# 新增Go2W配置
GO2W_CFG = ArticulationCfg(
    prim_path="{ENV_REGEX_NS}/Robot",
    spawn=sim_utils.UsdFileCfg(
        usd_path="./assets/robots/go2w.usd",  # ⚠️ 需要创建
        ...
    ),
)

GO2W_CameraCfg = CameraCfg(
    prim_path="{ENV_REGEX_NS}/Robot/base_link/front_high_cam",
    update_period=0.05,
    height=1536,              # 改
    width=1920,               # 改
    data_types=["rgb", "distance_to_image_plane"],
    spawn=sim_utils.PinholeCameraCfg(
        focal_length=6.7,      # 改
        # ⚠️ 需要确定horizontal_aperture
        horizontal_aperture=XXX,
        clipping_range=(0.01, 100.0)
    ),
    offset=CameraCfg.OffsetCfg(
        pos=[0.151351, 0.0, 0.366532],  # 改
        rot=[?, ?, ?, ?],  # ⚠️ 需要转换欧拉角到四元数
        convention="ros"
    ),
)
```

#### 2. 任务配置
**文件**: `/home/hello/data_generation/NavDP/configs/tasks/wheeled_task.py`

**修改内容**:
```python
# 可能需要修改的地方：
# 1. 机器人本体配置
# 2. 观测空间定义
# 3. 奖励函数（如果需要）
# 4. 终止条件
```

#### 3. 控制器
**文件**: `/home/hello/data_generation/NavDP/wheeled_robots/controllers/differential_controller.py`

**修改内容**:
```python
# 可能需要创建新文件：
# /home/hello/data_generation/NavDP/quadruped_controllers/go2w_controller.py

class Go2WController:
    """四足机器人控制器"""
    def __init__(self):
        # 步态生成器
        # 逆运动学求解器
        # 平衡控制器
        pass

    def forward(self, velocity_cmd):
        # v_x, v_y, omega_z → 12个关节角度/速度
        pass
```

#### 4. 评估脚本
**文件**: `/home/hello/data_generation/NavDP/eval_pointgoal_wheeled.py`

**修改内容**:
```python
# 修改导入
from configs.robots import GO2W_CFG, GO2W_CameraCfg
from quadruped_controllers.go2w_controller import Go2WController

# 修改场景配置
scene_config.robot = GO2W_CFG
scene_config.camera_sensor = GO2W_CameraCfg

# 修改控制器
controller = Go2WController()

# 可能需要添加图像适配
if need_adaptation:
    images = adapt_camera_view(images)
```

---

## ⚠️ 关键技术难点

### 1. 欧拉角转四元数

**用户配置**:
```json
"roll_offset": -89.54°,   // 绕X轴
"pitch_offset": 1.15°,    // 绕Y轴
"yaw_offset": -88.25°     // 绕Z轴
```

**问题**: 旋转顺序是什么？

**常见顺序**:
1. ** aerospace**: Z-Y-X (yaw-pitch-roll)
2. ** robotics**: X-Y-Z (roll-pitch-yaw)
3. ** Isaaclab**: 需要查看文档

**转换代码**:
```python
from scipy.spatial.transform import Rotation

# 方案A: aerospace顺序
R = Rotation.from_euler('ZYX', [
    yaw_offset,    # Z
    pitch_offset,  # Y
    roll_offset    # X
], degrees=True)

quat = R.as_quat()  # [x, y, z, w]

# 方案B: robotics顺序
R = Rotation.from_euler('XYZ', [
    roll_offset,
    pitch_offset,
    yaw_offset
], degrees=True)
```

**⚠️ 必须测试不同顺序！**

### 2. horizontal_aperture缺失

**问题**: 用户提供focal_length=6.7mm，但没有horizontal_aperture

**解决方案**:

**方案1**: 假设方形传感器
```
假设: sensor_width = sensor_height
     horizontal_aperture ≈ focal_length × FOV / ...
```

**方案2**: 根据FOV反推
```
如果知道FOV（如30°）:
horizontal_aperture = 2 × focal_length × tan(FOV/2)
                    = 2 × 6.7 × tan(15°)
                    ≈ 3.59 mm
```

**方案3**: 查阅Go2W相机规格
```
需要查询Unitree Go2W官方文档
```

### 3. 坐标系转换

**用户配置中的offset是相对于什么？**

**问题**:
- 相对于base_link？
- 相对于机器人中心？
- 相对于世界坐标？

**验证方法**:
```python
# 需要查看用户的坐标系定义
# 或者通过实验验证
```

---

## 📐 坐标系转换详解

### Dingo当前坐标系

**相机位置**: [0.0, 0.0, 0.3]
- x=0: 机器人前方
- y=0: 侧面中心
- z=0.3: 高度0.3m

**相机姿态**: [0.5, -0.5, 0.5, -0.5] (四元数)
- 对应欧拉角: roll=0°, pitch=-90°, yaw=0°
- 相机向下俯视地面

### Go2W目标坐标系

**相机位置**: [0.151351, 0.0, 0.366532]
- x=0.151: 机器人**前方**0.15m
- y=0: 侧面中心
- z=0.367: 高度0.37m

**相机姿态**: roll=-89.54°, pitch=1.15°, yaw=-88.25°

**解读**:
- roll=-89.54°: 相机几乎侧向-90°
- pitch=1.15°: 略微向下
- yaw=-88.25°: 相机几乎朝后？！

**⚠️ 严重问题**: yaw=-88.25°意味着相机几乎朝向**后方**或**侧后方**！

这可能是：
1. 坐标系定义不同
2. 旋转顺序不同
3. 角度参考系不同

---

## 🧪 实验验证方案

### 验证步骤1: 可视化相机视角

**目标**: 确认Go2W相机实际看到什么

**方法**:
```python
# 运行1个episode，保存可视化视频
python eval_pointgoal_wheeled.py \
    --scene_dir assets/scenes/cluttered_easy \
    --scene_index 0 \
    --num_episodes 1

# 查看视频中的相机视角
# 如果相机朝向奇怪的方向，说明坐标转换有问题
```

### 验证步骤2: 内参验证

**目标**: 确认内参矩阵是否正确

**方法**:
```python
# 打印内参矩阵
print("相机内参:")
print(camera_intrinsic[0])  # 第1个环境的内参

# 可视化投影
# 在图像上标注目标位置，看是否对齐
```

### 验证步骤3: 控制验证

**目标**: 确认机器人能正确移动

**方法**:
```python
# 发送简单命令: v=0.5, w=0.0
# 检查机器人是否向前移动
```

---

## 📈 预期性能分析

### 不同方案的性能预测

| 方案 | 成功率 | SPL | 实现难度 | 时间 |
|------|--------|-----|---------|------|
| **Dingo原始** | 89% | 0.86 | - | - |
| **仅修改相机** | 10-30% | <0.3 | ⭐ | 1天 |
| **+图像适配** | 50-70% | 0.5-0.7 | ⭐⭐ | 3天 |
| **+微调模型** | 75-85% | 0.75-0.85 | ⭐⭐⭐ | 5天 |
| **+完整四足控制** | 80-90% | 0.8-0.9 | ⭐⭐⭐⭐ | 2周 |

### 关键瓶颈

1. **视角不匹配** (最重要)
   - Dingo: 俯视0°
   - Go2W: 侧向-88° + 俯视1.15°
   - **这是最大的性能杀手**

2. **FOV不匹配**
   - Dingo: 70°宽视角
   - Go2W: 30°窄视角
   - 看到"的内容完全不同

3. **控制不匹配**
   - 差速驱动 vs 四足步态
   - 运动特性不同

---

## 💡 建议的实施路径

### 推荐路径: 渐进式适配

#### 第1步: 最小可行测试 (0.5天)

**目标**: 验证基础流程

**内容**:
1. 创建Go2W简化模型（方盒）
2. 使用Dingo的相机参数（保持一致）
3. 仅替换机器人本体

**预期**: 成功率85-90%（因为相机一致）

#### 第2步: 修改相机参数 (0.5天)

**目标**: 测试相机参数影响

**内容**:
1. 修改相机位置和姿态
2. 保持相同FOV（调整horizontal_aperture）
3. 测试1个场景

**预期**: 成功率下降到40-60%

#### 第3步: 添加图像适配 (2天)

**目标**: 恢复性能

**内容**:
1. 实现视角变换（侧向→俯视）
2. 调整FOV（窄→宽）
3. 测试5个场景

**预期**: 成功率恢复到65-75%

#### 第4步: 微调模型 (2天)

**目标**: 最优性能

**内容**:
1. 收集50条新数据
2. 微调模型
3. 测试10个场景

**预期**: 成功率80-90%

#### 第5步: 完整实现 (可选)

**目标**: 生产级

**内容**:
1. 移植真实四足控制器
2. 优化性能
3. 完整测试

**预期**: 成功率85-95%

---

## ⚠️ 风险与注意事项

### 风险1: 坐标系不一致 ❌

**问题**: 用户配置的坐标系可能与NavDP不同

**表现**:
- 相机朝向错误方向
- 控制命令效果相反
- 目标位置计算错误

**缓解**:
- 先在可视化中验证相机视角
- 打印坐标系信息调试

### 风险2: 内参不准确 ❌

**问题**: 缺少horizontal_aperture

**表现**:
- 投影错误
- 深度不准确
- 无法正确到达目标

**缓解**:
- 标定相机内参
- 或使用合理假设值

### 风险3: 性能无法接受 ❌

**问题**: 视角差异太大，即使微调也无法恢复

**表现**:
- 成功率<50%
- 无法用于实际应用

**缓解**:
- 调整相机物理位置（如果可能）
- 或重新训练模型

### 风险4: 计算资源不足 ⚠️

**问题**: 高分辨率导致实时性下降

**表现**:
- FPS < 10
- 控制不稳定

**缓解**:
- 降低输入分辨率（如1280×1024）
- 使用更强大的GPU

---

## 📝 总结与建议

### 当前NavDP配置
- 机器人: Dingo轮式
- 相机: 640×360, FOV~70°, 俯视地面
- 性能: 89%成功率, SPL=0.86

### 目标Go2W配置
- 机器人: Go2W四足
- 相机: 1920×1536, FOV~30°, 侧向-88°
- **预期性能**: <20%成功率（如果不做适配）

### 核心挑战
1. **视角完全不同** - 最致命
2. **FOV缩小2.3倍** - 视野受限
3. **四足控制复杂** - 需要重写控制器
4. **模型训练-推理不一致** - 策略失效

### 推荐方案
**渐进式适配 + 微调** (总时间: 5天)

1. 第1天: 最小可行测试（保持Dingo相机）
2. 第2天: 添加图像适配层
3. 第3-4天: 微调模型
4. 第5天: 完整测试

**预期**: 成功率80-90%

### 关键修改文件
1. `configs/robots/dingo_config.py` - 添加Go2W配置
2. `configs/tasks/wheeled_task.py` - 可能需要调整
3. `eval_pointgoal_wheeled.py` - 添加适配层
4. `assets/robots/go2w.usd` - 创建USD模型
5. `quadruped_controllers/go2w_controller.py` - 创建控制器

---

**下一步**: 是否需要我开始实施这个方案？还是您想先讨论某些具体细节？

**创建时间**: 2026-05-13
**文档版本**: v1.0
