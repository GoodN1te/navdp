# Review Sensitivity Diagnostics

- Valid-only summary: `True`
- Variants are read from the result suffix, so reruns with different scenes can be merged.

## Aggregate Sensitivity

| Variant | Episodes | Success | SR | SPL | Strict SR | Fast Fail | Timeout | Contact | Emergency Ep. | Emergency Succ. | Avg Ctrl | Avg Emg | Plan Time |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| lambda0.00_m0.50 | 15 | 13 | 0.8667 | 0.8413 | 0.8667 | 0.0667 | 0.0000 | 0.0000 | 0.0000 | - | 190.4 | 0.0 | 0.1554 |
| lambda1.00_m0.50 | 15 | 13 | 0.8667 | 0.8403 | 0.8667 | 0.1333 | 0.0000 | 0.0000 | 0.0000 | - | 169.3 | 0.0 | 0.1533 |
| lambda2.00_m0.35 | 15 | 14 | 0.9333 | 0.9042 | 0.9333 | 0.0667 | 0.0000 | 0.0000 | 0.0000 | - | 192.9 | 0.0 | 0.1546 |
| lambda2.00_m0.50 | 15 | 13 | 0.8667 | 0.8389 | 0.8667 | 0.1333 | 0.0000 | 0.0000 | 0.0000 | - | 166.5 | 0.0 | 0.1541 |
| lambda2.00_m0.70 | 15 | 13 | 0.8667 | 0.8436 | 0.8667 | 0.1333 | 0.0000 | 0.0000 | 0.0000 | - | 167.3 | 0.0 | 0.1543 |
| lambda3.00_m0.50 | 15 | 13 | 0.8667 | 0.8409 | 0.8667 | 0.1333 | 0.0000 | 0.0000 | 0.0000 | - | 172.4 | 0.0 | 0.1542 |
| lambda5.00_m0.50 | 15 | 14 | 0.9333 | 0.9038 | 0.9333 | 0.0667 | 0.0000 | 0.0000 | 0.0000 | - | 191.7 | 0.0 | 0.1533 |
| v1e_dctrl0.35 | 15 | 14 | 0.9333 | 0.9068 | 0.9333 | 0.0000 | 0.0000 | 0.0000 | 0.2000 | 0.6667 | 207.7 | 5.7 | 0.1560 |
| v1e_dctrl0.45 | 15 | 15 | 1.0000 | 0.9668 | 1.0000 | 0.0000 | 0.0000 | 0.0000 | 0.1333 | 1.0000 | 197.6 | 2.3 | 0.1553 |
| v1e_dctrl0.55 | 15 | 15 | 1.0000 | 0.9729 | 1.0000 | 0.0000 | 0.0000 | 0.0000 | 0.2000 | 1.0000 | 201.3 | 4.1 | 0.1550 |

## Per-Scene SR/SPL

| Variant | Scene | Episodes | Success | SR | SPL |
|---|---|---:|---:|---:|---:|
| lambda0.00_m0.50 | hard_2 | 5 | 5 | 1.0000 | 0.9817 |
| lambda0.00_m0.50 | hard_8 | 5 | 4 | 0.8000 | 0.7633 |
| lambda0.00_m0.50 | hard_9 | 5 | 4 | 0.8000 | 0.7788 |
| lambda1.00_m0.50 | hard_2 | 5 | 4 | 0.8000 | 0.7866 |
| lambda1.00_m0.50 | hard_8 | 5 | 4 | 0.8000 | 0.7611 |
| lambda1.00_m0.50 | hard_9 | 5 | 5 | 1.0000 | 0.9732 |
| lambda2.00_m0.35 | hard_2 | 5 | 5 | 1.0000 | 0.9807 |
| lambda2.00_m0.35 | hard_8 | 5 | 4 | 0.8000 | 0.7594 |
| lambda2.00_m0.35 | hard_9 | 5 | 5 | 1.0000 | 0.9724 |
| lambda2.00_m0.50 | hard_2 | 5 | 4 | 0.8000 | 0.7808 |
| lambda2.00_m0.50 | hard_8 | 5 | 4 | 0.8000 | 0.7697 |
| lambda2.00_m0.50 | hard_9 | 5 | 5 | 1.0000 | 0.9661 |
| lambda2.00_m0.70 | hard_2 | 5 | 4 | 0.8000 | 0.7837 |
| lambda2.00_m0.70 | hard_8 | 5 | 4 | 0.8000 | 0.7712 |
| lambda2.00_m0.70 | hard_9 | 5 | 5 | 1.0000 | 0.9759 |
| lambda3.00_m0.50 | hard_2 | 5 | 4 | 0.8000 | 0.7826 |
| lambda3.00_m0.50 | hard_8 | 5 | 4 | 0.8000 | 0.7641 |
| lambda3.00_m0.50 | hard_9 | 5 | 5 | 1.0000 | 0.9759 |
| lambda5.00_m0.50 | hard_2 | 5 | 5 | 1.0000 | 0.9769 |
| lambda5.00_m0.50 | hard_8 | 5 | 4 | 0.8000 | 0.7626 |
| lambda5.00_m0.50 | hard_9 | 5 | 5 | 1.0000 | 0.9718 |
| v1e_dctrl0.35 | hard_2 | 5 | 4 | 0.8000 | 0.7803 |
| v1e_dctrl0.35 | hard_8 | 5 | 5 | 1.0000 | 0.9679 |
| v1e_dctrl0.35 | hard_9 | 5 | 5 | 1.0000 | 0.9722 |
| v1e_dctrl0.45 | hard_2 | 5 | 5 | 1.0000 | 0.9793 |
| v1e_dctrl0.45 | hard_8 | 5 | 5 | 1.0000 | 0.9464 |
| v1e_dctrl0.45 | hard_9 | 5 | 5 | 1.0000 | 0.9748 |
| v1e_dctrl0.55 | hard_2 | 5 | 5 | 1.0000 | 0.9805 |
| v1e_dctrl0.55 | hard_8 | 5 | 5 | 1.0000 | 0.9620 |
| v1e_dctrl0.55 | hard_9 | 5 | 5 | 1.0000 | 0.9762 |

## Source Files

- `lambda0.00_m0.50` `hard_2`: `custom/output0.2step/pointgoal_front_high_cluttered_hard_hard_2_depth_rerank_l0.00_b0.00_m0.50_review_sensitivity_e5_lambda0.00_m0.50/metric.csv`
- `lambda0.00_m0.50` `hard_8`: `custom/output0.2step/pointgoal_front_high_cluttered_hard_hard_8_depth_rerank_l0.00_b0.00_m0.50_review_sensitivity_e5_lambda0.00_m0.50/metric.csv`
- `lambda0.00_m0.50` `hard_9`: `custom/output0.2step/pointgoal_front_high_cluttered_hard_hard_9_depth_rerank_l0.00_b0.00_m0.50_review_sensitivity_e5_lambda0.00_m0.50/metric.csv`
- `lambda1.00_m0.50` `hard_2`: `custom/output0.2step/pointgoal_front_high_cluttered_hard_hard_2_depth_rerank_l1.00_b0.00_m0.50_review_sensitivity_e5_lambda1.00_m0.50/metric.csv`
- `lambda1.00_m0.50` `hard_8`: `custom/output0.2step/pointgoal_front_high_cluttered_hard_hard_8_depth_rerank_l1.00_b0.00_m0.50_review_sensitivity_e5_lambda1.00_m0.50/metric.csv`
- `lambda1.00_m0.50` `hard_9`: `custom/output0.2step/pointgoal_front_high_cluttered_hard_hard_9_depth_rerank_l1.00_b0.00_m0.50_review_sensitivity_e5_lambda1.00_m0.50/metric.csv`
- `lambda2.00_m0.35` `hard_2`: `custom/output0.2step/pointgoal_front_high_cluttered_hard_hard_2_depth_rerank_l2.00_b0.00_m0.35_review_sensitivity_e5_lambda2.00_m0.35/metric.csv`
- `lambda2.00_m0.35` `hard_8`: `custom/output0.2step/pointgoal_front_high_cluttered_hard_hard_8_depth_rerank_l2.00_b0.00_m0.35_review_sensitivity_e5_lambda2.00_m0.35/metric.csv`
- `lambda2.00_m0.35` `hard_9`: `custom/output0.2step/pointgoal_front_high_cluttered_hard_hard_9_depth_rerank_l2.00_b0.00_m0.35_review_sensitivity_e5_lambda2.00_m0.35/metric.csv`
- `lambda2.00_m0.50` `hard_2`: `custom/output0.2step/pointgoal_front_high_cluttered_hard_hard_2_depth_rerank_l2.00_b0.00_m0.50_review_sensitivity_e5_lambda2.00_m0.50/metric.csv`
- `lambda2.00_m0.50` `hard_8`: `custom/output0.2step/pointgoal_front_high_cluttered_hard_hard_8_depth_rerank_l2.00_b0.00_m0.50_review_sensitivity_e5_lambda2.00_m0.50/metric.csv`
- `lambda2.00_m0.50` `hard_9`: `custom/output0.2step/pointgoal_front_high_cluttered_hard_hard_9_depth_rerank_l2.00_b0.00_m0.50_review_sensitivity_e5_lambda2.00_m0.50/metric.csv`
- `lambda2.00_m0.70` `hard_2`: `custom/output0.2step/pointgoal_front_high_cluttered_hard_hard_2_depth_rerank_l2.00_b0.00_m0.70_review_sensitivity_e5_lambda2.00_m0.70/metric.csv`
- `lambda2.00_m0.70` `hard_8`: `custom/output0.2step/pointgoal_front_high_cluttered_hard_hard_8_depth_rerank_l2.00_b0.00_m0.70_review_sensitivity_e5_lambda2.00_m0.70/metric.csv`
- `lambda2.00_m0.70` `hard_9`: `custom/output0.2step/pointgoal_front_high_cluttered_hard_hard_9_depth_rerank_l2.00_b0.00_m0.70_review_sensitivity_e5_lambda2.00_m0.70/metric.csv`
- `lambda3.00_m0.50` `hard_2`: `custom/output0.2step/pointgoal_front_high_cluttered_hard_hard_2_depth_rerank_l3.00_b0.00_m0.50_review_sensitivity_e5_lambda3.00_m0.50/metric.csv`
- `lambda3.00_m0.50` `hard_8`: `custom/output0.2step/pointgoal_front_high_cluttered_hard_hard_8_depth_rerank_l3.00_b0.00_m0.50_review_sensitivity_e5_lambda3.00_m0.50/metric.csv`
- `lambda3.00_m0.50` `hard_9`: `custom/output0.2step/pointgoal_front_high_cluttered_hard_hard_9_depth_rerank_l3.00_b0.00_m0.50_review_sensitivity_e5_lambda3.00_m0.50/metric.csv`
- `lambda5.00_m0.50` `hard_2`: `custom/output0.2step/pointgoal_front_high_cluttered_hard_hard_2_depth_rerank_l5.00_b0.00_m0.50_review_sensitivity_e5_lambda5.00_m0.50/metric.csv`
- `lambda5.00_m0.50` `hard_8`: `custom/output0.2step/pointgoal_front_high_cluttered_hard_hard_8_depth_rerank_l5.00_b0.00_m0.50_review_sensitivity_e5_lambda5.00_m0.50/metric.csv`
- `lambda5.00_m0.50` `hard_9`: `custom/output0.2step/pointgoal_front_high_cluttered_hard_hard_9_depth_rerank_l5.00_b0.00_m0.50_review_sensitivity_e5_lambda5.00_m0.50/metric.csv`
- `v1e_dctrl0.35` `hard_2`: `custom/output0.2step/pointgoal_front_high_cluttered_hard_hard_2_depth_rerank_l2.00_b0.00_m0.50_depth_emergency_n0.80_fw8.00_lw2.00_emergency_control_v-0.15_w0.80_review_sensitivity_e5_v1e_dctrl0.35/metric.csv`
- `v1e_dctrl0.35` `hard_8`: `custom/output0.2step/pointgoal_front_high_cluttered_hard_hard_8_depth_rerank_l2.00_b0.00_m0.50_depth_emergency_n0.80_fw8.00_lw2.00_emergency_control_v-0.15_w0.80_review_sensitivity_e5_v1e_dctrl0.35/metric.csv`
- `v1e_dctrl0.35` `hard_9`: `custom/output0.2step/pointgoal_front_high_cluttered_hard_hard_9_depth_rerank_l2.00_b0.00_m0.50_depth_emergency_n0.80_fw8.00_lw2.00_emergency_control_v-0.15_w0.80_review_sensitivity_e5_v1e_dctrl0.35/metric.csv`
- `v1e_dctrl0.45` `hard_2`: `custom/output0.2step/pointgoal_front_high_cluttered_hard_hard_2_depth_rerank_l2.00_b0.00_m0.50_depth_emergency_n0.80_fw8.00_lw2.00_emergency_control_v-0.15_w0.80_review_sensitivity_e5_v1e_dctrl0.45/metric.csv`
- `v1e_dctrl0.45` `hard_8`: `custom/output0.2step/pointgoal_front_high_cluttered_hard_hard_8_depth_rerank_l2.00_b0.00_m0.50_depth_emergency_n0.80_fw8.00_lw2.00_emergency_control_v-0.15_w0.80_review_sensitivity_e5_v1e_dctrl0.45/metric.csv`
- `v1e_dctrl0.45` `hard_9`: `custom/output0.2step/pointgoal_front_high_cluttered_hard_hard_9_depth_rerank_l2.00_b0.00_m0.50_depth_emergency_n0.80_fw8.00_lw2.00_emergency_control_v-0.15_w0.80_review_sensitivity_e5_v1e_dctrl0.45/metric.csv`
- `v1e_dctrl0.55` `hard_2`: `custom/output0.2step/pointgoal_front_high_cluttered_hard_hard_2_depth_rerank_l2.00_b0.00_m0.50_depth_emergency_n0.80_fw8.00_lw2.00_emergency_control_v-0.15_w0.80_review_sensitivity_e5_v1e_dctrl0.55/metric.csv`
- `v1e_dctrl0.55` `hard_8`: `custom/output0.2step/pointgoal_front_high_cluttered_hard_hard_8_depth_rerank_l2.00_b0.00_m0.50_depth_emergency_n0.80_fw8.00_lw2.00_emergency_control_v-0.15_w0.80_review_sensitivity_e5_v1e_dctrl0.55/metric.csv`
- `v1e_dctrl0.55` `hard_9`: `custom/output0.2step/pointgoal_front_high_cluttered_hard_hard_9_depth_rerank_l2.00_b0.00_m0.50_depth_emergency_n0.80_fw8.00_lw2.00_emergency_control_v-0.15_w0.80_review_sensitivity_e5_v1e_dctrl0.55/metric.csv`
