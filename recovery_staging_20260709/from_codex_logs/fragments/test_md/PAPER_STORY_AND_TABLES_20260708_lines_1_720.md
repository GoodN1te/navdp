# Paper Story and Current Tables

## 1. Working Title

Chinese:

```text
面向复杂障碍场景的深度感知测试时轨迹重排序导航扩散策略
```

English:

```text
Depth-aware Test-time Trajectory Re-ranking for Robust Navigation Diffusion Policy
```

## 2. One-sentence Idea

NavDP generates multiple candidate trajectories and selects one using its learned critic. We add a training-free depth-aware test-time re-ranking module that penalizes candidate trajectories close to obstacles observed in the current depth image.

## 3. Paper Motivation

The current baseline results show that NavDP can fail in cluttered hard scenes, especially under the `front_high` camera setting. This suggests that the learned critic may sometimes select a trajectory that has a high model score but is geometrically risky in the current depth observation.

The proposed method does not retrain NavDP. It keeps the original diffusion policy and only changes the trajectory selection stage at test time.

Original pipeline:

```text
RGB-D + point goal -> NavDP -> candidate trajectories -> learned critic -> selected trajectory -> MPC
```

Our pipeline:

```text
RGB-D + point goal -> NavDP -> candidate trajectories
                         |
                         +-> depth-based obstacle risk
                         |
                 critic score - depth risk
                         |
                  re-ranked trajectory -> MPC
```

## 4. Method

For each candidate trajectory, we compute:

```text
final_score = critic_score - lambda * collision_risk - beta * unknown_depth_risk
```

Current best setting:

```text
lambda = 2.0
collision_margin = 0.50
beta = 0.0
camera = front_high
```

Implementation:

- `utils_tasks/trajectory_reranker.py`
- `eval_pointgoal_wheeled.py --use_depth_rerank`

The depth image is converted into local BEV obstacle points. A candidate trajectory receives higher collision risk if its waypoints are close to the observed obstacle points.

### V2 Trial: Safety-progress gated re-ranking

The first version only uses depth-based obstacle risk. This is easy to explain but methodologically thin. V2 upgrades the test-time selector into a safety-progress trade-off:

```text
final_score =
    critic_score
    - lambda * collision_risk
    - beta * unknown_depth_risk
    + alpha * goal_progress
    + eta * path_efficiency
    - gamma * smoothness_risk
```

V2 also adds a safety gate. It does not always override the NavDP critic. It switches to another candidate only when the critic-selected trajectory has enough local collision risk and the alternative gives a meaningful risk reduction without losing too much goal progress.

Default V2 setting:

```text
mode = gated_progress
lambda = 2.0
collision_margin = 0.50
alpha = 0.30
eta = 0.05
gamma = 0.05
switch_margin = 0.02
switch_min_collision_drop = 0.05
trigger_collision = 0.10
max_progress_drop = 0.35
```

This gives a stronger paper story than pure depth re-ranking:

```text
Instead of blindly choosing the lowest-risk candidate, the selector keeps the learned critic in normal cases and only performs safety-aware correction when local depth geometry indicates that the critic trajectory is risky.
```

Pilot result:

```text
Scenes: hard_2, hard_5, hard_8, hard_9
NavDP: 15/20 success, SR=0.7500, SPL=0.7286
V1 Depth Rerank: 18/20 success, SR=0.9000, SPL=0.8777
V2 Gated Progress: 17/20 success, SR=0.8500, SPL=0.8246
```

Decision:

```text
Current V2 is not better than V1. It keeps the no-hurt property, but it misses the hard_2 recovery that V1 achieves. Do not use current V2 as the main method unless later tuning fixes this.
```

Qualitative diagnosis:

```text
In hard_2 episode 2, the robot starts almost face-to-face with a nearby obstacle. Baseline and V2 remain stuck near the initial pose and fail quickly. V1 is also slow and visibly struggles for about 12 seconds, but it eventually escapes and reaches the goal. This suggests that V1's gain comes partly from near-field obstacle escape, not only from smoother global trajectory choice.
```

This motivates a future recovery-focused variant:

```text
When the current depth image shows a very close frontal obstacle, the selector should prefer trajectories with immediate lateral clearance and should be allowed to override the critic more aggressively.
```

### V1.5: Safety-filter re-ranking

V1.5 keeps the useful depth risk from V1 but changes the selection rule from a soft penalty to a safety-constrained selector.

Instead of always maximizing:

```text
critic_score - lambda * collision_risk
```

V1.5 first builds a safe candidate set:

```text
S_safe = {tau_i | collision_risk(tau_i) <= threshold}
```

Then it selects:

```text
if S_safe is not empty:
    choose the candidate in S_safe with the highest NavDP critic score
else:
    choose the candidate with the lowest depth risk, using critic score only as a small tie-breaker
```

Default V1.5 setting:

```text
mode = safety_filter
collision_margin = 0.50
safety_collision_threshold = 0.20
safety_unknown_threshold = 1.0
fallback_critic_weight = 0.05
```

Why this may be better for the paper:

```text
V1 is a weighted-score heuristic. V1.5 is a constrained safety layer: it preserves the learned critic among locally safe trajectories and only overrides it when the selected trajectory violates the depth-based safety constraint.
```

Pilot result:

```text
Scenes: hard_2, hard_5, hard_8, hard_9
NavDP: 15/20 success, SR=0.7500, SPL=0.7286
V1 Depth Rerank: 18/20 success, SR=0.9000, SPL=0.8777
V2 Gated Progress: 17/20 success, SR=0.8500, SPL=0.8246
V1.5 Safety Filter: 17/20 success, SR=0.8500, SPL=0.8302
```

Decision:

```text
V1.5 is slightly better than V2, but still worse than V1. It does not recover hard_2 episode 2, which is the near-field obstacle escape case. Keep V1 Depth Rerank as the current main method.
```

### V1-E: Raw-depth emergency escape

The `hard_8` episode 3 video reveals a different failure mode: the RGB view shows a nearby front obstacle, but the BEV panels do not clearly show that obstacle. This means the current depth-to-BEV obstacle extraction can miss near-field hazards before re-ranking even sees them as collision risk.

V1-E keeps V1 as the base method and adds a raw-depth emergency trigger:

```text
if central/lower depth ROI contains enough pixels closer than 0.80 m:
    penalize early forward motion in the center lane
    reward immediate lateral displacement
```

This is not the current main method yet. It is a targeted diagnostic variant for near-field frontal obstacle failures.

Run command inside Docker:

```bash
cd /workspace/NavDP
bash test_eval/run_pointgoal_depth_emergency_pilot.sh
```

Default pilot:

```text
Scene: cluttered_hard/hard_8
Episodes: 3
Target video: fps_2.mp4
Video overlay: emg, near, minD
```

Decision rule:
Decision rule:

```text
If V1-E recovers hard_8 episode 3, it becomes a meaningful method extension.
If emg=0 during collision, tune the raw-depth ROI/threshold.
If emg=1 but it still collides, inspect whether NavDP generated any lateral escape candidates.
```

Follow-up diagnosis:

```text
hard_8 episode 3 has emg=1, near about 0.35, and minD about 0.31 m.
The obstacle is detected correctly, but the generated candidate trajectories are still mostly directed toward the obstacle and only differ by about 20-30 degrees.
This means pure re-ranking cannot solve the case unless the candidate generator proposes a stronger escape trajectory.
```

This motivates a separate diagnostic variant, V1-E-Control:

```text
When a very close frontal obstacle is detected, temporarily override MPC with a short back-and-turn recovery command.
This is an emergency recovery layer, not just candidate re-ranking.
```

Run command inside Docker:

```bash
cd /workspace/NavDP
bash test_eval/run_pointgoal_depth_emergency_control_pilot.sh
```

Default scope:

```text
Scenes: hard_2, hard_5, hard_8, hard_9
Episodes per scene: 5
Goal: check whether emergency recovery adds hard_8 recovery without hurting representative scenes
```

Pilot4 result:

| Method | Episodes | Success | SR | SPL |
|---|---:|---:|---:|---:|
| NavDP | 20 | 15/20 | 0.7500 | 0.7286 |
| V1 Depth Rerank | 20 | 18/20 | 0.9000 | 0.8777 |
| V2 Gated Progress | 20 | 17/20 | 0.8500 | 0.8246 |
| V1.5 Safety Filter | 20 | 17/20 | 0.8500 | 0.8302 |
| V1-E-Control | 20 | 19/20 | 0.9500 | 0.9198 |
| V1-E-Control, valid-only | 19 | 19/19 | 1.0000 | 0.9682 |

Per-scene V1-E-Control result:

| Scene | Episodes | Valid Episodes | SR All | SPL All | SR Valid | SPL Valid | Emergency-control Steps |
|---|---:|---:|---:|---:|---:|---:|---:|
| hard_2 | 5 | 5 | 1.0000 | 0.9818 | 1.0000 | 0.9818 | 18 |
| hard_5 | 5 | 4 | 0.8000 | 0.7811 | 1.0000 | 0.9764 | 0 |
| hard_8 | 5 | 5 | 1.0000 | 0.9435 | 1.0000 | 0.9435 | 17 |
| hard_9 | 5 | 5 | 1.0000 | 0.9727 | 1.0000 | 0.9727 | 0 |

Current interpretation:

```text
V1-E-Control is the strongest method variant so far. It recovers the hard_8 near-field failure that pure re-ranking cannot solve, while emergency control remains sparse and does not reduce SR in the representative pilot scenes.
```

Important caveat:

```text
V1-E-Control is no longer a pure trajectory re-ranking method. It is a test-time safety recovery layer added on top of depth-aware re-ranking. The paper story should describe it as local emergency recovery, not only as candidate re-ranking.
```

Formal hard10 command:

```bash
cd /workspace/NavDP
bash test_eval/run_pointgoal_depth_emergency_control_hard10.sh
```

## 5. Contributions

1. A training-free test-time trajectory re-ranking method for navigation diffusion policy.
2. A depth-aware geometric risk score that complements the learned NavDP critic.
3. An empirical study showing that re-ranking improves robustness in cluttered hard scenes under the `front_high` camera setting.

## 6. Formal Main Result Table

Formal result on all 10 `cluttered_hard` scenes with 5 episodes per scene:

| Scene | NavDP SR | NavDP SPL | V1 Depth Rerank SR | V1 Depth Rerank SPL | V1-E-Control SR | V1-E-Control SPL |
|---|---:|---:|---:|---:|---:|---:|
| hard_0 | 1.0000 | 0.9749 | 1.0000 | 0.9792 | 1.0000 | 0.9814 |
| hard_1 | 0.8000 | 0.7912 | 0.8000 | 0.7925 | 0.8000 | 0.7942 |
| hard_2 | 0.8000 | 0.7916 | 1.0000 | 0.9875 | 1.0000 | 0.9782 |
| hard_3 | 1.0000 | 0.9854 | 1.0000 | 0.9848 | 1.0000 | 0.9857 |
| hard_4 | 1.0000 | 0.9814 | 1.0000 | 0.9750 | 1.0000 | 0.9661 |
| hard_5 | 0.8000 | 0.7887 | 0.8000 | 0.7763 | 0.8000 | 0.7885 |
| hard_6 | 0.8000 | 0.7772 | 0.8000 | 0.7847 | 1.0000 | 0.9769 |
| hard_7 | 0.8000 | 0.7821 | 1.0000 | 0.9784 | 1.0000 | 0.9881 |
| hard_8 | 0.6000 | 0.5524 | 0.8000 | 0.7692 | 1.0000 | 0.9672 |
| hard_9 | 0.8000 | 0.7818 | 1.0000 | 0.9776 | 1.0000 | 0.9759 |

Overall result:

| Method | Scenes | Episodes | SR | SPL |
|---|---|---:|---:|---:|
| NavDP | hard_0 ... hard_9 | 50 | 0.8400 | 0.8207 |
| V1 Depth Rerank | hard_0 ... hard_9 | 50 | 0.9200 | 0.9005 |
| V1-E-Control | hard_0 ... hard_9 | 50 | 0.9600 | 0.9402 |
| V1-E-Control, valid-only | hard_0 ... hard_9 | 49 | 0.9796 | 0.9594 |

Key message:

```text
Across all 10 cluttered hard scenes, V1 Depth Rerank improves SR from 84.00% to 92.00%.
Adding the V1-E-Control local recovery layer further improves SR to 96.00% and SPL to 0.9402.
```

Interpretation:

- V1 Depth Rerank recovers one failed episode each in `hard_2`, `hard_7`, `hard_8`, and `hard_9`.
- V1-E-Control additionally recovers `hard_6` episode 3 and `hard_8` episode 3 compared with V1.
- Paired check versus NavDP: 6 rescued, 0 hurt, 42 same successes, 2 same failures.
- Paired check versus V1 Depth Rerank: 2 rescued, 0 hurt, 46 same successes, 2 same failures.
- `hard_5` episode 1 remains an invalid zero-plan episode and should be reported separately in diagnostics.
- `hard_1` episode 1 appears to be a physical initialization abnormality: videos from all checked methods show the robot starting in a fallen/tilted state, while other `hard_1` episodes are normal.
- Excluding `hard_1` episode 1 and `hard_5` episode 1 as diagnostic artifacts gives V1-E-Control `48/48` success and SPL `0.9794`. This should be treated as a diagnostic-filtered number, not the primary metric.
- High emergency-control counts in `hard_7` episode 1 and `hard_9` episode 1 are qualitatively reasonable: the robot is close to obstacles near the goal and uses repeated back-and-turn recovery to finish. `hard_9` episode 2 only shows one short trigger near the start.

## 7. Parameter Study Draft

| Scene | Method | Camera | Episodes | SR | SPL |
|---|---|---|---:|---:|---:|
| hard_2 | NavDP | front_high | 3 | 0.6667 | 0.6628 |
| hard_2 | Rerank l1 m0.35 | front_high | 3 | 0.6667 | 0.6603 |
| hard_2 | Rerank l2 m0.50 | front_high | 3 | 1.0000 | 0.9830 |
| hard_2 | Rerank l4 m0.50 | front_high | 3 | 1.0000 | 0.9786 |

Message:

```text
A weak penalty is insufficient. Increasing the collision margin and risk weight recovers the failed episode in hard_2, while too large a weight slightly reduces SPL.
```

## 8. Camera Robustness Motivation Table

| Scene | Camera | Method | Episodes | SR | SPL |
|---|---|---|---:|---:|---:|
| hard_2 | front | NavDP | 3 | 1.0000 | 0.9694 |
| hard_2 | front_high | NavDP | 3 | 0.6667 | 0.6628 |
| hard_2 | front_high | Depth Rerank | 3 | 1.0000 | 0.9830 |

Message:

```text
The camera placement change hurts the original NavDP in hard_2. Depth-aware re-ranking recovers the front_high performance.
```

## 9. Failure and Limitation Table

The method is not universally better. These scenes should be discussed honestly.

| Scene | Method | Camera | Episodes | SR | SPL | Comment |
|---|---|---|---:|---:|---:|---|
| easy_7 | NavDP | front_high | 3 | 0.6667 | 0.6381 | Baseline failure is not fixed |
| easy_7 | Depth Rerank | front_high | 3 | 0.6667 | 0.6359 | Slight SPL decrease |
| hard_1 | NavDP | front_high | 3 | 0.6667 | 0.6534 | First episode fails; later video inspection suggests abnormal initial physical state |
| hard_1 | Depth Rerank | front_high | 3 | 0.6667 | 0.6505 | Same first episode fails under all checked methods |
| hard_6 | NavDP | front_high | 3 | 0.6667 | 0.6524 | One failure remains |
| hard_6 | Depth Rerank | front_high | 3 | 0.6667 | 0.6502 | No improvement |

Interpretation:

```text
The current risk term helps when the failure is caused by selecting a locally unsafe trajectory near visible obstacles. The V1-E-Control layer further helps when the generated candidate set lacks a strong near-field escape trajectory. It does not fix evaluator/physics artifacts such as abnormal initial robot state.
```

Emergency-control qualitative notes:

```text
hard_7 episode 1: the goal lies very close to two obstacles; repeated recovery helps the robot reach the goal safely.
hard_9 episode 1: the formal run approaches the final obstacle from the right side and must circle around it, causing repeated recovery near the goal.
hard_9 episode 2: only one short recovery event occurs near the start, so it is not a high-trigger failure case.
```

## 10. Suggested Paper Structure

1. Introduction
   - Visual navigation diffusion policies are powerful but can fail in cluttered scenes.
   - Learned critics may miss local geometric safety under viewpoint changes.
   - We propose training-free depth-aware trajectory re-ranking.

2. Related Work
   - Visual navigation.
   - Diffusion policy / trajectory generation.
   - Test-time planning and safety-aware trajectory selection.

3. Method
   - Briefly describe NavDP candidate generation.
   - Describe depth-to-BEV obstacle extraction.
   - Define collision risk and final score.
   - Explain this is training-free and plug-in.

4. Experiments
   - Simulator: IsaacSim/IsaacLab.
   - Task: PointGoal with Dingo.
   - Camera: `front_high`.
   - Scenes: `cluttered_hard`.
   - Metrics: SR and SPL.

5. Results
   - Main table: hard_0 ... hard_9.
   - Parameter study: lambda/margin.
   - Camera robustness: hard_2 front vs front_high.
   - Failure cases: easy_7, hard_1, hard_6.

6. Conclusion
   - Training-free depth-aware re-ranking improves robustness in cluttered hard scenes.
   - Future work: stronger unknown-depth modeling and long-horizon recovery.

## 11. Next Experiment Plan

The current hard10 result is positive but not enough by itself. The next step is to make the method and evidence stronger.

Completed formal setting:

```text
Scenes: hard_0 ... hard_9
Camera: front_high
Methods: NavDP, Depth Rerank
Episodes per scene: 5
Rerank params: lambda=2.0, collision_margin=0.50, beta=0.0
```

Recommended next steps:

1. Run an ablation on all hard scenes or a representative subset:
   - NavDP baseline.
   - Critic-only original selection.
   - Depth collision risk only.
   - Critic + depth risk.
   - V2 safety-progress gated re-ranking as a negative/diagnostic variant, not as the current main method.
   - V1.5 safety-filter re-ranking.
2. First run the V1-E hard_8 pilot because it directly targets the current observed failure.
3. If pure V1-E still fails because the candidate set lacks escape diversity, run V1-E-Control as a diagnostic emergency-recovery variant.
4. Keep V1 Depth Rerank as the current main method unless V1-E or V1-E-Control clearly recovers additional failures without hurting existing successes.
5. If `interscenes_home` and `interscenes_commercial` become available, run the same comparison there for external scene generalization.
6. Save qualitative failure/recovery cases from `hard_2`, `hard_7`, `hard_8`, and `hard_9`.

V2 run command inside the Docker container:

```bash
cd /workspace/NavDP
mkdir -p test_eval/logs
bash test_eval/run_pointgoal_rerank_v2_hard10.sh 2>&1 | tee test_eval/logs/rerank_v2_hard10_$(date +%Y%m%d_%H%M%S).log
```

Small pilot command:

```bash
cd /workspace/NavDP
SCENES="hard_2 hard_8 hard_9" bash test_eval/run_pointgoal_rerank_v2_hard10.sh 2>&1 | tee test_eval/logs/rerank_v2_pilot_$(date +%Y%m%d_%H%M%S).log
```

V1.5 pilot command:

```bash
cd /workspace/NavDP
mkdir -p test_eval/logs
bash test_eval/run_pointgoal_rerank_v15_safety_filter.sh 2>&1 | tee test_eval/logs/rerank_v15_pilot_$(date +%Y%m%d_%H%M%S).log
```

## 12. Review Baseline Update, 2026-07-07

Claude Code review raised a major concern:

```text
Depth-to-BEV collision cost and back-turn recovery may look like standard local planning heuristics.
The paper needs additional baselines and safety metrics, not only SR/SPL.
```

To address this, we added a review baseline benchmark:

```text
Scenes: hard_2, hard_5, hard_8, hard_9
Episodes per scene: 10
Camera: front_high
Valid-only reporting
```

Methods:

| Method | Role in paper |
|---|---|
| NavDP | Original baseline. |
| Geometry-only Min-Risk | Tests whether ignoring the learned critic and choosing the lowest depth risk is enough. |
| Geometry-only Progress | Tests whether a simple geometric progress heuristic is enough. |
| V1 Depth Rerank | Original proposed depth-aware reranking module. |
| Safety Filter | Tests a constrained locally-safe candidate selection baseline. |
| V1-E-Control | Current full method with emergency recovery. |

Aggregate result:

| Method | Valid Episodes | Success | SR | SPL | Strict SR | Fast Fail | Contact |
|---|---:|---:|---:|---:|---:|---:|---:|
| NavDP | 39 | 33 | 0.8462 | 0.8246 | 0.7949 | 0.1282 | 0.0769 |
| Geometry-only Min-Risk | 39 | 32 | 0.8205 | 0.8010 | 0.7949 | 0.1282 | 0.0513 |
| Geometry-only Progress | 39 | 31 | 0.7949 | 0.7813 | 0.7692 | 0.1282 | 0.0513 |
| V1 Depth Rerank | 39 | 33 | 0.8462 | 0.8282 | 0.8205 | 0.1282 | 0.0513 |
| Safety Filter | 39 | 33 | 0.8462 | 0.8251 | 0.8205 | 0.1538 | 0.0256 |
| V1-E-Control | 39 | 37 | 0.9487 | 0.9251 | 0.9487 | 0.0256 | 0.0256 |

Paper interpretation:

```text
The pure geometric baselines do not outperform NavDP, and the safety-filter baseline only matches NavDP in SR.
The full method is strongest because it combines candidate-level depth risk with a sparse raw-depth recovery action for near-field failures.
```

This supports a stronger paper claim:

```text
A depth-aware candidate selector alone is useful but insufficient.
The key failure mode of diffusion navigation policies includes candidate-set collapse near frontal obstacles, where all sampled trajectories may remain locally unsafe.
The emergency recovery module handles this mode by temporarily stepping outside candidate selection.
```

Recommended paper tables after this update:

1. Main hard10 e20 table:
   - NavDP, V1 Depth Rerank, V1-E-Control.
   - Metrics: SR, SPL, fast-fail rate, emergency trigger rate.
2. Review baseline table:
   - NavDP, Geometry-only Min-Risk, Geometry-only Progress, Safety Filter, V1, V1-E.
   - Metrics: SR, SPL, Strict SR, Contact, Fast Fail.
3. Failure/rescue table:
   - Pairwise rescues and hurts for V1-E vs NavDP and V1-E vs V1.
4. Sensitivity table:
   - `lambda`, collision margin, `d_ctrl`; still pending.

Status:

```text
Review baseline complete.
Sensitivity experiment complete.
Docker evaluator environment fixed as navdp_isaaclab:4.2.0-ready.
```

## 13. Review Sensitivity Update, 2026-07-08

Purpose:

```text
Test whether the improvement is just a lucky hyperparameter setting.
Separate the effect of depth reranking parameters from the effect of emergency recovery.
```

Setting:

```text
Scenes: hard_2, hard_8, hard_9
Episodes per scene: 5
Variants: 10
Total rows: 150/150
Report: test_md/review_sensitivity_review_sensitivity_e5.md
```

Aggregate result:

| Variant | Episodes | Success | SR | SPL | Strict SR | Fast Fail | Emergency Ep. | Emergency Succ. |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| lambda0.00_m0.50 | 15 | 13 | 0.8667 | 0.8413 | 0.8667 | 0.0667 | 0.0000 | - |
| lambda1.00_m0.50 | 15 | 13 | 0.8667 | 0.8403 | 0.8667 | 0.1333 | 0.0000 | - |
| lambda2.00_m0.35 | 15 | 14 | 0.9333 | 0.9042 | 0.9333 | 0.0667 | 0.0000 | - |
| lambda2.00_m0.50 | 15 | 13 | 0.8667 | 0.8389 | 0.8667 | 0.1333 | 0.0000 | - |
| lambda2.00_m0.70 | 15 | 13 | 0.8667 | 0.8436 | 0.8667 | 0.1333 | 0.0000 | - |
| lambda3.00_m0.50 | 15 | 13 | 0.8667 | 0.8409 | 0.8667 | 0.1333 | 0.0000 | - |
| lambda5.00_m0.50 | 15 | 14 | 0.9333 | 0.9038 | 0.9333 | 0.0667 | 0.0000 | - |
| v1e_dctrl0.35 | 15 | 14 | 0.9333 | 0.9068 | 0.9333 | 0.0000 | 0.2000 | 0.6667 |
| v1e_dctrl0.45 | 15 | 15 | 1.0000 | 0.9668 | 1.0000 | 0.0000 | 0.1333 | 1.0000 |
| v1e_dctrl0.55 | 15 | 15 | 1.0000 | 0.9729 | 1.0000 | 0.0000 | 0.2000 | 1.0000 |

Paper interpretation:

```text
Changing only the depth reranking weight or collision margin cannot remove all failures on the selected difficult subset.
Emergency recovery is not just a stronger value of the same local cost; it handles cases where the candidate set itself remains unsafe.
```

Recommended default:

```text
d_ctrl = 0.45
```

Reason:

- `d_ctrl=0.45` and `d_ctrl=0.55` both achieve 15/15 success.
- `d_ctrl=0.45` has a lower emergency episode rate and fewer average emergency steps, so it is less intrusive.
- This is consistent with the formal hard10 e20 experiment, where the same default was used.

## 14. Candidate-Set Safety Diagnosis

This direction is now partially implemented as diagnostic instrumentation. The current implementation records candidate-set statistics, but it does not change the controller or selection behavior.

Concern:

```text
The current method is mostly a post-processing safety layer.
It does not modify NavDP's diffusion model, training process, or sampling dynamics.
Reviewers may argue that the novelty is limited.
```

Possible reframing:

```text
Instead of presenting the method as simple local cost post-processing,
frame it as a safety supervisor that diagnoses the generated diffusion candidate set.
```

Core idea:

NavDP outputs a set of candidate trajectories and critic scores. This candidate set contains information that a classical single-trajectory controller does not have. We can use it to diagnose failure modes:

| Diagnosis | Meaning | Action |
|---|---|---|
| Safe candidate exists, critic candidate risky | NavDP generated a safe path but critic selected poorly. | Use depth-aware reranking. |
| No safe candidate exists | Diffusion candidates collapse into unsafe near-obstacle motion. | Trigger recovery control. |
| Low candidate diversity | All sampled trajectories point in similar directions. | Trigger stronger recovery or request resampling. |
| Critic-selected risk low | Normal case. | Follow NavDP critic. |

Candidate-set diagnostics:

```text
safe_candidate_ratio
min_collision_risk
mean_collision_risk
critic_selected_collision_risk
candidate_lateral_diversity
candidate_heading_diversity
rerank_switch_rate
```

Implemented metric fields:

```text
critic_collision_mean
critic_unsafe_rate
safe_candidate_ratio_mean
safe_candidate_ratio_min
no_safe_candidate_rate
candidate_lateral_diversity_mean
candidate_heading_diversity_mean
candidate_endpoint_spread_mean
candidate_collapse_rate
```

Batch command:

```bash
cd /workspace/NavDP
bash test_eval/run_pointgoal_candidate_diagnostics.sh
```

Expected outputs:

```text
test_md/candidate_set_diagnostics_candidate_diag_e5.md
test_md/figures/candidate_set_diagnostics_candidate_diag_e5.svg
```

Potential paper claim:

```text
Diffusion navigation policies expose a multi-candidate trajectory distribution.
Safety failures can be separated into critic-selection errors and candidate-set collapse.
Our supervisor uses this diagnosis to choose between critic following, safety reranking, and emergency recovery.
```

Why this may be stronger than the current story:

- It is specific to diffusion or multi-candidate policies.
- It explains when reranking is sufficient and when recovery is necessary.
- It turns emergency recovery from an ad hoc patch into a response to candidate-set collapse.

Risk:

```text
Still training-free and still not a model-architecture innovation.
But it is more methodologically tied to diffusion policy outputs than a generic local planner.
```
