# Review-Oriented Experiment Diagnostics

- Valid-only summary: `True`
- Fast failure is approximated by `control_steps <= 40`.
- Timeout is approximated by `control_steps >= 580`.
- Contact/strict metrics are shown only for metric files generated after contact logging was added.

## Aggregate Diagnostics

| Method | Episodes | Success | SR | SPL | Strict SR | Fast Fail | Timeout | Contact | Emergency Ep. | Emergency Succ. | Avg Ctrl | Avg Emg | Rerank Switch | Sel. Coll. | Plan Time |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| NavDP | 199 | 171 | 0.8593 | 0.8365 | - | 0.0905 | 0.0000 | - | 0.0000 | - | 185.1 | 0.0 | - | - | - |
| V1 Depth Rerank | 199 | 178 | 0.8945 | 0.8704 | - | 0.0905 | 0.0000 | - | 0.0000 | - | 181.8 | 0.0 | - | - | - |
| V1-E-Control | 199 | 193 | 0.9698 | 0.9453 | - | 0.0151 | 0.0050 | - | 0.3065 | 0.9180 | 203.2 | 10.0 | - | - | - |

## Per-Scene SR/SPL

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

## Pairwise Rescue/Hurt Analysis

### V1 Depth Rerank vs NavDP

- Rescued episodes: `8`
- Hurt episodes: `1`

| Scene | Rescue Episodes | Hurt Episodes |
|---|---|---|
| hard_1 | [7] | [] |
| hard_2 | [] | [1] |
| hard_3 | [8] | [] |
| hard_5 | [1] | [] |
| hard_6 | [7] | [] |
| hard_7 | [0, 5] | [] |
| hard_9 | [0, 17] | [] |

### V1-E-Control vs NavDP

- Rescued episodes: `25`
- Hurt episodes: `3`

| Scene | Rescue Episodes | Hurt Episodes |
|---|---|---|
| hard_0 | [14, 19] | [] |
| hard_1 | [7] | [16] |
| hard_2 | [6, 8, 16, 19] | [] |
| hard_3 | [8] | [] |
| hard_5 | [1, 8, 11, 15, 17] | [] |
| hard_6 | [2, 7, 13] | [] |
| hard_7 | [0, 5, 8, 10, 15] | [] |
| hard_8 | [2, 5] | [] |
| hard_9 | [0, 17] | [7, 15] |

### V1-E-Control vs V1 Depth Rerank

- Rescued episodes: `18`
- Hurt episodes: `3`

| Scene | Rescue Episodes | Hurt Episodes |
|---|---|---|
| hard_0 | [14, 19] | [] |
| hard_1 | [] | [16] |
| hard_2 | [1, 6, 8, 16, 19] | [] |
| hard_5 | [8, 11, 15, 17] | [] |
| hard_6 | [2, 13] | [] |
| hard_7 | [8, 10, 15] | [] |
| hard_8 | [2, 5] | [] |
| hard_9 | [] | [7, 15] |
