# Review-Oriented Experiment Diagnostics

- Valid-only summary: `True`
- Fast failure is approximated by `control_steps <= 40`.
- Timeout is approximated by `control_steps >= 580`.
- Contact/strict metrics are shown only for metric files generated after contact logging was added.

## Aggregate Diagnostics

| Method | Episodes | Success | SR | SPL | Strict SR | Fast Fail | Timeout | Contact | Emergency Ep. | Emergency Succ. | Avg Ctrl | Avg Emg | Rerank Switch | Sel. Coll. | Plan Time |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| NavDP | 39 | 33 | 0.8462 | 0.8246 | 0.7949 | 0.1282 | 0.0000 | 0.0769 | 0.0000 | - | 172.5 | 0.0 | 0.0000 | 0.0000 | 0.2550 |
| Min-Depth Heuristic | 39 | 31 | 0.7949 | 0.7530 | 0.7692 | 0.1538 | 0.0000 | 0.0769 | 0.0000 | - | 180.6 | 0.0 | 0.9034 | 0.2037 | 0.1602 |
| Geometry-only Min-Risk | 39 | 32 | 0.8205 | 0.8010 | 0.7949 | 0.1282 | 0.0000 | 0.0513 | 0.0000 | - | 173.8 | 0.0 | 0.8251 | 0.0818 | 0.2886 |
| Geometry-only Progress | 39 | 31 | 0.7949 | 0.7813 | 0.7692 | 0.1282 | 0.0000 | 0.0513 | 0.0000 | - | 161.7 | 0.0 | 0.8256 | 0.0772 | 0.2861 |
| DWA-style Reranker | 39 | 33 | 0.8462 | 0.8268 | 0.8205 | 0.1282 | 0.0000 | 0.0769 | 0.0000 | - | 172.0 | 0.0 | 0.8378 | 0.0599 | 0.1577 |
| V1 Depth Rerank | 39 | 33 | 0.8462 | 0.8282 | 0.8205 | 0.1282 | 0.0000 | 0.0513 | 0.0000 | - | 164.3 | 0.0 | 0.0000 | 0.0591 | 0.2801 |
| Safety Filter | 39 | 33 | 0.8462 | 0.8251 | 0.8205 | 0.1538 | 0.0000 | 0.0256 | 0.0000 | - | 166.8 | 0.0 | 0.2074 | 0.0785 | 0.2836 |
| CBF-style Filter | 39 | 35 | 0.8974 | 0.8700 | 0.8718 | 0.1026 | 0.0000 | 0.0513 | 0.0000 | - | 178.1 | 0.0 | 0.2097 | 0.0761 | 0.1574 |
| V1-E-Control | 39 | 37 | 0.9487 | 0.9251 | 0.9487 | 0.0256 | 0.0256 | 0.0256 | 0.2821 | 0.8182 | 204.8 | 11.8 | 0.0000 | 0.0838 | 0.2951 |

## Per-Scene SR/SPL

| Scene | NavDP | Min-Depth Heuristic | Geometry-only Min-Risk | Geometry-only Progress | DWA-style Reranker | V1 Depth Rerank | Safety Filter | CBF-style Filter | V1-E-Control |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| hard_2 | 8/10 / 0.7892 | 7/10 / 0.6622 | 8/10 / 0.7872 | 7/10 / 0.6951 | 8/10 / 0.7851 | 7/10 / 0.6916 | 7/10 / 0.6894 | 9/10 / 0.8792 | 10/10 / 0.9833 |
| hard_5 | 8/9 / 0.8564 | 8/9 / 0.8283 | 8/9 / 0.8520 | 8/9 / 0.8725 | 8/9 / 0.8657 | 8/9 / 0.8726 | 8/9 / 0.8712 | 8/9 / 0.8570 | 8/9 / 0.8727 |
| hard_8 | 7/10 / 0.6815 | 6/10 / 0.5649 | 7/10 / 0.6902 | 7/10 / 0.6872 | 8/10 / 0.7802 | 8/10 / 0.7846 | 8/10 / 0.7744 | 8/10 / 0.7743 | 9/10 / 0.8694 |
| hard_9 | 10/10 / 0.9743 | 10/10 / 0.9640 | 9/10 / 0.8797 | 9/10 / 0.8794 | 9/10 / 0.8801 | 10/10 / 0.9684 | 10/10 / 0.9701 | 10/10 / 0.9685 | 10/10 / 0.9698 |

## Pairwise Rescue/Hurt Analysis

### V1 Depth Rerank vs NavDP

- Rescued episodes: `1`
- Hurt episodes: `1`

| Scene | Rescue Episodes | Hurt Episodes |
|---|---|---|
| hard_2 | [] | [1] |
| hard_8 | [3] | [] |

### V1-E-Control vs NavDP

- Rescued episodes: `4`
- Hurt episodes: `0`

| Scene | Rescue Episodes | Hurt Episodes |
|---|---|---|
| hard_2 | [6, 8] | [] |
| hard_8 | [2, 3] | [] |

### V1-E-Control vs V1 Depth Rerank

- Rescued episodes: `4`
- Hurt episodes: `0`

| Scene | Rescue Episodes | Hurt Episodes |
|---|---|---|
| hard_2 | [1, 6, 8] | [] |
| hard_8 | [2] | [] |
