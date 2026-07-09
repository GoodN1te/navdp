# NavDP 视频黑屏问题分析与修复方案

## 📋 问题描述

生成的可视化视频背景几乎全黑：

| 场景类型 | 平均亮度 | 黑色像素占比 | 视觉效果 |
|---------|---------|-------------|---------|
| **Cluttered场景** | 19-38 | ~80% | 很暗，但隐约可见内容 |
| **InternScenes场景** | 3-4 | 97% | 几乎全黑，看不清 |

## 🔍 根本原因

### 1. Headless模式渲染限制

评估脚本使用 `headless=True`:
```python
app_launcher = AppLauncher(headless=True, enable_cameras=True)
```

**影响**:
- 禁用了高级渲染特性（路径追踪、全局光照等）
- 使用简化的光栅化渲染
- 没有环境光遮蔽和间接光照

### 2. 场景光照配置差异

**Cluttered场景**:
- 合成场景，材质有自发光属性
- 简单几何形状有基础反射
- 亮度：19-38（勉强可见）

**InternScenes场景**:
- 真实扫描场景，依赖环境光照
- USD文件中可能缺少环境光设置
- 亮度：3-4（几乎全黑）

### 3. 相机曝光设置

相机传感器可能使用默认曝光设置，在低光照环境下无法正确曝光。

## 🛠️ 修复方案

### 方案1: 添加环境光照（推荐）

在场景加载后添加环境光和天空盒：

```python
# 在评估脚本中添加（约150行，env.reset()之后）
import omni.lights.utils as light_utils

def add_environment_lights():
    """添加环境光照和远光"""
    # 添加环境光（Ambient Light）
    ambient_light = light_utils.create_light(
        light_type="ambient",
        intensity=500.0,  # 环境光强度
        color=(1.0, 1.0, 1.0)  # 白色光
    )

    # 添加远光（Directional Light - 模拟太阳光）
    distant_light = light_utils.create_light(
        light_type="distant",
        intensity=10000.0,  # 远光强度
        color=(1.0, 1.0, 1.0),  # 白色光
        position=(0, 0, 10),
        target=(0, 0, 0),
        temperature=6500  # 日光色温
    )

    # 添加半球光（Hemisphere Light）
    hemisphere_light = light_utils.create_light(
        light_type="sphere",
        intensity=1000.0,
        color=(0.8, 0.9, 1.0),  # 天空蓝色调
        position=(5, 5, 10),
        radius=0.5
    )

# 在env.reset()之后调用
env.reset()
add_environment_lights()
```

### 方案2: 修改相机传感器配置

调整相机曝光设置：

```python
# 在配置中修改相机参数
camera_sensor_config = CameraCfg(
    prim_path="{ENV_REGEX_NS}/Robot/base/camera_sensor",
    update_period=0.1,
    height=360,
    width=640,
    data_types=["rgb", "depth"],
    exposure=1.0,  # 增加曝光
    gain=2.0,      # 增增益
    color_grading={
        " saturation": 1.2,  # 增加饱和度
        "contrast": 1.1,    # 增加对比度
    }
)
```

### 方案3: 使用非Headless模式（次优）

关闭headless模式但保持后台运行：

```python
# 修改启动参数
app_launcher = AppLauncher(
    headless=False,  # 启用完整渲染
    enable_cameras=True
)
```

**缺点**: 需要显示连接，资源消耗更大

### 方案4: 图像后处理（临时方案）

对生成的视频进行亮度增强：

```python
# 在保存视频前增强图像
def enhance_image(image):
    """增强图像亮度和对比度"""
    # 转换为float
    img_float = image.astype(np.float32) / 255.0

    # Gamma校正
    gamma = 0.6
    img_enhanced = np.power(img_float, gamma)

    # 增加亮度
    img_enhanced = img_enhanced * 1.5

    # 裁剪到[0,1]
    img_enhanced = np.clip(img_enhanced, 0.0, 1.0)

    # 转回uint8
    return (img_enhanced * 255).astype(np.uint8)
```

## 📊 预期效果

### 修复前（当前状态）
- InternScenes场景: 亮度3-4，几乎全黑
- Cluttered场景: 亮度19-38，很暗

### 修复后（预期）
- InternScenes场景: 亮度80-120 ✅
- Cluttered场景: 亮度100-150 ✅
- 清晰可见场景内容、机器人轨迹和目标

## 🎯 推荐实施步骤

1. **立即修复**: 使用方案1（添加环境光）
   - 修改评估脚本
   - 在env.reset()后添加光照设置
   - 重新生成视频

2. **验证**: 测试一个场景
   - 运行一个InternScenes场景
   - 检查视频亮度
   - 确认内容可见

3. **批量重新生成**: 修复后重新评估所有场景

## ⚠️ 注意事项

1. **光照强度需要调试**
   - 不同场景可能需要不同光照参数
   - 建议先测试几个典型场景

2. **性能影响**
   - 添加光源会增加计算量
   - 可能略微降低评估速度

3. **一致性**
   - 确保所有场景使用相同光照设置
   - 保证评估的公平性

## 📝 相关文件

- 评估脚本: `/home/hello/data_generation/NavDP/eval_pointgoal_wheeled.py`
- 配置文件: `/home/hello/data_generation/NavDP/configs/scenes/default_scene.py`
- 视频目录: `/home/hello/data_generation/NavDP/pointgoal_navdp_*/`

---

**问题严重程度**: 高 - 影响所有可视化结果
**优先级**: 紧急 - 需要立即修复
**预计修复时间**: 30分钟（包括重新生成视频）
