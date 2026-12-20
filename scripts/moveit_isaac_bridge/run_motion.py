"""Plans with MoveIt and executes through the bridge: home -> left -> right -> low -> home (joint goals, OMPL). Prints whether each segment was executed.
python3 run_motion.py [--plan-only]"""
import sys, time
import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from moveit_msgs.action import MoveGroup
from moveit_msgs.msg import Constraints, JointConstraint, MotionPlanRequest, PlanningOptions
J = [f"panda_joint{i}" for i in range(1, 8)]
POSES = [("home", [0.0, -0.785, 0.0, -2.356, 0.0, 1.571, 0.785]), ("left", [1.0, -0.4, 0.2, -1.9, 0.1, 1.9, 0.3]), ("right", [-0.9, 0.2, -0.3, -1.5, -0.2, 1.6, 1.2]), ("low", [0.3, 0.6, 0.0, -1.6, 0.0, 2.2, 0.785]), ("home", [0.0, -0.785, 0.0, -2.356, 0.0, 1.571, 0.785])]
rclpy.init(); n = Node("run_motion"); ac = ActionClient(n, MoveGroup, "move_action"); plan_only = "--plan-only" in sys.argv
if not ac.wait_for_server(timeout_sec=30): sys.exit("move_group not available")
ok_all = 0
for name, q in POSES:
    req = MotionPlanRequest(); req.group_name = "panda_arm"; req.num_planning_attempts = 5; req.allowed_planning_time = 5.0; req.planner_id = "RRTConnectkConfigDefault"
    req.max_velocity_scaling_factor = 0.4; req.max_acceleration_scaling_factor = 0.4
    c = Constraints(); c.joint_constraints = [JointConstraint(joint_name=j, position=p, tolerance_above=0.005, tolerance_below=0.005, weight=1.0) for j, p in zip(J, q)]; req.goal_constraints = [c]
    g = MoveGroup.Goal(); g.request = req; g.planning_options = PlanningOptions(); g.planning_options.plan_only = plan_only
    f = ac.send_goal_async(g); rclpy.spin_until_future_complete(n, f); r = f.result().get_result_async(); rclpy.spin_until_future_complete(n, r); code = r.result().result.error_code.val
    print(name, "ok" if code == 1 else f"failed code {code}", flush=True); ok_all += code == 1; time.sleep(0.5)
print("segments ok", ok_all, "of", len(POSES)); rclpy.shutdown()
