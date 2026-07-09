#!/usr/bin/env python3
import numpy as np
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from utils_tasks.trajectory_reranker import (
    _cbf_style_selection_scores,
    _collision_risk_for_candidates,
    _dwa_style_scores_for_candidates,
    _emergency_escape_terms,
    _front_depth_emergency,
    _path_quality_for_candidates,
    _raw_min_depth_scores_for_candidates,
    _safety_filter_selection_scores,
    depth_aware_rerank,
)


def test_path_quality_prefers_goal_progress():
    trajectories = np.array(
        [
            [[0.5, 0.0], [1.0, 0.0], [1.5, 0.0]],
            [[0.0, 0.5], [0.0, 1.0], [0.0, 1.5]],
        ],
        dtype=np.float32,
    )
    progress, path_score, smoothness = _path_quality_for_candidates(
        trajectories,
        goal=np.array([3.0, 0.0], dtype=np.float32),
    )
    assert progress[0] > progress[1]
    assert path_score[0] > 0.99
    assert smoothness[0] < 1e-5


def test_collision_risk_penalizes_near_obstacle():
    trajectories = np.array(
        [
            [[0.8, 0.0], [1.0, 0.0], [1.2, 0.0]],
            [[0.5, 1.0], [1.0, 1.0], [1.5, 1.0]],
        ],
        dtype=np.float32,
    )
    obstacle_points = np.array([[1.0, 0.0]], dtype=np.float32)
    risks = _collision_risk_for_candidates(
        trajectories,
        obstacle_points,
        collision_margin=0.5,
    )
    assert risks[0] > 0.9
    assert risks[1] < 1e-5


def test_gated_progress_keeps_critic_when_no_depth_risk():
    all_trajectories = np.array(
        [
            [
                [[0.0, 1.0], [0.0, 1.5], [0.0, 2.0]],
                [[0.5, 0.0], [1.0, 0.0], [1.5, 0.0]],
            ]
        ],
        dtype=np.float32,
    )
    critic_values = np.array([[0.1, 0.0]], dtype=np.float32)
    depth = np.full((1, 16, 16), 6.0, dtype=np.float32)
    intrinsic = np.array([[8.0, 0.0, 8.0], [0.0, 8.0, 8.0], [0.0, 0.0, 1.0]], dtype=np.float32)

    _, info = depth_aware_rerank(
        all_trajectories,
        critic_values,
        depth,
        intrinsic,
        goals=np.array([[3.0, 0.0]], dtype=np.float32),
        mode="gated_progress",
        lambda_collision=2.0,
        goal_progress_weight=1.0,
        path_efficiency_weight=0.1,
        trigger_collision=0.1,
        normalize_values=False,
        return_info=True,
    )

    assert info["proposal_indices"][0] == 1
    assert info["selected_indices"][0] == 0
    assert not bool(info["switched_from_critic"][0])


def test_safety_filter_selects_best_safe_candidate():
    base_scores = np.array([1.0, 0.8, 0.2], dtype=np.float32)
    collision = np.array([0.6, 0.1, 0.0], dtype=np.float32)
    unknown = np.zeros_like(collision)
    selection_scores, safe_mask = _safety_filter_selection_scores(
        base_scores,
        collision,
        unknown,
        collision_threshold=0.2,
    )
    assert safe_mask.tolist() == [False, True, True]
    assert int(np.argmax(selection_scores)) == 1


def test_safety_filter_falls_back_to_lowest_risk():
    base_scores = np.array([1.0, 0.8, 0.2], dtype=np.float32)
    collision = np.array([0.6, 0.4, 0.3], dtype=np.float32)
    unknown = np.zeros_like(collision)
    selection_scores, safe_mask = _safety_filter_selection_scores(
        base_scores,
        collision,
        unknown,
        collision_threshold=0.2,
        fallback_critic_weight=0.01,
    )
    assert not bool(safe_mask.any())
    assert int(np.argmax(selection_scores)) == 2


def test_front_depth_emergency_detects_near_center_obstacle():
    depth = np.full((20, 20), 6.0, dtype=np.float32)
    depth[10:14, 9:11] = 0.45

    active, near_fraction, min_depth = _front_depth_emergency(
        depth,
        near_threshold=0.8,
        min_fraction=0.03,
    )

    assert active
    assert near_fraction > 0.03
    assert min_depth < 0.8


def test_geometry_only_ignores_high_critic_unsafe_candidate():
    all_trajectories = np.array(
        [
            [
                [[0.8, 0.0], [1.0, 0.0], [1.2, 0.0]],
                [[0.6, 0.9], [1.0, 0.9], [1.4, 0.9]],
            ]
        ],
        dtype=np.float32,
    )
    critic_values = np.array([[1.0, 0.1]], dtype=np.float32)
    depth = np.full((1, 32, 32), 6.0, dtype=np.float32)
    depth[:, 10:12, 15:17] = 1.0
    intrinsic = np.array([[16.0, 0.0, 16.0], [0.0, 16.0, 16.0], [0.0, 0.0, 1.0]], dtype=np.float32)

    _, info = depth_aware_rerank(
        all_trajectories,
        critic_values,
        depth,
        intrinsic,
        mode="geometry_only",
        lambda_collision=1.0,
        collision_margin=0.5,
        depth_stride=1,
        normalize_values=False,
        return_info=True,
    )

    assert info["critic_indices"][0] == 0
    assert info["selected_indices"][0] == 1
    assert bool(info["switched_from_critic"][0])


def test_min_depth_heuristic_uses_raw_depth_corridor():
    all_trajectories = np.array(
        [
            [
                [[0.8, 0.0], [1.0, 0.0], [1.2, 0.0]],
                [[0.8, 0.8], [1.0, 0.8], [1.2, 0.8]],
            ]
        ],
        dtype=np.float32,
    )
    critic_values = np.array([[1.0, 0.1]], dtype=np.float32)
    depth = np.full((1, 32, 32), 6.0, dtype=np.float32)
    depth[:, 18:25, 13:19] = 0.45
    intrinsic = np.array([[16.0, 0.0, 16.0], [0.0, 16.0, 16.0], [0.0, 0.0, 1.0]], dtype=np.float32)

    _, info = depth_aware_rerank(
        all_trajectories,
        critic_values,
        depth,
        intrinsic,
        mode="min_depth",
        depth_stride=1,
        normalize_values=False,
        return_info=True,
    )

    assert info["critic_indices"][0] == 0
    assert info["selected_indices"][0] == 1
    assert bool(info["switched_from_critic"][0])


def test_raw_min_depth_scores_penalize_close_projected_depth():
    trajectories = np.array(
        [
            [[0.8, 0.0], [1.0, 0.0], [1.2, 0.0]],
            [[0.8, 0.8], [1.0, 0.8], [1.2, 0.8]],
        ],
        dtype=np.float32,
    )
    depth = np.full((32, 32), 6.0, dtype=np.float32)
    depth[18:25, 13:19] = 0.45
    intrinsic = np.array([[16.0, 0.0, 16.0], [0.0, 16.0, 16.0], [0.0, 0.0, 1.0]], dtype=np.float32)

    scores = _raw_min_depth_scores_for_candidates(
        trajectories,
        depth,
        intrinsic,
    )

    assert scores[1] > scores[0]


def test_dwa_style_scores_trade_progress_and_clearance():
    trajectories = np.zeros((2, 3, 2), dtype=np.float32)
    collision = np.array([0.8, 0.1], dtype=np.float32)
    progress = np.array([1.0, 0.7], dtype=np.float32)
    path_efficiency = np.array([1.0, 0.8], dtype=np.float32)
    smoothness = np.array([0.0, 0.1], dtype=np.float32)

    scores = _dwa_style_scores_for_candidates(
        trajectories,
        collision,
        progress,
        path_efficiency,
        smoothness,
        clearance_weight=1.0,
        progress_weight=0.8,
    )

    assert scores[1] > scores[0]


def test_dwa_mode_can_ignore_high_critic_unsafe_candidate():
    all_trajectories = np.array(
        [
            [
                [[0.8, 0.0], [1.0, 0.0], [1.2, 0.0]],
                [[0.8, 0.8], [1.0, 0.8], [1.2, 0.8]],
            ]
        ],
        dtype=np.float32,
    )
    critic_values = np.array([[1.0, 0.1]], dtype=np.float32)
    depth = np.full((1, 32, 32), 6.0, dtype=np.float32)
    depth[:, 10:12, 15:17] = 1.0
    intrinsic = np.array([[16.0, 0.0, 16.0], [0.0, 16.0, 16.0], [0.0, 0.0, 1.0]], dtype=np.float32)

    _, info = depth_aware_rerank(
        all_trajectories,
        critic_values,
        depth,
        intrinsic,
        goals=np.array([[2.0, 0.8]], dtype=np.float32),
        mode="dwa",
        collision_margin=0.5,
        depth_stride=1,
        normalize_values=False,
        return_info=True,
    )

    assert info["critic_indices"][0] == 0
    assert info["selected_indices"][0] == 1


def test_cbf_style_filter_selects_best_safe_candidate():
    base_scores = np.array([1.0, 0.8, 0.2], dtype=np.float32)
    collision = np.array([0.6, 0.1, 0.0], dtype=np.float32)
    unknown = np.zeros_like(collision)

    selection_scores, safe_mask = _cbf_style_selection_scores(
        base_scores,
        collision,
        unknown,
        collision_threshold=0.2,
    )

    assert safe_mask.tolist() == [False, True, True]
    assert int(np.argmax(selection_scores)) == 1


def test_cbf_filter_mode_rejects_unsafe_critic_candidate():
    all_trajectories = np.array(
        [
            [
                [[0.8, 0.0], [1.0, 0.0], [1.2, 0.0]],
                [[0.8, 0.9], [1.0, 0.9], [1.2, 0.9]],
            ]
        ],
        dtype=np.float32,
    )
    critic_values = np.array([[1.0, 0.1]], dtype=np.float32)
    depth = np.full((1, 32, 32), 6.0, dtype=np.float32)
    depth[:, 10:12, 15:17] = 1.0
    intrinsic = np.array([[16.0, 0.0, 16.0], [0.0, 16.0, 16.0], [0.0, 0.0, 1.0]], dtype=np.float32)

    _, info = depth_aware_rerank(
        all_trajectories,
        critic_values,
        depth,
        intrinsic,
        mode="cbf_filter",
        collision_margin=0.5,
        safety_collision_threshold=0.2,
        depth_stride=1,
        normalize_values=False,
        return_info=True,
    )

    assert info["critic_indices"][0] == 0
    assert info["selected_indices"][0] == 1


def test_emergency_escape_terms_penalize_center_forward_motion():
    trajectories = np.array(
        [
            [[0.4, 0.0], [0.8, 0.0], [1.2, 0.0], [1.6, 0.0]],
            [[0.1, 0.6], [0.2, 0.7], [0.3, 0.8], [0.4, 0.9]],
        ],
        dtype=np.float32,
    )

    forward_risk, lateral_score = _emergency_escape_terms(
        trajectories,
        early_horizon=4,
        forward_limit=1.2,
        center_width=0.35,
        lateral_target=0.55,
    )

    assert forward_risk[0] > forward_risk[1]
    assert lateral_score[1] > lateral_score[0]


def test_depth_emergency_prefers_lateral_escape_when_near_obstacle():
    all_trajectories = np.array(
        [
            [
                [[0.4, 0.0], [0.8, 0.0], [1.2, 0.0], [1.6, 0.0]],
                [[0.1, 0.6], [0.2, 0.7], [0.3, 0.8], [0.4, 0.9]],
            ]
        ],
        dtype=np.float32,
    )
    critic_values = np.array([[1.0, 0.95]], dtype=np.float32)
    depth = np.full((1, 20, 20), 6.0, dtype=np.float32)
    depth[:, 10:14, 9:11] = 0.45
    intrinsic = np.array([[10.0, 0.0, 10.0], [0.0, 10.0, 10.0], [0.0, 0.0, 1.0]], dtype=np.float32)

    _, info = depth_aware_rerank(
        all_trajectories,
        critic_values,
        depth,
        intrinsic,
        mode="depth_emergency",
        lambda_collision=0.0,
        beta_unknown=0.0,
        emergency_forward_weight=2.0,
        emergency_lateral_weight=0.8,
        normalize_values=False,
        return_info=True,
    )

    assert bool(info["emergency_flags"][0])
    assert info["critic_indices"][0] == 0
    assert info["selected_indices"][0] == 1


def test_depth_emergency_keeps_critic_without_near_obstacle():
    all_trajectories = np.array(
        [
            [
                [[0.4, 0.0], [0.8, 0.0], [1.2, 0.0], [1.6, 0.0]],
                [[0.1, 0.6], [0.2, 0.7], [0.3, 0.8], [0.4, 0.9]],
            ]
        ],
        dtype=np.float32,
    )
    critic_values = np.array([[1.0, 0.95]], dtype=np.float32)
    depth = np.full((1, 20, 20), 6.0, dtype=np.float32)
    intrinsic = np.array([[10.0, 0.0, 10.0], [0.0, 10.0, 10.0], [0.0, 0.0, 1.0]], dtype=np.float32)

    _, info = depth_aware_rerank(
        all_trajectories,
        critic_values,
        depth,
        intrinsic,
        mode="depth_emergency",
        lambda_collision=0.0,
        beta_unknown=0.0,
        normalize_values=False,
        return_info=True,
    )

    assert not bool(info["emergency_flags"][0])
    assert info["selected_indices"][0] == 0


def test_candidate_set_diagnostics_are_reported():
    all_trajectories = np.array(
        [
            [
                [[0.8, 0.0], [1.0, 0.0], [1.2, 0.0]],
                [[0.6, 0.9], [1.0, 0.9], [1.4, 0.9]],
                [[0.4, -0.8], [0.8, -1.0], [1.2, -1.2]],
            ]
        ],
        dtype=np.float32,
    )
    critic_values = np.array([[1.0, 0.7, 0.2]], dtype=np.float32)
    depth = np.full((1, 32, 32), 6.0, dtype=np.float32)
    depth[:, 10:12, 15:17] = 1.0
    intrinsic = np.array([[16.0, 0.0, 16.0], [0.0, 16.0, 16.0], [0.0, 0.0, 1.0]], dtype=np.float32)

    _, info = depth_aware_rerank(
        all_trajectories,
        critic_values,
        depth,
        intrinsic,
        mode="depth",
        lambda_collision=1.0,
        collision_margin=0.5,
        depth_stride=1,
        normalize_values=False,
        return_info=True,
    )

    assert "safe_candidate_ratios" in info
    assert "candidate_lateral_diversity" in info
    assert "candidate_heading_diversity" in info
    assert "critic_collision" in info
    assert 0.0 <= info["safe_candidate_ratios"][0] <= 1.0
    assert info["candidate_lateral_diversity"][0] > 0.0
    assert info["candidate_heading_diversity"][0] > 0.0


if __name__ == "__main__":
    test_path_quality_prefers_goal_progress()
    test_collision_risk_penalizes_near_obstacle()
    test_gated_progress_keeps_critic_when_no_depth_risk()
    test_safety_filter_selects_best_safe_candidate()
    test_safety_filter_falls_back_to_lowest_risk()
    test_front_depth_emergency_detects_near_center_obstacle()
    test_geometry_only_ignores_high_critic_unsafe_candidate()
    test_min_depth_heuristic_uses_raw_depth_corridor()
    test_raw_min_depth_scores_penalize_close_projected_depth()
    test_dwa_style_scores_trade_progress_and_clearance()
    test_dwa_mode_can_ignore_high_critic_unsafe_candidate()
    test_cbf_style_filter_selects_best_safe_candidate()
    test_cbf_filter_mode_rejects_unsafe_critic_candidate()
    test_emergency_escape_terms_penalize_center_forward_motion()
    test_depth_emergency_prefers_lateral_escape_when_near_obstacle()
    test_depth_emergency_keeps_critic_without_near_obstacle()
    test_candidate_set_diagnostics_are_reported()
    print("trajectory reranker tests passed")
