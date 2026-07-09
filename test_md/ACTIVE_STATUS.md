# Active Status

Last consolidated: 2026-07-09, after repository/source recovery

This file is the maintained single source of truth for the current project state. New conversations should update this file whenever the active method, results, commands, or next steps change.

## Project Goal

Write a small paper based on NavDP by adding and evaluating a training-free test-time safety layer.

## Repository Recovery State

The `/home/zxs/hy/NavDP` tree was repaired on 2026-07-09 after the current
root lost valid Git metadata and several base source directories. The recovery
kept existing raw outputs under `custom/output0.2step/`, restored base NavDP
source/assets from `/home/zxs/zxs/NavDP`, restored `.git` metadata from that
valid local clone, and replaced maintained paper/status files from
`recovery_staging_20260709/from_codex_logs/latest/`.

Current runnable source is present for the cluttered-hard PointGoal workflow:

```text
eval_pointgoal_wheeled.py
configs/
wheeled_robots/
assets/scenes/cluttered_hard/
checkpoint/navdp-cross-modal.ckpt
utils_tasks/trajectory_reranker.py
```

Known remaining data caveat: `assets/scenes/internscenes_*` still contains
broken symlinks to `/home/hello/data_generation/scene_data/...` on the host.
Do not treat InternScenes validation as available until those targets are
reinstalled or relinked.

Current working title:

```text
Depth-aware Test-time Trajectory Re-ranking for Robust Navigation Diffusion Policy
```

Current paper draft:

```text
paper/main.tex
paper/main.pdf
```

Paper folder:

```text
paper/
```

## Current Method

The active method has two levels:

| Name | Meaning | Paper role |
|---|---|---|
| NavDP | Original learned critic selection. | Baseline |
| V1 Depth Rerank | Selects among NavDP candidates using critic score minus depth collision risk. | Main reranking component |
| V1-E-Control | V1 plus sparse raw-depth back-and-turn emergency recovery. | Full safety supervisor / best current method |

Important distinction:

```text
V1 is a pure candidate reranker.
V1-E-Control is not pure reranking; it adds an explicit emergency recovery action.
```

The strongest current framing is:

```text
NavDP's candidate set lets us diagnose whether a failure is a critic-selection error or a candidate-set/near-field failure. Reranking addresses the first case; emergency recovery addresses the second.
```

## Current Main Result

Use the formal hard10 e20 result in the paper.

Setting:

```text
Task: PointGoal
Scenes: cluttered_hard hard_0 ... hard_9
Camera: front_high
Episodes: 20 per scene
Valid episodes: 199
Invalid episode: one hard_5 zero-plan diagnostic artifact
```

Aggregate:

| Method | Valid Episodes | Success | SR | SPL |
|---|---:|---:|---:|---:|
| NavDP | 199 | 171 | 0.8593 | 0.8365 |
| V1 Depth Rerank | 199 | 178 | 0.8945 | 0.8704 |
| V1-E-Control | 199 | 193 | 0.9698 | 0.9453 |

Per-scene and pairwise rescue/hurt source:

```text
test_md/review_experiment_diagnostics.md
```

Do not use the older 50-episode table as the main paper result unless explicitly reverting to the e5 setting.

## Completed Supporting Evidence

### Review Baselines

Source:

```text
test_md/review_baselines_review_baselines_e10.md
```

Setting:

```text
Scenes: hard_2, hard_5, hard_8, hard_9
Episodes: 10 per scene
Valid rows per method: 39
```

Key result:

| Method | SR | SPL | Strict SR | Fast Fail | Contact |
|---|---:|---:|---:|---:|---:|
| NavDP | 0.8462 | 0.8246 | 0.7949 | 0.1282 | 0.0769 |
| Min-Depth Heuristic | 0.7949 | 0.7530 | 0.7692 | 0.1538 | 0.0769 |
| Geometry-only Min-Risk | 0.8205 | 0.8010 | 0.7949 | 0.1282 | 0.0513 |
| Geometry-only Progress | 0.7949 | 0.7813 | 0.7692 | 0.1282 | 0.0513 |
| DWA-style Reranker | 0.8462 | 0.8268 | 0.8205 | 0.1282 | 0.0769 |
| V1 Depth Rerank | 0.8462 | 0.8282 | 0.8205 | 0.1282 | 0.0513 |
| Safety Filter | 0.8462 | 0.8251 | 0.8205 | 0.1538 | 0.0256 |
| CBF-style Filter | 0.8974 | 0.8700 | 0.8718 | 0.1026 | 0.0513 |
| V1-E-Control | 0.9487 | 0.9251 | 0.9487 | 0.0256 | 0.0256 |

Interpretation:

```text
Min-Depth is worse than NavDP, so the result is not explained by a trivial nearest-depth heuristic.
DWA-style roughly ties NavDP/V1 and does not produce a clear SR gain.
CBF-style is the strongest non-emergency baseline, but still trails V1-E-Control by 2/39 successes and lower SPL/strict SR.
V1-E-Control remains the strongest method on this review subset because it can leave candidate selection during raw-depth near-field danger.
```

### Sensitivity

Source:

```text
test_md/review_sensitivity_review_sensitivity_e5.md
```

Key result:

```text
Depth-only lambda/margin changes cannot remove all difficult failures.
V1-E-Control with d_ctrl=0.45 and d_ctrl=0.55 both reach 15/15 success on hard_2, hard_8, hard_9.
Default remains d_ctrl=0.45 because it is less intrusive.
```

### Candidate-Set Diagnostics

Source:

```text
test_md/candidate_set_diagnostics_candidate_diag_e5.md
test_md/figures/candidate_set_diagnostics_candidate_diag_e5.svg
```

Key interpretation:

```text
hard_2 episode 1: a large pink obstacle fills the front camera view near the start, but BEV risk is still insufficient; V1 fails, V1-E triggers one raw-depth emergency recovery and succeeds.
hard_8 episode 2: a short green near-start obstacle is not projected into BEV; V1 fails, V1-E triggers one raw-depth emergency recovery and succeeds.
hard_2 can support candidate-set-collapse / near-field recovery. hard_8 is better described as a BEV blind-spot near-field failure, not candidate-set collapse.
```

Use this as mechanism analysis, not as the main performance table.

Important caveat:

```text
Do not claim that V1-E-Control improves candidate-set quality.
Aggregate candidate diagnostics can look similar or even slightly worse for V1-E than for V1, because V1-E does not change NavDP candidate generation.
The correct interpretation is that V1-E succeeds despite similar candidate-set risk by bypassing candidate selection when raw-depth near-field danger is detected.
```

Current conservative paper positioning:

```text
This is not a strong model-architecture innovation.
Frame the work as a diagnostic study of NavDP near-field failure modes plus a lightweight training-free safety supervisor.
Avoid overclaiming novelty; emphasize empirical failure analysis, paired rescues, and sparse emergency recovery.
```

## Environment And Commands

Use:

```text
test_md/CURRENT_RUN_COMMANDS.md
```

Current host path:

```text
/home/zxs/hy/NavDP
```

Current Docker image:

```text
navdp_isaaclab:4.2.0-ready
```

Current evaluator mount:

```text
/workspace/NavDP
```

Start NavDP server on host:

```bash
conda activate navdp
cd /home/zxs/hy/NavDP/baselines/navdp
python3 navdp_server.py --port 8888 --checkpoint /home/zxs/hy/NavDP/checkpoint/navdp-cross-modal.ckpt
```

Run current formal comparison inside Docker:

```bash
cd /workspace/NavDP
bash test_eval/run_pointgoal_formal_hard10_e20_compare.sh
```

Run review baselines:

```bash
cd /workspace/NavDP
bash test_eval/run_pointgoal_review_baselines.sh
```

Run sensitivity:

```bash
cd /workspace/NavDP
bash test_eval/run_pointgoal_review_sensitivity.sh
```

Run candidate diagnostics:

```bash
cd /workspace/NavDP
bash test_eval/run_pointgoal_candidate_diagnostics.sh
```

## File Map

Maintain these:

| File | Role |
|---|---|
| `PROJECT_HANDOFF.md` | First-read overview for new conversations |
| `test_md/ACTIVE_STATUS.md` | Current truth; update this when state changes |
| `test_md/CURRENT_RUN_COMMANDS.md` | Current runnable commands and environment |
| `test_md/EXPERIMENT_LOG.md` | Detailed append-only experiment history |
| `test_md/review_experiment_diagnostics.md` | Formal e20 main result diagnostics |
| `test_md/review_comments_experiment_response.md` | Reviewer-concern response plan |
| `paper/main.tex` | Current LaTeX paper draft |
| `paper/README.md` | Paper folder summary and build command |

Archived historical or one-off references:

```text
test_md/archive_legacy/VIDEO_BLACK_FIX.md
test_md/archive_legacy/CAMERA_CONFIGURATION.md
test_md/archive_legacy/FRONT_HIGH_CAMERA_ANALYSIS.md
test_md/archive_legacy/MODEL_INPUT_ANALYSIS.md
test_md/archive_legacy/GO2W_ADAPTATION_ANALYSIS.md
test_md/archive_legacy/INTERNSCENES_ISSUE_ANALYSIS.md
test_md/archive_legacy/RESEARCH_PLAN_DEPTH_RERANK.md
```

These can be useful for details, but they should not be treated as current project state.

Removed legacy clutter from `test_md` top level:

```text
old May 2026 logs, old hard-coded /home/hello evaluation scripts, old generated reports,
and obsolete run manuals.
```

## Next Work

Highest-value next steps:

1. Add a direct emergency-recovery table: trigger episodes, success when triggered, success without trigger, average emergency steps.
2. Choose final qualitative videos or figures for `hard_2` and `hard_8` failure/recovery cases.
3. Add candidate-diagnostic figures only if they clarify the mechanism without overclaiming candidate quality.
4. Polish the paper text for conservative claims: training-free safety supervisor, not learned model improvement.
5. If data becomes available, run external scene validation on InternScenes or another scene set.

## Update Protocol

When future work changes the project:

1. Update `Last consolidated`.
2. Update the relevant current result, caveat, or next step in this file.
3. Append detailed experiment notes to `test_md/EXPERIMENT_LOG.md`.
4. If commands changed, update `test_md/CURRENT_RUN_COMMANDS.md`.
5. If paper numbers changed, update both `paper/main.tex` and `paper/README.md`.
