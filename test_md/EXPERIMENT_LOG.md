# Experiment Log

This file was reconstructed on 2026-07-09 after the original maintainable docs
were missing. Entries below are based on recovered result directories, logs,
and regenerated reports. Treat this as a recovered log, not the original
append-only history.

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

## Recovered Experiment: Formal Hard10 E20 Compare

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

## Recovered Experiment: Review Baselines E10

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

## Recovered Experiment: Review Sensitivity E5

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

## Recovered Experiment: Candidate Diagnostics E5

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
  works again against upstream `https://github.com/InternRobotics/NavDP.git`.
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
