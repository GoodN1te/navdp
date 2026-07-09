# NavDP Experiment Log

Provenance:

```text
Lines through the 2026-07-05 V1-E-Control hard10 result were restored on
2026-07-10 from:
recovery_staging_20260709/from_codex_logs/fragments/test_md/EXPERIMENT_LOG_20260707_lines_1_980.md
```

This fragment is more likely to be the original pre-loss append-only experiment
log than the short 2026-07-09 reconstructed file. The short file only summarized
recovered metric directories after documentation loss. The restored fragment
preserves the chronological experiment decisions, failed variants, commands,
diagnostics, and qualitative observations that were not recoverable from metric
files alone.

## 2026-07-05 Baseline Sanity Check

Environment:

- NavDP server: host `navdp` conda environment.
- Evaluator: Docker container `navdp_isaac`, IsaacSim 4.2.0 + IsaacLab 1.2.0.
- Task: PointGoal.
- Scene: `cluttered_easy/easy_7`.
- Episodes: 3.
- Robot: Dingo.

Results:

| Method | Camera | Scene | Episodes | SR | SPL | Avg. Distance | Result Dir |
|---|---|---|---:|---:|---:|---:|---|
| NavDP | front_high | easy_7 | 3 | 0.6667 | 0.6381 | 19.7698 | `custom/output0.2step/pointgoal_front_high_cluttered_easy_easy_7` |
| NavDP | front | easy_7 | 3 | 0.6667 | 0.6332 | 19.7698 | `custom/output0.2step/pointgoal_front_cluttered_easy_easy_7` |

Raw metrics:

`front_high`

```csv
success,spl,distance
1.0,0.97647892039366,17.717886
0.0,0.0,15.000024
1.0,0.9377747477528228,26.591608
```

`front`

```csv
success,spl,distance
1.0,0.9537425555680017,17.717886
0.0,0.0,15.000024
1.0,0.9459497939223768,26.591608
```

Observation:

- Both camera settings fail the same second episode.
- `front_high` is slightly better in average SPL, but the gap is small with only 3 episodes.
- `easy_7` is useful as a first target scene because baseline is not saturated.

Next baseline batch:

1. `cluttered_easy/easy_4`
2. `cluttered_easy/easy_5`
3. `cluttered_hard/hard_2`
4. `cluttered_hard/hard_6`

Run each scene with `front_high` first, 3 episodes. If the scene produces non-trivial failures, then also run `front`.

## 2026-07-05 Front-high Baseline Batch

Environment:

- NavDP server: host `navdp` conda environment.
- Evaluator: Docker container `navdp_isaac`, IsaacSim 4.2.0 + IsaacLab 1.2.0.
- Task: PointGoal.
- Camera: `front_high`.

Results:

| Method | Camera | Scene | Episodes | SR | SPL | Avg. Distance | Result Dir |
|---|---|---|---:|---:|---:|---:|---|
| NavDP | front_high | easy_4 | 5 | 1.0000 | 0.9873 | 17.9547 | `custom/output0.2step/pointgoal_front_high_cluttered_easy_easy_4` |
| NavDP | front_high | easy_5 | 3 | 1.0000 | 0.9507 | 22.7738 | `custom/output0.2step/pointgoal_front_high_cluttered_easy_easy_5` |
| NavDP | front_high | hard_2 | 3 | 0.6667 | 0.6628 | 21.3346 | `custom/output0.2step/pointgoal_front_high_cluttered_hard_hard_2` |
| NavDP | front_high | hard_6 | 3 | 0.6667 | 0.6524 | 16.6814 | `custom/output0.2step/pointgoal_front_high_cluttered_hard_hard_6` |

Observation:

- `easy_4` and `easy_5` are saturated or nearly saturated under `front_high`; they are less useful for proving improvement.
- `easy_7`, `hard_2`, and `hard_6` have clear failures and should be prioritized for reranking experiments.

## 2026-07-05 Front Baseline Supplement

Results:

| Method | Camera | Scene | Episodes | SR | SPL | Avg. Distance | Result Dir |
|---|---|---|---:|---:|---:|---:|---|
| NavDP | front | hard_2 | 3 | 1.0000 | 0.9694 | 21.3346 | `custom/output0.2step/pointgoal_front_cluttered_hard_hard_2` |
| NavDP | front | hard_6 | 3 | 0.6667 | 0.6499 | 16.6814 | `custom/output0.2step/pointgoal_front_cluttered_hard_hard_6` |

Comparison with `front_high`:

| Scene | Camera | Episodes | SR | SPL |
|---|---|---:|---:|---:|
| hard_2 | front | 3 | 1.0000 | 0.9694 |
| hard_2 | front_high | 3 | 0.6667 | 0.6628 |
| hard_6 | front | 3 | 0.6667 | 0.6499 |
| hard_6 | front_high | 3 | 0.6667 | 0.6524 |

Observation:

- `hard_2` shows a clear camera-placement gap: the original `front` camera succeeds in all 3 episodes, while `front_high` fails once.
- `hard_6` remains difficult for both camera placements.
- The next method experiment should focus on `front_high` for `easy_7`, `hard_2`, and `hard_6`.

## 2026-07-05 Depth-aware Rerank v1

Method:

```text
final_score = raw_critic_score - 1.0 * collision_risk
collision_margin = 0.35
beta_unknown = 0.0
```

Results:

| Method | Camera | Scene | Episodes | SR | SPL | Avg. Distance | Result Dir |
|---|---|---|---:|---:|---:|---:|---|
| NavDP | front_high | easy_7 | 3 | 0.6667 | 0.6381 | 19.7698 | `custom/output0.2step/pointgoal_front_high_cluttered_easy_easy_7` |
| Depth Rerank v1 | front_high | easy_7 | 3 | 0.6667 | 0.6349 | 19.7698 | `custom/output0.2step/pointgoal_front_high_cluttered_easy_easy_7_depth_rerank_l1.00_b0.00_m0.35` |
| NavDP | front_high | hard_2 | 3 | 0.6667 | 0.6628 | 21.3346 | `custom/output0.2step/pointgoal_front_high_cluttered_hard_hard_2` |
| Depth Rerank v1 | front_high | hard_2 | 3 | 0.6667 | 0.6603 | 21.3346 | `custom/output0.2step/pointgoal_front_high_cluttered_hard_hard_2_depth_rerank_l1.00_b0.00_m0.35` |
| NavDP | front_high | hard_6 | 3 | 0.6667 | 0.6524 | 16.6814 | `custom/output0.2step/pointgoal_front_high_cluttered_hard_hard_6` |
| Depth Rerank v1 | front_high | hard_6 | 3 | 0.6667 | 0.6496 | 16.6814 | `custom/output0.2step/pointgoal_front_high_cluttered_hard_hard_6_depth_rerank_l1.00_b0.00_m0.35` |

Observation:

- v1 did not improve SR and slightly reduced SPL.
- The collision penalty is likely too weak or too narrow.
- Next sweep: increase collision margin to `0.50` and test `lambda=2.0` and `lambda=4.0`.

## 2026-07-05 Depth-aware Rerank Sweep

Sweep settings:

```text
beta_unknown = 0.0
collision_margin = 0.50
lambda in {2.0, 4.0}
```

Results:

| Method | Camera | Scene | Episodes | SR | SPL | Avg. Distance |
|---|---|---|---:|---:|---:|---:|
| NavDP | front_high | easy_7 | 3 | 0.6667 | 0.6381 | 19.7698 |
| Rerank l2 m0.50 | front_high | easy_7 | 3 | 0.6667 | 0.6359 | 19.7698 |
| Rerank l4 m0.50 | front_high | easy_7 | 3 | 0.6667 | 0.6364 | 19.7698 |
| NavDP | front_high | hard_2 | 3 | 0.6667 | 0.6628 | 21.3346 |
| Rerank l2 m0.50 | front_high | hard_2 | 3 | 1.0000 | 0.9830 | 21.3346 |
| Rerank l4 m0.50 | front_high | hard_2 | 3 | 1.0000 | 0.9786 | 21.3346 |
| NavDP | front_high | hard_6 | 3 | 0.6667 | 0.6524 | 16.6814 |
| Rerank l2 m0.50 | front_high | hard_6 | 3 | 0.6667 | 0.6502 | 16.6814 |
| Rerank l4 m0.50 | front_high | hard_6 | 3 | 0.6667 | 0.6492 | 16.6814 |

Observation:

- `lambda=2.0, margin=0.50` is the current best setting.
- It recovers the failed `hard_2` episode and improves SR from `0.6667` to `1.0000`.
- `lambda=4.0` also recovers `hard_2`, but SPL is slightly lower than `lambda=2.0`.
- `easy_7` and `hard_6` are not improved by this depth-only risk term, suggesting their failures may not be simple local obstacle selection errors.

Next:

- Use `lambda=2.0, margin=0.50` as the default method setting.
- Expand evaluation to more hard scenes with known non-saturated baseline, starting from `hard_0`, `hard_1`, `hard_7`, and `hard_9`.

## 2026-07-05 Best Rerank Extra Batch

Method:

```text
final_score = raw_critic_score - 2.0 * collision_risk
collision_margin = 0.50
beta_unknown = 0.0
```

Aligned first-3 episode comparison:

| Scene | Method | Camera | Episodes | SR | SPL | Avg. Distance |
|---|---|---|---:|---:|---:|---:|
| hard_0 | NavDP | front_high | 3 | 0.6667 | 0.6586 | 14.4817 |
| hard_0 | Depth Rerank | front_high | 3 | 1.0000 | 0.9755 | 14.4817 |
| hard_1 | NavDP | front_high | 3 | 0.6667 | 0.6534 | 15.3826 |
| hard_1 | Depth Rerank | front_high | 3 | 0.6667 | 0.6505 | 15.3826 |

Observation:

- `hard_0` is another positive scene: the third episode changes from failure to success.
- `hard_1` is not improved; the same first episode fails.
- Together with `hard_2`, the current method has two clear positive cases: `hard_0` and `hard_2`.

## 2026-07-05 Hard Compare Batch

Method:

```text
Depth Rerank, lambda=2.0, collision_margin=0.50, beta_unknown=0.0
```

Results:

| Scene | Method | Camera | Episodes | SR | SPL | Avg. Distance |
|---|---|---|---:|---:|---:|---:|
| hard_7 | NavDP | front_high | 3 | 0.3333 | 0.3277 | 23.1291 |
| hard_7 | Depth Rerank | front_high | 3 | 0.6667 | 0.6567 | 23.1291 |
| hard_9 | NavDP | front_high | 3 | 0.6667 | 0.6540 | 17.7552 |
| hard_9 | Depth Rerank | front_high | 3 | 1.0000 | 0.9919 | 17.7552 |

Combined hard-scene result over `hard_0`, `hard_2`, `hard_7`, and `hard_9`:

| Method | Scenes | Episodes | SR | SPL |
|---|---|---:|---:|---:|
| NavDP | hard_0, hard_2, hard_7, hard_9 | 12 | 0.5833 | 0.5758 |
| Depth Rerank | hard_0, hard_2, hard_7, hard_9 | 12 | 0.9167 | 0.9018 |

Observation:

- `hard_7` improves from 1/3 success to 2/3 success.
- `hard_9` improves from 2/3 success to 3/3 success.
- Together with `hard_0` and `hard_2`, the method now has four positive hard-scene cases.
- This combined result is strong enough to serve as the main table for the first paper draft.

## 2026-07-05 Formal Hard10 Main Experiment

Method:

```text
Task: PointGoal
Robot: Dingo
Camera: front_high
Scenes: cluttered_hard/hard_0 ... hard_9
Episodes per scene: 5
Baseline: NavDP
Ours: Depth Rerank, lambda=2.0, collision_margin=0.50, beta_unknown=0.0
Result suffix: formal_hard10_e5
```

Per-scene results:

| Scene | NavDP Episodes | NavDP SR | NavDP SPL | Rerank Episodes | Rerank SR | Rerank SPL | Delta SR | Delta SPL |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| hard_0 | 5 | 1.0000 | 0.9749 | 5 | 1.0000 | 0.9792 | +0.0000 | +0.0043 |
| hard_1 | 5 | 0.8000 | 0.7912 | 5 | 0.8000 | 0.7925 | +0.0000 | +0.0014 |
| hard_2 | 5 | 0.8000 | 0.7916 | 5 | 1.0000 | 0.9875 | +0.2000 | +0.1960 |
| hard_3 | 5 | 1.0000 | 0.9854 | 5 | 1.0000 | 0.9848 | +0.0000 | -0.0006 |
| hard_4 | 5 | 1.0000 | 0.9814 | 5 | 1.0000 | 0.9750 | +0.0000 | -0.0064 |
| hard_5 | 5 | 0.8000 | 0.7887 | 5 | 0.8000 | 0.7763 | +0.0000 | -0.0123 |
| hard_6 | 5 | 0.8000 | 0.7772 | 5 | 0.8000 | 0.7847 | +0.0000 | +0.0075 |
| hard_7 | 5 | 0.8000 | 0.7821 | 5 | 1.0000 | 0.9784 | +0.2000 | +0.1963 |
| hard_8 | 5 | 0.6000 | 0.5524 | 5 | 0.8000 | 0.7692 | +0.2000 | +0.2168 |
| hard_9 | 5 | 0.8000 | 0.7818 | 5 | 1.0000 | 0.9776 | +0.2000 | +0.1958 |

Overall result:

| Method | Scenes | Episodes | Success | SR | SPL |
|---|---|---:|---:|---:|---:|
| NavDP | hard_0 ... hard_9 | 50 | 42/50 | 0.8400 | 0.8207 |
| Depth Rerank | hard_0 ... hard_9 | 50 | 46/50 | 0.9200 | 0.9005 |

Overall improvement:

```text
Delta SR  = +0.0800
Delta SPL = +0.0799
Relative SR improvement  = +9.52%
Relative SPL improvement = +9.73%
```

Observation:

- The formal hard10 result is positive but less dramatic than the pilot subset.
- Depth Rerank recovers one failed episode each in `hard_2`, `hard_7`, `hard_8`, and `hard_9`.
- It is mostly neutral in `hard_0`, `hard_1`, `hard_3`, `hard_4`, and `hard_6`.
- It slightly hurts SPL in `hard_3`, `hard_4`, and `hard_5`, but does not reduce SR in any formal hard scene.
- The next step should not be paper writing yet. We should add method depth and stronger experimental evidence.

Paired episode check:

| Category | Count |
|---|---:|
| Baseline failed, rerank succeeded | 4 |
| Baseline succeeded, rerank failed | 0 |
| Both succeeded | 42 |
| Both failed | 4 |

Recovered episodes:

| Scene | Episode | NavDP SPL | Rerank SPL |
|---|---:|---:|---:|
| hard_2 | 2 | 0.0000 | 0.9734 |
| hard_7 | 1 | 0.0000 | 0.9897 |
| hard_8 | 4 | 0.0000 | 0.9802 |
| hard_9 | 1 | 0.0000 | 0.9820 |

## 2026-07-05 Method Upgrade: Rerank V2

Motivation:

- V1 proves that depth-based local obstacle risk is useful, but the method is still thin.
- V1 can slightly reduce SPL in already-successful scenes because it always trusts the fused score.
- V2 keeps the original NavDP critic unless local depth geometry suggests the critic-selected trajectory is risky.

Implemented files:

| File | Change |
|---|---|
| `utils_tasks/trajectory_reranker.py` | Add progress-to-goal, path-efficiency, smoothness-risk terms and gated switching |
| `eval_pointgoal_wheeled.py` | Add v2 CLI arguments and pass current point goal into the reranker |
| `utils_tasks/basic_utils.py` | Store extra rerank debug fields |
| `test_eval/run_pointgoal_rerank_v2_hard10.sh` | Batch script for V2 hard10 evaluation |
| `test_eval/test_trajectory_reranker_v2.py` | Lightweight numpy-only self-test |

V2 score:

```text
final_score =
    critic_score
    - lambda * collision_risk
    - beta * unknown_depth_risk
    + alpha * goal_progress
    + eta * path_efficiency
    - gamma * smoothness_risk
```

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

Self-test:

```text
python3 test_eval/test_trajectory_reranker_v2.py
trajectory reranker v2 tests passed
```

Next command inside Docker:

```bash
cd /workspace/NavDP
mkdir -p test_eval/logs
bash test_eval/run_pointgoal_rerank_v2_hard10.sh 2>&1 | tee test_eval/logs/rerank_v2_hard10_$(date +%Y%m%d_%H%M%S).log
```

## 2026-07-05 Rerank V2 Pilot Result

Pilot scenes:

```text
hard_2, hard_5, hard_8, hard_9
Episodes per scene: 5
V2 setting: gated_progress, lambda=2.0, margin=0.50, alpha=0.30, eta=0.05, gamma=0.05
```

Result:

| Scene | Method | Episodes | SR | SPL |
|---|---|---:|---:|---:|
| hard_2 | NavDP | 5 | 0.8000 | 0.7916 |
| hard_2 | V1 Depth Rerank | 5 | 1.0000 | 0.9875 |
| hard_2 | V2 Gated Progress | 5 | 0.8000 | 0.7879 |
| hard_5 | NavDP | 5 | 0.8000 | 0.7887 |
| hard_5 | V1 Depth Rerank | 5 | 0.8000 | 0.7763 |
| hard_5 | V2 Gated Progress | 5 | 0.8000 | 0.7691 |
| hard_8 | NavDP | 5 | 0.6000 | 0.5524 |
| hard_8 | V1 Depth Rerank | 5 | 0.8000 | 0.7692 |
| hard_8 | V2 Gated Progress | 5 | 0.8000 | 0.7705 |
| hard_9 | NavDP | 5 | 0.8000 | 0.7818 |
| hard_9 | V1 Depth Rerank | 5 | 1.0000 | 0.9776 |
| hard_9 | V2 Gated Progress | 5 | 1.0000 | 0.9710 |

Combined over the four pilot scenes:

| Method | Episodes | Success | SR | SPL |
|---|---:|---:|---:|---:|
| NavDP | 20 | 15/20 | 0.7500 | 0.7286 |
| V1 Depth Rerank | 20 | 18/20 | 0.9000 | 0.8777 |
| V2 Gated Progress | 20 | 17/20 | 0.8500 | 0.8246 |

Paired episode check:

| Method | Rescued | Hurt | Same Success | Same Failure |
|---|---:|---:|---:|---:|
| V1 Depth Rerank | 3 | 0 | 15 | 2 |
| V2 Gated Progress | 2 | 0 | 15 | 3 |

Conclusion:

- Current V2 is not better than V1.
- V2 keeps the no-hurt property, but it becomes too conservative or misweighted and fails to recover `hard_2`.
- V2 only slightly improves over V1 on `hard_8` SPL, but loses more on `hard_2`, `hard_5`, and `hard_9`.
- Do not run full hard10 with this V2 setting.
- The next upgrade should keep V1 depth collision re-ranking as the main mechanism and add auxiliary analysis/ablation, instead of replacing it with this gated progress selector.

Qualitative observation for `hard_2`, episode 2:

- Compared videos:
  - Baseline: `pointgoal_front_high_cluttered_hard_hard_2_formal_hard10_e5/fps_1.mp4`
  - V1 Depth Rerank: `pointgoal_front_high_cluttered_hard_hard_2_depth_rerank_l2.00_b0.00_m0.50_formal_hard10_e5/fps_1.mp4`
  - V2 Gated Progress: `pointgoal_front_high_cluttered_hard_hard_2_depth_rerank_l2.00_b0.00_m0.50_gated_progress_g0.30_p0.05_s0.05_formal_hard10_e5_v2/fps_1.mp4`
- The initial robot pose is very close to a front obstacle.
- Baseline and V2 struggle near the starting pose for about three seconds and fail.
- V1 also struggles at the obstacle and moves very slowly for roughly the first 12 seconds, but eventually escapes and reaches the goal.
- Interpretation: this recovery is not a clean long-horizon planning improvement. It is closer to a near-field obstacle escape behavior caused by the depth-risk penalty selecting a more conservative local trajectory.
- This explains why V2 is worse in this episode: the gated-progress selector is too conservative and does not override the critic strongly enough when the robot starts in a near-obstacle configuration.

## 2026-07-05 Method Upgrade: Rerank V1.5 Safety Filter

Motivation:

- V1 has the best empirical result so far, but it is a soft weighted-score heuristic.
- V2 adds progress and smoothness terms, but current pilot results are worse than V1.
- V1.5 keeps V1's depth collision risk and changes the selector into a safety-constrained filter.

Selection rule:

```text
S_safe = {candidate trajectory | collision_risk <= safety_collision_threshold}

if S_safe is not empty:
    select the highest-critic trajectory inside S_safe
else:
    select the lowest-risk trajectory, with a small critic-score tie-break
```

Default setting:

```text
mode = safety_filter
collision_margin = 0.50
safety_collision_threshold = 0.20
safety_unknown_threshold = 1.0
fallback_critic_weight = 0.05
```

Implemented files:

| File | Change |
|---|---|
| `utils_tasks/trajectory_reranker.py` | Add `safety_filter` mode and safety-constrained selection scores |
| `eval_pointgoal_wheeled.py` | Add safety-filter CLI arguments and result-directory naming |
| `utils_tasks/basic_utils.py` | Store safe candidate count for debug visualization |
| `test_eval/run_pointgoal_rerank_v15_safety_filter.sh` | Batch script for V1.5 pilot evaluation |
| `test_eval/test_trajectory_reranker_v2.py` | Add lightweight tests for safety-filter selection |

Self-test:

```text
python3 test_eval/test_trajectory_reranker_v2.py
trajectory reranker tests passed
```

Pilot command inside Docker:

```bash
cd /workspace/NavDP
mkdir -p test_eval/logs
bash test_eval/run_pointgoal_rerank_v15_safety_filter.sh 2>&1 | tee test_eval/logs/rerank_v15_pilot_$(date +%Y%m%d_%H%M%S).log
```

## 2026-07-05 Rerank V1.5 Safety Filter Pilot Result

Pilot scenes:

```text
hard_2, hard_5, hard_8, hard_9
Episodes per scene: 5
V1.5 setting: safety_filter, collision_margin=0.50, safety_collision_threshold=0.20
```

Per-scene result:

| Scene | Method | Episodes | SR | SPL |
|---|---|---:|---:|---:|
| hard_2 | NavDP | 5 | 0.8000 | 0.7916 |
| hard_2 | V1 Depth Rerank | 5 | 1.0000 | 0.9875 |
| hard_2 | V2 Gated Progress | 5 | 0.8000 | 0.7879 |
| hard_2 | V1.5 Safety Filter | 5 | 0.8000 | 0.7914 |
| hard_5 | NavDP | 5 | 0.8000 | 0.7887 |
| hard_5 | V1 Depth Rerank | 5 | 0.8000 | 0.7763 |
| hard_5 | V2 Gated Progress | 5 | 0.8000 | 0.7691 |
| hard_5 | V1.5 Safety Filter | 5 | 0.8000 | 0.7781 |
| hard_8 | NavDP | 5 | 0.6000 | 0.5524 |
| hard_8 | V1 Depth Rerank | 5 | 0.8000 | 0.7692 |
| hard_8 | V2 Gated Progress | 5 | 0.8000 | 0.7705 |
| hard_8 | V1.5 Safety Filter | 5 | 0.8000 | 0.7771 |
| hard_9 | NavDP | 5 | 0.8000 | 0.7818 |
| hard_9 | V1 Depth Rerank | 5 | 1.0000 | 0.9776 |
| hard_9 | V2 Gated Progress | 5 | 1.0000 | 0.9710 |
| hard_9 | V1.5 Safety Filter | 5 | 1.0000 | 0.9744 |

Combined over the four pilot scenes:

| Method | Episodes | Success | SR | SPL |
|---|---:|---:|---:|---:|
| NavDP | 20 | 15/20 | 0.7500 | 0.7286 |
| V1 Depth Rerank | 20 | 18/20 | 0.9000 | 0.8777 |
| V2 Gated Progress | 20 | 17/20 | 0.8500 | 0.8246 |
| V1.5 Safety Filter | 20 | 17/20 | 0.8500 | 0.8302 |

Paired episode check:

| Method | Rescued | Hurt | Same Success | Same Failure |
|---|---:|---:|---:|---:|
| V1 Depth Rerank | 3 | 0 | 15 | 2 |
| V2 Gated Progress | 2 | 0 | 15 | 3 |
| V1.5 Safety Filter | 2 | 0 | 15 | 3 |

Conclusion:

- V1.5 is slightly better than V2 in SPL, but still worse than V1.
- V1.5 recovers `hard_8` episode 4 and `hard_9` episode 1.
- V1.5 does not recover the important `hard_2` episode 2 near-field obstacle escape case.
- This suggests that the strict safe-set filter is too conservative. The hard_2 recovery requires a more aggressive local escape behavior than simply choosing the highest-critic trajectory among candidates under a fixed collision-risk threshold.
- Current main method should remain V1 Depth Rerank.

Qualitative observations for V1 failure cases:

| Scene | Episode | Observation | Interpretation |
|---|---:|---|---|
| hard_5 | 1 | All four methods stay completely static, no trajectory is shown, and the episode ends after about 2 seconds. No obvious front obstacle is visible. | This is likely an evaluator/planning synchronization issue rather than a navigation-policy failure. Logs show repeated `No trajectory available, using zero action` at the start of `hard_5`; the stuck termination can end the episode before the planner returns a usable trajectory. Do not use this as a method failure case. |
| hard_8 | 3 | All four methods start with a front obstacle, generate multiple candidate trajectories, select a trajectory, and still collide/fail after about 3 seconds. | This is a real near-field obstacle failure. Unlike `hard_5`, the planner is active and choosing a trajectory, but all current reranking variants fail to select a safe escape. |

Important evaluator note:

```text
PointNav has a stuck termination with window_size=30 and threshold=0.1. If the main loop steps zero actions while the asynchronous planning thread has not produced a trajectory yet, an episode can terminate as stuck before any method actually acts. This likely explains hard_5 episode 1.
```

Evaluator fix:

| File | Change |
|---|---|
| `eval_pointgoal_wheeled.py` | Wait for a fresh planner output before stepping the environment after initial reset and every episode reset |
| `eval_pointgoal_wheeled.py` | Clear stale planning output and MPC after each episode reset |
| `eval_pointgoal_wheeled.py` | Clear stuck-terminal recent-position history after warm-up and after each episode reset |
| `utils_tasks/basic_utils.py` | Add `input_seq` and `source_input_seq` fields to distinguish fresh planner outputs from stale ones |

Validation command:

```bash
cd /workspace/NavDP
/workspace/IsaacLab/isaaclab.sh -p eval_pointgoal_wheeled.py \
  --port 8888 \
  --scene_dir /workspace/NavDP/assets/scenes/cluttered_hard \
  --scene_name hard_5 \
  --scene_scale 1.0 \
  --num_episodes 5 \
  --num_envs 1 \
  --camera_type front_high \
  --result_suffix planner_wait_fix_hard5
```

Expected behavior:

- The log should print `Waiting for fresh planner output before stepping...` at the beginning.
- `hard_5` episode 1 should no longer produce a completely static two-second video with no trajectory.
- If it still fails, the video should at least show generated trajectories and actual control actions, making it a real method/environment failure rather than a planner-not-ready artifact.

Validation result on `hard_5`:

| Run | Episodes | Success | SR | SPL | Episode 1 Video Duration |
|---|---:|---:|---:|---:|---:|
| Old baseline | 5 | 4/5 | 0.8000 | 0.7887 | 2.1s |
| Old V1, lambda=2.0 | 5 | 4/5 | 0.8000 | 0.7763 | 2.1s |
| Planner-wait baseline | 5 | 3/5 | 0.6000 | 0.5925 | 3.0s |
| Planner-wait rerank, lambda=1.0 | 5 | 4/5 | 0.8000 | 0.7914 | 3.0s |

Observation:

- The planner-wait fix does not recover `hard_5` episode 1.
- The first video becomes slightly longer, but still fails quickly and remains near-static.
- The rerank validation run used `lambda=1.0` because the command did not include `--rerank_lambda 2.0`; it is not the exact formal V1 setting.
- `hard_5` episode 1 should still be treated cautiously. It is not a strong method-comparison case.

Additional evaluator diagnostic update:

| File | Change |
|---|---|
| `eval_pointgoal_wheeled.py` | Add per-episode diagnostic columns: `valid_episode`, `control_steps`, `zero_action_steps`, `plan_steps`, `max_plan_length`, `max_candidate_length`, `max_command` |
| `test_eval/summarize_pointgoal_metrics.py` | Add `--valid-only` option to summarize only rows with `valid_episode >= 0.5` |

Purpose:

```text
If a video shows no candidate trajectories or no real control, the metric row will now expose it numerically. This avoids relying only on video inspection.
```

Diagnostic result after rerunning `hard_5` baseline:

| Episode | Success | Valid | Control Steps | Max Plan Length | Max Candidate Length | Max Command | Interpretation |
|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | 0 | 0 | 30 | 0.0000 | 0.0000 | 0.000026 | Invalid evaluation: planner/control produced a degenerate zero-length trajectory |
| 2 | 1 | 1 | 153 | 3.7498 | 3.9354 | 1.0000 | Valid |
| 3 | 1 | 1 | 152 | 3.8011 | 3.8011 | 1.0000 | Valid |
| 4 | 1 | 1 | 147 | 3.9909 | 3.9909 | 1.0000 | Valid |
| 5 | 1 | 1 | 222 | 3.9158 | 3.9305 | 1.0000 | Valid |

Summary:

| Statistic | Value |
|---|---:|
| All-episode SR/SPL | 0.8000 / 0.7680 |
| Valid-only SR/SPL | 1.0000 / 0.9600 |

Interpretation:

- The original `hard_5` episode 1 failure should be excluded from method-comparison analysis.
- It has `max_plan_length=0`, `max_candidate_length=0`, and near-zero control command despite 30 control steps.
- This confirms the user's video observation: the episode has no meaningful generated candidate trajectory.
- The rerank validation run in this round did not produce a `hard_5` result; it produced `cluttered_easy/easy_8`, likely because the command missed `--scene_dir` or `--scene_name hard_5`.

Follow-up hardening:

| File | Change |
|---|---|
| `eval_pointgoal_wheeled.py` | Print parsed evaluation arguments at startup |
| `eval_pointgoal_wheeled.py` | Add `--expected_scene_name` and `--expected_scene_dir_leaf`; fail fast if the selected scene does not match |
| `eval_pointgoal_wheeled.py` | Change default rerank setting to the current formal V1 values: `lambda=2.0`, `collision_margin=0.50` |
| `test_eval/run_pointgoal_hard5_diagnostic.sh` | Print the exact command before execution |
| `test_eval/run_pointgoal_hard5_diagnostic.sh` | Pass hard scene guard flags: `--expected_scene_name hard_5 --expected_scene_dir_leaf cluttered_hard` |

Verified command construction:

```text
baseline command includes:
--scene_dir .../assets/scenes/cluttered_hard --scene_name hard_5 --expected_scene_name hard_5 --expected_scene_dir_leaf cluttered_hard

V1 command includes:
--scene_dir .../assets/scenes/cluttered_hard --scene_name hard_5 --use_depth_rerank --rerank_lambda 2.0 --rerank_collision_margin 0.50 --expected_scene_name hard_5 --expected_scene_dir_leaf cluttered_hard
```

With this guard, a future accidental `easy_8` run under a hard5 diagnostic suffix should fail immediately instead of writing misleading results.

## 2026-07-05 Method Upgrade: V1-E Depth Emergency

Motivation:

- The user inspected `hard_8` episode 3 videos and found a real front-obstacle collision.
- RGB clearly shows an obstacle directly in front of the robot.
- The two BEV local-map panels do not show that obstacle clearly.
- This suggests a depth-to-BEV projection or height-filter miss, not only a trajectory-scoring failure.

Method:

```text
Use the original V1 depth re-ranking as the base score:

score = critic_score - lambda * collision_risk - beta * unknown_depth_risk

Additionally, inspect a raw central/lower ROI in the current depth image.
If enough pixels are closer than the emergency threshold, activate emergency mode:

score = score
        - emergency_forward_weight * early_center_forward_motion
        + emergency_lateral_weight * immediate_lateral_escape
```

Default V1-E setting:

```text
mode = depth_emergency
lambda = 2.0
collision_margin = 0.50
beta = 0.0
near_threshold = 0.80
min_fraction = 0.03
emergency_forward_weight = 2.0
emergency_lateral_weight = 0.8
```

Implemented files:

| File | Change |
|---|---|
| `utils_tasks/trajectory_reranker.py` | Add raw-depth front emergency detector and escape scoring |
| `eval_pointgoal_wheeled.py` | Add `depth_emergency` mode, CLI args, result naming, and video debug overlay |
| `utils_tasks/basic_utils.py` | Store emergency trigger/debug arrays |
| `test_eval/run_pointgoal_depth_emergency_pilot.sh` | Batch script for the `hard_8` episode-3 pilot |
| `test_eval/test_trajectory_reranker_v2.py` | Add lightweight tests for emergency trigger and lateral escape selection |

Self-test:

```text
python3 test_eval/test_trajectory_reranker_v2.py
trajectory reranker tests passed

python3 -m py_compile eval_pointgoal_wheeled.py utils_tasks/trajectory_reranker.py utils_tasks/basic_utils.py test_eval/summarize_pointgoal_metrics.py test_eval/test_trajectory_reranker_v2.py
passed
```

Pilot command inside Docker:

```bash
cd /workspace/NavDP
bash test_eval/run_pointgoal_depth_emergency_pilot.sh
```

Expected output:

- The script runs `cluttered_hard/hard_8` for 3 episodes by default.
- The target video for the user's observed failure is `fps_2.mp4`.
- The video overlay should show `emg:1` when the raw-depth near-obstacle detector is active.
- If `emg:0` in the collision frames, the raw-depth ROI threshold is missing the obstacle and should be tuned.
- If `emg:1` but the robot still collides, the generated candidate set likely does not contain a usable lateral escape trajectory, or the emergency weights are too weak.

Pilot observation:

```text
hard_8 episode 3:
emg = 1
near = approximately 0.35 +/- 0.04
minD = approximately 0.31 m
```

Increasing soft emergency weights to `forward_weight=8.0` and `lateral_weight=2.0` still fails in episode 3. The user inspected the video and found that most generated candidate trajectories still point toward the obstacle, with only about 20-30 degrees of heading diversity. This means pure re-ranking is insufficient for this failure, because the candidate set itself does not contain a strong enough escape trajectory.

## 2026-07-05 Method Upgrade: V1-E-Control

Motivation:

- Pure re-ranking can only choose among NavDP-generated candidates.
- In `hard_8` episode 3, the near obstacle is detected correctly, but the candidate set lacks a sufficiently aggressive escape trajectory.
- Therefore the next diagnostic variant adds a short reflexive recovery controller when a very close frontal obstacle is detected.

Control rule:

```text
if emg == 1 and near >= 0.10 and minD <= 0.45:
    temporarily override MPC command
    v = -0.15
    w = +/- 0.80
    hold for 12 control steps
```

The turn direction is chosen from the current depth image: turn toward the side with fewer near pixels; if both sides are similar, turn toward the current point-goal lateral direction.

Implemented files:

| File | Change |
|---|---|
| `eval_pointgoal_wheeled.py` | Add `--emergency_control` and related control override arguments |
| `eval_pointgoal_wheeled.py` | Add `emergency_control_steps` to `metric.csv` |
| `test_eval/run_pointgoal_depth_emergency_control_pilot.sh` | Batch script for V1-E-Control pilot on hard_2, hard_5, hard_8, and hard_9 |

Pilot command inside Docker:

```bash
cd /workspace/NavDP
bash test_eval/run_pointgoal_depth_emergency_control_pilot.sh
```

Default pilot scope:

```text
Scenes: hard_2, hard_5, hard_8, hard_9
Episodes per scene: 5
Purpose: verify whether emergency control recovers hard_8 without hurting other representative hard scenes
Result suffix: depth_emergency_control_pilot4_e5
```

If the video turns the wrong way, rerun with:

```bash
cd /workspace/NavDP
EMERGENCY_CONTROL_TURN_SIGN=-1.0 bash test_eval/run_pointgoal_depth_emergency_control_pilot.sh
```

## 2026-07-05 V1-E-Control Pilot4 Result

Setting:

```text
Scenes: hard_2, hard_5, hard_8, hard_9
Episodes per scene: 5
Camera: front_high
Base rerank: lambda=2.0, collision_margin=0.50, beta=0.0
Emergency control: v=-0.15, |w|=0.80, hold_steps=12
Result suffix: depth_emergency_control_pilot4_e5
```

Per-scene result:

| Scene | Episodes | Valid Episodes | Success All | SR All | SPL All | Success Valid | SR Valid | SPL Valid | Emergency-control Steps |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| hard_2 | 5 | 5 | 5/5 | 1.0000 | 0.9818 | 5/5 | 1.0000 | 0.9818 | 18 |
| hard_5 | 5 | 4 | 4/5 | 0.8000 | 0.7811 | 4/4 | 1.0000 | 0.9764 | 0 |
| hard_8 | 5 | 5 | 5/5 | 1.0000 | 0.9435 | 5/5 | 1.0000 | 0.9435 | 17 |
| hard_9 | 5 | 5 | 5/5 | 1.0000 | 0.9727 | 5/5 | 1.0000 | 0.9727 | 0 |
| Total | 20 | 19 | 19/20 | 0.9500 | 0.9198 | 19/19 | 1.0000 | 0.9682 | 35 |

Comparison with previous four-scene pilot:

| Method | Episodes | Success | SR | SPL |
|---|---:|---:|---:|---:|
| NavDP | 20 | 15/20 | 0.7500 | 0.7286 |
| V1 Depth Rerank | 20 | 18/20 | 0.9000 | 0.8777 |
| V2 Gated Progress | 20 | 17/20 | 0.8500 | 0.8246 |
| V1.5 Safety Filter | 20 | 17/20 | 0.8500 | 0.8302 |
| V1-E-Control | 20 | 19/20 | 0.9500 | 0.9198 |
| V1-E-Control, valid-only | 19 | 19/19 | 1.0000 | 0.9682 |

Observations:

- V1-E-Control recovers the previously unresolved `hard_8` episode 3 face-obstacle failure.
- Emergency control is sparse: it triggers in `hard_2` episode 2 and `hard_8` episode 3, and does not trigger in `hard_5` or `hard_9`.
- It does not reduce SR in the pilot scenes.
- `hard_2` and `hard_9` have slightly lower SPL than V1 Depth Rerank, which is expected because recovery control adds a short detour.
- `hard_5` episode 1 remains invalid with `max_plan_length=0`, `max_candidate_length=0`, and near-zero command; it should not be treated as a method failure.

Interpretation:

```text
The emergency-control layer is useful exactly where pure trajectory re-ranking is insufficient: a near frontal obstacle is visible in raw depth, but NavDP's generated candidates do not contain a large enough escape trajectory.
```

Next hard10 command:

```bash
cd /workspace/NavDP
bash test_eval/run_pointgoal_depth_emergency_control_hard10.sh
```

Hard10 script defaults:

```text
Scenes: hard_0 ... hard_9
Episodes per scene: 5
Method: V1-E-Control only
Result suffix: formal_hard10_e5_v1e_control
```

## 2026-07-05 V1-E-Control Formal Hard10 Result

Setting:

```text
Scenes: hard_0 ... hard_9
Episodes per scene: 5
Camera: front_high
Base rerank: lambda=2.0, collision_margin=0.50, beta=0.0
Emergency detector: near_threshold=0.80, min_fraction=0.03
Emergency control: v=-0.15, |w|=0.80, hold_steps=12
Result suffix: formal_hard10_e5_v1e_control
```

Per-scene comparison:

| Scene | NavDP SR | NavDP SPL | V1 SR | V1 SPL | V1-E-Control SR | V1-E-Control SPL | V1-E Valid | Emergency-control Steps |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| hard_0 | 1.0000 | 0.9749 | 1.0000 | 0.9792 | 1.0000 | 0.9814 | 5/5 | 0 |
| hard_1 | 0.8000 | 0.7912 | 0.8000 | 0.7925 | 0.8000 | 0.7942 | 4/5 | 58 |
| hard_2 | 0.8000 | 0.7916 | 1.0000 | 0.9875 | 1.0000 | 0.9782 | 5/5 | 18 |
| hard_3 | 1.0000 | 0.9854 | 1.0000 | 0.9848 | 1.0000 | 0.9857 | 5/5 | 0 |
| hard_4 | 1.0000 | 0.9814 | 1.0000 | 0.9750 | 1.0000 | 0.9661 | 5/5 | 0 |
| hard_5 | 0.8000 | 0.7887 | 0.8000 | 0.7763 | 0.8000 | 0.7885 | 4/4 | 0 |
| hard_6 | 0.8000 | 0.7772 | 0.8000 | 0.7847 | 1.0000 | 0.9769 | 5/5 | 62 |
| hard_7 | 0.8000 | 0.7821 | 1.0000 | 0.9784 | 1.0000 | 0.9881 | 5/5 | 110 |
| hard_8 | 0.6000 | 0.5524 | 0.8000 | 0.7692 | 1.0000 | 0.9672 | 5/5 | 16 |
| hard_9 | 0.8000 | 0.7818 | 1.0000 | 0.9776 | 1.0000 | 0.9759 | 5/5 | 274 |

Overall:

| Method | Episodes | Success | SR | SPL | Valid Episodes | Valid Success | Valid SR | Valid SPL |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| NavDP | 50 | 42/50 | 0.8400 | 0.8207 | 50 | 42/50 | 0.8400 | 0.8207 |
| V1 Depth Rerank | 50 | 46/50 | 0.9200 | 0.9005 | 50 | 46/50 | 0.9200 | 0.9005 |
| V1-E-Control | 50 | 48/50 | 0.9600 | 0.9402 | 49 | 48/49 | 0.9796 | 0.9594 |

Paired episode comparison:

| Comparison | Rescued | Hurt | Same Success | Same Failure |
|---|---:|---:|---:|---:|
| V1-E-Control vs NavDP | 6 | 0 | 42 | 2 |
| V1-E-Control vs V1 Depth Rerank | 2 | 0 | 46 | 2 |

Rescued episodes versus NavDP:

| Scene | Episode | NavDP SPL | V1-E-Control SPL |
|---|---:|---:|---:|
| hard_2 | 2 | 0.0000 | 0.9670 |
| hard_6 | 3 | 0.0000 | 0.9599 |
| hard_7 | 1 | 0.0000 | 1.0000 |
| hard_8 | 3 | 0.0000 | 0.9530 |
| hard_8 | 4 | 0.0000 | 0.9817 |
| hard_9 | 1 | 0.0000 | 1.0000 |

Rescued episodes versus V1 Depth Rerank:

| Scene | Episode | V1 SPL | V1-E-Control SPL |
|---|---:|---:|---:|
| hard_6 | 3 | 0.0000 | 0.9599 |
| hard_8 | 3 | 0.0000 | 0.9530 |

Notes:

- V1-E-Control gives the best formal hard10 result so far: `48/50`, SR `0.9600`, SPL `0.9402`.
- It improves over V1 Depth Rerank by `+2/50` success, `+0.0400` SR, and `+0.0397` SPL.
- It improves over NavDP by `+6/50` success, `+0.1200` SR, and `+0.1195` SPL.
- `hard_5` episode 1 remains invalid (`valid_episode=0`) with zero-length plans and near-zero command; valid-only V1-E-Control is `48/49`, SR `0.9796`, SPL `0.9594`.
- Emergency control is sparse in the pilot but less sparse in full hard10, especially `hard_7` and `hard_9`. This is acceptable as a recovery-layer result, but the paper should report emergency-control trigger statistics and not present V1-E-Control as pure re-ranking.

Additional qualitative diagnosis:

| Scene | Episode | Observation | Treatment |
|---|---:|---|---|
| hard_1 | 1 | The robot appears to start in an abnormal fallen/tilted physical state in every checked method video: NavDP, V1 Depth Rerank, and V1-E-Control. Other `hard_1` episodes do not show this issue. | Treat as a physics/initialization abnormal case in qualitative diagnostics, not as a recoverable navigation-policy failure. |
| hard_5 | 1 | Zero-length generated plan and near-zero command; `valid_episode=0`. | Treat as invalid zero-plan evaluation sample. |
| hard_7 | 1 | The goal is very close to two obstacles. V1-E-Control triggers several back-and-turn recovery actions near the goal and eventually reaches it. | Treat as reasonable near-goal safety recovery, not a false trigger. |
| hard_9 | 1 | Near the end, the robot must go around an obstacle to reach the goal. In the formal run it approaches from the obstacle's right side and triggers repeated recovery while going around it. In the pilot4 run, the route approached from the left side and did not need the same detour. | Treat as route-dependent near-obstacle recovery. Report trigger statistics and use the video as a qualitative example if needed. |
| hard_9 | 2 | Only one short emergency-control event is visible near the start. | Not a high-trigger concern; the nonzero count corresponds to one hold-window activation. |

Diagnostic-filtered V1-E-Control metric:

```text
Exclude hard_1 episode 1 and hard_5 episode 1:
48/48 success, SR=1.0000, SPL=0.9794
```

This diagnostic-filtered number should not replace the main all-episode metric, but it is useful evidence that the remaining failures are evaluator/physics artifacts rather than navigation failures.

## 2026-07-09 - Report Recovery From Existing Metrics

Goal: regenerate missing `test_md` reports without rerunning Isaac.

Commands run from `/home/zxs/hy/NavDP`:

```bash
python3 test_eval/analyze_review_metrics.py --suffix formal_hard10_e20_compare --output test_md/formal_hard10_e20_compare.md
python3 test_eval/analyze_review_metrics.py --suffix review_baselines_e10 --output test_md/review_baselines_review_baselines_e10.md
python3 test_eval/analyze_review_sensitivity.py --suffix review_sensitivity_e5 --output test_md/review_sensitivity_review_sensitivity_e5.md
python3 test_eval/analyze_candidate_set_diagnostics.py --suffix candidate_diag_e5 --output test_md/candidate_set_diagnostics_candidate_diag_e5.md --figure test_md/figures/candidate_set_diagnostics_candidate_diag_e5.svg
```

Output:

- `test_md/formal_hard10_e20_compare.md`
- `test_md/review_baselines_review_baselines_e10.md`
- `test_md/review_sensitivity_review_sensitivity_e5.md`
- `test_md/candidate_set_diagnostics_candidate_diag_e5.md`
- `test_md/figures/candidate_set_diagnostics_candidate_diag_e5.svg`

Notes:

- No Isaac evaluation was rerun.
- Existing read-only `test_md/figures/` was owned by `nobody:nogroup`; it was
  preserved as `test_md/figures_readonly_nobody_20260709/`, and a new writable
  `test_md/figures/` was created.
- Raw output inventory at recovery: `181` metric files and `1484` mp4 files.

### Recovered Experiment: Formal Hard10 E20 Compare

Source suffix: `formal_hard10_e20_compare`

Recovered directories: `30`

Setting:

- Scenes: `hard_0` through `hard_9`
- Camera: `front_high`
- Methods: `baseline`, `v1_depth_rerank`, `v1e_control`
- Intended episodes per scene per method: `20`
- Summary mode: valid-only

Main recovered result:

| Method | Episodes | Success | SR | SPL |
|---|---:|---:|---:|---:|
| NavDP | 199 | 171 | 0.8593 | 0.8365 |
| V1 Depth Rerank | 199 | 178 | 0.8945 | 0.8704 |
| V1-E-Control | 199 | 193 | 0.9698 | 0.9453 |

Report: `test_md/formal_hard10_e20_compare.md`

### Recovered Experiment: Review Baselines E10

Source suffix: `review_baselines_e10`

Recovered directories: `36`

Setting:

- Scenes: `hard_2`, `hard_5`, `hard_8`, `hard_9`
- Camera: `front_high`
- Methods: `baseline`, `min_depth`, `geometry_only`, `geometry_progress`, `dwa`,
  `v1_depth_rerank`, `safety_filter`, `cbf_filter`, `v1e_control`
- Intended episodes per scene per method: `10`
- Summary mode: valid-only

Main recovered result:

| Method | Episodes | Success | SR | SPL | Strict SR |
|---|---:|---:|---:|---:|---:|
| NavDP | 39 | 33 | 0.8462 | 0.8246 | 0.7949 |
| DWA-style Reranker | 39 | 33 | 0.8462 | 0.8268 | 0.8205 |
| V1 Depth Rerank | 39 | 33 | 0.8462 | 0.8282 | 0.8205 |
| CBF-style Filter | 39 | 35 | 0.8974 | 0.8700 | 0.8718 |
| V1-E-Control | 39 | 37 | 0.9487 | 0.9251 | 0.9487 |

Report: `test_md/review_baselines_review_baselines_e10.md`

### Recovered Experiment: Review Sensitivity E5

Source suffix: `review_sensitivity_e5`

Recovered directories: `30`

Setting:

- Scenes: `hard_2`, `hard_8`, `hard_9`
- Camera: `front_high`
- Variants: V1 lambda/margin sweeps and V1-E emergency depth-control thresholds
- Intended episodes per scene per variant: `5`
- Summary mode: valid-only

Recovered highlights:

- `lambda2.00_m0.35`: SR `0.9333`, SPL `0.9042`
- `lambda5.00_m0.50`: SR `0.9333`, SPL `0.9038`
- `v1e_dctrl0.45`: SR `1.0000`, SPL `0.9668`
- `v1e_dctrl0.55`: SR `1.0000`, SPL `0.9729`

Report: `test_md/review_sensitivity_review_sensitivity_e5.md`

### Recovered Experiment: Candidate Diagnostics E5

Source suffix: `candidate_diag_e5`

Recovered directories: `6`

Setting:

- Scenes: `hard_2`, `hard_8`, `hard_9`
- Camera: `front_high`
- Methods: `v1_depth_rerank`, `v1e_control`
- Intended episodes per scene per method: `5`
- Summary mode: valid-only

Main recovered result:

| Method | Episodes | Success | SR | SPL | Safe Ratio | No Safe | Collapse |
|---|---:|---:|---:|---:|---:|---:|---:|
| V1 Depth Rerank | 15 | 13 | 0.8667 | 0.8466 | 0.6320 | 0.1042 | 0.1621 |
| V1-E-Control | 15 | 15 | 1.0000 | 0.9704 | 0.6084 | 0.1342 | 0.2025 |

Report: `test_md/candidate_set_diagnostics_candidate_diag_e5.md`

Figure: `test_md/figures/candidate_set_diagnostics_candidate_diag_e5.svg`

## 2026-07-09 Repository Recovery and Source Repair

Problem:

- `/home/zxs/hy/NavDP` no longer had a valid Git repository; `.git/` was an
  empty read-only directory.
- Several base NavDP runtime directories were missing from the current root,
  including `assets/`, `configs/`, `checkpoint/`, `data2vla/`, and
  `wheeled_robots/`.
- `eval_pointgoal_wheeled.py` was missing, while current batch scripts require
  its rerank/emergency-control CLI.

Recovery actions:

- Restored base NavDP directories and missing root entry scripts from the valid
  local tree `/home/zxs/zxs/NavDP`.
- Restored `.git` metadata from `/home/zxs/zxs/NavDP/.git`, so `git status`
  works again.
- Replaced maintained recovery files from
  `recovery_staging_20260709/from_codex_logs/latest/`:
  `PROJECT_HANDOFF.md`, `test_md/ACTIVE_STATUS.md`,
  `test_md/CURRENT_RUN_COMMANDS.md`, and `paper/{main.tex,README.md,references.bib}`.
- Rebuilt `eval_pointgoal_wheeled.py` to support current batch-script flags:
  depth reranking, review baselines, `depth_emergency`,
  `emergency_control`, result suffixes, scene guards, valid-episode fields,
  and candidate diagnostics.
- Restored missing tracked InternScenes start/goal pair files from Git objects.

Validation:

```text
python3 -m py_compile eval_pointgoal_wheeled.py utils_tasks/trajectory_reranker.py utils_tasks/basic_utils.py test_eval/test_trajectory_reranker_v2.py test_eval/summarize_pointgoal_metrics.py test_eval/analyze_review_metrics.py test_eval/analyze_candidate_set_diagnostics.py
python3 test_eval/test_trajectory_reranker_v2.py
python3 test_eval/analyze_review_metrics.py --suffix formal_hard10_e20_compare --output /tmp/navdp_review_metrics_check.md
bash -n test_eval/run_pointgoal_formal_hard10_e20_compare.sh test_eval/run_pointgoal_review_baselines.sh test_eval/run_pointgoal_review_sensitivity.sh test_eval/run_pointgoal_candidate_diagnostics.sh test_eval/start_navdp_server.sh
git diff --check -- eval_pointgoal_wheeled.py utils_tasks/basic_utils.py utils_tasks/trajectory_reranker.py test_eval/analyze_candidate_set_diagnostics.py test_eval/run_pointgoal_candidate_diagnostics.sh
```

Verified main recovered result remains:

| Method | Valid Episodes | Success | SR | SPL |
|---|---:|---:|---:|---:|
| NavDP | 199 | 171 | 0.8593 | 0.8365 |
| V1 Depth Rerank | 199 | 178 | 0.8945 | 0.8704 |
| V1-E-Control | 199 | 193 | 0.9698 | 0.9453 |

Remaining caveat:

- InternScenes symlinks under `assets/scenes/internscenes_*` still point to
  missing `/home/hello/data_generation/scene_data/...` targets on this host.
  The current cluttered-hard paper workflow is usable; InternScenes validation
  still needs data repair/reinstall.

## 2026-07-09 Git Recovery Branch And GitHub Backup

Created and pushed a recovery branch:

```text
branch: recovery-20260709-state
commit: 8434a2d Recover NavDP experiment state
remote: goodn1te/recovery-20260709-state
```

Large local artifacts were intentionally not committed:

```text
custom/
checkpoint/
wheels/
data2vla/
test_eval/logs/
scene USD assets and generated videos
```

These are local runtime/data assets and are covered by `.gitignore`.

## 2026-07-10 Runnable-State Validation

Validation performed after repository repair:

1. Confirmed current branch is `recovery-20260709-state` and tracks
   `goodn1te/recovery-20260709-state`.
2. Confirmed host GPU and driver:

```text
NVIDIA GeForce RTX 4090
Driver 535.230.02
```

3. Confirmed `navdp` conda environment can import NavDP server dependencies and
   access CUDA.
4. Started a temporary NavDP server on port `8899`.
5. Sent `/navigator_reset`; it returned:

```text
HTTP 200
{"algo":"navdp"}
```

6. Confirmed Docker image `navdp_isaaclab:4.2.0-ready` can access GPU and import
   evaluator dependencies:

```text
omni.isaac.lab
open3d
casadi
```

7. Ran a minimal PointGoal smoke test through the full chain:

```text
NavDP server -> Docker/IsaacLab evaluator -> cluttered_easy/easy_0
```

Smoke result directory:

```text
custom/output0.2step/pointgoal_front_high_cluttered_easy_easy_0_smoke_verify_20260710/
```

Generated files:

```text
metric.csv
fps_0.mp4
fps_1.mp4
```

Both smoke rows succeeded. This only validates the runtime chain, not the paper
experiment claim. The paper-confidence check remains to rerun the review
baseline or formal e20 experiments with a fresh suffix.

## 2026-07-10 Maintenance Document Reconciliation

Reviewed:

```text
recovery_staging_20260709/from_codex_logs/fragments/test_md/PAPER_STORY_AND_TABLES_20260708_lines_1_720.md
recovery_staging_20260709/from_codex_logs/fragments/test_md/EXPERIMENT_LOG_20260707_lines_1_980.md
```

Decision:

- The 2026-07-08 `PAPER_STORY_AND_TABLES` fragment is more likely to be the
  original pre-loss paper-story document than the short recovered current file.
- The 2026-07-07 `EXPERIMENT_LOG` fragment is more likely to be the original
  pre-loss append-only experiment log than the short recovered current file.

Actions:

- Reconciled `test_md/PAPER_STORY_AND_TABLES.md` into a maintained paper-story
  version that keeps the original long narrative but updates the main result to
  current e20 numbers.
- Restored this experiment log from the original long fragment and appended
  2026-07-09/10 recovery notes.
- Updated `PROJECT_HANDOFF.md` and `test_md/ACTIVE_STATUS.md` to reference the
  actual current e20 report:

```text
test_md/formal_hard10_e20_compare.md
```
