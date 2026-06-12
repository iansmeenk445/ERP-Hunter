import os
import yaml

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, OpaqueFunction
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory


def _build_launch(context):
    aerial_micro_inspection_share = get_package_share_directory('aerial_micro_inspection')

    mission_config_rel = LaunchConfiguration('mission_config_file').perform(context)
    mission_config = os.path.join(aerial_micro_inspection_share, 'config', mission_config_rel)

    inspection_only = False
    try:
        with open(mission_config, 'r') as config_stream:
            mission_yaml = yaml.safe_load(config_stream) or {}
        inspection_only = (
            mission_yaml.get('pipeline', {}).get('camera_mode') == 'inspection_only'
        )
    except Exception:
        inspection_only = False

    scanner_system_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(aerial_micro_inspection_share, 'launch', 'scanner.launch.py')
        ),
        launch_arguments={
            'mission_config_file': mission_config,
            'det_mode': LaunchConfiguration('det_mode'),
        }.items(),
    )

    camera_node = Node(
        package='aerial_micro_inspection',
        executable='camera_node',
        name='camera_node',
        parameters=[{
            'mission_config_file': mission_config,
        }],
        output='screen',
    )

    actions = [scanner_system_launch, camera_node]

    if not inspection_only:
        zed_launch = IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(
                    get_package_share_directory('zed_wrapper'),
                    'launch',
                    'zed_camera.launch.py',
                )
            ),
            launch_arguments={
                'camera_model': 'zed2',
                'ros_params_override_path': os.path.join(
                    get_package_share_directory('aerial_micro_inspection'),
                    'config',
                    'zed2_rgb_depth_config.yaml',
                ),
                'publish_tf': 'false',
                'publish_map_tf': 'false',
            }.items(),
        )
        actions.insert(0, zed_launch)

    return actions


def generate_launch_description():
    mission_configs_arg = DeclareLaunchArgument('mission_config_file')
    det_mode_arg = DeclareLaunchArgument('det_mode')

    return LaunchDescription([
        mission_configs_arg,
        det_mode_arg,
        OpaqueFunction(function=_build_launch),
    ])
