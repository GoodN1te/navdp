# 当前初稿的 IROS 风格审稿意见

审阅时间：2026-07-09

审阅文件：

- `paper/main.tex`
- `paper/main.pdf`
- 支撑状态与实验结果：`test_md/ACTIVE_STATUS.md`、`test_md/review_experiment_diagnostics.md`、`test_md/review_baselines_review_baselines_e10.md`、`test_md/review_sensitivity_review_sensitivity_e5.md`、`test_md/candidate_set_diagnostics_candidate_diag_e5.md`

论文标题：

> Training-Free Safety Enhancement for Navigation Diffusion Policies via Depth-Aware Reranking and Emergency Recovery

## 简短结论

推荐意见：**Weak Reject / Reject，即当前版本不建议投 IROS 主会**。

估计录用概率：

- **当前初稿直接投 IROS 主会**：约 **8-12%**。
- **如果补强写作、图片、完整方法细节、主表安全指标和统计检验，但不补新环境**：约 **18-25%**。
- **如果额外补一个环境或条件验证，例如 InternScenes、easy/medium/hard、front vs front_high，并补全 full-size baselines、strict/contact metrics 和更强 failure analysis**：约 **30-45%**。
- **Workshop 或短文型 workshop 投稿**：约 **45-65%**，因为工程结果有价值，故事也比较清楚。

按 IROS 类似 1-6 分制：**3/6，Weak Reject**。

审稿人置信度：**4/5**。我对方法和实验层面的判断较有把握；对最终录用概率的估计不可能精确，因为 IROS 不同 area 和不同 reviewer 的容忍度会变化。

## 领域定位

主要领域：robot learning / visual navigation / local planning。

方法类型：经验型机器人系统论文，核心是 training-free test-time safety supervisor。

论文成熟度：**早期修改稿，还不是 submission-ready**。当前初稿结构完整，也有真实实验数字，但仍明显像 AI 生成的第一版完整草稿：没有图，方法细节不够，相关工作偏薄，缺统计分析，实验解释压缩过度。

当前最适合的论文定位：

> 对 NavDP 类 candidate trajectory selection 失败模式的诊断研究，加上一个轻量 depth-based safety supervisor，用来区分 critic-selection errors 和 near-field candidate-set / BEV failures。

当前标题和摘要把论文包装成比较泛化的 "safety enhancement" 方法，这个范围对现有证据来说偏大。

## 主要优点

1. **问题真实且实用。** NavDP 会生成多个候选轨迹，但 learned critic 可能选择局部不安全轨迹。这是 diffusion navigation policy 中可信的失败模式。

2. **主实验结果在当前 benchmark 上不是微小提升。** 在 199 个有效 cluttered-hard episode 上，V1-E-Control 把 NavDP 从 171/199 提升到 193/199，SPL 从 0.8365 提升到 0.9453。

3. **当前初稿已经比旧版多了关键 baseline。** diagnostic subset 包含 Min-Depth、geometry-only、DWA-style、Safety Filter、CBF-style baseline。这已经回应了旧审稿意见中最明显的一类质疑。

4. **失败分析比较诚实。** 草稿明确承认 V1-E-Control 是局部方法，在 goal-behind-obstacle 且 candidate set 持续指向障碍物时会失败。

5. **方法有部署价值。** Training-free、test-time、低复杂度模块在机器人系统里有意义，前提是实验证据足够广。

## 致命 / 主要问题

### M1. 对 IROS 主会来说，方法新颖性仍然偏弱

两个核心组件都比较常见：

- 对 candidate trajectories 做 depth-to-BEV collision risk；
- 在 near-field obstacle 下执行固定 backward-turn recovery。

这不一定直接否定论文，但论文需要更清楚的智力贡献。现在看起来像是“把经典局部安全启发式加到 NavDP 外面”。IROS reviewer 很可能会问：这是不是一个实用工程补丁，而不是一个有新意的研究贡献？

最佳修改方向：

- 把论文重构为 **基于 NavDP candidate set 的失败诊断**：
  - critic-selection error：存在安全候选，但 learned critic 选了 risky candidate；
  - near-field BEV/candidate failure：candidate selection 本身不足，因此需要 raw-depth emergency recovery。
- 加一个紧凑的 failure taxonomy 图和 paired rescue/hurt 表。
- 避免声称一般意义上的 safety enhancement。更稳妥的说法是：**training-free diagnostic safety supervisor for candidate-based diffusion navigation**。

### M2. 方法描述和实现不够一致

当前论文中的方法描述干净但过于简化。一些会影响复现性的实现细节没有写，或者和代码不一致：

- `paper/main.tex` 第 167-175 行只说 back-project valid depth 并忽略 range 外点。实际实现还估计 ground-height mode，并保留高度带内点，默认 `min_height=0.15`、`max_height=1.50`。这很重要，否则地面点可能被当成障碍。
- 第 179-185 行把 collision risk 写成 waypoint average。实际实现是 `0.7 * max + 0.3 * mean` 的组合。这会显著改变轨迹选择行为。
- 第 194-203 行只描述 critic minus collision risk。代码还支持 normalized critic scores，以及一些 baseline/模式中的 progress、path、smoothness 项。最终 V1 可以保持简单，但论文需要明确哪些项在最终方法里启用，哪些只是 baseline 用。
- 第 210-236 行把 raw-depth emergency recovery 描述成 trigger 加 control override。但实现中还有 near-field emergency flags 和 candidate escape terms。当前写法容易让 V1-E 看起来比实际代码路径更简单。
- 第 234-236 行的 “side with more free space” 没有具体定义。实现里是用固定 ROI 的 left/right near-pixel fraction，并用 goal-y fallback。
- 第 282-285 行列出了一些阈值，但没有给出 ROI 边界、`rho_min`、depth stride、point height range、max obstacle points、max forward range 和 emergency hold 行为。

这是主要的可复现性问题。审稿人无法只根据论文复现方法。

### M3. 主实验还不足以支撑 “safety” 这个强说法

主表目前只在 199 个 episode 上报告 SR/SPL。更强的 safety metrics 只出现在 39 episode diagnostic subset 中。

如果标题里有 "Safety Enhancement"，主表至少应该包括：

- strict SR 或 collision-free SR；
- contact rate；
- fast-failure rate；
- emergency trigger rate；
- emergency success/hurt statistics；
- average control steps 或 path efficiency 影响。

当前问题：formal 199-episode run 的生成报告里，NavDP/V1 没有完整 contact/strict metrics。因此中心安全 claim 比成功率 claim 弱。

最佳修改方向：

- 用 contact logging 和 strict success 重新跑 formal hard10 e20 comparison。
- 主表改成 “Performance and Safety Metrics”，而不是只有 SR/SPL。
- 把 paired rescue/hurt counts 放进正文，而不是只放在 `test_md`。

### M4. 实验范围太窄

当前主要证据是：

- 一个任务：PointGoal；
- 一个模拟环境族：Isaac Sim cluttered-hard；
- 一个相机配置：front_high；
- 一个场景组：cluttered_hard hard_0 ... hard_9；
- 没有真实机器人；
- 还没有 InternScenes/home/commercial 验证。

如果论文声称对 navigation diffusion policies 有一般价值，这个实验范围对 IROS 来说偏薄。如果定位成经验诊断论文会好一些，但泛化证据仍然不够。

最低限度的补充：

1. 至少在另一个场景分布上评估三种方法：
   - 如果 InternScenes 安装修好，就用 InternScenes commercial/home；
   - 或者做 cluttered_easy + cluttered_hard full split；
   - 或者做 front vs front_high camera comparison。
2. 加一个小型 cross-condition table：
   - baseline、V1、V1-E；
   - SR、SPL、strict SR/contact；
   - 使用相同超参数，不重新调参。
3. 如果真实机器人做不了，至少加定性视频和明确的 sim-to-real limitation。

### M5. Baseline 有用，但样本小且比较不完全公平

diagnostic baselines 只在四个困难场景的 39 个有效 episode 上跑。作为诊断 subset 是有价值的，但不足以完全回应 “V1-E 只是调过参的 reactive controller” 这个质疑。

具体问题：

- DWA-style 和 CBF-style baselines 是 candidate-level adaptations，不是真正完整的 local planner/controller。论文已经正确说明 CBF-style 不是 formal continuous-time CBF，但比较时还要更谨慎。
- baseline subset 是从困难场景里挑出来的。用于 diagnostics 合理，但不能作为广泛 dominance 的证据。
- V1-E-Control 的大部分 headline gain 可能来自 raw-depth emergency controller，而不是 depth-aware reranking。当前 ablation 没有完全隔离 “controller-only” 和 “reranking-only plus emergency scoring”。

建议补充的 baseline / ablation：

- NavDP + raw-depth emergency controller only，不加 depth reranking。
- V1 + emergency candidate escape scoring，但没有 control override。
- V1 + fixed reverse-turn trigger，使用同样 raw-depth ROI，用来证明 candidate-aware 部分是否有必要。
- V1-E with adaptive exit vs fixed 12-step hold。
- 至少对 NavDP、CBF-style、V1、V1-E 做完整 199-episode comparison。

### M6. Sensitivity analysis 样本太小且选择性较强

当前 sensitivity table 只用三个困难场景、共 15 个 episode。它是有用的，但不能证明超参数真的鲁棒。另外，默认的 `lambda=2.0, m=0.50` 在 sensitivity table 里不是最好的 pure reranking setting：`lambda=2.0, m=0.35` 和 `lambda=5.0, m=0.50` 都达到 14/15，而默认只有 13/15。

Reviewer 可能会问：最终 setting 是否是在早期实验里调出来的？sensitivity 和主实验是否有场景/episode 重叠？

最佳修改方向：

- 明确说明超参数如何选择。
- 使用 held-out scenes，或者至少 held-out episodes 做 sensitivity。
- 加 confidence intervals，或者说明默认值不是单纯按最佳性能挑选。
- 如果保留 `m=0.50`，需要用 formal e20 结果解释，而不能只靠 e5 sensitivity table。

### M7. 缺少统计不确定性和 paired significance testing

主结果很有希望，但论文只报告点估计。

建议补充：

- SR 和 SPL 的 95% bootstrap confidence intervals。
- 对 success/failure 变化做 McNemar test 或 exact paired sign test：
  - V1 vs NavDP：formal run 中 rescued 8，hurt 1；
  - V1-E vs NavDP：rescued 25，hurt 3；
  - V1-E vs V1：rescued 18，hurt 3。
- 明确承认 V1 的提升比较温和，V1-E 的提升更强。

这会显著提高论文的说服力。

### M8. Failure analysis 仍然太 anecdotal

论文讨论了 hard_1 episode 16 和 hard_9 episode 15。这有用，但还太薄。

问题：

- hard_1 episode 16 被归因为 “closed-loop execution stochasticity and contact dynamics”，但如果没有重复运行支持，这个解释不够令人信服。
- hard_9 episode 15 暴露了指标问题：V1 可能因为 final point-goal distance 小而被计为成功，即使它移动到障碍物附近或撞上障碍。这应该推动论文把 strict SR/contact-free success 放进主表。
- 论文应该量化 hurt cases，而不仅是叙述两个例子。

建议：

- 加一个所有 V1-E hurt episodes 的表：hard_1 ep16、hard_9 ep7、hard_9 ep15，并列出 trigger status、contact status、min depth、是否 goal behind obstacle。
- 加一张四联图：RGB、depth ROI、BEV obstacle/candidates、selected action/recovery。
- 对 stochasticity claim，尽可能把这两个 hurt episodes 重跑 5-10 次。

### M9. 没有任何图，这是严重展示短板

对 IROS 来说，系统/导航论文没有图很难过审。当前草稿只有表和公式。

最低限度需要的图：

1. System diagram：RGB-D + goal -> NavDP candidates -> depth risk diagnosis -> rerank/recovery -> MPC/wheel command。
2. Method visualization：depth image、ROI、projected BEV obstacle points、reranking 前后 candidate trajectories。
3. Paired rescue example：NavDP/V1 failure vs V1-E success。
4. Failure example：goal-behind-obstacle / recovery loop。
5. 可选：使用 `test_md/figures/candidate_set_diagnostics_candidate_diag_e5.svg` 的 candidate-set diagnostics plot。

### M10. Related work 太浅

当前 related work 只是点名 visual navigation 和 diffusion policies，但没有充分讨论：

- classical local planners：DWA、TEB、MPC local planning；
- mobile robotics recovery behaviors；
- learned control 的 safety filters；
- model predictive safety filters / CBFs / reachability-style safety；
- 如有必要，补充 NavDP 之外的 diffusion navigation systems。

论文不需要写成长综述，但必须提前回应 “这是不是 DWA/recovery 的重新包装” 这个质疑。

## Reviewer Panel Summary

### EIC 视角

推荐：**Weak Reject**。

论文有有用结果，也有清楚的工程故事，但当前新颖性和实验证据低于 IROS 主会标准。更有效的路线是缩小 claim、加深实验分析，而不是过度包装方法。

### 方法学审稿人视角

推荐：**Major Revision / Weak Reject**。

实验设置基本有效，但范围太窄。最大的方法学缺口是主实验缺 safety metrics、没有 uncertainty/significance testing、sensitivity 太小、emergency controller 的关键 ablation 不足。

### 领域审稿人视角

推荐：**Weak Reject**。

论文和 robot learning / visual navigation 相关，但没有充分定位到 classical local planning 和 safety-filter literature。贡献应该写成 candidate-set failure diagnosis + lightweight supervisor，而不是泛化的新 safety method。

### 实用 / 跨领域审稿人视角

推荐：**Major Revision**。

方法简单、可部署，这是优点。但缺少真实环境或更广场景验证，使人难以判断它是否能离开当前 front_high cluttered-hard 设置。

### Devil's Advocate 视角

最强反对意见：

> 这个结果可能只是一个手动调参的 reactive recovery behavior 在特定 benchmark 上有效，而不是对 navigation diffusion policies 的一般贡献。V1 reranking 相比 NavDP 只净增 7 个成功 episode，且有时会 hurt；headline gain 大部分来自当 near-field obstacle 被检测到时直接 override learned controller。没有更广环境、strict safety metrics 和 controller-only ablation，论文无法证明 diffusion candidate-set structure 是必要的。同样的提升可能通过给很多 local navigation policies 加一个标准 obstacle-triggered reverse-turn behavior 获得。

修改版本必须正面击败这个反对意见。

## 具体修改路线图

### Priority 1：认真投 IROS 前必须修

1. **加图。**
   - 系统流程图。
   - BEV/candidate/rerank visualization。
   - 一个成功 rescue 例子和一个 failure case。

2. **让方法可复现。**
   - 写出所有 active hyperparameters。
   - 描述 ground/height filtering。
   - 修改 collision risk 公式，使其和实现一致；或者修改实现，使其和论文一致。
   - 描述 emergency ROI、side-selection、countdown hold 和 exit behavior。

3. **重新生成或重跑主实验 safety metrics。**
   - 主表应包含 strict SR/contact/fast fail/emergency ep。
   - 如果旧 NavDP/V1 run 缺 contact logging，建议重跑 formal comparison。

4. **加 paired statistical analysis。**
   - 对 rescue/hurt counts 做 McNemar 或 exact sign test。
   - 对 SR/SPL 做 bootstrap confidence intervals。

5. **加 controller-only ablation。**
   - NavDP + raw-depth emergency controller only。
   - 这是最重要的缺失 ablation，因为它检验 reranking 是否真的有贡献。

### Priority 2：强烈建议补

1. **跑一个更广的 generalization experiment。**
   - InternScenes 如果可用。
   - 否则 cluttered_easy/medium/hard 或 front vs front_high。
   - 使用同一套超参数。

2. **把 candidate-set diagnostics 提升到正文。**
   - 使用 critic unsafe rate、safe candidate ratio、no-safe/collapse metrics。
   - 解释 V1-E 不改善 candidate generation；它是在 raw-depth danger 下绕过 candidate selection。

3. **如果时间允许，跑 full-size CBF/DWA baselines。**
   - 至少在 199 formal episodes 上跑 CBF-style。
   - 如果做不到，明确把 39-episode table 标为 diagnostic，而不是 decisive。

4. **完善 failure taxonomy。**
   - critic-selection error；
   - BEV blind spot / near-field raw-depth hazard；
   - candidate-set collapse；
   - goal-behind-obstacle / global planning failure。

### Priority 3：如果想把论文质量再拔高，可以改方法

1. **让 emergency recovery 更有原则。**
   - 用 raw-depth danger 和 candidate-set risk/collapse 共同触发 recovery。
   - 加 adaptive exit condition，而不是固定 12 步。
   - 加 loop detection，避免反复 recovery。

2. **在论文里重命名 V1-E-Control。**
   - “Depth-Supervised Safety Supervisor” 或 “Depth-Aware Rerank + Emergency Recovery” 更清楚。
   - 避免让读者误以为它是 pure reranking。

3. **避免过宽 safety claims。**
   - 用 “local near-field safety supervision”，不要用泛化的 “safe navigation”。

## 建议的论文重定位

当前定位：

> Training-Free Safety Enhancement for Navigation Diffusion Policies

建议定位：

> Diagnosing and Mitigating Near-Field Failures in Navigation Diffusion Policies with Test-Time Depth Supervision

这个标题更稳，因为当前工作最强的是 diagnosis + mitigation，而不是一个新的通用 safety-control framework。

建议贡献写法：

1. 我们识别并量化 NavDP candidate selection 中的两类失败：critic-selection errors 和 near-field candidate/BEV failures。
2. 我们提出一个 training-free depth supervisor：当安全候选存在时 rerank candidate；当 candidate selection 不足时触发 raw-depth recovery。
3. 我们通过 paired rescue/hurt analysis、diagnostic baselines 和 failure-case visualization 展示 reranking 何时有效，以及 emergency recovery 何时必要。

## 最终建议

不要把当前初稿直接投 IROS 主会。结果有潜力，但论文还需要一轮实验和写作修改。

最高效的路线不是发明复杂新方法，而是：

1. 收窄 claim；
2. 加图；
3. 让方法描述和代码完全一致；
4. 在主实验里报告 safety metrics；
5. 加 controller-only 和 full-size CBF/DWA 对比；
6. 增加一个更广环境或相机条件验证。

如果完成这些修改，这篇可以变成一篇扎实的 robotics systems paper。否则，大概率会被认为是有用但验证不足的工程补丁。
