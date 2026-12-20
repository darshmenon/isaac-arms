"""Starts MoveIt move_group for the Panda (planning only, no robot and no controllers)."""
from launch import LaunchDescription
from launch_ros.actions import Node
from moveit_configs_utils import MoveItConfigsBuilder

def generate_launch_description():
    cfg = (MoveItConfigsBuilder("moveit_resources_panda").robot_description(file_path="config/panda.urdf.xacro")
           .robot_description_semantic(file_path="config/panda.srdf").trajectory_execution(file_path="config/gripper_moveit_controllers.yaml")
           .planning_pipelines(pipelines=["ompl"]).to_moveit_configs())
    params = [cfg.to_dict(), {"use_sim_time": False, "publish_robot_description_semantic": True}]
    return LaunchDescription([
        Node(package="moveit_ros_move_group", executable="move_group", output="screen", parameters=params),
        Node(package="robot_state_publisher", executable="robot_state_publisher", parameters=[cfg.robot_description]),
    ])
