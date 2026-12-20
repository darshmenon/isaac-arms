"""Franka in an Isaac Sim world that talks ROS 2 through Isaac's bridge: it publishes /clock, /joint_states, camera RGB, depth and camera_info, and obeys /joint_command.
Run with the Isaac Sim python, with ROS 2 settings from run_isaac_side.sh:   python franka_ros2_scene.py [--seconds 600] [--env ENV_USD_PATH_OR_URL]
The arm is moved by joint targets sent from outside (MoveIt through follow_traj_bridge.py). Isaac does not plan anything here."""
import argparse, os
p = argparse.ArgumentParser(); p.add_argument("--seconds", type=float, default=600.0); p.add_argument("--env", default=os.environ.get("RENDER_ENV", "")); p.add_argument("--franka", default=os.environ.get("FRANKA_USD", ""))
args, _ = p.parse_known_args()
from isaacsim import SimulationApp
app = SimulationApp({"headless": True, "create_new_stage": False, "width": 1280, "height": 720})
import numpy as np
import omni.graph.core as og, omni.usd
from isaacsim.core.utils import extensions
extensions.enable_extension("isaacsim.ros2.bridge")
app.update()
from pxr import UsdGeom, Gf
from isaacsim.core.api import World
from isaacsim.core.utils.stage import add_reference_to_stage
from isaacsim.core.utils.nucleus import get_assets_root_path
from isaacsim.core.utils.rotations import euler_angles_to_quat
from isaacsim.core.prims import SingleArticulation
from isaacsim.sensors.camera import Camera
world = World(stage_units_in_meters=1.0); world.scene.add_default_ground_plane(); stage = omni.usd.get_context().get_stage()
if args.env: add_reference_to_stage(usd_path=args.env, prim_path="/World/Env")
franka_usd = args.franka or (get_assets_root_path() + "/Isaac/Robots/Franka/franka.usd")
add_reference_to_stage(usd_path=franka_usd, prim_path="/World/panda")
cam = Camera(prim_path="/World/RosCam", resolution=(640, 480), position=np.array([1.5, -1.3, 1.0]))
import math; pitch = math.degrees(math.atan2(-(0.35 - 1.0), math.hypot(-1.5, 1.3))); yaw = math.degrees(math.atan2(1.3, -1.5))
cam.set_world_pose(position=np.array([1.5, -1.3, 1.0]), orientation=euler_angles_to_quat(np.array([0.0, pitch, yaw]), degrees=True)); cam.initialize(); cam.set_clipping_range(0.02, 100.0)
world.reset()
keys = og.Controller.Keys
og.Controller.edit({"graph_path": "/ActionGraph", "evaluator_name": "execution"}, {
    keys.CREATE_NODES: [("tick", "omni.graph.action.OnPlaybackTick"), ("ctx", "isaacsim.ros2.bridge.ROS2Context"), ("simtime", "isaacsim.core.nodes.IsaacReadSimulationTime"),
        ("clock", "isaacsim.ros2.bridge.ROS2PublishClock"), ("pubjs", "isaacsim.ros2.bridge.ROS2PublishJointState"), ("subjs", "isaacsim.ros2.bridge.ROS2SubscribeJointState"),
        ("artic", "isaacsim.core.nodes.IsaacArticulationController"), ("rp", "isaacsim.core.nodes.IsaacCreateRenderProduct"),
        ("rgb", "isaacsim.ros2.bridge.ROS2CameraHelper"), ("depth", "isaacsim.ros2.bridge.ROS2CameraHelper"), ("info", "isaacsim.ros2.bridge.ROS2CameraHelper")],
    keys.CONNECT: [("tick.outputs:tick", "clock.inputs:execIn"), ("tick.outputs:tick", "pubjs.inputs:execIn"), ("tick.outputs:tick", "subjs.inputs:execIn"), ("tick.outputs:tick", "artic.inputs:execIn"),
        ("tick.outputs:tick", "rp.inputs:execIn"), ("simtime.outputs:simulationTime", "clock.inputs:timeStamp"), ("simtime.outputs:simulationTime", "pubjs.inputs:timeStamp"),
        ("ctx.outputs:context", "clock.inputs:context"), ("ctx.outputs:context", "pubjs.inputs:context"), ("ctx.outputs:context", "subjs.inputs:context"),
        ("subjs.outputs:jointNames", "artic.inputs:jointNames"), ("subjs.outputs:positionCommand", "artic.inputs:positionCommand"),
        ("rp.outputs:execOut", "rgb.inputs:execIn"), ("rp.outputs:execOut", "depth.inputs:execIn"), ("rp.outputs:execOut", "info.inputs:execIn"),
        ("rp.outputs:renderProductPath", "rgb.inputs:renderProductPath"), ("rp.outputs:renderProductPath", "depth.inputs:renderProductPath"), ("rp.outputs:renderProductPath", "info.inputs:renderProductPath"),
        ("ctx.outputs:context", "rgb.inputs:context"), ("ctx.outputs:context", "depth.inputs:context"), ("ctx.outputs:context", "info.inputs:context")],
    keys.SET_VALUES: [("pubjs.inputs:targetPrim", "/World/panda"), ("pubjs.inputs:topicName", "joint_states"), ("subjs.inputs:topicName", "joint_command"), ("artic.inputs:targetPrim", "/World/panda"),
        ("rp.inputs:cameraPrim", "/World/RosCam"), ("rp.inputs:width", 640), ("rp.inputs:height", 480),
        ("rgb.inputs:type", "rgb"), ("rgb.inputs:topicName", "camera/color/image_raw"), ("rgb.inputs:frameId", "camera_color"),
        ("depth.inputs:type", "depth"), ("depth.inputs:topicName", "camera/depth/image_raw"), ("depth.inputs:frameId", "camera_color"),
        ("info.inputs:type", "camera_info"), ("info.inputs:topicName", "camera/color/camera_info"), ("info.inputs:frameId", "camera_color")]})
import time; t0 = time.time(); n = 0
while app.is_running() and time.time() - t0 < args.seconds:
    world.step(render=True); n += 1
    if n % 300 == 0: print("steps", n, flush=True)
print("done", n, "steps"); app.close()
