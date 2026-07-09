# Paper Story And Tables

Recovered on 2026-07-09 from existing metric files. These tables are valid-only
summaries generated from `custom/output0.2step/**/metric.csv`.

## Current Paper Framing

Do not frame the current work as a new end-to-end NavDP model. The defensible
story is:

1. NavDP can fail because the learned critic selects unsafe trajectories or
   because near-field obstacles are not represented well enough in the local
   BEV/depth-derived safety signal.
2. V1 Depth Rerank adds a test-time geometric candidate selection layer.
3. V1-E-Control adds a local emergency safety controller when immediate depth
   evidence indicates that continuing the selected trajectory is unsafe.
4. The correct comparison set is local safety/planning filters, including
   DWA-style and CBF-style variants, not only the original NavDP baseline.

## Main Table: Formal Hard10 E20

Report: `test_md/formal_hard10_e20_compare.md`

| Method | Episodes | Success | SR | SPL | Fast Fail | Emergency Ep. |
|---|---:|---:|---:|---:|---:|---:|
| NavDP | 199 | 171 | 0.8593 | 0.8365 | 0.0905 | 0.0000 |
| V1 Depth Rerank | 199 | 178 | 0.8945 | 0.8704 | 0.0905 | 0.0000 |
| V1-E-Control | 199 | 193 | 0.9698 | 0.9453 | 0.0151 | 0.3065 |

Pairwise outcome summary:

| Comparison | Rescued | Hurt |
|---|---:|---:|
| V1 Depth Rerank vs NavDP | 8 | 1 |
| V1-E-Control vs NavDP | 25 | 3 |
| V1-E-Control vs V1 Depth Rerank | 18 | 3 |

Takeaway: V1 Depth Rerank provides a modest improvement, while V1-E-Control is
the main performance driver and reduces fast failures.

## Reviewer Baseline Table

Report: `test_md/review_baselines_review_baselines_e10.md`

| Method | Episodes | Success | SR | SPL | Strict SR | Contact | Avg Ctrl |
|---|---:|---:|---:|---:|---:|---:|---:|
| NavDP | 39 | 33 | 0.8462 | 0.8246 | 0.7949 | 0.0769 | 172.5 |
| Min-Depth Heuristic | 39 | 31 | 0.7949 | 0.7530 | 0.7692 | 0.0769 | 180.6 |
| Geometry-only Min-Risk | 39 | 32 | 0.8205 | 0.8010 | 0.7949 | 0.0513 | 173.8 |
| Geometry-only Progress | 39 | 31 | 0.7949 | 0.7813 | 0.7692 | 0.0513 | 161.7 |
| DWA-style Reranker | 39 | 33 | 0.8462 | 0.8268 | 0.8205 | 0.0769 | 172.0 |
| V1 Depth Rerank | 39 | 33 | 0.8462 | 0.8282 | 0.8205 | 0.0513 | 164.3 |
| Safety Filter | 39 | 33 | 0.8462 | 0.8251 | 0.8205 | 0.0256 | 166.8 |
| CBF-style Filter | 39 | 35 | 0.8974 | 0.8700 | 0.8718 | 0.0513 | 178.1 |
| V1-E-Control | 39 | 37 | 0.9487 | 0.9251 | 0.9487 | 0.0256 | 204.8 |

Takeaway: among local baselines, CBF-style filtering is a strong comparator.
V1-E-Control remains strongest on this recovered subset, but the story must
explain why emergency action is more than another heuristic.

## Sensitivity Table

Report: `test_md/review_sensitivity_review_sensitivity_e5.md`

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

Takeaway: the rerank-only lambda/margin sweep is not the main story. The
emergency-control threshold is more important on this hard subset.

## Candidate-Set Diagnostic Table

Report: `test_md/candidate_set_diagnostics_candidate_diag_e5.md`

| Method | Episodes | Success | SR | SPL | Critic Unsafe | Safe Ratio | No Safe | Collapse |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| V1 Depth Rerank | 15 | 13 | 0.8667 | 0.8466 | 0.2593 | 0.6320 | 0.1042 | 0.1621 |
| V1-E-Control | 15 | 15 | 1.0000 | 0.9704 | 0.2505 | 0.6084 | 0.1342 | 0.2025 |

Takeaway: failures are not only caused by having no safe candidate. There is
evidence for both critic-selection risk and candidate-set limitations. This
supports discussing why reranking alone is insufficient and why local emergency
handling can rescue some cases.

## Required Caveats

- These numbers are recovered from existing files after documentation loss.
- Current source tree integrity is abnormal: `paper/`, `eval_pointgoal_wheeled.py`,
  and valid `.git/` are missing from the current root.
- Results should not be submitted or copied into a paper until the source tree
  is restored and the regenerated reports are checked against the restored repo.
- The current method is a test-time local safety layer. Claims about training,
  learned representation, or end-to-end model innovation would be misleading
  unless new model-side changes are made.
