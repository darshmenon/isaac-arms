#!/bin/bash
# Environment for Isaac's ROS 2 bridge from the pip install, then the scene. Usage: ./run_isaac_side.sh [python args]    ISAAC_PY points to the Isaac Sim python.
export ROS_DOMAIN_ID=${ROS_DOMAIN_ID:-88} RMW_IMPLEMENTATION=rmw_fastrtps_cpp OMNI_KIT_ACCEPT_EULA=YES PYTHONUNBUFFERED=1
PKG=$(${ISAAC_PY:-python} -c "import isaacsim, os; print(os.path.dirname(isaacsim.__file__))")
export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:$PKG/exts/isaacsim.ros2.bridge/humble/lib
exec ${ISAAC_PY:-python} "$(dirname "$0")/franka_ros2_scene.py" "$@"
