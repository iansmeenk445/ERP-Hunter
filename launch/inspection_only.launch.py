#!/usr/bin/env python3
"""Launch the inspection pipeline using only the zoom / inspection camera.

Use together with tree_car_px4.launch.py in simulation, or with camera_node on
real hardware (Sony). Does not start ZED / nav camera drivers.
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PythonExpression
from launch_ros.actions import Node


def generate_launch_description():
    pkg_share = get_package_share_directory('aerial_micro_inspection')

    default_mission = os.path.join(
        pkg_share, 'config', 'inspection_only', 'mission.yaml'
    )

    mission_config_arg = DeclareLaunchArgument(
        'mission_config_file',
        default_value=default_mission,
        description='Path to mission YAML (must set pipeline.camera_mode: inspection_only)',
    )
    det_mode_arg = DeclareLaunchArgument(
        'det_mode',
        default_value='ai',
        description="Surface detection mode: 'ai' or 'color'",
    )
    run_camera_node_arg = DeclareLaunchArgument(
        'run_camera_node',
        default_value='false',
        description='Start USB camera_node for real Sony camera (not needed in Gazebo sim)',
    )

    scanner_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_share, 'launch', 'scanner.launch.py')
        ),
        launch_arguments={
            'mission_config_file': LaunchConfiguration('mission_config_file'),
            'det_mode': LaunchConfiguration('det_mode'),
        }.items(),
    )

    camera_node = Node(
        package='aerial_micro_inspection',
        executable='camera_node',
        name='camera_node',
        output='screen',
        parameters=[{
            'mission_config_file': LaunchConfiguration('mission_config_file'),
        }],
        condition=IfCondition(
            PythonExpression(["'", LaunchConfiguration('run_camera_node'), "' == 'true'"])
        ),
    )

    return LaunchDescription([
        mission_config_arg,
        det_mode_arg,
        run_camera_node_arg,
        scanner_launch,
        camera_node,
    ])
