# IROS 审稿意见

**论文标题**: Training-Free Safety Enhancement for Navigation Diffusion Policies via Depth-Aware Reranking and Emergency Recovery

**推荐决定**: Reject (borderline, 倾向于拒稿；如作为 Workshop 短文可考虑接收)

**总体评分**: 3/6 (Weak Reject)

---

## 一、论文总结 (Summary)

本文针对 Navigation Diffusion Policy (NavDP) 在杂乱场景下容易发生近距离前向碰撞的问题，提出了一种**训练无关 (training-free)** 的安全增强层，包含两个模块：

1. **深度感知候选轨迹重排序 (Depth-aware reranking)**：将深度图投影到局部 BEV，根据轨迹点到障碍物距离对 NavDP 生成的候选轨迹进行重打分；
2. **原始深度紧急恢复控制器 (Raw-depth emergency recovery)**：当中央下方 ROI 检测到近距离障碍时，执行短暂后退+转向动作。

在 Isaac Sim cluttered-hard 场景（199 有效 episode）上，成功率从 85.93% 提升至 96.98%，SPL 从 83.65% 提升至 94.53%。

---

## 二、优点 (Strengths)

1. **问题动机清晰**：准确指出了扩散策略在局部几何安全性上的不足，是一个实际存在的失败模式。
2. **方法简洁实用**：训练无关、可插拔部署，无需重新训练或采集数据，工程上有价值。
3. **实验闭环完整**：使用 Isaac Sim 官方 NavDP benchmark 进行了闭环评估，指标标准（SR / SPL）。
4. **诚实的失败分析**：作者明确讨论了方法的局限（如 goal-behind-obstacle 情况），学术态度端正。
5. **消融合理**：通过 NavDP → V1 → V1-E 的对比清晰隔离了两个模块各自的贡献。

---

## 三、主要问题 (Major Concerns)

### 1. **技术新颖性不足 (Novelty is limited)**

- 深度投影 → BEV → 轨迹碰撞代价，是导航文献中的经典操作 (e.g., DWA, TEB, MPPI-based rerankers)，本身没有方法创新。
- "后退+转向" 的紧急恢复几乎是所有经典移动机器人系统 (ROS `move_base` recovery behaviors, e.g., `rotate_recovery`, `clear_costmap_recovery`) 的标准配置。
- 论文本质上是把**传统 reactive 避障 + recovery 行为**套在扩散策略输出之外，缺少对"为何扩散策略这一新范式需要专门设计的安全层"的方法论洞见。建议作者与 CBF、MPC safety filter、DWA-style local rerankers 做具体对比与差异讨论。

### 2. **实验规模与说服力不足 (Insufficient experimental evidence)**

- **仅在一个 benchmark (NavDP Isaac Sim cluttered-hard)、10 个场景、199 个 episode**上评测，样本量对 IROS 主会偏薄。
- 缺少其他 baseline：例如经典 DWA/TEB reranker、朴素 "score - k·min_depth" 启发式、随机选择候选、以及最短距离候选，无法证明所提模块的必要性。
- 未在 **realistic InternScenes / HM3D / Gibson** 等场景验证泛化性，作者也自己承认这一点。
- 缺少**碰撞率 (collision rate)**、**平均近距离距离**、**触发误报率 (false-positive trigger rate)** 等更能反映"安全性"的指标。目前只报 SR/SPL，无法回答"是否真的更安全"。
- 缺少**真实机器人实验** (sim-to-real)，而 NavDP 原文强调 sim-to-real，本文只做 sim 内测试，说服力受限。

### 3. **超参数敏感性未分析 (Lack of sensitivity study)**

- λ=2.0, m=0.5m, d_near=0.8m, d_ctrl=0.45m, v_back=−0.15, ω=0.8, 12 步等阈值均为手工调参。
- 未提供任何**超参数敏感性实验**，读者无从判断方法在不同场景下的鲁棒性。这在 training-free 方法中尤为关键（因为无法通过训练自适应）。

### 4. **方法描述不完整 (Method details missing)**

- BEV 投影时如何处理**地面点** (floor points) 与**天花板点**？直接投影会把地面误当作障碍。
- 深度采样的分辨率、有效范围、相机外参处理未说明。
- 紧急恢复的**退出条件** (exit condition) 未描述：是固定 12 步后无条件退出，还是判断障碍解除？如果只是固定步数，可能反复陷入 recovery loop（在 hard_9 ep15 中似乎正是如此）。
- "left/right free space" 具体如何计算？"ambiguous" 的阈值是什么？
- 未讨论**与 MPC 控制器的交互**：切换 recovery 时是否会造成控制不连续？

### 5. **失败案例分析偏薄 (Failure analysis is superficial)**

- hard_1 ep16 中 V1-E 失败被简单归因为"随机性"，但两方法运行相同种子应可复现，未深入。
- hard_9 ep15 提到"V1 移动到障碍物但因终点距离小被判定成功"，这暴露了 **benchmark 评测指标本身的问题**，作者应指出并建议更严格的 SR 定义（如引入 collision-free 成功条件）。
- 未统计"reranking 改变选择的比例"、"紧急恢复触发后成功率" 等更细粒度的诊断数据。

### 6. **写作与排版问题 (Writing & presentation)**

- 摘要中数字有明显打字错误：`9.98%` 应为 `96.98%`。
- 公式编号 (1)-(10) 集中堆叠在页面末端，未在正文对应位置引用，排版异常。
- Algorithm 1 中 `arg max si` 应为 `arg max ŝ_i`。
- 参考文献中 NoMaD、ViNT 等缺少完整会议信息，格式不规范。
- 缺少**方法框图 (system diagram)** 和**定性可视化 (qualitative figures)**，读者难以直观理解 BEV 投影结果、reranking 前后差异、recovery 触发场景。
- 图表数量严重不足（全文仅两个数字表），对 IROS 会议论文而言偏少。

---

## 四、次要问题 (Minor Comments)

- Sec. III-B 中 x/y 方向定义与图示缺失，建议加入坐标系示意图。
- 公式 (3) 中 max(0, 1 − d/m) 是线性 hinge，是否尝试过指数或 quadratic barrier？
- 未讨论**计算开销**：BEV 投影 + K 条轨迹碰撞检查的实时性 (Hz)？
- 未讨论方法对**动态障碍物**的表现（当前 BEV 是瞬时的，未考虑时序）。
- "199 valid episodes" 的原因（hard_5 ep0 invalid）应更详细，是否可能引入选择偏差？
- Related Work 对 **safety filter for learned policies** (如 Model Predictive Safety Filter, Reachability-based Safety) 覆盖不足。
- 建议对比 **NoMaD 自带的轨迹选择机制**（也是扩散策略），讨论方法的可迁移性。

---

## 五、给作者的建议 (Suggestions for Revision)

1. **扩充 baseline**：至少加入 (a) 纯几何贪心 (min-depth heuristic)，(b) 传统 DWA reranker，(c) 无 recovery 的单模块对比。
2. **补充实验**：多 benchmark (HM3D/Gibson/InternScenes)、超参敏感性、碰撞率、触发统计、真实机器人 demo（哪怕小规模）。
3. **方法细化**：明确 BEV 地面滤除、recovery 退出条件、超参数选择方法（是否 grid search？）。
4. **加图**：系统框图、BEV 投影示例、成功/失败案例的第一视角+俯视图对比。
5. **重写讨论**：明确本方法与经典 recovery/DWA/CBF 的关系与差异，避免"重新发明轮子"的质疑。
6. **修改指标**：引入 collision-based strict SR，回应 hard_9 ep15 暴露的评价问题。

---

## 六、总体评价 (Overall Assessment)

本文解决了一个真实且实用的问题，方法简单有效，实验结果在其目标 benchmark 上确实带来了明显提升 (SR +11.05%)，工程价值值得肯定。但从 IROS 主会 (top-tier robotics conference) 的标准衡量，本工作在**方法新颖性、实验广度、真机验证、写作完整性**上均存在明显短板，两个模块本质上是经典技术在新载体 (diffusion policy) 上的直接组合，缺乏方法论上的深入贡献。

**建议**：

- **当前形式**：Reject for IROS main conference；
- **推荐去向**：适合投稿到 IROS/ICRA workshop（如 Safe Robot Learning, Embodied AI）或作为 RA-L 短文，若能补充真机实验与更广泛 benchmark，可考虑重投；
- **改进后**：若作者能在 6 个月内补齐上述实验与分析，本工作有潜力升级为一篇扎实的会议论文。

---

**审稿人置信度**: 4/5 (熟悉视觉导航与扩散策略领域)











# 论文改进方案：从 Weak Reject 到 Accept

下面我给你一份**系统性的改进路线图**，分为 **方法层面**、**实验层面**、**写作层面** 三大块，并给出**优先级**和**可执行的具体动作**。

---

## 一、总体策略：重新定位论文卖点

### 当前问题

你的论文卖点是"training-free safety layer"，但审稿人会觉得：**"这不就是把 DWA 套在扩散策略外面吗？"**

### 建议重新定位为以下 3 个方向之一（选一个主打）

| 方向                | 卖点                                                         | 适合投稿    |
| ------------------- | ------------------------------------------------------------ | ----------- |
| **A. 系统工程贡献** | 面向扩散导航策略的即插即用安全模块，重点做真机 + 多 benchmark | IROS / ICRA |
| **B. 方法论贡献**   | 提出扩散策略专属的"候选多样性 + 几何一致性"重排序框架        | RA-L / CoRL |
| **C. 分析性贡献**   | 系统性分析扩散导航策略的失败模式，安全层作为诊断工具         | RA-L / 短文 |

**我推荐方向 A**，因为你已经有 sim 实验基础，扩展成本最低。

---

## 二、方法层面改进 (Priority: High)

### 1. **升级 BEV 投影模块**（解决"太朴素"的批评）

**当前问题**：直接投影，未处理地面/天花板，未考虑时序。

**改进方案**：

```
(a) 地面滤除：使用 RANSAC 或高度阈值 (z < 0.05m) 去除地面点
(b) 高度过滤：只保留机器人碰撞高度范围内的点 (0.05 < z < 1.5m)
(c) 时序融合：维护 T=5 帧的 BEV 缓存，用 odometry 对齐，缓解视野盲区
(d) 不确定性建模：远距离深度点权重降低（深度噪声 ~ d²）
```

**写作时强调**：这些设计是"面向扩散策略输出特性的针对性优化"，而不是通用 DWA。

### 2. **重构 reranking 分数**（增加方法深度）

**当前**：`ŝ_i = s_i - λ·r_col(τ_i)`

**改进版**：

```
ŝ_i = s_i - λ₁·r_col(τ_i) - λ₂·r_progress(τ_i) + λ₃·r_diversity(τ_i)

其中：
- r_col: 碰撞风险（已有）
- r_progress: 朝向目标进展（避免选到安全但绕远的轨迹）
- r_diversity: 候选轨迹间的多样性惩罚（避免所有候选都指向同一障碍）
```

**关键创新点**：引入 **"候选集诊断" (Candidate Set Diagnosis)**：

- 当所有候选轨迹的 r_col 都很高时 → 说明扩散策略"陷入模式坍塌"
- 此时不再选"最不差"的候选，而是**主动触发 recovery**

这样 recovery 从"补丁"变成了**"基于候选集不确定性的原则性决策"**，方法论上更漂亮。

### 3. **改进 Emergency Recovery**（回应"就是 ROS recovery"的批评）

**当前**：固定 12 步后退 + 转向。

**改进方案**：

```
(a) 自适应退出条件：当 BEV 前方 1.5m 内无障碍 OR ρ_t < 0.1 时退出
(b) 转向方向优化：不用简单"哪边空"，而是用
    σ = argmax_σ ∈ {-1,+1} [free_space(σ) + w·align_with_goal(σ)]
(c) 循环检测：若同一位置 30s 内触发 ≥3 次 recovery，切换到"大范围随机探索"模式
(d) 平滑过渡：recovery 结束后，前 3 步用低速逐步交回 MPC，避免控制突变
```

### 4. **形式化"安全保证"**（拔高理论层次）

即使做不到严格证明，也可以在文中给出：

- **命题**：若 BEV 投影完整（无遮挡），且 r_col(τ) < ε，则轨迹 τ 在下一规划周期内 collision-free 的概率 ≥ 1-δ
- 讨论假设何时被违反（动态障碍、视野盲区、深度噪声）

审稿人会觉得"作者是认真思考过的"，而不只是工程 hack。

---

## 三、实验层面改进 (Priority: Very High)

### 1. **补充 Baseline**（最关键！）

必须加入至少 4 个 baseline 对比：

| Baseline                                            | 目的                                  |
| --------------------------------------------------- | ------------------------------------- |
| NavDP (原)                                          | 已有                                  |
| **NavDP + Min-Depth Heuristic**                     | 证明你的 BEV 不是"随便一个几何启发式" |
| **NavDP + Classical DWA Reranker**                  | 证明你比经典方法好                    |
| **NavDP + Learned Safety Critic (train一个小 MLP)** | 证明 training-free 的价值             |
| **NavDP + CBF-style Safety Filter**                 | 证明与控制理论方法可比                |
| **Ours (V1)**                                       | 深度 rerank                           |
| **Ours (V1-E)**                                     | 完整方法                              |

### 2. **补充 Metric**（回应"只有 SR/SPL 不够"）

新增以下指标：

```
- Collision Rate (CR): 每 episode 的碰撞次数
- Strict SR: 无碰撞完成的成功率（回应 hard_9 ep15 问题）
- Min-Clearance: 全轨迹最小障碍距离的均值
- Recovery Trigger Rate: 平均每 episode 触发次数
- Recovery Precision: 触发后确实避免碰撞的比例
- Latency: reranking + recovery 决策的平均耗时 (ms)
```

### 3. **扩展 Benchmark**（回应"实验单一"）

至少增加 **2 个**其他环境：

- **HM3D** (Habitat) 上的 PointNav
- **NavDP 的 InternScenes 场景**（作者已有的另一 split）
- 或 **Gibson** 简单场景

如果时间紧，至少扩展到 NavDP benchmark 的 **easy / medium / hard 全部难度**，而不是只有 hard。

### 4. **超参数敏感性分析**（必须补！）

给出至少 3 张图：

```
Figure: SR vs. λ (0, 1, 2, 3, 5, 10)
Figure: SR vs. m (0.2, 0.3, 0.5, 0.7, 1.0)
Figure: SR vs. d_ctrl (0.3, 0.4, 0.5, 0.6)
```

**关键**：证明方法在合理超参范围内 (λ∈[1,3]) 都能获得 >93% SR，说明**不敏感、易部署**。

### 5. **真机实验**（能加就加，加分巨大）

哪怕只做**一个简单 demo**：

- TurtleBot / Jackal + RealSense
- 3-5 个室内场景，每个 5-10 trials
- 报告定性视频 + 简单 SR 数字

**没有真机 → RA-L 都难过；有真机 → IROS 有戏。**

### 6. **失败案例的深入分析**

针对 hard_9 ep15（goal 在障碍后）：

- 可视化候选轨迹分布 → 证明扩散策略"模式坍塌"
- 提出"候选集诊断"信号（承接方法改进 #2）
- 讨论未来如何结合 global planner（引出 future work）

---

## 四、写作与呈现层面改进 (Priority: High)

### 1. **必加图表**

| 图                       | 内容                                                 |
| ------------------------ | ---------------------------------------------------- |
| **Fig. 1 (Teaser)**      | 展示典型场景：NavDP 撞墙 vs. 你的方法后退避让        |
| **Fig. 2 (System)**      | 系统框图：RGB-D → NavDP → Reranking + Recovery → MPC |
| **Fig. 3 (BEV vis)**     | 深度→BEV→候选轨迹→重排序结果的可视化                 |
| **Fig. 4 (Qualitative)** | 3-4 个典型 case 的第三人称+第一人称+BEV 三视图       |
| **Fig. 5 (Sensitivity)** | 超参数敏感性曲线                                     |
| **Fig. 6 (Failure)**     | hard_9 ep15 的候选轨迹分布分析                       |

### 2. **修正现有问题**

- 摘要 `9.98%` → `96.98%`
- Algorithm 1 中 `arg max s_i` → `arg max ŝ_i`
- 公式统一编号并在正文引用
- 参考文献补全会议信息

### 3. **重写 Related Work**

新增段落：**"Safety Filters for Learned Policies"**，讨论：

- Control Barrier Functions (CBF)
- Model Predictive Safety Filter
- Reachability-based safety
- 说明你的方法定位：**"面向多模态候选输出的策略（如扩散策略），传统单轨迹 safety filter 不适用"**

### 4. **重写 Introduction**

增加一个明确的**"Why diffusion policies need special safety treatment"**段落：

- 扩散策略生成多模态候选 → 存在"选择"问题（传统方法没有）
- 学习的 critic 可能忽视局部几何 → 需要几何后验
- 候选集可能整体偏差 → 需要 recovery 机制

**这样你的方法就有了"扩散策略专属"的合理性，而不是"通用避障"。**

---

## 五、具体执行时间表（假设 2 个月周期）

### Week 1-2：方法改进 + 代码实现

- 实现改进的 BEV 投影（地面滤除 + 时序融合）
- 实现候选集诊断信号
- 实现自适应 recovery 退出

### Week 3-4：Baseline 实现

- 实现 Min-Depth / DWA / Learned Critic 三个 baseline
- 在同一 benchmark 上跑通

### Week 5-6：大规模实验

- 全难度 (easy/medium/hard) × 200 episodes × 6 方法
- 新增所有 metric
- 超参数敏感性扫描

### Week 7：真机实验（如果有条件）

- 3-5 场景，录制视频

### Week 8：写作

- 重写 intro / related work
- 制作所有 figure
- 精修语言

---

## 六、投稿策略

改进后按以下优先级投稿：

1. **首选 RA-L**：8 页，允许更充分的实验描述，接收率高于 IROS
2. **次选 ICRA 2025**：主会 6 页
3. **保底 IROS Workshop**：如 "Safe Robot Learning" workshop

---

## 七、一句话总结

> **把论文从"给 NavDP 打了个补丁" 重新包装成 "系统性研究：扩散导航策略的安全性问题、诊断方法与恢复机制"，同时补齐 baseline、metric、真机实验，就能从 Weak Reject 上升到 Accept。**

需要我帮你**具体展开某一部分**（比如：帮你写改进版 Introduction、设计候选集诊断算法、或者列出真机实验清单），随时告诉我！