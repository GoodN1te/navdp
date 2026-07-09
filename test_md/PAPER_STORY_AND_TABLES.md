# Paper Story And Tables

Last updated: 2026-07-10.

This file is the maintained paper-story document. It reconciles two sources:

1. `recovery_staging_20260709/from_codex_logs/fragments/test_md/PAPER_STORY_AND_TABLES_20260708_lines_1_720.md`
2. The current recovered reports in `test_md/` and `custom/output0.2step/`

## Provenance Decision

The 2026-07-08 fragment is more likely to be the original pre-loss version.

Reasons:

- It is much longer and preserves the chronological method evolution: V1,
  V2, V1.5, V1-E, V1-E-Control, review baselines, sensitivity, and
  candidate-set diagnosis.
- It contains decisions, failed variants, caveats, and paper-positioning notes
  that are unlikely to be reconstructed from metric files alone.
- The current short `PAPER_STORY_AND_TABLES.md` was explicitly marked as
  recovered on 2026-07-09 from existing metric files after documentation loss.
- The short recovered version contained outdated caveats saying that `.git`,
  `paper/`, and `eval_pointgoal_wheeled.py` were missing. Those caveats were
  true during recovery but are no longer true after the repository repair.

Use this file as the current edited version. Treat the 2026-07-08 fragment as
historical detail, not as the latest result table.

## Working Title

```text
Depth-aware Test-time Safety Supervision for Navigation Diffusion Policy
```

Older title:

```text
Depth-aware Test-time Trajectory Re-ranking for Robust Navigation Diffusion Policy
```

The newer title is more accurate because the best method is no longer pure
trajectory re-ranking. It includes a sparse raw-depth emergency recovery action.

## Core Story

NavDP generates multiple candidate trajectories and selects one using a learned
critic. In cluttered hard scenes, failures can come from two different sources:

1. The candidate set contains a locally safer trajectory, but the learned critic
   selects a risky one.
2. The generated candidates are all locally unsafe or the depth-to-BEV safety
   signal misses a near-field obstacle.

The method is a training-free test-time safety supervisor:

```text
RGB-D + point goal -> NavDP candidate trajectories + critic scores
                         |
                         +-> depth-risk diagnosis
                         +-> raw-depth near-field emergency check
                         |
                 critic following / depth reranking / emergency recovery
                         |
                         v
                       MPC / robot action
```

This is not a new end-to-end NavDP model. The defensible claim is a lightweight
test-time safety layer and a diagnostic study of NavDP near-field failures.

## Method Variants

| Name | Meaning | Current role |
|---|---|---|
| NavDP | Original learned critic selection. | Baseline |
| V1 Depth Rerank | Re-score candidates with critic score minus depth collision risk. | Pure reranking component |
| V2 Gated Progress | Safety/progress gated reranking. | Historical negative/diagnostic variant |
| V1.5 Safety Filter | Select highest-critic candidate from a depth-safe set. | Review baseline |
| Min-Depth Heuristic | Corridor minimum-depth heuristic. | Review baseline |
| DWA-style Reranker | Local-planner-style score over candidates. | Review baseline |
| CBF-style Filter | Barrier-style local safety filter over candidates. | Strong non-emergency baseline |
| V1-E-Control | V1 plus sparse raw-depth back-and-turn emergency recovery. | Current best/full method |

### V1 Depth Rerank

For each candidate trajectory:

```text
final_score = critic_score - lambda * collision_risk - beta * unknown_depth_risk
```

Default setting:

```text
lambda = 2.0
collision_margin = 0.50
beta = 0.0
camera = front_high
```

Implementation:

```text
utils_tasks/trajectory_reranker.py
eval_pointgoal_wheeled.py --use_depth_rerank
```

V1 addresses critic-selection errors: NavDP sampled a safer trajectory, but its
critic did not select it.

### V2 Gated Progress

Historical trial from the 2026-07-08 fragment:

```text
final_score =
    critic_score
    - lambda * collision_risk
    - beta * unknown_depth_risk
    + alpha * goal_progress
    + eta * path_efficiency
    - gamma * smoothness_risk
```

Pilot result on `hard_2 hard_5 hard_8 hard_9`, 5 episodes each:

| Method | Episodes | Success | SR | SPL |
|---|---:|---:|---:|---:|
| NavDP | 20 | 15 | 0.7500 | 0.7286 |
| V1 Depth Rerank | 20 | 18 | 0.9000 | 0.8777 |
| V2 Gated Progress | 20 | 17 | 0.8500 | 0.8246 |

Decision: do not use V2 as the main method. It was useful for analysis but did
not outperform V1.

### V1.5 Safety Filter

Historical safety-constrained selector:

```text
S_safe = {tau_i | collision_risk(tau_i) <= threshold}

if S_safe is not empty:
    choose the candidate in S_safe with the highest NavDP critic score
else:
    choose the candidate with the lowest depth risk, using critic score as a small tie-breaker
```

Decision from the old fragment: V1.5 is more principled than a weighted-score
heuristic, but it did not solve the hard near-field failures. Keep it as a
review baseline rather than the main method.

### V1-E-Control

V1-E-Control adds raw-depth emergency recovery:

```text
if central/lower depth ROI contains enough pixels closer than d_ctrl:
    temporarily override MPC with a short back-and-turn recovery action
```

Default current setting:

```text
d_ctrl = 0.45
emergency_control_linear = -0.15
emergency_control_angular = 0.80
emergency_control_hold_steps = 12
```

Why this matters:

- Pure reranking can only choose among generated candidates.
- In some failures, the candidate set itself is unsafe or the BEV projection
  misses a near-field obstacle.
- Emergency recovery steps outside candidate selection only when raw depth
  shows immediate frontal danger.

Important wording:

```text
V1-E-Control is not pure trajectory re-ranking. It is a test-time safety
supervisor that combines candidate-level depth reranking with sparse local
emergency recovery.
```

## Main Result: Formal Hard10 E20

Primary source:

```text
test_md/formal_hard10_e20_compare.md
```

Setting:

```text
Task: PointGoal
Scenes: cluttered_hard hard_0 ... hard_9
Camera: front_high
Episodes: 20 per scene
Summary: valid-only
Valid episodes: 199
Invalid episode: one hard_5 zero-plan diagnostic artifact
```

Aggregate:

| Method | Episodes | Success | SR | SPL | Fast Fail | Emergency Ep. |
|---|---:|---:|---:|---:|---:|---:|
| NavDP | 199 | 171 | 0.8593 | 0.8365 | 0.0905 | 0.0000 |
| V1 Depth Rerank | 199 | 178 | 0.8945 | 0.8704 | 0.0905 | 0.0000 |
| V1-E-Control | 199 | 193 | 0.9698 | 0.9453 | 0.0151 | 0.3065 |

Per-scene SR/SPL:

| Scene | NavDP | V1 Depth Rerank | V1-E-Control |
|---|---:|---:|---:|
| hard_0 | 17/20 / 0.8268 | 17/20 / 0.8227 | 19/20 / 0.9232 |
| hard_1 | 18/20 / 0.8836 | 19/20 / 0.9291 | 18/20 / 0.8849 |
| hard_2 | 16/20 / 0.7781 | 15/20 / 0.7388 | 20/20 / 0.9790 |
| hard_3 | 18/20 / 0.8854 | 19/20 / 0.9320 | 19/20 / 0.9328 |
| hard_4 | 20/20 / 0.9628 | 20/20 / 0.9640 | 20/20 / 0.9625 |
| hard_5 | 14/19 / 0.7237 | 15/19 / 0.7677 | 19/19 / 0.9787 |
| hard_6 | 17/20 / 0.8198 | 18/20 / 0.8684 | 20/20 / 0.9690 |
| hard_7 | 15/20 / 0.7196 | 17/20 / 0.8162 | 20/20 / 0.9701 |
| hard_8 | 18/20 / 0.8791 | 18/20 / 0.8831 | 20/20 / 0.9707 |
| hard_9 | 18/20 / 0.8806 | 20/20 / 0.9767 | 18/20 / 0.8840 |

Pairwise outcome summary:

| Comparison | Rescued | Hurt |
|---|---:|---:|
| V1 Depth Rerank vs NavDP | 8 | 1 |
| V1-E-Control vs NavDP | 25 | 3 |
| V1-E-Control vs V1 Depth Rerank | 18 | 3 |

Takeaway:

```text
V1 Depth Rerank provides a modest but real improvement.
V1-E-Control is the main performance driver, especially for fast failures and
near-field recovery cases.
```

## Historical Hard10 E5 Result

The 2026-07-08 fragment used an older 5-episode-per-scene formal result.
Keep it only as historical context.

| Method | Scenes | Episodes | SR | SPL |
|---|---|---:|---:|---:|
| NavDP | hard_0 ... hard_9 | 50 | 0.8400 | 0.8207 |
| V1 Depth Rerank | hard_0 ... hard_9 | 50 | 0.9200 | 0.9005 |
| V1-E-Control | hard_0 ... hard_9 | 50 | 0.9600 | 0.9402 |
| V1-E-Control, valid-only | hard_0 ... hard_9 | 49 | 0.9796 | 0.9594 |

Do not use this as the main paper table unless intentionally reverting to the
old e5 setting.

## Review Baselines E10

Primary source:

```text
test_md/review_baselines_review_baselines_e10.md
```

Setting:

```text
Scenes: hard_2, hard_5, hard_8, hard_9
Episodes: 10 per scene
Valid rows per method: 39
Camera: front_high
```

Aggregate:

| Method | Episodes | Success | SR | SPL | Strict SR | Fast Fail | Contact |
|---|---:|---:|---:|---:|---:|---:|---:|
| NavDP | 39 | 33 | 0.8462 | 0.8246 | 0.7949 | 0.1282 | 0.0769 |
| Min-Depth Heuristic | 39 | 31 | 0.7949 | 0.7530 | 0.7692 | 0.1538 | 0.0769 |
| Geometry-only Min-Risk | 39 | 32 | 0.8205 | 0.8010 | 0.7949 | 0.1282 | 0.0513 |
| Geometry-only Progress | 39 | 31 | 0.7949 | 0.7813 | 0.7692 | 0.1282 | 0.0513 |
| DWA-style Reranker | 39 | 33 | 0.8462 | 0.8268 | 0.8205 | 0.1282 | 0.0769 |
| V1 Depth Rerank | 39 | 33 | 0.8462 | 0.8282 | 0.8205 | 0.1282 | 0.0513 |
| Safety Filter | 39 | 33 | 0.8462 | 0.8251 | 0.8205 | 0.1538 | 0.0256 |
| CBF-style Filter | 39 | 35 | 0.8974 | 0.8700 | 0.8718 | 0.1026 | 0.0513 |
| V1-E-Control | 39 | 37 | 0.9487 | 0.9251 | 0.9487 | 0.0256 | 0.0256 |

Interpretation:

- Min-depth is worse than NavDP, so the gain is not explained by a trivial
  nearest-depth heuristic.
- DWA-style roughly ties NavDP/V1 and does not produce a clear SR gain.
- CBF-style is the strongest non-emergency comparator.
- V1-E-Control remains strongest because it can leave candidate selection when
  raw depth indicates immediate danger.

## Sensitivity

Primary source:

```text
test_md/review_sensitivity_review_sensitivity_e5.md
```

Setting:

```text
Scenes: hard_2, hard_8, hard_9
Episodes per scene: 5
Variants: V1 lambda/margin sweeps and V1-E emergency-control thresholds
```

Aggregate:

| Variant | Episodes | Success | SR | SPL | Emergency Ep. |
|---|---:|---:|---:|---:|---:|
| lambda0.00_m0.50 | 15 | 13 | 0.8667 | 0.8413 | 0.0000 |
| lambda1.00_m0.50 | 15 | 13 | 0.8667 | 0.8403 | 0.0000 |
| lambda2.00_m0.35 | 15 | 14 | 0.9333 | 0.9042 | 0.0000 |
| lambda2.00_m0.50 | 15 | 13 | 0.8667 | 0.8389 | 0.0000 |
| lambda2.00_m0.70 | 15 | 13 | 0.8667 | 0.8436 | 0.0000 |
| lambda3.00_m0.50 | 15 | 13 | 0.8667 | 0.8409 | 0.0000 |
| lambda5.00_m0.50 | 15 | 14 | 0.9333 | 0.9038 | 0.0000 |
| v1e_dctrl0.35 | 15 | 14 | 0.9333 | 0.9068 | 0.2000 |
| v1e_dctrl0.45 | 15 | 15 | 1.0000 | 0.9668 | 0.1333 |
| v1e_dctrl0.55 | 15 | 15 | 1.0000 | 0.9729 | 0.2000 |

Interpretation:

```text
Changing only the depth reranking weight or collision margin cannot remove all
difficult failures on this subset. Emergency recovery is not just a stronger
value of the same local cost; it handles cases where candidate selection itself
is insufficient.
```

Recommended default: `d_ctrl = 0.45`, because it reaches 15/15 success while
using emergency recovery less often than `d_ctrl = 0.55`.

## Candidate-Set Diagnosis

Primary sources:

```text
test_md/candidate_set_diagnostics_candidate_diag_e5.md
test_md/figures/candidate_set_diagnostics_candidate_diag_e5.svg
```

Aggregate:

| Method | Episodes | Success | SR | SPL | Critic Unsafe | Safe Ratio | No Safe | Collapse |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| V1 Depth Rerank | 15 | 13 | 0.8667 | 0.8466 | 0.2593 | 0.6320 | 0.1042 | 0.1621 |
| V1-E-Control | 15 | 15 | 1.0000 | 0.9704 | 0.2505 | 0.6084 | 0.1342 | 0.2025 |

Mechanism interpretation:

- `hard_2` episode 1: a large near obstacle fills the front camera view near the
  start. V1 fails, while V1-E triggers one raw-depth emergency recovery and
  succeeds.
- `hard_8` episode 2: a near-start obstacle is not projected clearly into BEV.
  V1 fails, while V1-E succeeds via raw-depth emergency recovery.
- Aggregate candidate diagnostics may look similar or slightly worse for V1-E
  because V1-E does not improve the NavDP candidate set. It succeeds by
  bypassing candidate selection when raw-depth near-field danger is detected.

Potential paper claim:

```text
Diffusion navigation policies expose a multi-candidate trajectory distribution.
Safety failures can be separated into critic-selection errors and near-field
candidate/sensing failures. The supervisor uses this diagnosis to choose
between critic following, depth reranking, and emergency recovery.
```

## Camera Robustness Motivation

Historical fragment result:

| Scene | Camera | Method | Episodes | SR | SPL |
|---|---|---|---:|---:|---:|
| hard_2 | front | NavDP | 3 | 1.0000 | 0.9694 |
| hard_2 | front_high | NavDP | 3 | 0.6667 | 0.6628 |
| hard_2 | front_high | Depth Rerank | 3 | 1.0000 | 0.9830 |

Message:

```text
The camera placement change can hurt original NavDP in hard_2. Depth-aware
test-time safety supervision recovers some front_high failures.
```

## Failure And Limitation Notes

Use these honestly in the paper:

- V1 reranking alone gives only a modest e20 improvement and can hurt a small
  number of paired episodes.
- V1-E-Control is not a model-side innovation. It is a test-time local safety
  supervisor.
- Emergency recovery is a heuristic action. The paper must justify it through
  near-field failure analysis and sparse trigger statistics.
- InternScenes validation is not currently available on this host because
  `assets/scenes/internscenes_*` still needs full data repair/reinstall.
- Current support is strongest for `cluttered_hard` PointGoal under
  `front_high`.

Do not claim:

- that NavDP was retrained;
- that candidate-set quality improved;
- that the method is an end-to-end model architecture contribution;
- that results generalize to InternScenes before those assets are restored and
  evaluated.

## Suggested Paper Structure

1. Introduction
   - Visual navigation diffusion policies are strong but can fail in cluttered
     scenes.
   - Learned critics can miss local geometric safety under viewpoint changes.
   - Near-field failures may require stepping outside candidate selection.

2. Related Work
   - Visual navigation.
   - Diffusion policy / trajectory generation.
   - Test-time planning, safety filters, DWA/CBF-style local planning.

3. Method
   - Briefly describe NavDP candidate generation and learned critic.
   - Define depth-to-BEV obstacle extraction and collision risk.
   - Define V1 depth reranking.
   - Define raw-depth emergency trigger and recovery action.
   - Explain the diagnostic policy: critic following, reranking, or emergency.

4. Experiments
   - Simulator: IsaacSim/IsaacLab.
   - Task: PointGoal with Dingo.
   - Camera: `front_high`.
   - Scenes: `cluttered_hard`.
   - Metrics: SR, SPL, fast-fail rate, contact/strict success where available,
     emergency trigger rate.

5. Results
   - Main e20 hard10 table.
   - Review baseline table.
   - Sensitivity table.
   - Candidate-set/failure analysis.

6. Conclusion
   - Training-free safety supervision improves robustness in cluttered hard
     scenes.
   - Future work: model-side candidate diversity, safer diffusion sampling, and
     restored InternScenes validation.

## Current Commands

Use `test_md/CURRENT_RUN_COMMANDS.md` as the command source of truth.

Start server on host:

```bash
cd /home/zxs/hy/NavDP
bash test_eval/start_navdp_server.sh 8888
```

Run formal comparison inside Docker:

```bash
cd /workspace/NavDP
bash test_eval/run_pointgoal_formal_hard10_e20_compare.sh
```

Run review baselines inside Docker:

```bash
cd /workspace/NavDP
PORT=8888 EPISODES=10 RESULT_SUFFIX=review_baselines_rerun_20260710_e10 SKIP_COMPLETED=0 \
  bash test_eval/run_pointgoal_review_baselines.sh
```

## Current Status

Repository/source recovery is complete for the cluttered-hard PointGoal
workflow:

```text
eval_pointgoal_wheeled.py
utils_tasks/trajectory_reranker.py
configs/
wheeled_robots/
assets/scenes/cluttered_hard/
checkpoint/navdp-cross-modal.ckpt
paper/
.git/
```

Verified runnable chain on 2026-07-10:

```text
NavDP server -> Docker/IsaacLab evaluator -> cluttered_easy smoke episode
```

For paper-confidence validation, reproduce the review baseline or formal e20
experiments with a fresh suffix rather than relying only on recovered metrics.
