"""Saves one RGB frame and one depth frame from the Isaac camera topics, and prints how far the arm joints moved between two joint_states samples.
python3 save_frame.py OUTDIR"""
import sys, os, time
import numpy as np
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image, JointState
from PIL import Image as PI
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
rclpy.init(); n = Node("save_frame"); got = {}
def rgb(m): got.setdefault("rgb", m)
def dep(m): got.setdefault("depth", m)
def js(m): got.setdefault("js0", dict(zip(m.name, m.position))); got["js"] = dict(zip(m.name, m.position))
n.create_subscription(Image, "camera/color/image_raw", rgb, 1); n.create_subscription(Image, "camera/depth/image_raw", dep, 1); n.create_subscription(JointState, "joint_states", js, 10)
t0 = time.time()
while time.time() - t0 < 30 and not all(k in got for k in ("rgb", "depth", "js")): rclpy.spin_once(n, timeout_sec=0.5)
if "rgb" in got:
    m = got["rgb"]; a = np.frombuffer(bytes(m.data), np.uint8).reshape(m.height, m.width, -1)[:, :, :3]; PI.fromarray(a).save(os.path.join(out, "rgb.png")); print("rgb", m.width, m.height, m.encoding)
if "depth" in got:
    m = got["depth"]; a = np.frombuffer(bytes(m.data), np.float32).reshape(m.height, m.width); print("depth", m.width, m.height, "min", float(np.nanmin(a)), "max", float(np.nanmax(a)))
    d = np.nan_to_num(a, posinf=0); d = (255 * (d - d.min()) / max(1e-6, d.max() - d.min())).astype(np.uint8); PI.fromarray(d).save(os.path.join(out, "depth.png"))
if "js" in got:
    moved = max(abs(got["js"][k] - got["js0"][k]) for k in got["js"]); print("joint_states ok, joints", len(got["js"]), "largest change since first sample", round(moved, 3))
rclpy.shutdown()
