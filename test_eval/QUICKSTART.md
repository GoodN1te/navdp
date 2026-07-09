# NavDP 快速启动指南

## 最快 5 分钟测试

### 终端 1: 启动 NavDP 服务器
```bash
cd /home/hello/data_generation/NavDP/test_eval
bash start_navdp_server.sh
```

等待服务器启动完成 (看到 Flask running 提示)

### 终端 2: 运行评估
```bash
cd /home/hello/data_generation/NavDP/test_eval
bash eval_pointgoal.sh 0 1
```

## 完整测试流程

### 1. 单场景快速测试 (推荐先做)
```bash
# 测试一个简单场景，1个回合
bash eval_pointgoal.sh 0 1
```

### 2. 多场景测试
```bash
# 测试所有简单场景，每个1个回合
for i in {0..9}; do
    bash eval_pointgoal.sh $i 1
done
```

### 3. 不同任务类型测试
```bash
# PointGoal (点到点导航)
bash eval_pointgoal.sh 0 5

# ImageGoal (图像目标导航)
bash eval_imagegoal.sh 0 5

# NoGoal (无目标探索)
bash eval_nogoal.sh 0 5
```

### 4. 真实场景测试 (注意缩放)
```bash
# 修改 eval_pointgoal.sh 中的 SCENE_DIR 和 SCENE_SCALE:
# SCENE_DIR="/home/hello/data_generation/NavDP/assets/scenes/internscenes_home"
# SCENE_SCALE=0.01

bash eval_pointgoal.sh 0 1
```

## 场景数据说明

### Cluttered 场景 (合成场景)
- **cluttered_easy**: 10个简单场景 (索引 0-9)
- **cluttered_hard**: 10个困难场景 (索引 0-9)
- **缩放**: 1.0
- **用途**: 快速测试和算法开发

### InternScenes 场景 (真实场景)
- **internscenes_home**: 22个家庭场景
- **internscenes_commercial**: 22个商业场景
- **缩放**: 0.01 ⚠️ 重要!
- **用途**: 真实性能评估

## 常用命令

### 检查环境
```bash
# 检查 conda 环境
conda env list

# 检查场景数据
ls /home/hello/data_generation/NavDP/assets/scenes/

# 检查 checkpoint
ls /home/hello/data_generation/NavDP/checkpoint/
```

### 停止服务
```bash
# 停止 NavDP 服务器 (在终端1按 Ctrl+C)

# 或强制停止
pkill -f navdp_server.py
```

### 查看结果
```bash
# 查看 CSV 结果文件
ls -lt *.csv

# 查看生成的视频
ls -lt *.mp4
```

## 故障排除

### 问题 1: 服务器启动失败
```bash
# 检查端口是否被占用
lsof -i :8888

# 杀死占用端口的进程
kill -9 <PID>

# 使用其他端口
bash start_navdp_server.sh 9999
```

### 问题 2: 评估脚本报错
```bash
# 确认 conda 环境
conda activate isaaclab

# 确认场景存在
ls /home/hello/data_generation/NavDP/assets/scenes/cluttered_easy/easy_0/

# 查看详细错误
python eval_pointgoal_wheeled.py --help
```

### 问题 3: IsaacSim 无法启动
```bash
# 检查 IsaacSim 安装
conda activate isaaclab
python -c "import omni.isaac.lab; print('OK')"

# 重新安装 IsaacLab (如果需要)
cd /home/hello/data_generation/IsaacLab
./isaaclab.sh -i
```

## 性能基准

参考性能 (单 GPU, 场景 easy_0):
- **PointGoal**: ~10-30 秒/episode
- **ImageGoal**: ~15-40 秒/episode
- **NoGoal**: ~10-25 秒/episode

## 下一步

1. ✅ 完成快速测试
2. 📊 分析结果数据
3. 🎬 查看可视化视频
4. 🔧 调整参数优化性能
5. 📈 运行完整评估

详细文档请查看 [README.md](./README.md)
