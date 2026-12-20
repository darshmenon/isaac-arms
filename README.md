# isaac-arms

### UR10 and Franka arms in Isaac Sim 4.5 and Isaac Lab 2.1 · scripted scenes and short trained tasks · one laptop

Scripted UR10 scenes (pick and place, colour pick, conveyor, dual-arm, stacking, mobile base) and Isaac Lab arm tasks (UR10 reach, Franka lift cube, Franka open drawer, Shadow hand), with every result stated with its limits. Split out of [isaac-sim-robots](https://github.com/darshmenon/isaac-sim-robots), which keeps the full history and setup notes.

<p align="center"><img src="docs/ur10_pick_by_color.gif" alt="UR10 picks four coloured cubes and places each in its slot" width="60%"/></p>

<details>
<summary><b>Contents</b></summary>

- [1. Status](#1-status)
- [2. Install](#2-install)
- [3. Run a scene](#3-run-a-scene)
- [4. Results, read honestly](#4-results-read-honestly)
- [5. Limits and not done yet](#5-limits-and-not-done-yet)
- [6. Related repos](#6-related-repos)

</details>

---

## 1. Status

| Part | State |
|---|---|
| UR10 pick and place, colour pick | Works (scripted, suction). One run each. |
| Conveyor, dual-arm, stacking, mobile base scenes | Written and framing checked, no finished results yet. |
| UR10 reach, Franka lift, Franka drawer | Trained for a few hundred iterations, short evaluation only. |
| Parallel-jaw gripper on the UR10 | Not working. |
| Realistic rooms (`HERO_LOOK`) | `room` checked on two scenes; `warehouse` and `office` not checked. |

### How it fits together

![isaac-arms architecture](docs/architecture.svg)

## 2. Install

Works on Ubuntu 22.04 with an NVIDIA GPU and a recent driver.

```bash
python3 -m venv env && . env/bin/activate
pip install "isaacsim[all,extscache]==4.5.0" --extra-index-url https://pypi.nvidia.com
pip install torch==2.5.1 torchvision==0.20.1 --index-url https://download.pytorch.org/whl/cu118   # Isaac Lab 2.1 wants torch 2.5.1
pip install "setuptools<70" wheel toml "numpy==1.26.4"; pip install --no-build-isolation flatdict==4.0.1
git clone --branch v2.1.0 https://github.com/isaac-sim/IsaacLab.git && ./IsaacLab/isaaclab.sh --install rsl_rl
```

One Isaac job needs about 7 GB of RAM, and the first camera run compiles shaders for several minutes. Run jobs one at a time, capped:
`systemd-run --user -p MemoryMax=6500M -p RuntimeMaxSec=3600 <command>`

## 3. Run a scene

All scripts run from `scripts/` with the Isaac Sim python, one at a time. Output (MP4 and GIF) goes to `--out`.

| Scene | Command |
|---|---|
| UR10 pick and place | `python scripts/ur10_pick_place.py --out out` |
| UR10 colour pick | `python scripts/ur10_pick_by_color.py --out out` (camera: `--cam x,y,z,pitch,yaw`, `--focal`) |
| UR10 conveyor sort | `python scripts/ur10_conveyor_sort.py --out out` |
| UR10 dual-arm sort | `python scripts/ur10_dual_arm_sort.py --out out` |
| UR10 stack cubes | `python scripts/ur10_stack_cubes.py --out out` |
| UR10 mobile pick | `python scripts/ur10_mobile_pick.py --out out` |

`HERO_LOOK=room` (or `1`, `dark`, `outdoor`, `warehouse`, `office`) changes the look through `scripts/hero_look.py`, for example `HERO_LOOK=room python scripts/ur10_stack_cubes.py --out out`. The rooms load from NVIDIA's Isaac asset server at run time.

To evaluate a trained arm policy, copy `scripts/eval_policy.py` into `IsaacLab/scripts/reinforcement_learning/rsl_rl/` and run it with `--task <Play task> --num_envs 256`.

## 4. Results, read honestly

### 4.1 Scripted scenes

| Demo | Scripted or trained | Evaluated? |
|---|---|---|
| UR10 pick and place, UR10 colour pick | Scripted (`PickPlaceController`, suction) | End position error only, one run |
| ANYmal-D, Go2, Spot, H1, G1, Cassie, Go2 rough | Trained, PPO | Training-log numbers only |
| UR10 reach, Franka lift cube, Franka open drawer | Trained, PPO | Short evaluation (section 3 table below) |
| Shadow hand repose | Trained, PPO | No |


**Scripted arm demos: no learning.** They use Isaac's built-in `PickPlaceController` and a suction gripper. The controller does the work.

| Robot | What | Result (one run, fixed cube positions, no randomisation) |
|---|---|---|
| UR10 | Suction pick and place of one cube (`scripts/ur10_pick_place.py`) | Cube ends within 1 mm of the target |
| UR10 | Four coloured cubes, one after another, each to its own slot (`scripts/ur10_pick_by_color.py`) | All four placed, 0.000 m error at the end of each pick |

**Newer scripted scenes (ideas from my UR3 pick-and-place and rosnav projects): framing checked, no results yet.** `ur10_conveyor_sort.py`, `ur10_dual_arm_sort.py`, `ur10_mobile_pick.py`, `ur10_stack_cubes.py`, `jetbot_planned_nav.py` and `jetbot_fleet_nav.py` are all scripted: the belt, the base motion and the planner are hand-written, not learned, and the navigation planner is a simple A* script, not Nav2. Their first full runs were unusable: the views pointed at empty floor, and in the dual-arm scene both arms sat on top of each other. The views are now aimed from the target position (`scripts/camera_rig.py`) and the arms are placed correctly. Only short runs of 300 to 600 steps have been checked by eye since. The mobile base has visual wheels that roll as it moves, but the base is moved directly, not driven by them. None of these has a finished run or a result number here yet.

#### UR10 in an Isaac RTX room

<p align="center"><img src="docs/ur10_stack_room.gif" alt="UR10 with a suction gripper picking coloured cubes on a table in an Isaac Sim room" width="60%"/></p>

Real Isaac RTX render in NVIDIA's Simple Room (Isaac Sim 4.5 assets, credit NVIDIA). The motion is scripted, with no learning. The run timed out, so the clip is partial: it ends while the arm is still working on the cubes and the stack is not finished.

<p align="center"><img src="docs/franka_table_orbit.gif" alt="A slow camera orbit around a Franka arm standing on a table with coloured blocks in an Isaac Sim room" width="60%"/></p>

Franka on a plain box table with coloured blocks, in the same Isaac RTX room (NVIDIA assets, credit NVIDIA). The arm is posed and does not move: only the camera circles it, so this is a picture of the robot and scene, not a task.

### 4.2 Trained arms

Isaac Lab stock tasks, rsl_rl PPO, 1024 training environments, one seed. Evaluation: the `Play` version of each task, 256 environments, 1500 steps (`scripts/eval_policy.py`), reading metrics only on steps where an episode ended.

| Task | Training iterations | What the evaluation shows |
|---|---|---|
| UR10 reach (`Isaac-Reach-UR10-v0`) | 200 | End-effector position error **4.2 cm**, orientation error 0.17 rad. All 256 environments ran to the time limit, none failed early. |
| Franka lift cube (`Isaac-Lift-Cube-Franka-v0`) | 300 | The cube is lifted (lifting reward 4.27) but ends **0.50 m** from its goal on average, so goal tracking is weak. About a quarter of episode ends are drops (0.61 drop terminations against 1.77 time-outs per reset step). |
| Franka open drawer (`Isaac-Open-Drawer-Franka-v0`) | 300 | **No success rate available**: the task only logs reward terms. The handle approach term is 3.96 and the open-drawer bonus 5.61, which are reward units, not a fraction of drawers opened. |

<p align="center"><img src="docs/franka_lift_close.gif" alt="Franka lift cube policy, camera following the hand" width="60%"/></p>

Franka lift cube (`Isaac-Lift-Cube-Franka-Play-v0`, checkpoint `model_299`), close view that follows the hand. The camera swings near the end and the clip may include an environment reset.

These runs are short (the stock tasks are normally trained much longer), so read them as a floor. The reward values are per-episode sums from Isaac Lab, not probabilities.

<p align="center"><img src="docs/training_curves.png" alt="Mean training reward per iteration for each run" width="760"></p>

Training curves (`scripts/plot_training_curves.py`). Cassie, Go2 rough and Franka lift cube are still rising at the last iteration, so they are undertrained; UR10 reach falls in its last few iterations. Mean reward averages finished episodes only, so any run reads low for its first ~40 iterations. That is the likely reason the resumed Spot leg starts near 0 although it loaded the iteration-150 checkpoint (not verified).

### 4.3 MuJoCo scenes (not Isaac)

Two short MuJoCo clips, rendered on the CPU. They show the arms in a different simulator and are here for comparison.

<p align="center"><img src="docs/mujoco_ur3_pick_place.gif" alt="UR3 with a Robotiq gripper picks a red cube and places it on a green mark in MuJoCo" width="48%"/> <img src="docs/mujoco_tidybot_pick_place.gif" alt="TidyBot with a Kinova Gen3 arm picks a cube from a table in MuJoCo" width="48%"/></p>

- UR3 with a Robotiq 2F-85: a trained policy picks the cube and places it on the green mark (one episode, success in 406 steps).
- TidyBot (Kinova Gen3 on a mobile base): a scripted pick and place with inverse kinematics, no learned policy. The cube ends within a few millimetres of the target.
- Models come from MuJoCo Menagerie and the UR3 repo; textures are CC0 from Poly Haven. The Kinova Gen3 and Robotiq files keep their original licences.

### 4.4 MoveIt 2 with the Franka in Isaac (written, not run yet)

`scripts/moveit_isaac_bridge/` has the code to plan with MoveIt 2 and have the Franka in Isaac Sim follow the plan through Isaac's ROS 2 bridge: `franka_ros2_scene.py` (clock, joint states, joint commands, RGB-D images), `follow_traj_bridge.py` (joint trajectory and gripper action servers that turn into joint commands), `move_group_exec.launch.py`, `run_motion.py` and `run_isaac_side.sh`. **None of it has run against Isaac yet.** The MoveIt planning itself ran on its own (`scripts/moveit_panda/`).

## 5. Limits and not done yet

- **Arm tasks:** UR10 reach, Franka lift and Franka drawer now have a short evaluation (see section 3); the drawer has no success measure, and the Shadow hand is still recorded but not evaluated. No arm task has a real success rate.
- **ROS 2 link through Isaac's bridge** (MoveIt for the UR10, Nav2 for the quadruped): the extension is installed, but nothing is connected or tested. Nav2 has been run against MuJoCo instead (section 3.6). MoveIt planning has run on its own, but not connected to Isaac (section 4.4).
- **A parallel-jaw gripper (Robotiq 2F-140 or 2F-85) on the UR10 is not working.** The suction gripper in the UR10 demos attaches a joint when the cup is near the cube, so it is not a physical grasp. A first attempt to bolt the 2F-140 to the UR10e wrist with a fixed joint gave PhysX errors and an unusable render; the likely cause is that the joint targeted the wrong body. My UR3 project also never got a Robotiq to hold a cube reliably in Gazebo. Unverified.

## 6. Related repos

- [isaac-sim-robots](https://github.com/darshmenon/isaac-sim-robots): the original repo, with everything in one place.
- [isaacsim-ur-rl](https://github.com/darshmenon/isaacsim-ur-rl): UR10 reaching with SAC and force-aware manipulation.
- [UR3_ROS2_PICK_AND_PLACE](https://github.com/darshmenon/UR3_ROS2_PICK_AND_PLACE): the UR3 stack the scenes borrow ideas from.
- [isaac-legged](https://github.com/darshmenon/isaac-legged), [isaac-navigation](https://github.com/darshmenon/isaac-navigation).

Code is MIT licensed (`LICENSE`). The Isaac rooms and robot models load from NVIDIA's asset server under NVIDIA's own asset licence and are not copied here.
