from pathlib import Path

import xacro
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import AppendEnvironmentVariable, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    share = Path(get_package_share_directory('basic_robot'))
    gz = Path(get_package_share_directory('ros_gz_sim'))
    model = xacro.process_file(str(share / 'models/mobile_puma.urdf.xacro')).toxml()
    world = share / 'worlds/test.sdf'

    topics = [
        '/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock',
        '/joint_states@sensor_msgs/msg/JointState[gz.msgs.Model',
        '/tf@tf2_msgs/msg/TFMessage[gz.msgs.Pose_V',
    ]
    topics.extend(f'/arm/j{i}@std_msgs/msg/Float64]gz.msgs.Double' for i in range(1, 7))
    sim_time = {'use_sim_time': True}

    return LaunchDescription([
        AppendEnvironmentVariable('GZ_SIM_RESOURCE_PATH', str(share.parent)),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(str(gz / 'launch/gz_sim.launch.py')),
            launch_arguments={
                'gz_args': f'-r "{world}"',
                'on_exit_shutdown': 'true',
            }.items(),
        ),
        Node(
            package='robot_state_publisher', executable='robot_state_publisher',
            parameters=[sim_time, {'robot_description': ParameterValue(model, value_type=str)}],
        ),
        Node(
            package='ros_gz_sim', executable='create',
            arguments=['-topic', 'robot_description', '-name', 'wildthumper', '-z', '0.094'],
            output='screen',
        ),
        Node(
            package='ros_gz_bridge', executable='parameter_bridge',
            arguments=topics, parameters=[sim_time], output='screen',
        ),
        Node(
            package='rviz2', executable='rviz2', parameters=[sim_time],
            arguments=['-d', str(share / 'rviz/wildthumper_config.rviz')],
        ),
    ])
