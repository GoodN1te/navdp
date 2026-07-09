#!/usr/bin/env python3
"""Test script with simple plane terrain to verify setup."""

import argparse
from omni.isaac.lab.app import AppLauncher

parser = argparse.ArgumentParser(description="Test simple plane setup")
parser.add_argument("--num_envs", type=int, default=1)
args_cli = parser.parse_args()

# Create AppLauncher in headless mode
app_launcher = AppLauncher(
    headless=True,
    enable_cameras=True
)
simulation_app = app_launcher.app

import torch
from omni.isaac.lab.envs import ManagerBasedRLEnv
from configs.robots import *
from configs.scenes import *
from configs.tasks import *

# Simple test scene with plane terrain
from omni.isaac.lab.utils import configclass
from omni.isaac.lab.terrains import TerrainImporterCfg

@configclass
class SimpleTestSceneCfg(PointNavSceneCfg):
    """Simple test scene with plane terrain."""
    terrain = TerrainImporterCfg(
        prim_path="/World/ground",
        terrain_type="plane",
    )

scene_config = SimpleTestSceneCfg()
scene_config.num_envs = args_cli.num_envs
scene_config.env_spacing = 0.0
scene_config.robot = DINGO_CFG
scene_config.camera_sensor = DINGO_CameraCfg
scene_config.contact_sensor = DINGO_ContactCfg
scene_config.goal = GOAL_CFG

env_config = DingoPointNavCfg()
env_config.scene = scene_config
env_config.events.reset_pose.params = {
    'init_point_path': None,
    'height_offset': 0.1,
    'robot_visible': False,
    'light_enabled': False
}

print("Creating environment...")
try:
    env = ManagerBasedRLEnv(env_config)
    print("✓ Environment created successfully!")

    print("Resetting environment...")
    obs, infos = env.reset()
    print("✓ Environment reset successfully!")

    print("Stepping environment...")
    action = torch.zeros((args_cli.num_envs, 2), device="cuda:0")
    obs, rewards, dones, truncated, infos = env.step(action)
    print("✓ Environment step successful!")

    print("\n=== ALL TESTS PASSED ===")
    print(f"Observation shape: {obs.shape}")
    print(f"Reward: {rewards}")

except Exception as e:
    print(f"\n✗ ERROR: {e}")
    import traceback
    traceback.print_exc()

simulation_app.close()
