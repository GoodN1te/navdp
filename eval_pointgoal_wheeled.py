import argparse
from omni.isaac.lab.app import AppLauncher


parser = argparse.ArgumentParser(description="Run NavDP PointGoal evaluation.")
parser.add_argument("--scene_dir", type=str, default="./assets/scenes/cluttered_easy")
parser.add_argument("--scene_index", type=int, default=8)
parser.add_argument(
    "--scene_name",
    type=str,
    default=None,
    help="Scene directory name, for example easy_7 or hard_2. Overrides --scene_index.",
)
parser.add_argument("--scene_scale", type=float, default=1.0)
parser.add_argument("--stop_threshold", type=float, default=-3.0)
parser.add_argument("--num_envs", type=int, default=1)
parser.add_argument("--num_episodes", type=int, default=5)
parser.add_argument("--speed", type=float, default=0.5)
parser.add_argument("--port", type=int, default=8888)
parser.add_argument(
    "--camera_type",
    type=str,
    default="front_high",
    choices=["front", "front_high"],
    help="Camera type.",
)
parser.add_argument("--use_depth_rerank", action="store_true")
parser.add_argument(
    "--rerank_mode",
    type=str,
    default="depth",
    choices=[
        "depth",
        "geometry_only",
        "min_depth",
        "dwa",
        "safety_filter",
        "cbf_filter",
        "gated_progress",
        "depth_emergency",
    ],
)
parser.add_argument("--rerank_lambda", type=float, default=2.0)
parser.add_argument("--rerank_beta", type=float, default=0.0)
parser.add_argument("--rerank_goal_weight", type=float, default=0.0)
parser.add_argument("--rerank_path_weight", type=float, default=0.0)
parser.add_argument("--rerank_smoothness_weight", type=float, default=0.0)
parser.add_argument("--rerank_collision_margin", type=float, default=0.50)
parser.add_argument("--rerank_depth_stride", type=int, default=6)
parser.add_argument("--rerank_max_obstacle_points", type=int, default=4096)
parser.add_argument("--rerank_normalize_values", action="store_true")
parser.add_argument("--rerank_switch_margin", type=float, default=0.0)
parser.add_argument("--rerank_switch_min_collision_drop", type=float, default=0.0)
parser.add_argument("--rerank_trigger_collision", type=float, default=0.0)
parser.add_argument("--rerank_max_progress_drop", type=float, default=1.0)
parser.add_argument("--rerank_safety_collision_threshold", type=float, default=0.20)
parser.add_argument("--rerank_safety_unknown_threshold", type=float, default=1.0)
parser.add_argument("--rerank_safety_fallback_critic_weight", type=float, default=0.05)
parser.add_argument("--rerank_cbf_barrier_gain", type=float, default=0.5)
parser.add_argument("--rerank_min_depth_corridor_half_width", type=int, default=4)
parser.add_argument("--rerank_dwa_clearance_weight", type=float, default=1.0)
parser.add_argument("--rerank_dwa_progress_weight", type=float, default=0.8)
parser.add_argument("--rerank_dwa_velocity_weight", type=float, default=0.2)
parser.add_argument("--rerank_dwa_smoothness_weight", type=float, default=0.2)
parser.add_argument("--rerank_emergency_near_threshold", type=float, default=0.80)
parser.add_argument("--rerank_emergency_min_fraction", type=float, default=0.03)
parser.add_argument("--rerank_emergency_forward_weight", type=float, default=8.0)
parser.add_argument("--rerank_emergency_lateral_weight", type=float, default=2.0)
parser.add_argument("--rerank_emergency_early_horizon", type=int, default=4)
parser.add_argument("--rerank_emergency_forward_limit", type=float, default=1.20)
parser.add_argument("--rerank_emergency_center_width", type=float, default=0.35)
parser.add_argument("--rerank_emergency_lateral_target", type=float, default=0.55)
parser.add_argument("--emergency_control", action="store_true")
parser.add_argument("--emergency_control_near_fraction", type=float, default=0.10)
parser.add_argument("--emergency_control_min_depth", type=float, default=0.45)
parser.add_argument("--emergency_control_linear", type=float, default=-0.15)
parser.add_argument("--emergency_control_angular", type=float, default=0.80)
parser.add_argument("--emergency_control_hold_steps", type=int, default=12)
parser.add_argument("--emergency_control_turn_sign", type=float, default=1.0)
parser.add_argument("--rerank_debug", action="store_true")
parser.add_argument("--result_suffix", type=str, default="")
parser.add_argument("--planner_wait_timeout", type=float, default=10.0)
parser.add_argument("--disable_planner_wait", action="store_true")
parser.add_argument("--valid_min_control_steps", type=int, default=5)
parser.add_argument("--valid_min_plan_length", type=float, default=0.20)
parser.add_argument("--expected_scene_name", type=str, default=None)
parser.add_argument("--expected_scene_dir_leaf", type=str, default=None)
args_cli = parser.parse_args()
print("Parsed eval args:", vars(args_cli), flush=True)

app_launcher = AppLauncher(headless=True, enable_cameras=True, device="cuda:0")
simulation_app = app_launcher.app

import cv2
import imageio
import numpy as np
import os
import threading
import time
import torch
from scipy.spatial.transform import Rotation as R
from omni.isaac.lab.envs import ManagerBasedRLEnv
from wheeled_robots.controllers.differential_controller import DifferentialController

from utils_tasks.basic_utils import (
    PlanningInput,
    PlanningOutput,
    adjust_usd_scale,
    draw_box_with_text,
    find_usd_path,
    write_metrics,
)
from configs.robots import *
from configs.scenes import *
from configs.tasks import *
from utils_tasks.client_utils import navigator_reset, pointgoal_step
from utils_tasks.tracking_utils import MPC_Controller
from utils_tasks.trajectory_reranker import depth_aware_rerank
from utils_tasks.visualization_utils import VisualizationManager


planning_input = PlanningInput()
planning_output = PlanningOutput()
input_lock = threading.Lock()
output_lock = threading.Lock()
stop_event = threading.Event()
vis_manager = [VisualizationManager(history_size=5) for _ in range(args_cli.num_envs)]
mpc = None


def reset_planning_output():
    global mpc
    with output_lock:
        planning_output.trajectory_points_world = None
        planning_output.all_trajectories_world = None
        planning_output.all_values_camera = None
        planning_output.sub_pointgoal_pd = None
        planning_output.rerank_selected_indices = None
        planning_output.rerank_critic_indices = None
        planning_output.rerank_proposal_indices = None
        planning_output.rerank_collision_risks = None
        planning_output.rerank_unknown_risks = None
        planning_output.rerank_progress_scores = None
        planning_output.rerank_path_scores = None
        planning_output.rerank_smoothness_risks = None
        planning_output.rerank_scores = None
        planning_output.rerank_switched_from_critic = None
        planning_output.rerank_safe_candidate_counts = None
        planning_output.rerank_emergency_flags = None
        planning_output.rerank_emergency_near_fractions = None
        planning_output.rerank_emergency_min_depths = None
        planning_output.rerank_emergency_forward_risks = None
        planning_output.rerank_emergency_lateral_scores = None
        planning_output.rerank_candidate_collision_min = None
        planning_output.rerank_candidate_collision_mean = None
        planning_output.rerank_candidate_collision_std = None
        planning_output.rerank_critic_collision = None
        planning_output.rerank_critic_unknown = None
        planning_output.rerank_safe_candidate_ratios = None
        planning_output.rerank_candidate_lateral_diversity = None
        planning_output.rerank_candidate_heading_diversity = None
        planning_output.rerank_candidate_endpoint_spread = None
        planning_output.planning_time = 0.0
        planning_output.plan_id = 0
        planning_output.source_input_seq = -1
        planning_output.is_planning = False
        planning_output.planning_error = None
    mpc = None


def path_length(points):
    points = np.asarray(points)
    if points.ndim != 2 or points.shape[0] < 2:
        return 0.0
    segments = np.diff(points[:, :2], axis=0)
    return float(np.linalg.norm(segments, axis=1).sum())


def resolve_scene_path(scene_dir, scene_index, scene_name):
    if "internscenes" in scene_dir:
        scenes_subdir = "scenes_commercial" if "commercial" in scene_dir else "scenes_home"
        scene_base = os.path.join(scene_dir, scenes_subdir)
    else:
        scene_base = scene_dir

    scene_names = sorted(
        entry for entry in os.listdir(scene_base)
        if os.path.isdir(os.path.join(scene_base, entry))
    )
    if scene_name is not None:
        if scene_name not in scene_names:
            raise ValueError(
                "Scene %s not found under %s. Available scenes include: %s"
                % (scene_name, scene_base, ", ".join(scene_names[:20]))
            )
        selected_name = scene_name
    else:
        selected_name = scene_names[scene_index]
    return os.path.join(scene_base, selected_name) + "/", selected_name


def emergency_turn_direction(
    depth,
    goal_y,
    near_threshold=0.80,
    roi=(0.25, 0.75, 0.45, 0.85),
    min_side_gap=0.03,
):
    depth = np.asarray(depth).squeeze()
    if depth.ndim != 2:
        return 1.0 if goal_y >= 0 else -1.0
    height, width = depth.shape
    x0 = int(np.clip(roi[0], 0.0, 1.0) * width)
    x1 = int(np.clip(roi[1], 0.0, 1.0) * width)
    y0 = int(np.clip(roi[2], 0.0, 1.0) * height)
    y1 = int(np.clip(roi[3], 0.0, 1.0) * height)
    if x1 <= x0 or y1 <= y0:
        return 1.0 if goal_y >= 0 else -1.0

    patch = depth[y0:y1, x0:x1].astype(np.float32)
    valid = np.isfinite(patch) & (patch > 0.05)
    if valid.sum() == 0:
        return 1.0 if goal_y >= 0 else -1.0

    mid = patch.shape[1] // 2
    left = patch[:, :mid]
    right = patch[:, mid:]
    left_valid = np.isfinite(left) & (left > 0.05)
    right_valid = np.isfinite(right) & (right > 0.05)
    left_near = float(np.mean(left[left_valid] < near_threshold)) if left_valid.any() else 1.0
    right_near = float(np.mean(right[right_valid] < near_threshold)) if right_valid.any() else 1.0
    if abs(left_near - right_near) >= min_side_gap:
        return 1.0 if left_near < right_near else -1.0
    return 1.0 if goal_y >= 0 else -1.0


def format_result_name(scene_dir_leaf, scene_name):
    result_name = "pointgoal_%s_%s_%s" % (args_cli.camera_type, scene_dir_leaf, scene_name)
    if args_cli.use_depth_rerank:
        result_name += "_depth_rerank_l%.2f_b%.2f_m%.2f" % (
            args_cli.rerank_lambda,
            args_cli.rerank_beta,
            args_cli.rerank_collision_margin,
        )
        if args_cli.rerank_mode != "depth":
            result_name += "_%s" % args_cli.rerank_mode
        if args_cli.rerank_mode == "depth_emergency":
            result_name += "_n%.2f_fw%.2f_lw%.2f" % (
                args_cli.rerank_emergency_near_threshold,
                args_cli.rerank_emergency_forward_weight,
                args_cli.rerank_emergency_lateral_weight,
            )
        if args_cli.emergency_control:
            result_name += "_emergency_control_v%.2f_w%.2f" % (
                args_cli.emergency_control_linear,
                args_cli.emergency_control_angular,
            )
        if args_cli.rerank_normalize_values:
            result_name += "_norm"
    if args_cli.result_suffix:
        result_name += "_%s" % args_cli.result_suffix
    return result_name


def planning_thread(env, camera_intrinsic):
    global mpc
    while not stop_event.is_set():
        try:
            with input_lock:
                if (
                    planning_input.current_goal is None
                    or planning_input.current_image is None
                    or planning_input.current_depth is None
                    or planning_input.camera_pos is None
                    or planning_input.camera_rot is None
                ):
                    time.sleep(0.01)
                    continue
                goal = planning_input.current_goal.copy()
                image = planning_input.current_image.copy()
                depth = planning_input.current_depth.copy()
                camera_pos = planning_input.camera_pos.copy()
                camera_rot = planning_input.camera_rot.copy()
                source_input_seq = int(planning_input.input_seq)

            with output_lock:
                planning_output.is_planning = True

            planning_start = time.time()
            pointgoal_response = pointgoal_step(goal, image, depth, port=args_cli.port)
            if len(pointgoal_response) == 4:
                trajectory_points_camera, all_trajectories_camera, all_values_camera, sub_pointgoal_pd = pointgoal_response
            else:
                trajectory_points_camera, all_trajectories_camera, all_values_camera = pointgoal_response
                sub_pointgoal_pd = None

            rerank_info = {}
            if args_cli.use_depth_rerank:
                trajectory_points_camera, rerank_info = depth_aware_rerank(
                    all_trajectories_camera,
                    all_values_camera,
                    depth,
                    camera_intrinsic,
                    goals=goal,
                    fallback_trajectories=trajectory_points_camera,
                    stop_threshold=args_cli.stop_threshold,
                    mode=args_cli.rerank_mode,
                    lambda_collision=args_cli.rerank_lambda,
                    beta_unknown=args_cli.rerank_beta,
                    goal_progress_weight=args_cli.rerank_goal_weight,
                    path_efficiency_weight=args_cli.rerank_path_weight,
                    smoothness_weight=args_cli.rerank_smoothness_weight,
                    collision_margin=args_cli.rerank_collision_margin,
                    depth_stride=args_cli.rerank_depth_stride,
                    max_obstacle_points=args_cli.rerank_max_obstacle_points,
                    normalize_values=args_cli.rerank_normalize_values,
                    switch_margin=args_cli.rerank_switch_margin,
                    switch_min_collision_drop=args_cli.rerank_switch_min_collision_drop,
                    trigger_collision=args_cli.rerank_trigger_collision,
                    max_progress_drop=args_cli.rerank_max_progress_drop,
                    safety_collision_threshold=args_cli.rerank_safety_collision_threshold,
                    safety_unknown_threshold=args_cli.rerank_safety_unknown_threshold,
                    safety_fallback_critic_weight=args_cli.rerank_safety_fallback_critic_weight,
                    cbf_barrier_gain=args_cli.rerank_cbf_barrier_gain,
                    min_depth_corridor_half_width=args_cli.rerank_min_depth_corridor_half_width,
                    dwa_clearance_weight=args_cli.rerank_dwa_clearance_weight,
                    dwa_progress_weight=args_cli.rerank_dwa_progress_weight,
                    dwa_velocity_weight=args_cli.rerank_dwa_velocity_weight,
                    dwa_smoothness_weight=args_cli.rerank_dwa_smoothness_weight,
                    emergency_near_threshold=args_cli.rerank_emergency_near_threshold,
                    emergency_min_fraction=args_cli.rerank_emergency_min_fraction,
                    emergency_forward_weight=args_cli.rerank_emergency_forward_weight,
                    emergency_lateral_weight=args_cli.rerank_emergency_lateral_weight,
                    emergency_early_horizon=args_cli.rerank_emergency_early_horizon,
                    emergency_forward_limit=args_cli.rerank_emergency_forward_limit,
                    emergency_center_width=args_cli.rerank_emergency_center_width,
                    emergency_lateral_target=args_cli.rerank_emergency_lateral_target,
                    return_info=True,
                )

            batch_optimal_points_world = []
            for env_index in range(trajectory_points_camera.shape[0]):
                trajectory_points_world = []
                for point in trajectory_points_camera[env_index]:
                    point_local = np.array([point[0], point[1], 0.0])
                    point_world = camera_pos[env_index] + camera_rot[env_index] @ point_local
                    trajectory_points_world.append(point_world[:2])
                trajectory_points_world = np.asarray(trajectory_points_world)
                batch_optimal_points_world.append(trajectory_points_world)
                mpc = MPC_Controller(
                    trajectory_points_world,
                    desired_v=args_cli.speed,
                    v_max=args_cli.speed,
                    w_max=args_cli.speed,
                )
            batch_optimal_points_world = np.asarray(batch_optimal_points_world)

            batch_all_points_world = []
            for env_index in range(all_trajectories_camera.shape[0]):
                all_trajectories_world = []
                for traj_camera in all_trajectories_camera[env_index]:
                    traj_world = []
                    for point in traj_camera:
                        point_local = np.array([point[0], point[1], 0.0])
                        point_world = camera_pos[env_index] + camera_rot[env_index] @ point_local
                        traj_world.append(point_world[:2])
                    all_trajectories_world.append(np.asarray(traj_world))
                batch_all_points_world.append(all_trajectories_world)
            batch_all_points_world = np.asarray(batch_all_points_world)

            with output_lock:
                planning_output.trajectory_points_world = batch_optimal_points_world
                planning_output.all_trajectories_world = batch_all_points_world
                planning_output.all_values_camera = all_values_camera
                planning_output.sub_pointgoal_pd = sub_pointgoal_pd
                planning_output.rerank_selected_indices = rerank_info.get("selected_indices")
                planning_output.rerank_critic_indices = rerank_info.get("critic_indices")
                planning_output.rerank_proposal_indices = rerank_info.get("proposal_indices")
                planning_output.rerank_collision_risks = rerank_info.get("collision_risks")
                planning_output.rerank_unknown_risks = rerank_info.get("unknown_risks")
                planning_output.rerank_progress_scores = rerank_info.get("progress_scores")
                planning_output.rerank_path_scores = rerank_info.get("path_scores")
                planning_output.rerank_smoothness_risks = rerank_info.get("smoothness_risks")
                planning_output.rerank_scores = rerank_info.get("final_scores")
                planning_output.rerank_switched_from_critic = rerank_info.get("switched_from_critic")
                planning_output.rerank_safe_candidate_counts = rerank_info.get("safe_candidate_counts")
                planning_output.rerank_emergency_flags = rerank_info.get("emergency_flags")
                planning_output.rerank_emergency_near_fractions = rerank_info.get("emergency_near_fractions")
                planning_output.rerank_emergency_min_depths = rerank_info.get("emergency_min_depths")
                planning_output.rerank_emergency_forward_risks = rerank_info.get("emergency_forward_risks")
                planning_output.rerank_emergency_lateral_scores = rerank_info.get("emergency_lateral_scores")
                planning_output.rerank_candidate_collision_min = rerank_info.get("candidate_collision_min")
                planning_output.rerank_candidate_collision_mean = rerank_info.get("candidate_collision_mean")
                planning_output.rerank_candidate_collision_std = rerank_info.get("candidate_collision_std")
                planning_output.rerank_critic_collision = rerank_info.get("critic_collision")
                planning_output.rerank_critic_unknown = rerank_info.get("critic_unknown")
                planning_output.rerank_safe_candidate_ratios = rerank_info.get("safe_candidate_ratios")
                planning_output.rerank_candidate_lateral_diversity = rerank_info.get("candidate_lateral_diversity")
                planning_output.rerank_candidate_heading_diversity = rerank_info.get("candidate_heading_diversity")
                planning_output.rerank_candidate_endpoint_spread = rerank_info.get("candidate_endpoint_spread")
                planning_output.planning_time = time.time() - planning_start
                planning_output.plan_id += 1
                planning_output.source_input_seq = source_input_seq
                planning_output.is_planning = False
                planning_output.planning_error = None

            if args_cli.rerank_debug and args_cli.use_depth_rerank:
                print(
                    "rerank selected=%s critic=%s switched=%s"
                    % (
                        rerank_info.get("selected_indices"),
                        rerank_info.get("critic_indices"),
                        rerank_info.get("switched_from_critic"),
                    ),
                    flush=True,
                )

        except Exception as exc:
            print(f"Planning error: {exc}", flush=True)
            with output_lock:
                planning_output.is_planning = False
                planning_output.planning_error = str(exc)
        time.sleep(0.1)


scene_path, selected_scene_name = resolve_scene_path(
    args_cli.scene_dir,
    args_cli.scene_index,
    args_cli.scene_name,
)
scene_dir_leaf = os.path.basename(os.path.normpath(args_cli.scene_dir))
if args_cli.expected_scene_name is not None and selected_scene_name != args_cli.expected_scene_name:
    raise ValueError(
        "Selected scene %s does not match expected scene %s"
        % (selected_scene_name, args_cli.expected_scene_name)
    )
if args_cli.expected_scene_dir_leaf is not None and scene_dir_leaf != args_cli.expected_scene_dir_leaf:
    raise ValueError(
        "Scene dir leaf %s does not match expected leaf %s"
        % (scene_dir_leaf, args_cli.expected_scene_dir_leaf)
    )

usd_path, init_path = find_usd_path(scene_path, task="pointgoal")
original_dir = os.getcwd()
scene_abs_path = os.path.abspath(scene_path)
usd_abs_path = os.path.abspath(usd_path)
init_abs_path = os.path.abspath(init_path)

os.chdir(scene_abs_path)
print(f"Working directory changed to: {scene_abs_path}", flush=True)
print(f"Scene USD path: {usd_abs_path}", flush=True)

scene_config = PointNavSceneCfg()
scene_config.num_envs = args_cli.num_envs
scene_config.env_spacing = 0.0
scene_config.terrain = BENCH_TERRAIN_CFG
scene_config.terrain.usd_path = usd_abs_path
scene_config.goal = GOAL_CFG
scene_config.robot = DINGO_CFG
scene_config.camera_sensor = DINGO_FrontHigh_CameraCfg if args_cli.camera_type == "front_high" else DINGO_CameraCfg
scene_config.contact_sensor = DINGO_ContactCfg

env_config = DingoPointNavCfg()
env_config.scene = scene_config
env_config.events.reset_pose.params = {
    "init_point_path": init_abs_path,
    "height_offset": 0.1,
    "robot_visible": False,
    "light_enabled": True,
}
env = ManagerBasedRLEnv(env_config)
adjust_usd_scale(scale=args_cli.scene_scale)
_, infos = env.reset()

for _ in range(10):
    action = torch.zeros((args_cli.num_envs, 2), device="cuda:0")
    obs, rewards, dones, truncated, infos = env.step(action)

camera_intrinsic = env.unwrapped.scene.sensors["camera_sensor"].data.intrinsic_matrices[0]

planning_thread_obj = threading.Thread(target=planning_thread, args=(env, camera_intrinsic), daemon=True)
planning_thread_obj.start()

controller = DifferentialController(
    name="simple_control",
    wheel_radius=DINGO_WHEEL_RADIUS,
    wheel_base=DINGO_WHEEL_BASE,
)
print("DEBUG: About to call navigator_reset...", flush=True)
algo = navigator_reset(
    camera_intrinsic.cpu().numpy(),
    batch_size=scene_config.num_envs,
    stop_threshold=args_cli.stop_threshold,
    port=args_cli.port,
)
print("DEBUG: navigator_reset completed!", flush=True)

episode_num = args_cli.num_envs - 1
evaluation_metrics = []
result_name = format_result_name(scene_dir_leaf, selected_scene_name)
output_root = os.environ.get("NAVDP_ROOT", "/home/hello/data_generation/NavDP")
save_dir = os.path.join(output_root, "custom", "output0.2step", result_name) + "/"
os.makedirs(save_dir, exist_ok=True)
print(f"Result directory: {save_dir}", flush=True)

euclidean = np.sqrt(np.square(obs["goal_pose"].cpu().numpy()[:, 0:2]).sum(axis=-1))
fps_writer = [imageio.get_writer(save_dir + "fps_%d.mp4" % i, fps=10) for i in range(scene_config.num_envs)]

trajectory_length = np.zeros((scene_config.num_envs), dtype=np.float32)
episode_control_steps = np.zeros((scene_config.num_envs), dtype=np.int32)
episode_zero_action_steps = np.zeros((scene_config.num_envs), dtype=np.int32)
episode_plan_steps = np.zeros((scene_config.num_envs), dtype=np.int32)
episode_contact_steps = np.zeros((scene_config.num_envs), dtype=np.int32)
episode_max_plan_length = np.zeros((scene_config.num_envs), dtype=np.float32)
episode_max_candidate_length = np.zeros((scene_config.num_envs), dtype=np.float32)
episode_max_command = np.zeros((scene_config.num_envs), dtype=np.float32)
episode_emergency_control_steps = np.zeros((scene_config.num_envs), dtype=np.int32)
episode_rerank_steps = np.zeros((scene_config.num_envs), dtype=np.int32)
episode_rerank_switch_steps = np.zeros((scene_config.num_envs), dtype=np.int32)
episode_rerank_emergency_flag_steps = np.zeros((scene_config.num_envs), dtype=np.int32)
episode_selected_collision_sum = np.zeros((scene_config.num_envs), dtype=np.float32)
episode_selected_collision_max = np.zeros((scene_config.num_envs), dtype=np.float32)
episode_selected_unknown_sum = np.zeros((scene_config.num_envs), dtype=np.float32)
episode_safe_candidate_sum = np.zeros((scene_config.num_envs), dtype=np.float32)
episode_safe_candidate_min = np.full((scene_config.num_envs), 1.0e9, dtype=np.float32)
episode_candidate_collision_min_sum = np.zeros((scene_config.num_envs), dtype=np.float32)
episode_candidate_collision_min_global = np.full((scene_config.num_envs), 1.0e9, dtype=np.float32)
episode_candidate_collision_mean_sum = np.zeros((scene_config.num_envs), dtype=np.float32)
episode_candidate_collision_std_sum = np.zeros((scene_config.num_envs), dtype=np.float32)
episode_critic_collision_sum = np.zeros((scene_config.num_envs), dtype=np.float32)
episode_critic_collision_max = np.zeros((scene_config.num_envs), dtype=np.float32)
episode_critic_unknown_sum = np.zeros((scene_config.num_envs), dtype=np.float32)
episode_critic_unsafe_steps = np.zeros((scene_config.num_envs), dtype=np.int32)
episode_safe_candidate_ratio_sum = np.zeros((scene_config.num_envs), dtype=np.float32)
episode_safe_candidate_ratio_min = np.full((scene_config.num_envs), 1.0e9, dtype=np.float32)
episode_no_safe_candidate_steps = np.zeros((scene_config.num_envs), dtype=np.int32)
episode_candidate_lateral_diversity_sum = np.zeros((scene_config.num_envs), dtype=np.float32)
episode_candidate_lateral_diversity_min = np.full((scene_config.num_envs), 1.0e9, dtype=np.float32)
episode_candidate_heading_diversity_sum = np.zeros((scene_config.num_envs), dtype=np.float32)
episode_candidate_heading_diversity_min = np.full((scene_config.num_envs), 1.0e9, dtype=np.float32)
episode_candidate_endpoint_spread_sum = np.zeros((scene_config.num_envs), dtype=np.float32)
episode_candidate_endpoint_spread_min = np.full((scene_config.num_envs), 1.0e9, dtype=np.float32)
episode_low_lateral_diversity_steps = np.zeros((scene_config.num_envs), dtype=np.int32)
episode_low_heading_diversity_steps = np.zeros((scene_config.num_envs), dtype=np.int32)
episode_candidate_collapse_steps = np.zeros((scene_config.num_envs), dtype=np.int32)
emergency_control_countdowns = np.zeros((scene_config.num_envs), dtype=np.int32)


def reset_episode_counters(env_index):
    trajectory_length[env_index] = 0.0
    episode_control_steps[env_index] = 0
    episode_zero_action_steps[env_index] = 0
    episode_plan_steps[env_index] = 0
    episode_contact_steps[env_index] = 0
    episode_max_plan_length[env_index] = 0.0
    episode_max_candidate_length[env_index] = 0.0
    episode_max_command[env_index] = 0.0
    episode_emergency_control_steps[env_index] = 0
    episode_rerank_steps[env_index] = 0
    episode_rerank_switch_steps[env_index] = 0
    episode_rerank_emergency_flag_steps[env_index] = 0
    episode_selected_collision_sum[env_index] = 0.0
    episode_selected_collision_max[env_index] = 0.0
    episode_selected_unknown_sum[env_index] = 0.0
    episode_safe_candidate_sum[env_index] = 0.0
    episode_safe_candidate_min[env_index] = 1.0e9
    episode_candidate_collision_min_sum[env_index] = 0.0
    episode_candidate_collision_min_global[env_index] = 1.0e9
    episode_candidate_collision_mean_sum[env_index] = 0.0
    episode_candidate_collision_std_sum[env_index] = 0.0
    episode_critic_collision_sum[env_index] = 0.0
    episode_critic_collision_max[env_index] = 0.0
    episode_critic_unknown_sum[env_index] = 0.0
    episode_critic_unsafe_steps[env_index] = 0
    episode_safe_candidate_ratio_sum[env_index] = 0.0
    episode_safe_candidate_ratio_min[env_index] = 1.0e9
    episode_no_safe_candidate_steps[env_index] = 0
    episode_candidate_lateral_diversity_sum[env_index] = 0.0
    episode_candidate_lateral_diversity_min[env_index] = 1.0e9
    episode_candidate_heading_diversity_sum[env_index] = 0.0
    episode_candidate_heading_diversity_min[env_index] = 1.0e9
    episode_candidate_endpoint_spread_sum[env_index] = 0.0
    episode_candidate_endpoint_spread_min[env_index] = 1.0e9
    episode_low_lateral_diversity_steps[env_index] = 0
    episode_low_heading_diversity_steps[env_index] = 0
    episode_candidate_collapse_steps[env_index] = 0
    emergency_control_countdowns[env_index] = 0


try:
    while simulation_app.is_running():
        with torch.inference_mode():
            goals = obs["goal_pose"].cpu().numpy()[:, 0:2]
            images = obs["rgb"].cpu().numpy()[:, :, :, 0:3]
            depths = obs["depth"].cpu().numpy()[:, :, :]
            camera_pos = env.unwrapped.scene.sensors["camera_sensor"].data.pos_w.cpu().numpy()
            camera_rot_quat = env.unwrapped.scene.sensors["camera_sensor"].data.quat_w_world.cpu().numpy()
            camera_rot_quat = camera_rot_quat[:, [1, 2, 3, 0]]
            camera_rot = R.from_quat(camera_rot_quat).as_matrix()

            with input_lock:
                planning_input.current_goal = goals.copy()
                planning_input.current_image = images.copy()
                planning_input.current_depth = depths.copy()
                planning_input.camera_pos = camera_pos.copy()
                planning_input.camera_rot = camera_rot.copy()
                planning_input.input_seq += 1
                current_input_seq = int(planning_input.input_seq)

            robot_vel = env.unwrapped.scene.articulations["robot"].data.root_lin_vel_w[:, :2].norm(dim=1).cpu().numpy()
            robot_ang_vel = env.unwrapped.scene.articulations["robot"].data.root_ang_vel_w[:, 2].cpu().numpy()
            x0 = np.stack(
                [
                    camera_pos[:, 0],
                    camera_pos[:, 1],
                    np.arctan2(camera_rot[:, 1, 0], camera_rot[:, 0, 0]),
                    robot_vel,
                    robot_ang_vel,
                ],
                axis=-1,
            )

            current_trajectory = None
            current_all_trajectories = None
            current_all_values = None
            with output_lock:
                if planning_output.trajectory_points_world is not None:
                    current_trajectory = planning_output.trajectory_points_world.copy()
                    current_all_trajectories = planning_output.all_trajectories_world.copy()
                    current_all_values = planning_output.all_values_camera.copy()
                    current_rerank_selected = planning_output.rerank_selected_indices
                    current_rerank_critic = planning_output.rerank_critic_indices
                    current_rerank_collision = planning_output.rerank_collision_risks
                    current_rerank_unknown = planning_output.rerank_unknown_risks
                    current_rerank_switched = planning_output.rerank_switched_from_critic
                    current_rerank_safe_count = planning_output.rerank_safe_candidate_counts
                    current_rerank_emergency = planning_output.rerank_emergency_flags
                    current_rerank_near_fraction = planning_output.rerank_emergency_near_fractions
                    current_rerank_min_depth = planning_output.rerank_emergency_min_depths
                    current_candidate_collision_min = planning_output.rerank_candidate_collision_min
                    current_candidate_collision_mean = planning_output.rerank_candidate_collision_mean
                    current_candidate_collision_std = planning_output.rerank_candidate_collision_std
                    current_critic_collision = planning_output.rerank_critic_collision
                    current_critic_unknown = planning_output.rerank_critic_unknown
                    current_safe_candidate_ratio = planning_output.rerank_safe_candidate_ratios
                    current_candidate_lateral_diversity = planning_output.rerank_candidate_lateral_diversity
                    current_candidate_heading_diversity = planning_output.rerank_candidate_heading_diversity
                    current_candidate_endpoint_spread = planning_output.rerank_candidate_endpoint_spread
                    current_source_input_seq = int(planning_output.source_input_seq)
                else:
                    current_rerank_selected = None
                    current_rerank_critic = None
                    current_rerank_collision = None
                    current_rerank_unknown = None
                    current_rerank_switched = None
                    current_rerank_safe_count = None
                    current_rerank_emergency = None
                    current_rerank_near_fraction = None
                    current_rerank_min_depth = None
                    current_candidate_collision_min = None
                    current_candidate_collision_mean = None
                    current_candidate_collision_std = None
                    current_critic_collision = None
                    current_critic_unknown = None
                    current_safe_candidate_ratio = None
                    current_candidate_lateral_diversity = None
                    current_candidate_heading_diversity = None
                    current_candidate_endpoint_spread = None
                    current_source_input_seq = -1

            if (
                current_trajectory is not None
                and not args_cli.disable_planner_wait
                and current_source_input_seq < current_input_seq
            ):
                wait_start = time.time()
                while time.time() - wait_start < args_cli.planner_wait_timeout:
                    with output_lock:
                        if (
                            planning_output.trajectory_points_world is not None
                            and planning_output.source_input_seq >= current_input_seq
                        ):
                            current_trajectory = planning_output.trajectory_points_world.copy()
                            current_all_trajectories = planning_output.all_trajectories_world.copy()
                            current_all_values = planning_output.all_values_camera.copy()
                            current_rerank_selected = planning_output.rerank_selected_indices
                            current_rerank_critic = planning_output.rerank_critic_indices
                            current_rerank_collision = planning_output.rerank_collision_risks
                            current_rerank_unknown = planning_output.rerank_unknown_risks
                            current_rerank_switched = planning_output.rerank_switched_from_critic
                            current_rerank_safe_count = planning_output.rerank_safe_candidate_counts
                            current_rerank_emergency = planning_output.rerank_emergency_flags
                            current_rerank_near_fraction = planning_output.rerank_emergency_near_fractions
                            current_rerank_min_depth = planning_output.rerank_emergency_min_depths
                            current_candidate_collision_min = planning_output.rerank_candidate_collision_min
                            current_candidate_collision_mean = planning_output.rerank_candidate_collision_mean
                            current_candidate_collision_std = planning_output.rerank_candidate_collision_std
                            current_critic_collision = planning_output.rerank_critic_collision
                            current_critic_unknown = planning_output.rerank_critic_unknown
                            current_safe_candidate_ratio = planning_output.rerank_safe_candidate_ratios
                            current_candidate_lateral_diversity = planning_output.rerank_candidate_lateral_diversity
                            current_candidate_heading_diversity = planning_output.rerank_candidate_heading_diversity
                            current_candidate_endpoint_spread = planning_output.rerank_candidate_endpoint_spread
                            break
                    time.sleep(0.02)

            if current_trajectory is not None:
                action_list = []
                for env_index in range(args_cli.num_envs):
                    vis_image = vis_manager[env_index].visualize_trajectory(
                        images[env_index],
                        depths[env_index][:, :, None],
                        camera_intrinsic.cpu().numpy(),
                        current_trajectory[env_index],
                        robot_pose=x0[env_index],
                        all_trajectories_points=current_all_trajectories[env_index],
                        all_trajectories_values=current_all_values[env_index],
                    )
                    if mpc is None:
                        continue

                    opt_u_controls, opt_x_states = mpc.solve(x0[env_index, :3])
                    v, w = opt_u_controls[1, 0], opt_u_controls[1, 1]
                    emergency_control_active = False
                    if args_cli.emergency_control and current_rerank_emergency is not None:
                        emergency_flag = bool(current_rerank_emergency[env_index])
                        near_fraction = (
                            current_rerank_near_fraction[env_index]
                            if current_rerank_near_fraction is not None
                            else 0.0
                        )
                        min_depth = (
                            current_rerank_min_depth[env_index]
                            if current_rerank_min_depth is not None
                            else np.inf
                        )
                        if (
                            emergency_flag
                            and near_fraction >= args_cli.emergency_control_near_fraction
                            and min_depth <= args_cli.emergency_control_min_depth
                        ):
                            emergency_control_countdowns[env_index] = max(
                                emergency_control_countdowns[env_index],
                                max(int(args_cli.emergency_control_hold_steps), 0),
                            )
                        if emergency_control_countdowns[env_index] > 0:
                            turn_direction = emergency_turn_direction(
                                depths[env_index],
                                goals[env_index][1],
                                near_threshold=args_cli.rerank_emergency_near_threshold,
                            )
                            turn_sign = 1.0 if args_cli.emergency_control_turn_sign >= 0 else -1.0
                            v = args_cli.emergency_control_linear
                            w = abs(args_cli.emergency_control_angular) * turn_direction * turn_sign
                            emergency_control_countdowns[env_index] -= 1
                            episode_emergency_control_steps[env_index] += 1
                            emergency_control_active = True

                    action = torch.tensor([v, w], device="cuda:0")
                    action_cpu = action.cpu().numpy()
                    joint_velocities = controller.forward(action_cpu).joint_velocities
                    action_list.append(joint_velocities)
                    episode_control_steps[env_index] += 1
                    episode_max_command[env_index] = max(
                        episode_max_command[env_index],
                        float(abs(v) + abs(w)),
                    )
                    episode_plan_steps[env_index] += 1
                    episode_max_plan_length[env_index] = max(
                        episode_max_plan_length[env_index],
                        path_length(current_trajectory[env_index]),
                    )
                    if current_all_trajectories is not None:
                        candidate_lengths = [
                            path_length(candidate)
                            for candidate in current_all_trajectories[env_index]
                        ]
                        episode_max_candidate_length[env_index] = max(
                            episode_max_candidate_length[env_index],
                            max(candidate_lengths) if candidate_lengths else 0.0,
                        )

                    if current_rerank_selected is not None:
                        episode_rerank_steps[env_index] += 1
                        selected_idx = int(current_rerank_selected[env_index])
                        if current_rerank_switched is not None and bool(current_rerank_switched[env_index]):
                            episode_rerank_switch_steps[env_index] += 1
                        if current_rerank_emergency is not None and bool(current_rerank_emergency[env_index]):
                            episode_rerank_emergency_flag_steps[env_index] += 1
                        if current_rerank_collision is not None and selected_idx >= 0:
                            selected_collision = float(current_rerank_collision[env_index, selected_idx])
                            episode_selected_collision_sum[env_index] += selected_collision
                            episode_selected_collision_max[env_index] = max(
                                episode_selected_collision_max[env_index],
                                selected_collision,
                            )
                        if current_rerank_unknown is not None and selected_idx >= 0:
                            episode_selected_unknown_sum[env_index] += float(
                                current_rerank_unknown[env_index, selected_idx]
                            )
                        if current_rerank_safe_count is not None:
                            safe_count = float(current_rerank_safe_count[env_index])
                            episode_safe_candidate_sum[env_index] += safe_count
                            episode_safe_candidate_min[env_index] = min(
                                episode_safe_candidate_min[env_index],
                                safe_count,
                            )
                        if current_candidate_collision_min is not None:
                            value = float(current_candidate_collision_min[env_index])
                            episode_candidate_collision_min_sum[env_index] += value
                            episode_candidate_collision_min_global[env_index] = min(
                                episode_candidate_collision_min_global[env_index],
                                value,
                            )
                        if current_candidate_collision_mean is not None:
                            episode_candidate_collision_mean_sum[env_index] += float(
                                current_candidate_collision_mean[env_index]
                            )
                        if current_candidate_collision_std is not None:
                            episode_candidate_collision_std_sum[env_index] += float(
                                current_candidate_collision_std[env_index]
                            )
                        if current_critic_collision is not None:
                            critic_collision = float(current_critic_collision[env_index])
                            episode_critic_collision_sum[env_index] += critic_collision
                            episode_critic_collision_max[env_index] = max(
                                episode_critic_collision_max[env_index],
                                critic_collision,
                            )
                            if critic_collision > args_cli.rerank_safety_collision_threshold:
                                episode_critic_unsafe_steps[env_index] += 1
                        if current_critic_unknown is not None:
                            episode_critic_unknown_sum[env_index] += float(
                                current_critic_unknown[env_index]
                            )
                        if current_safe_candidate_ratio is not None:
                            value = float(current_safe_candidate_ratio[env_index])
                            episode_safe_candidate_ratio_sum[env_index] += value
                            episode_safe_candidate_ratio_min[env_index] = min(
                                episode_safe_candidate_ratio_min[env_index],
                                value,
                            )
                            if value <= 0.0:
                                episode_no_safe_candidate_steps[env_index] += 1
                        if current_candidate_lateral_diversity is not None:
                            value = float(current_candidate_lateral_diversity[env_index])
                            episode_candidate_lateral_diversity_sum[env_index] += value
                            episode_candidate_lateral_diversity_min[env_index] = min(
                                episode_candidate_lateral_diversity_min[env_index],
                                value,
                            )
                            if value < 0.05:
                                episode_low_lateral_diversity_steps[env_index] += 1
                        if current_candidate_heading_diversity is not None:
                            value = float(current_candidate_heading_diversity[env_index])
                            episode_candidate_heading_diversity_sum[env_index] += value
                            episode_candidate_heading_diversity_min[env_index] = min(
                                episode_candidate_heading_diversity_min[env_index],
                                value,
                            )
                            if value < 0.05:
                                episode_low_heading_diversity_steps[env_index] += 1
                        if current_candidate_endpoint_spread is not None:
                            value = float(current_candidate_endpoint_spread[env_index])
                            episode_candidate_endpoint_spread_sum[env_index] += value
                            episode_candidate_endpoint_spread_min[env_index] = min(
                                episode_candidate_endpoint_spread_min[env_index],
                                value,
                            )
                            if value < 0.05:
                                episode_candidate_collapse_steps[env_index] += 1

                    try:
                        vis_image = draw_box_with_text(vis_image, 0, 0, 430, 50, "desired lin.:%.2f ang.:%.2f" % (v, w))
                        vis_image = draw_box_with_text(
                            vis_image,
                            0,
                            50,
                            430,
                            50,
                            "actual lin.:%.2f ang.:%.2f" % (robot_vel[env_index], robot_ang_vel[env_index]),
                        )
                        if current_all_values is not None:
                            vis_image = draw_box_with_text(
                                vis_image,
                                0,
                                770,
                                430,
                                50,
                                "critic max:%.2f min:%.2f"
                                % (np.max(current_all_values[env_index]), np.min(current_all_values[env_index])),
                            )
                        if current_rerank_selected is not None and current_rerank_collision is not None:
                            selected_idx = int(current_rerank_selected[env_index])
                            selected_collision = (
                                current_rerank_collision[env_index, selected_idx]
                                if selected_idx >= 0
                                else 0.0
                            )
                            safe_count = (
                                current_rerank_safe_count[env_index]
                                if current_rerank_safe_count is not None
                                else -1
                            )
                            switched = (
                                current_rerank_switched[env_index]
                                if current_rerank_switched is not None
                                else False
                            )
                            vis_image = draw_box_with_text(
                                vis_image,
                                0,
                                720,
                                430,
                                50,
                                "rerank idx:%d coll:%.2f safe:%d sw:%d"
                                % (selected_idx, selected_collision, safe_count, int(switched)),
                            )
                        if current_rerank_emergency is not None:
                            emergency_flag = current_rerank_emergency[env_index]
                            near_fraction = (
                                current_rerank_near_fraction[env_index]
                                if current_rerank_near_fraction is not None
                                else 0.0
                            )
                            min_depth = (
                                current_rerank_min_depth[env_index]
                                if current_rerank_min_depth is not None
                                else 0.0
                            )
                            vis_image = draw_box_with_text(
                                vis_image,
                                430,
                                720,
                                430,
                                50,
                                "emg:%d near:%.2f minD:%.2f"
                                % (int(emergency_flag), near_fraction, min_depth),
                            )
                            vis_image = draw_box_with_text(
                                vis_image,
                                430,
                                770,
                                430,
                                50,
                                "emg_ctrl:%d hold:%d"
                                % (int(emergency_control_active), emergency_control_countdowns[env_index]),
                            )
                        vis_image = draw_box_with_text(
                            vis_image,
                            0,
                            820,
                            430,
                            50,
                            "point goal:(%.2f, %.2f)" % (goals[env_index][0], goals[env_index][1]),
                        )
                        cv2.imwrite("frame_test.png", cv2.cvtColor(vis_image, cv2.COLOR_RGB2BGR))
                        fps_writer[env_index].append_data(vis_image)
                    except Exception as exc:
                        print(f"Video/debug overlay error: {exc}", flush=True)

                if action_list:
                    action = torch.as_tensor(np.stack(action_list, axis=0), device="cuda:0")
                else:
                    action = torch.zeros((args_cli.num_envs, 2), device="cuda:0")
                obs, rewards, dones, truncated, infos = env.step(action)
                trajectory_length += (obs["policy"][:, 0] * env.unwrapped.step_dt).cpu().numpy()
            else:
                action = torch.zeros((args_cli.num_envs, 2), device="cuda:0")
                obs, rewards, dones, truncated, infos = env.step(action)
                episode_zero_action_steps += 1
                print("No trajectory available, using zero action", flush=True)

            try:
                contact_force = env.unwrapped.scene.sensors["contact_sensor"].data.net_forces_w
                contact_any = contact_force.norm(dim=-1).amax(dim=-1).cpu().numpy() > DINGO_THRESHOLD
                episode_contact_steps += contact_any.astype(np.int32)
            except Exception:
                pass

            for env_index in range(args_cli.num_envs):
                if bool(dones[env_index]) or bool(truncated[env_index]):
                    episode_num += 1
                    navigator_reset(env_id=env_index, port=args_cli.port)
                    reset_planning_output()
                    success_flag = (np.sqrt(np.square(goals[env_index]).sum()) < 1.5).astype(np.float32)
                    valid_episode = (
                        episode_control_steps[env_index] >= args_cli.valid_min_control_steps
                        and episode_max_plan_length[env_index] >= args_cli.valid_min_plan_length
                        and episode_max_command[env_index] > 1e-3
                    )
                    contact_steps = int(episode_contact_steps[env_index])
                    strict_success_flag = success_flag * float(contact_steps == 0)
                    rerank_steps = max(int(episode_rerank_steps[env_index]), 1)
                    safe_candidate_min = (
                        0.0
                        if episode_safe_candidate_min[env_index] > 1.0e8
                        else float(episode_safe_candidate_min[env_index])
                    )
                    candidate_collision_min_global = (
                        0.0
                        if episode_candidate_collision_min_global[env_index] > 1.0e8
                        else float(episode_candidate_collision_min_global[env_index])
                    )
                    safe_candidate_ratio_min = (
                        0.0
                        if episode_safe_candidate_ratio_min[env_index] > 1.0e8
                        else float(episode_safe_candidate_ratio_min[env_index])
                    )
                    candidate_lateral_diversity_min = (
                        0.0
                        if episode_candidate_lateral_diversity_min[env_index] > 1.0e8
                        else float(episode_candidate_lateral_diversity_min[env_index])
                    )
                    candidate_heading_diversity_min = (
                        0.0
                        if episode_candidate_heading_diversity_min[env_index] > 1.0e8
                        else float(episode_candidate_heading_diversity_min[env_index])
                    )
                    candidate_endpoint_spread_min = (
                        0.0
                        if episode_candidate_endpoint_spread_min[env_index] > 1.0e8
                        else float(episode_candidate_endpoint_spread_min[env_index])
                    )
                    fps_writer[env_index].close()
                    evaluation_metrics.append(
                        {
                            "success": success_flag,
                            "strict_success": strict_success_flag,
                            "spl": np.clip(euclidean[env_index] / trajectory_length[env_index], 0, 1) * success_flag,
                            "strict_spl": np.clip(euclidean[env_index] / trajectory_length[env_index], 0, 1)
                            * strict_success_flag,
                            "distance": euclidean[env_index],
                            "valid_episode": float(valid_episode),
                            "control_steps": int(episode_control_steps[env_index]),
                            "zero_action_steps": int(episode_zero_action_steps[env_index]),
                            "plan_steps": int(episode_plan_steps[env_index]),
                            "contact_steps": contact_steps,
                            "max_plan_length": float(episode_max_plan_length[env_index]),
                            "max_candidate_length": float(episode_max_candidate_length[env_index]),
                            "max_command": float(episode_max_command[env_index]),
                            "emergency_control_steps": int(episode_emergency_control_steps[env_index]),
                            "rerank_steps": int(episode_rerank_steps[env_index]),
                            "rerank_switch_steps": int(episode_rerank_switch_steps[env_index]),
                            "rerank_switch_rate": float(episode_rerank_switch_steps[env_index]) / rerank_steps,
                            "rerank_emergency_flag_steps": int(episode_rerank_emergency_flag_steps[env_index]),
                            "selected_collision_mean": float(episode_selected_collision_sum[env_index]) / rerank_steps,
                            "selected_collision_max": float(episode_selected_collision_max[env_index]),
                            "selected_unknown_mean": float(episode_selected_unknown_sum[env_index]) / rerank_steps,
                            "safe_candidate_mean": float(episode_safe_candidate_sum[env_index]) / rerank_steps,
                            "safe_candidate_min": safe_candidate_min,
                            "candidate_collision_min_mean": float(episode_candidate_collision_min_sum[env_index])
                            / rerank_steps,
                            "candidate_collision_min_global": candidate_collision_min_global,
                            "candidate_collision_mean_mean": float(episode_candidate_collision_mean_sum[env_index])
                            / rerank_steps,
                            "candidate_collision_std_mean": float(episode_candidate_collision_std_sum[env_index])
                            / rerank_steps,
                            "critic_collision_mean": float(episode_critic_collision_sum[env_index]) / rerank_steps,
                            "critic_collision_max": float(episode_critic_collision_max[env_index]),
                            "critic_unknown_mean": float(episode_critic_unknown_sum[env_index]) / rerank_steps,
                            "critic_unsafe_rate": float(episode_critic_unsafe_steps[env_index]) / rerank_steps,
                            "safe_candidate_ratio_mean": float(episode_safe_candidate_ratio_sum[env_index])
                            / rerank_steps,
                            "safe_candidate_ratio_min": safe_candidate_ratio_min,
                            "no_safe_candidate_rate": float(episode_no_safe_candidate_steps[env_index])
                            / rerank_steps,
                            "candidate_lateral_diversity_mean": float(
                                episode_candidate_lateral_diversity_sum[env_index]
                            )
                            / rerank_steps,
                            "candidate_lateral_diversity_min": candidate_lateral_diversity_min,
                            "candidate_heading_diversity_mean": float(
                                episode_candidate_heading_diversity_sum[env_index]
                            )
                            / rerank_steps,
                            "candidate_heading_diversity_min": candidate_heading_diversity_min,
                            "candidate_endpoint_spread_mean": float(
                                episode_candidate_endpoint_spread_sum[env_index]
                            )
                            / rerank_steps,
                            "candidate_endpoint_spread_min": candidate_endpoint_spread_min,
                            "low_lateral_diversity_rate": float(
                                episode_low_lateral_diversity_steps[env_index]
                            )
                            / rerank_steps,
                            "low_heading_diversity_rate": float(
                                episode_low_heading_diversity_steps[env_index]
                            )
                            / rerank_steps,
                            "candidate_collapse_rate": float(episode_candidate_collapse_steps[env_index])
                            / rerank_steps,
                        }
                    )
                    write_metrics(evaluation_metrics, save_dir + "metric.csv")
                    euclidean[env_index] = np.sqrt(
                        np.square(obs["goal_pose"].cpu().numpy()[:, 0:2]).sum(axis=-1)
                    )[env_index]
                    fps_writer[env_index] = imageio.get_writer(save_dir + "fps_%d.mp4" % episode_num, fps=10)
                    reset_episode_counters(env_index)

            if episode_num > args_cli.num_episodes:
                break
finally:
    stop_event.set()
    for writer in fps_writer:
        try:
            writer.close()
        except Exception:
            pass
    try:
        simulation_app.close()
    except Exception:
        pass
