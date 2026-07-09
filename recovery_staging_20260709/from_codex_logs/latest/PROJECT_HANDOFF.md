# NavDP Project Handoff

This is the first file a new Codex/assistant conversation should read.

本项目当前目标不是重新复现原始 NavDP，而是在已发表 NavDP 工作基础上做一个可写小论文的实验改进。当前主线是：

```text
Depth-aware test-time safety supervision for NavDP.
Base: NavDP candidate trajectory generation.
V1: depth-aware candidate trajectory reranking.
V1-E-Control: V1 plus sparse raw-depth emergency recovery.
```

## Start Here

New conversations should read these files in order:

1. `PROJECT_HANDOFF.md`
2. `test_md/ACTIVE_STATUS.md`
3. `test_md/CURRENT_RUN_COMMANDS.md`
4. `paper/README.md`
5. `paper/main.tex`

Only read older `test_md/*.md` files when a specific detail is needed. Many of them are historical or one-off diagnostics.
Historical background notes that are not part of the active workflow live under `test_md/archive_legacy/`.

## Current Paper Story

NavDP outputs multiple candidate local trajectories and uses a learned critic to select one. In cluttered scenes, especially with the `front_high` camera setting, the critic can select trajectories that are locally risky. The current method keeps the NavDP model fixed and adds a test-time safety layer:

```text
RGB-D + goal -> NavDP -> candidate trajectories + critic scores
                         -> depth/geometric risk diagnosis
                         -> rerank or emergency recovery
                         -> MPC / wheel command
```

The key framing is not "we retrained NavDP". The key framing is:

```text
Use NavDP's multi-candidate output to diagnose safety failures:
1. critic-selection error: safe candidates exist, but the critic chooses a risky one;
2. candidate-set collapse / near-field failure: candidates or BEV risk are insufficient, so emergency recovery is needed.
```

## Main Results To Use

The current paper draft uses the formal hard10 e20 comparison, not the earlier hard10 e5 table.

Formal setting:

```text
Task: PointGoal
Scenes: cluttered_hard hard_0 ... hard_9
Camera: front_high
Episodes: 20 per scene
Valid episodes: 199, because one hard_5 episode is invalid/zero-plan
```

Aggregate current result:

| Method | Valid Episodes | Success | SR | SPL |
|---|---:|---:|---:|---:|
| NavDP | 199 | 171 | 0.8593 | 0.8365 |
| V1 Depth Rerank | 199 | 178 | 0.8945 | 0.8704 |
| V1-E-Control | 199 | 193 | 0.9698 | 0.9453 |

Source files:

```text
test_md/review_experiment_diagnostics.md
paper/main.tex
paper/README.md
```

Do not mix these with the older e5 result:

```text
NavDP 42/50, V1 46/50, V1-E-Control 48/50
```

The e5 result is useful as history, but the current paper uses e20/199-valid-episode numbers.

## Active Code Files

Main method and metrics:

```text
eval_pointgoal_wheeled.py
utils_tasks/trajectory_reranker.py
utils_tasks/basic_utils.py
```

Batch scripts and analysis:

```text
test_eval/run_pointgoal_formal_hard10_e20_compare.sh
test_eval/run_pointgoal_review_baselines.sh
test_eval/run_pointgoal_review_sensitivity.sh
test_eval/run_pointgoal_candidate_diagnostics.sh
test_eval/analyze_review_metrics.py
test_eval/analyze_review_sensitivity.py
test_eval/analyze_candidate_set_diagnostics.py
test_eval/summarize_pointgoal_metrics.py
```

Paper:

```text
paper/main.tex
paper/references.bib
paper/main.pdf
```

## Active Experiment Reports

Use these as maintained references:

```text
test_md/ACTIVE_STATUS.md
test_md/CURRENT_RUN_COMMANDS.md
test_md/review_experiment_diagnostics.md
test_md/review_baselines_review_baselines_e10.md
test_md/review_sensitivity_review_sensitivity_e5.md
test_md/candidate_set_diagnostics_candidate_diag_e5.md
test_md/review_comments_experiment_response.md
test_md/PAPER_STORY_AND_TABLES.md
test_md/EXPERIMENT_LOG.md
```

Maintenance roles:

| File | Role | Write rule |
|---|---|---|
| `PROJECT_HANDOFF.md` | Entry point for new conversations. | Keep it stable and short. It may keep the current main paper result, but do not add supporting experiment, ablation, sensitivity, or diagnostic tables here. |
| `test_md/ACTIVE_STATUS.md` | Current source of truth. | Update current method, main results, key supporting summaries, caveats, and next steps. Do not add implementation history. |
| `test_md/CURRENT_RUN_COMMANDS.md` | Runnable command reference. | Only update when commands, environment setup, defaults, or output paths change. Do not add result interpretation. |
| `test_md/EXPERIMENT_LOG.md` | Append-only experiment history. | Append detailed run notes, commands, implementation changes, validation, and full interpretation after each new experiment. |
| `test_md/PAPER_STORY_AND_TABLES.md` | Paper-planning workspace. | Put candidate paper tables, claim wording, and narrative decisions here. It may duplicate selected results only when useful for writing. |
| `test_md/review_comments_experiment_response.md` | Reviewer-concern response checklist. | Keep concise status and response logic. Link to reports instead of copying full tables unless necessary. |
| Auto-generated reports | Raw analysis outputs. | Treat as detailed sources. Do not manually rewrite unless regenerating through the analysis scripts is impossible. |

Writing rules:

1. Do not copy the same full table into every maintained file.
2. Put detailed numbers in generated reports and `EXPERIMENT_LOG.md`; put only key summaries in `ACTIVE_STATUS.md`.
3. Keep `PROJECT_HANDOFF.md` as a navigation file, not a result archive. The only table that belongs here is the current main paper result.
4. Keep `CURRENT_RUN_COMMANDS.md` free of conclusions; it should answer "how do I run this?"
5. When a result changes, first update `ACTIVE_STATUS.md`, then append details to `EXPERIMENT_LOG.md`, then update paper-facing files only if the claim or table changes.
6. If a statement is historical, label it as historical or move it to `EXPERIMENT_LOG.md` / `archive_legacy`.

## Known Caveats

- The worktree is dirty and contains many untracked assets, outputs, logs, and scene files. Do not clean or reset unless explicitly asked.
- `assets/scenes/internscenes_commercial` has had broken symlink/data-layout issues. The main paper result currently uses `cluttered_hard`, not InternScenes.
- Older quickstart files may still mention `/home/hello/data_generation/NavDP`. On this host, the real path is `/home/zxs/hy/NavDP`; inside Docker, use `/workspace/NavDP`.
- `hard_5` has an invalid zero-plan episode in the formal e20 run. Current reporting uses valid-only metrics for the 199-episode main table.
- V1-E-Control is not pure reranking. Describe it as a local emergency recovery layer on top of depth-aware reranking.
- Current evidence is still limited to Isaac Sim cluttered-hard PointGoal. Stronger paper work needs broader scenes/datasets or additional safety metrics.

## How To Continue

For any new substantial work:

1. Read `test_md/ACTIVE_STATUS.md`.
2. Check `git status --short`.
3. If running experiments, use `test_md/CURRENT_RUN_COMMANDS.md`.
4. After changes, update `test_md/ACTIVE_STATUS.md` with the current truth.
5. If a new experiment was run, append a concise entry to `test_md/EXPERIMENT_LOG.md`.
6. If paper numbers or claims change, update `paper/main.tex` and `paper/README.md`.
