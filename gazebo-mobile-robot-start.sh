#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
source ./install/local_setup.bash
export GZ_SIM_SYSTEM_PLUGIN_PATH="$PWD/3rdparty/ardupilot_gazebo/build${GZ_SIM_SYSTEM_PLUGIN_PATH:+:$GZ_SIM_SYSTEM_PLUGIN_PATH}"
exec ros2 launch basic_robot basic_mobile_robot_gazebo.launch.py "$@"
