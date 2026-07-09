import omni.isaac.lab.sim as sim_utils
from omni.isaac.lab.actuators import ImplicitActuatorCfg
from omni.isaac.lab.assets.articulation import ArticulationCfg
from omni.isaac.lab.utils.assets import ISAAC_NUCLEUS_DIR
from omni.isaac.lab.sensors import ContactSensorCfg, patterns, CameraCfg, RayCasterCfg, OffsetCfg
import os

# Use absolute path for robot USD to handle working directory changes
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(os.path.dirname(SCRIPT_DIR))
ROBOT_USD_PATH = os.path.join(PROJECT_ROOT, "assets/robots/dingo.usd")

DINGO_CFG = ArticulationCfg(
    prim_path = "{ENV_REGEX_NS}/Robot",
    spawn=sim_utils.UsdFileCfg(
        usd_path=ROBOT_USD_PATH,
        articulation_props=sim_utils.ArticulationRootPropertiesCfg(enabled_self_collisions=False),
        activate_contact_sensors=True,
        rigid_props=sim_utils.RigidBodyPropertiesCfg(
            disable_gravity=False,
            retain_accelerations=False,
            linear_damping=0.0,
            angular_damping=0.0,
            max_linear_velocity=1000.0,
            max_angular_velocity=1000.0,
            max_depenetration_velocity=1.0,
        ),
    ),
    actuators={
        "base": ImplicitActuatorCfg(
            joint_names_expr=["left_wheel_joint","right_wheel_joint"],
            velocity_limit=100.0,
            effort_limit=20.0,
            stiffness=0.0,
            damping=1.0,
        ),
    },
)
DINGO_BASE_LINK = 'base_link'
DINGO_WHEEL_JOINTS = ["left_wheel_joint","right_wheel_joint"]
DINGO_WHEEL_RADIUS = 0.0591
DINGO_WHEEL_BASE = 0.22616
DINGO_THRESHOLD = 15.0
DINGO_CAMERA_TRANS = [0.0,0.0,0.3]
DINGO_CAMERA_ROTS = [0.5, -0.5, 0.5, -0.5]
DINGO_IMAGEGOAL_TRANS = [5.0,0.0,0.3]
DINGO_IMAGEGOAL_ROTS = [0.5, -0.5, 0.5, -0.5]

DINGO_ContactCfg = ContactSensorCfg(prim_path="{ENV_REGEX_NS}/Robot/%s"%DINGO_BASE_LINK, 
                                    history_length=10, 
                                    track_air_time=True,
                                    update_period=0.02)

DINGO_CameraCfg = CameraCfg(
    prim_path="{ENV_REGEX_NS}/Robot/%s/front_cam"%DINGO_BASE_LINK,
    update_period=0.05,
    height=360,
    width=640,
    data_types=["rgb", "distance_to_image_plane"],
    spawn=sim_utils.PinholeCameraCfg(
        focal_length=1.4, focus_distance=0.205, horizontal_aperture=1.88, clipping_range=(0.01, 100.0)
    ),
    offset=CameraCfg.OffsetCfg(pos=DINGO_CAMERA_TRANS, rot=DINGO_CAMERA_ROTS, convention="ros"),
)

DINGO_ImageGoal_CameraCfg = CameraCfg(
    prim_path="{ENV_REGEX_NS}/goal_cam",
    update_period=0.05,
    height=360,
    width=640,
    data_types=["rgb"],
    spawn=sim_utils.PinholeCameraCfg(
        focal_length=1.4, focus_distance=0.205, horizontal_aperture=1.88, clipping_range=(0.01, 100.0)
    ),
    offset=CameraCfg.OffsetCfg(pos=DINGO_IMAGEGOAL_TRANS, rot=DINGO_IMAGEGOAL_ROTS, convention="ros"),
)

DINGO_MetricCameraCfg = CameraCfg(
    prim_path="{ENV_REGEX_NS}/Robot/%s/narritor_cam"%DINGO_BASE_LINK,
    update_period=0.05,
    height=90,
    width=160,
    data_types=["rgb", "distance_to_image_plane"],
    spawn=sim_utils.PinholeCameraCfg(
        focal_length=1.4, focus_distance=0.205, horizontal_aperture=1.88, clipping_range=(0.01, 100.0)
    ),
    offset=CameraCfg.OffsetCfg(pos=[0.0,0.0,1.0], rot=DINGO_CAMERA_ROTS, convention="ros"),
)

# 前高相机配置（基于用户自定义配置）
# 位置: /home/hello/data_generation/NavDP/custom/config/robot_profiles.json
# 按照camera_transform_matrices.md的Z-Y-X顺序（yaw-pitch-roll）转换
# roll_offset=-89.54°, pitch_offset=1.15°, yaw_offset=-88.25°
# → Quaternion [qx, qy, qz, qw] in ROS convention
# 修正：在原始高度上增加0.15m，使相机离地高度达到61.65cm (base_link 10cm + 相机51.65cm)
DINGO_FRONT_HIGH_CAMERA_TRANS = [0.151351, 0.0, 0.516532]
DINGO_FRONT_HIGH_CAMERA_ROTS = [-0.500550, 0.495415, -0.489180, 0.514506]

DINGO_FrontHigh_CameraCfg = CameraCfg(
    prim_path="{ENV_REGEX_NS}/Robot/%s/front_high_cam"%DINGO_BASE_LINK,
    update_period=0.05,
    height=1024,                # 降低分辨率以保持实时性（而非1920×1536）
    width=1280,
    data_types=["rgb", "distance_to_image_plane"],
    spawn=sim_utils.PinholeCameraCfg(
        focal_length=6.7,              # 从用户配置
        focus_distance=0.205,
        horizontal_aperture=6.7,      # 假设等于焦距
        clipping_range=(0.01, 100.0)
    ),
    offset=CameraCfg.OffsetCfg(
        pos=DINGO_FRONT_HIGH_CAMERA_TRANS,  # [0.151351, 0.0, 0.366532]
        rot=DINGO_FRONT_HIGH_CAMERA_ROTS,  # [0.0, 0.0, 0.130526, 0.991445]
        convention="ros"
    ),
)