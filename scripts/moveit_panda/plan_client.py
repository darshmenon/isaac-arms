"""Asks MoveIt (OMPL) for joint-space plans of the Panda between a few poses and writes them to plans.json.
Run after move_group.launch.py is up:  python3 plan_client.py"""
import json, sys, time
import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from moveit_msgs.action import MoveGroup
from moveit_msgs.msg import Constraints, JointConstraint, MotionPlanRequest, PlanningOptions
J = [f"panda_joint{i}" for i in range(1, 8)]
POSES = {"home": [0.0, -0.785, 0.0, -2.356, 0.0, 1.571, 0.785], "left": [1.0, -0.4, 0.2, -1.9, 0.1, 1.9, 0.3],
         "right": [-0.9, 0.2, -0.3, -1.5, -0.2, 1.6, 1.2], "low": [0.3, 0.6, 0.0, -1.6, 0.0, 2.2, 0.785]}
rclpy.init(); n = Node("plan_client"); ac = ActionClient(n, MoveGroup, "move_action")
if not ac.wait_for_server(timeout_sec=30): print("move_group not available"); sys.exit(1)
out = []; names = list(POSES); cur = POSES["home"]
for goal_name in names[1:] + ["home"]:
    req = MotionPlanRequest(); req.group_name = "panda_arm"; req.num_planning_attempts = 5; req.allowed_planning_time = 5.0
    req.max_velocity_scaling_factor = 0.5; req.max_acceleration_scaling_factor = 0.5; req.planner_id = "RRTConnectkConfigDefault"
    req.start_state.joint_state.name = J; req.start_state.joint_state.position = cur
    c = Constraints(); c.joint_constraints = [JointConstraint(joint_name=j, position=p, tolerance_above=0.001, tolerance_below=0.001, weight=1.0) for j, p in zip(J, POSES[goal_name])]
    req.goal_constraints = [c]; g = MoveGroup.Goal(); g.request = req; g.planning_options = PlanningOptions(); g.planning_options.plan_only = True
    f = ac.send_goal_async(g); rclpy.spin_until_future_complete(n, f); h = f.result(); r = h.get_result_async(); rclpy.spin_until_future_complete(n, r); res = r.result().result
    ok = res.error_code.val == 1; jt = res.planned_trajectory.joint_trajectory
    print(goal_name, "success" if ok else f"failed code {res.error_code.val}", "points", len(jt.points), flush=True)
    if ok: out.append({"to": goal_name, "joints": list(jt.joint_names), "t": [p.time_from_start.sec + p.time_from_start.nanosec * 1e-9 for p in jt.points], "q": [list(p.positions) for p in jt.points]}); cur = POSES[goal_name]
json.dump(out, open("plans.json", "w")); print("segments planned", len(out), "of", len(names)); rclpy.shutdown()
