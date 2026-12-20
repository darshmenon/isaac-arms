"""Makes MoveIt's trajectory execution work with Isaac: offers the FollowJointTrajectory action MoveIt expects (panda_arm_controller and panda_hand_controller) and
publishes the trajectory points as /joint_command at their time stamps. Joint states come back from Isaac on /joint_states (MoveIt reads them directly).
python3 follow_traj_bridge.py        (ROS 2 Humble, run next to move_group)"""
import time
import rclpy
from rclpy.node import Node
from rclpy.action import ActionServer
from rclpy.executors import MultiThreadedExecutor
from rclpy.callback_groups import ReentrantCallbackGroup
from control_msgs.action import FollowJointTrajectory, GripperCommand
from sensor_msgs.msg import JointState

class Bridge(Node):
    def __init__(self):
        super().__init__("follow_traj_bridge"); cb = ReentrantCallbackGroup()
        self.pub = self.create_publisher(JointState, "joint_command", 10)
        self.arm = ActionServer(self, FollowJointTrajectory, "panda_arm_controller/follow_joint_trajectory", self.run_arm, callback_group=cb)
        self.hand = ActionServer(self, GripperCommand, "panda_hand_controller/gripper_cmd", self.run_hand, callback_group=cb)
    def send(self, names, pos):
        m = JointState(); m.header.stamp = self.get_clock().now().to_msg(); m.name = list(names); m.position = [float(v) for v in pos]; self.pub.publish(m)
    def run_arm(self, goal):
        tr = goal.request.trajectory; t0 = time.time(); self.get_logger().info(f"arm trajectory: {len(tr.points)} points")
        for pt in tr.points:
            wait = pt.time_from_start.sec + pt.time_from_start.nanosec * 1e-9 - (time.time() - t0)
            if wait > 0: time.sleep(wait)
            self.send(tr.joint_names, pt.positions)
        goal.succeed(); r = FollowJointTrajectory.Result(); r.error_code = 0; return r
    def run_hand(self, goal):
        w = goal.request.command.position / 2.0; self.send(["panda_finger_joint1", "panda_finger_joint2"], [w, w]); time.sleep(0.8)
        goal.succeed(); r = GripperCommand.Result(); r.position = goal.request.command.position; r.reached_goal = True; return r

def main():
    rclpy.init(); n = Bridge(); ex = MultiThreadedExecutor(); ex.add_node(n)
    try: ex.spin()
    except KeyboardInterrupt: pass
main()
