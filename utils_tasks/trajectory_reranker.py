import numpy as np


def _to_numpy(array):
    if hasattr(array, "detach"):
        return array.detach().cpu().numpy()
    return np.asarray(array)


def _select_intrinsic(intrinsic, batch_index):
    intrinsic = _to_numpy(intrinsic)
    if intrinsic.ndim == 3:
        return intrinsic[batch_index]
    return intrinsic


def _depth_to_obstacle_points(
    depth,
    intrinsic,
    stride=6,
    max_points=4096,
    min_depth=0.15,
    max_depth=6.0,
    min_height=0.15,
    max_height=1.50,
    max_forward=5.0,
    max_lateral=3.0,
):
    """Convert a depth image into local BEV obstacle points.

    The local BEV frame follows NavDP's trajectory convention:
    x is forward and y is lateral. This mirrors the projection code used by
    the NavDP server and the existing visualization helper.
    """
    depth = _to_numpy(depth).squeeze()
    if depth.ndim != 2:
        return np.zeros((0, 2), dtype=np.float32)

    height, width = depth.shape
    step = max(int(stride), 1)
    sampled_depth = depth[::step, ::step]
    vv, uu = np.indices(sampled_depth.shape)
    uu = uu.astype(np.float32) * step
    vv = vv.astype(np.float32) * step
    z = sampled_depth.astype(np.float32)

    valid = np.isfinite(z) & (z > min_depth) & (z < max_depth)
    if valid.sum() == 0:
        return np.zeros((0, 2), dtype=np.float32)

    z = z[valid]
    uu = uu[valid]
    vv = vv[valid]

    fx = float(intrinsic[0, 0])
    fy = float(intrinsic[1, 1])
    cx = float(intrinsic[0, 2])
    cy = float(intrinsic[1, 2])
    if abs(fx) < 1e-6 or abs(fy) < 1e-6:
        return np.zeros((0, 2), dtype=np.float32)

    x_cam = (uu - cx) * z / fx
    y_cam = (vv - cy) * z / fy

    forward = z
    lateral = -x_cam
    point_height = -y_cam

    if point_height.size > 20:
        bins = np.arange(np.nanmin(point_height), np.nanmax(point_height) + 0.05, 0.05)
        if bins.size > 1:
            hist, bin_edges = np.histogram(point_height, bins=bins)
            ground_height = bin_edges[np.argmax(hist)]
            point_height = point_height - ground_height

    obstacle_mask = (
        (point_height >= min_height)
        & (point_height <= max_height)
        & (forward >= min_depth)
        & (forward <= max_forward)
        & (np.abs(lateral) <= max_lateral)
    )

    obstacle_points = np.stack([forward[obstacle_mask], lateral[obstacle_mask]], axis=1)
    if obstacle_points.shape[0] == 0:
        return np.zeros((0, 2), dtype=np.float32)

    if obstacle_points.shape[0] > max_points:
        indices = np.linspace(0, obstacle_points.shape[0] - 1, max_points).astype(np.int64)
        obstacle_points = obstacle_points[indices]
    return obstacle_points.astype(np.float32)


def _collision_risk_for_candidates(
    trajectories,
    obstacle_points,
    collision_margin=0.35,
    min_forward=0.20,
    max_forward=5.0,
):
    risks = np.zeros((trajectories.shape[0],), dtype=np.float32)
    if obstacle_points.shape[0] == 0:
        return risks

    margin = max(float(collision_margin), 1e-3)
    for traj_index, trajectory in enumerate(trajectories):
        waypoints = trajectory[:, :2].astype(np.float32)
        waypoint_mask = (
            np.isfinite(waypoints).all(axis=1)
            & (waypoints[:, 0] >= min_forward)
            & (waypoints[:, 0] <= max_forward)
        )
        waypoints = waypoints[waypoint_mask]
        if waypoints.shape[0] == 0:
            continue

        diff = waypoints[:, None, :] - obstacle_points[None, :, :]
        min_dist = np.sqrt(np.min(np.sum(diff * diff, axis=-1), axis=1))
        waypoint_risk = np.clip((margin - min_dist) / margin, 0.0, 1.0)
        risks[traj_index] = 0.7 * float(waypoint_risk.max()) + 0.3 * float(waypoint_risk.mean())
    return risks


def _unknown_depth_risk_for_candidates(
    trajectories,
    depth,
    intrinsic,
    min_forward=0.20,
    max_forward=5.0,
    occlusion_margin=0.20,
):
    depth = _to_numpy(depth).squeeze()
    if depth.ndim != 2:
        return np.zeros((trajectories.shape[0],), dtype=np.float32)

    height, width = depth.shape
    fx = float(intrinsic[0, 0])
    fy = float(intrinsic[1, 1])
    cx = float(intrinsic[0, 2])
    cy = float(intrinsic[1, 2])
    if abs(fx) < 1e-6 or abs(fy) < 1e-6:
        return np.zeros((trajectories.shape[0],), dtype=np.float32)

    risks = np.zeros((trajectories.shape[0],), dtype=np.float32)
    for traj_index, trajectory in enumerate(trajectories):
        waypoints = trajectory[:, :2].astype(np.float32)
        waypoint_mask = (
            np.isfinite(waypoints).all(axis=1)
            & (waypoints[:, 0] >= min_forward)
            & (waypoints[:, 0] <= max_forward)
        )
        waypoints = waypoints[waypoint_mask]
        if waypoints.shape[0] == 0:
            continue

        forward = waypoints[:, 0]
        lateral = waypoints[:, 1]
        u = fx * (-lateral) / np.maximum(forward, 1e-3) + cx
        v = height - 1 - fy * (-0.20) / np.maximum(forward, 1e-3) - cy
        u_int = np.round(u).astype(np.int64)
        v_int = np.round(v).astype(np.int64)

        in_bounds = (u_int >= 0) & (u_int < width) & (v_int >= 0) & (v_int < height)
        if in_bounds.sum() == 0:
            risks[traj_index] = 1.0
            continue

        measured_depth = np.zeros_like(forward, dtype=np.float32)
        measured_depth[in_bounds] = depth[v_int[in_bounds], u_int[in_bounds]]
        valid_depth = in_bounds & np.isfinite(measured_depth) & (measured_depth > 0.1)
        unknown = 1.0 - float(valid_depth.mean())
        occluded = valid_depth & (measured_depth + occlusion_margin < forward)
        risks[traj_index] = 0.5 * unknown + 0.5 * float(occluded.mean())
    return risks


def _raw_min_depth_scores_for_candidates(
    trajectories,
    depth,
    intrinsic,
    min_forward=0.20,
    max_forward=5.0,
    corridor_half_width=4,
    sample_vertical_offsets=(-6, 0, 6),
):
    """Score candidates with direct raw-depth clearance, without BEV filtering.

    This is intended as a simple min-depth heuristic baseline. It projects each
    candidate waypoint into the depth image and checks whether the measured raw
    depth in a small image corridor is closer than the waypoint depth.
    """
    depth = _to_numpy(depth).squeeze()
    if depth.ndim != 2:
        return np.zeros((trajectories.shape[0],), dtype=np.float32)

    height, width = depth.shape
    fx = float(intrinsic[0, 0])
    cx = float(intrinsic[0, 2])
    if abs(fx) < 1e-6:
        return np.zeros((trajectories.shape[0],), dtype=np.float32)

    scores = np.zeros((trajectories.shape[0],), dtype=np.float32)
    half_width = max(int(corridor_half_width), 0)
    x_offsets = np.arange(-half_width, half_width + 1, dtype=np.int64)
    y_offsets = np.asarray(sample_vertical_offsets, dtype=np.int64)

    for traj_index, trajectory in enumerate(trajectories):
        waypoints = trajectory[:, :2].astype(np.float32)
        waypoint_mask = (
            np.isfinite(waypoints).all(axis=1)
            & (waypoints[:, 0] >= min_forward)
            & (waypoints[:, 0] <= max_forward)
        )
        waypoints = waypoints[waypoint_mask]
        if waypoints.shape[0] == 0:
            continue

        clearances = []
        for forward, lateral in waypoints:
            u = int(round(fx * (-float(lateral)) / max(float(forward), 1e-3) + cx))
            # Use lower image rows where near-floor obstacles most often appear.
            v_center = int(round(height * 0.68))
            uu = u + x_offsets
            vv = v_center + y_offsets
            uu = uu[(uu >= 0) & (uu < width)]
            vv = vv[(vv >= 0) & (vv < height)]
            if uu.size == 0 or vv.size == 0:
                clearances.append(-float(forward))
                continue

            patch = depth[np.ix_(vv, uu)].astype(np.float32)
            valid = np.isfinite(patch) & (patch > 0.05)
            if valid.sum() == 0:
                clearances.append(-float(forward))
                continue
            min_depth = float(np.min(patch[valid]))
            clearances.append(min_depth - float(forward))

        if clearances:
            clearances = np.asarray(clearances, dtype=np.float32)
            # Larger is safer. Penalize the worst projected waypoint most.
            scores[traj_index] = 0.7 * float(np.min(clearances)) + 0.3 * float(np.mean(clearances))
    return scores


def _front_depth_emergency(depth, near_threshold=0.80, min_fraction=0.03, roi=(0.35, 0.65, 0.45, 0.85)):
    depth = _to_numpy(depth).squeeze()
    if depth.ndim != 2:
        return False, 0.0, np.inf

    height, width = depth.shape
    x0 = int(np.clip(roi[0], 0.0, 1.0) * width)
    x1 = int(np.clip(roi[1], 0.0, 1.0) * width)
    y0 = int(np.clip(roi[2], 0.0, 1.0) * height)
    y1 = int(np.clip(roi[3], 0.0, 1.0) * height)
    if x1 <= x0 or y1 <= y0:
        return False, 0.0, np.inf

    patch = depth[y0:y1, x0:x1].astype(np.float32)
    valid = np.isfinite(patch) & (patch > 0.05)
    if valid.sum() == 0:
        return False, 0.0, np.inf

    valid_depth = patch[valid]
    near_fraction = float(np.mean(valid_depth < float(near_threshold)))
    min_depth = float(np.min(valid_depth))
    return near_fraction >= float(min_fraction), near_fraction, min_depth


def _emergency_escape_terms(
    trajectories,
    early_horizon=4,
    forward_limit=1.20,
    center_width=0.35,
    lateral_target=0.55,
):
    forward_rush = np.zeros((trajectories.shape[0],), dtype=np.float32)
    lateral_escape = np.zeros((trajectories.shape[0],), dtype=np.float32)

    horizon = max(int(early_horizon), 1)
    for traj_index, trajectory in enumerate(trajectories):
        waypoints = trajectory[:horizon, :2].astype(np.float32)
        finite_mask = np.isfinite(waypoints).all(axis=1)
        waypoints = waypoints[finite_mask]
        if waypoints.shape[0] == 0:
            forward_rush[traj_index] = 1.0
            continue

        forward = waypoints[:, 0]
        lateral = np.abs(waypoints[:, 1])
        in_danger_lane = lateral < float(center_width)
        forward_pressure = np.clip(forward / max(float(forward_limit), 1e-3), 0.0, 1.0)
        if in_danger_lane.any():
            forward_rush[traj_index] = float(np.mean(forward_pressure[in_danger_lane]))
        else:
            forward_rush[traj_index] = 0.0

        lateral_escape[traj_index] = float(
            np.clip(np.max(lateral) / max(float(lateral_target), 1e-3), 0.0, 1.0)
        )

    return forward_rush, lateral_escape


def _path_quality_for_candidates(trajectories, goal=None):
    progress_scores = np.zeros((trajectories.shape[0],), dtype=np.float32)
    path_scores = np.zeros((trajectories.shape[0],), dtype=np.float32)
    smoothness_risks = np.zeros((trajectories.shape[0],), dtype=np.float32)

    goal_xy = None
    start_goal_distance = None
    if goal is not None:
        goal_xy = np.asarray(goal, dtype=np.float32).reshape(-1)[:2]
        if np.isfinite(goal_xy).all():
            start_goal_distance = float(np.linalg.norm(goal_xy))
        else:
            goal_xy = None

    origin = np.zeros((1, 2), dtype=np.float32)
    for traj_index, trajectory in enumerate(trajectories):
        waypoints = trajectory[:, :2].astype(np.float32)
        finite_mask = np.isfinite(waypoints).all(axis=1)
        waypoints = waypoints[finite_mask]
        if waypoints.shape[0] == 0:
            continue

        path_points = np.concatenate([origin, waypoints], axis=0)
        segments = np.diff(path_points, axis=0)
        segment_lengths = np.linalg.norm(segments, axis=1)
        path_length = float(segment_lengths.sum())
        displacement = float(np.linalg.norm(waypoints[-1]))
        if path_length > 1e-6:
            path_scores[traj_index] = np.clip(displacement / path_length, 0.0, 1.0)

        valid_segments = segments[segment_lengths > 1e-4]
        if valid_segments.shape[0] >= 2:
            directions = valid_segments / np.linalg.norm(valid_segments, axis=1, keepdims=True)
            cos_angles = np.sum(directions[:-1] * directions[1:], axis=1)
            angles = np.arccos(np.clip(cos_angles, -1.0, 1.0))
            smoothness_risks[traj_index] = np.clip(float(np.mean(np.abs(angles))) / np.pi, 0.0, 1.0)

        if goal_xy is not None and start_goal_distance is not None and start_goal_distance > 1e-3:
            final_goal_distance = float(np.linalg.norm(goal_xy - waypoints[-1]))
            progress = (start_goal_distance - final_goal_distance) / start_goal_distance
            progress_scores[traj_index] = np.clip(progress, -1.0, 1.0)

    return progress_scores, path_scores, smoothness_risks


def _candidate_diversity_for_candidates(trajectories):
    """Return simple candidate-set spread diagnostics.

    These diagnostics are not used for control. They describe whether NavDP's
    sampled candidates cover meaningfully different lateral/heading choices.
    """
    final_points = []
    for trajectory in trajectories:
        waypoints = trajectory[:, :2].astype(np.float32)
        finite_mask = np.isfinite(waypoints).all(axis=1)
        waypoints = waypoints[finite_mask]
        if waypoints.shape[0] == 0:
            continue
        final_points.append(waypoints[-1])

    if len(final_points) < 2:
        return 0.0, 0.0, 0.0

    final_points = np.asarray(final_points, dtype=np.float32)
    lateral_diversity = float(np.std(final_points[:, 1]))
    endpoint_spread = float(np.sqrt(np.var(final_points[:, 0]) + np.var(final_points[:, 1])))

    headings = np.arctan2(final_points[:, 1], np.maximum(final_points[:, 0], 1e-3))
    mean_cos = float(np.mean(np.cos(headings)))
    mean_sin = float(np.mean(np.sin(headings)))
    resultant = np.clip(np.sqrt(mean_cos * mean_cos + mean_sin * mean_sin), 1e-6, 1.0)
    heading_diversity = float(np.sqrt(-2.0 * np.log(resultant)))
    return lateral_diversity, heading_diversity, endpoint_spread


def _dwa_style_scores_for_candidates(
    trajectories,
    collision,
    progress,
    path_efficiency,
    smoothness,
    clearance_weight=1.0,
    progress_weight=0.8,
    velocity_weight=0.2,
    smoothness_weight=0.2,
):
    """Classical DWA-style scoring adapted to NavDP candidate trajectories."""
    clearance = 1.0 - np.clip(collision.astype(np.float32), 0.0, 1.0)
    return (
        float(clearance_weight) * clearance
        + float(progress_weight) * progress
        + float(velocity_weight) * path_efficiency
        - float(smoothness_weight) * smoothness
    ).astype(np.float32)


def _cbf_style_selection_scores(
    base_scores,
    collision,
    unknown,
    collision_threshold=0.20,
    unknown_threshold=1.0,
    fallback_critic_weight=0.05,
    barrier_gain=0.5,
    beta_unknown=0.0,
):
    """Discrete CBF-style candidate filter.

    This is a candidate-level baseline, not a formal continuous-time CBF
    controller. It treats low collision risk as a positive barrier value and
    rejects candidates that violate the local safety set.
    """
    barrier = float(collision_threshold) - collision
    barrier_margin = barrier + float(barrier_gain) * np.maximum(barrier, 0.0)
    safe_mask = (
        (barrier_margin >= 0.0)
        & (unknown <= float(unknown_threshold))
    )
    total_risk = collision + float(beta_unknown) * unknown
    if safe_mask.any():
        selection_scores = np.full_like(base_scores, -1.0e6, dtype=np.float32)
        selection_scores[safe_mask] = base_scores[safe_mask]
    else:
        selection_scores = (
            barrier_margin
            - total_risk
            + float(fallback_critic_weight) * base_scores
        ).astype(np.float32)
    return selection_scores, safe_mask


def _normalize_scores(values):
    values = values.astype(np.float32)
    value_min = float(np.min(values))
    value_max = float(np.max(values))
    if value_max - value_min < 1e-6:
        return np.zeros_like(values, dtype=np.float32)
    return (values - value_min) / (value_max - value_min)


def _as_batched_goals(goals, batch_size):
    if goals is None:
        return None
    goals = _to_numpy(goals).astype(np.float32)
    if goals.ndim == 1:
        goals = goals[None, :]
    if goals.shape[0] == 1 and batch_size > 1:
        goals = np.repeat(goals, batch_size, axis=0)
    if goals.shape[0] != batch_size:
        return None
    return goals[:, :2]


def _safety_filter_selection_scores(
    base_scores,
    collision,
    unknown,
    collision_threshold=0.20,
    unknown_threshold=1.0,
    fallback_critic_weight=0.05,
    beta_unknown=0.0,
):
    safe_mask = (
        (collision <= float(collision_threshold))
        & (unknown <= float(unknown_threshold))
    )
    total_risk = collision + float(beta_unknown) * unknown
    if safe_mask.any():
        selection_scores = np.full_like(base_scores, -1.0e6, dtype=np.float32)
        selection_scores[safe_mask] = base_scores[safe_mask]
    else:
        selection_scores = (
            -total_risk
            + float(fallback_critic_weight) * base_scores
        ).astype(np.float32)
    return selection_scores, safe_mask


def depth_aware_rerank(
    all_trajectories,
    critic_values,
    depth_images,
    intrinsic,
    goals=None,
    fallback_trajectories=None,
    stop_threshold=None,
    mode="depth",
    lambda_collision=1.0,
    beta_unknown=0.0,
    goal_progress_weight=0.0,
    path_efficiency_weight=0.0,
    smoothness_weight=0.0,
    collision_margin=0.35,
    depth_stride=6,
    max_obstacle_points=4096,
    min_forward=0.20,
    max_forward=5.0,
    normalize_values=True,
    switch_margin=0.0,
    switch_min_collision_drop=0.0,
    trigger_collision=0.0,
    max_progress_drop=1.0,
    safety_collision_threshold=0.20,
    safety_unknown_threshold=1.0,
    safety_fallback_critic_weight=0.05,
    cbf_barrier_gain=0.5,
    min_depth_corridor_half_width=4,
    dwa_clearance_weight=1.0,
    dwa_progress_weight=0.8,
    dwa_velocity_weight=0.2,
    dwa_smoothness_weight=0.2,
    emergency_near_threshold=0.80,
    emergency_min_fraction=0.03,
    emergency_forward_weight=2.0,
    emergency_lateral_weight=0.8,
    emergency_early_horizon=4,
    emergency_forward_limit=1.20,
    emergency_center_width=0.35,
    emergency_lateral_target=0.55,
    return_info=False,
):
    """Select one trajectory per environment using critic score and depth safety.

    Modes:
    - depth: learned critic plus BEV collision-risk penalty.
    - geometry_only: pure geometric baseline that ignores the learned critic and
      chooses the candidate with the lowest local depth risk.
    - min_depth: direct raw-depth min-clearance heuristic without BEV filtering.
    - dwa: DWA-style candidate scoring using progress, clearance, and smoothness.
    - safety_filter: choose the highest-critic locally safe candidate.
    - cbf_filter: candidate-level CBF-style safety filter.
    - gated_progress: switch away from the critic only under gated conditions.
    - depth_emergency: depth mode plus near-field raw-depth escape terms.
    """
    all_trajectories = _to_numpy(all_trajectories).astype(np.float32)
    critic_values = _to_numpy(critic_values).astype(np.float32)
    depth_images = _to_numpy(depth_images)

    if all_trajectories.ndim == 3:
        all_trajectories = all_trajectories[None, ...]
    if critic_values.ndim == 1:
        critic_values = critic_values[None, ...]
    if depth_images.ndim == 2:
        depth_images = depth_images[None, ...]

    batch_size = all_trajectories.shape[0]
    batched_goals = _as_batched_goals(goals, batch_size)
    selected_trajectories = np.zeros_like(all_trajectories[:, 0])
    selected_indices = np.zeros((batch_size,), dtype=np.int64)
    critic_indices = np.zeros((batch_size,), dtype=np.int64)
    proposal_indices = np.zeros((batch_size,), dtype=np.int64)
    collision_risks = np.zeros_like(critic_values, dtype=np.float32)
    unknown_risks = np.zeros_like(critic_values, dtype=np.float32)
    progress_scores = np.zeros_like(critic_values, dtype=np.float32)
    path_scores = np.zeros_like(critic_values, dtype=np.float32)
    smoothness_risks = np.zeros_like(critic_values, dtype=np.float32)
    final_scores = np.zeros_like(critic_values, dtype=np.float32)
    switched_from_critic = np.zeros((batch_size,), dtype=bool)
    safe_candidate_counts = np.zeros((batch_size,), dtype=np.int64)
    emergency_flags = np.zeros((batch_size,), dtype=bool)
    emergency_near_fractions = np.zeros((batch_size,), dtype=np.float32)
    emergency_min_depths = np.full((batch_size,), np.inf, dtype=np.float32)
    emergency_forward_risks = np.zeros_like(critic_values, dtype=np.float32)
    emergency_lateral_scores = np.zeros_like(critic_values, dtype=np.float32)
    collision_min = np.zeros((batch_size,), dtype=np.float32)
    collision_mean = np.zeros((batch_size,), dtype=np.float32)
    collision_std = np.zeros((batch_size,), dtype=np.float32)
    critic_collision = np.zeros((batch_size,), dtype=np.float32)
    critic_unknown = np.zeros((batch_size,), dtype=np.float32)
    safe_candidate_ratios = np.zeros((batch_size,), dtype=np.float32)
    lateral_diversity = np.zeros((batch_size,), dtype=np.float32)
    heading_diversity = np.zeros((batch_size,), dtype=np.float32)
    endpoint_spread = np.zeros((batch_size,), dtype=np.float32)

    for batch_index in range(batch_size):
        values = critic_values[batch_index]
        critic_index = int(np.argmax(values))
        critic_indices[batch_index] = critic_index
        if stop_threshold is not None and float(np.max(values)) < float(stop_threshold):
            selected_indices[batch_index] = -1
            proposal_indices[batch_index] = -1
            if fallback_trajectories is not None:
                selected_trajectories[batch_index] = _to_numpy(fallback_trajectories)[batch_index]
            else:
                selected_trajectories[batch_index] = all_trajectories[batch_index, critic_index]
            final_scores[batch_index] = values
            continue

        batch_intrinsic = _select_intrinsic(intrinsic, batch_index)
        batch_goal = batched_goals[batch_index] if batched_goals is not None else None
        obstacle_points = _depth_to_obstacle_points(
            depth_images[batch_index],
            batch_intrinsic,
            stride=depth_stride,
            max_points=max_obstacle_points,
            max_forward=max_forward,
        )
        collision = _collision_risk_for_candidates(
            all_trajectories[batch_index],
            obstacle_points,
            collision_margin=collision_margin,
            min_forward=min_forward,
            max_forward=max_forward,
        )
        unknown = _unknown_depth_risk_for_candidates(
            all_trajectories[batch_index],
            depth_images[batch_index],
            batch_intrinsic,
            min_forward=min_forward,
            max_forward=max_forward,
        )
        progress, path_efficiency, smoothness = _path_quality_for_candidates(
            all_trajectories[batch_index],
            goal=batch_goal,
        )
        min_depth_scores = _raw_min_depth_scores_for_candidates(
            all_trajectories[batch_index],
            depth_images[batch_index],
            batch_intrinsic,
            min_forward=min_forward,
            max_forward=max_forward,
            corridor_half_width=min_depth_corridor_half_width,
        )
        safe_mask_for_diagnostics = (
            (collision <= float(safety_collision_threshold))
            & (unknown <= float(safety_unknown_threshold))
        )
        safe_candidate_counts[batch_index] = int(safe_mask_for_diagnostics.sum())
        safe_candidate_ratios[batch_index] = float(
            safe_candidate_counts[batch_index] / max(collision.shape[0], 1)
        )
        collision_min[batch_index] = float(np.min(collision))
        collision_mean[batch_index] = float(np.mean(collision))
        collision_std[batch_index] = float(np.std(collision))
        critic_collision[batch_index] = float(collision[critic_index])
        critic_unknown[batch_index] = float(unknown[critic_index])
        (
            lateral_diversity[batch_index],
            heading_diversity[batch_index],
            endpoint_spread[batch_index],
        ) = _candidate_diversity_for_candidates(all_trajectories[batch_index])
        emergency_active, near_fraction, min_depth = _front_depth_emergency(
            depth_images[batch_index],
            near_threshold=emergency_near_threshold,
            min_fraction=emergency_min_fraction,
        )
        emergency_forward, emergency_lateral = _emergency_escape_terms(
            all_trajectories[batch_index],
            early_horizon=emergency_early_horizon,
            forward_limit=emergency_forward_limit,
            center_width=emergency_center_width,
            lateral_target=emergency_lateral_target,
        )
        base_scores = _normalize_scores(values) if normalize_values else values
        fused_scores = (
            base_scores
            - float(lambda_collision) * collision
            - float(beta_unknown) * unknown
            + float(goal_progress_weight) * progress
            + float(path_efficiency_weight) * path_efficiency
            - float(smoothness_weight) * smoothness
        )
        if mode == "depth_emergency" and emergency_active:
            fused_scores = (
                fused_scores
                - float(emergency_forward_weight) * emergency_forward
                + float(emergency_lateral_weight) * emergency_lateral
            )
        scores = fused_scores
        proposal_index = int(np.argmax(fused_scores))
        selected_index = proposal_index

        if mode == "geometry_only":
            geometry_scores = -(
                collision
                + float(beta_unknown) * unknown
                - float(goal_progress_weight) * progress
                - float(path_efficiency_weight) * path_efficiency
                + float(smoothness_weight) * smoothness
            )
            selected_index = int(np.argmax(geometry_scores))
            proposal_index = selected_index
            scores = geometry_scores
            switched_from_critic[batch_index] = bool(selected_index != critic_index)

        elif mode == "min_depth":
            selected_index = int(np.argmax(min_depth_scores))
            proposal_index = selected_index
            scores = min_depth_scores
            switched_from_critic[batch_index] = bool(selected_index != critic_index)

        elif mode == "dwa":
            dwa_scores = _dwa_style_scores_for_candidates(
                all_trajectories[batch_index],
                collision,
                progress,
                path_efficiency,
                smoothness,
                clearance_weight=dwa_clearance_weight,
                progress_weight=dwa_progress_weight,
                velocity_weight=dwa_velocity_weight,
                smoothness_weight=dwa_smoothness_weight,
            )
            selected_index = int(np.argmax(dwa_scores))
            proposal_index = selected_index
            scores = dwa_scores
            switched_from_critic[batch_index] = bool(selected_index != critic_index)

        elif mode == "safety_filter":
            selection_scores, safe_mask = _safety_filter_selection_scores(
                base_scores,
                collision,
                unknown,
                collision_threshold=safety_collision_threshold,
                unknown_threshold=safety_unknown_threshold,
                fallback_critic_weight=safety_fallback_critic_weight,
                beta_unknown=beta_unknown,
            )
            safe_candidate_counts[batch_index] = int(safe_mask.sum())
            safe_candidate_ratios[batch_index] = float(
                safe_candidate_counts[batch_index] / max(collision.shape[0], 1)
            )
            selected_index = int(np.argmax(selection_scores))
            scores = selection_scores
            proposal_index = selected_index
            switched_from_critic[batch_index] = bool(selected_index != critic_index)

        elif mode == "cbf_filter":
            selection_scores, safe_mask = _cbf_style_selection_scores(
                base_scores,
                collision,
                unknown,
                collision_threshold=safety_collision_threshold,
                unknown_threshold=safety_unknown_threshold,
                fallback_critic_weight=safety_fallback_critic_weight,
                barrier_gain=cbf_barrier_gain,
                beta_unknown=beta_unknown,
            )
            safe_candidate_counts[batch_index] = int(safe_mask.sum())
            safe_candidate_ratios[batch_index] = float(
                safe_candidate_counts[batch_index] / max(collision.shape[0], 1)
            )
            selected_index = int(np.argmax(selection_scores))
            scores = selection_scores
            proposal_index = selected_index
            switched_from_critic[batch_index] = bool(selected_index != critic_index)

        elif mode == "gated_progress":
            score_gain = float(fused_scores[proposal_index] - fused_scores[critic_index])
            collision_drop = float(collision[critic_index] - collision[proposal_index])
            progress_drop = float(progress[critic_index] - progress[proposal_index])
            should_switch = (
                proposal_index != critic_index
                and score_gain >= float(switch_margin)
                and collision[critic_index] >= float(trigger_collision)
                and collision_drop >= float(switch_min_collision_drop)
                and progress_drop <= float(max_progress_drop)
            )
            if not should_switch:
                selected_index = critic_index
            switched_from_critic[batch_index] = bool(should_switch)

        collision_risks[batch_index] = collision
        unknown_risks[batch_index] = unknown
        progress_scores[batch_index] = progress
        path_scores[batch_index] = path_efficiency
        smoothness_risks[batch_index] = smoothness
        emergency_flags[batch_index] = emergency_active
        emergency_near_fractions[batch_index] = near_fraction
        emergency_min_depths[batch_index] = min_depth
        emergency_forward_risks[batch_index] = emergency_forward
        emergency_lateral_scores[batch_index] = emergency_lateral
        final_scores[batch_index] = scores
        proposal_indices[batch_index] = proposal_index
        selected_indices[batch_index] = selected_index
        selected_trajectories[batch_index] = all_trajectories[batch_index, selected_index]

    if not return_info:
        return selected_trajectories

    return selected_trajectories, {
        "selected_indices": selected_indices,
        "critic_indices": critic_indices,
        "proposal_indices": proposal_indices,
        "collision_risks": collision_risks,
        "unknown_risks": unknown_risks,
        "progress_scores": progress_scores,
        "path_scores": path_scores,
        "smoothness_risks": smoothness_risks,
        "final_scores": final_scores,
        "switched_from_critic": switched_from_critic,
        "safe_candidate_counts": safe_candidate_counts,
        "emergency_flags": emergency_flags,
        "emergency_near_fractions": emergency_near_fractions,
        "emergency_min_depths": emergency_min_depths,
        "emergency_forward_risks": emergency_forward_risks,
        "emergency_lateral_scores": emergency_lateral_scores,
        "candidate_collision_min": collision_min,
        "candidate_collision_mean": collision_mean,
        "candidate_collision_std": collision_std,
        "critic_collision": critic_collision,
        "critic_unknown": critic_unknown,
        "safe_candidate_ratios": safe_candidate_ratios,
        "candidate_lateral_diversity": lateral_diversity,
        "candidate_heading_diversity": heading_diversity,
        "candidate_endpoint_spread": endpoint_spread,
    }
