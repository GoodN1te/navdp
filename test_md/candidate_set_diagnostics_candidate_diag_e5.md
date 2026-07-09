# Candidate-Set Diagnostics

- Suffix filter: `candidate_diag_e5`
- Valid-only summary: `True`
- Rows read: `30`
- Rows missing candidate diagnostics: `0`
- Figure: `test_md/figures/candidate_set_diagnostics_candidate_diag_e5.svg`

## Aggregate By Method

| Method | Episodes | Success | SR | SPL | Strict SR | Critic Risk | Critic Unsafe | Safe Ratio | No Safe | Collapse | Lat. Div. | Head Div. |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| V1 Depth Rerank | 15 | 13 | 0.8667 | 0.8466 | 0.8667 | 0.1261 | 0.2593 | 0.6320 | 0.1042 | 0.1621 | 0.2443 | 0.0781 |
| V1-E-Control | 15 | 15 | 1.0000 | 0.9704 | 1.0000 | 0.1271 | 0.2505 | 0.6084 | 0.1342 | 0.2025 | 0.2403 | 0.0774 |

## Success vs Failure Diagnostics

| Method | Outcome | Episodes | Critic Risk | Safe Ratio | No Safe | Collapse | Lat. Div. | Head Div. |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| V1 Depth Rerank | success | 13 | 0.0991 | 0.6565 | 0.0843 | 0.1512 | 0.2282 | 0.0720 |
| V1 Depth Rerank | failure | 2 | 0.3014 | 0.4727 | 0.2333 | 0.2333 | 0.3486 | 0.1179 |
| V1-E-Control | success | 15 | 0.1271 | 0.6084 | 0.1342 | 0.2025 | 0.2403 | 0.0774 |

## How To Use This In The Paper

- High `critic_unsafe_rate` with nonzero `safe_candidate_ratio` supports the critic-selection-error story.
- High `no_safe_candidate_rate` or `candidate_collapse_rate` supports the candidate-set-collapse story.
- Comparing success and failure rows helps show when reranking is sufficient and when emergency recovery is needed.
