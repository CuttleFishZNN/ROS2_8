import os

import launch
import launch_ros
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():
    firstrobot_navigation2_dir = get_package_share_directory(
        'firstrobot_navigation2'
    )
    slam_toolbox_dir = get_package_share_directory('slam_toolbox')
    nav2_bringup_dir = get_package_share_directory('nav2_bringup')

    default_slam_params_file = os.path.join(
        firstrobot_navigation2_dir, 'config', 'slam_params.yaml'
    )
    default_rviz_config_file = os.path.join(
        slam_toolbox_dir, 'config', 'slam_toolbox_default.rviz'
    )

    use_sim_time = launch.substitutions.LaunchConfiguration('use_sim_time')
    slam_params_file = launch.substitutions.LaunchConfiguration('slam_params_file')
    rviz_config_file = launch.substitutions.LaunchConfiguration('rviz_config')
    rviz = launch.substitutions.LaunchConfiguration('rviz')
    teleop = launch.substitutions.LaunchConfiguration('teleop')

    return launch.LaunchDescription([
        launch.actions.DeclareLaunchArgument(
            'use_sim_time',
            default_value='true',
            description='Use simulation clock if true'
        ),
        launch.actions.DeclareLaunchArgument(
            'slam_params_file',
            default_value=default_slam_params_file,
            description='Full path to slam_toolbox parameters file'
        ),
        launch.actions.DeclareLaunchArgument(
            'rviz_config',
            default_value=default_rviz_config_file,
            description='Full path to RViz config file'
        ),
        launch.actions.DeclareLaunchArgument(
            'rviz',
            default_value='true',
            description='Start RViz if true'
        ),
        launch.actions.DeclareLaunchArgument(
            'teleop',
            default_value='false',
            description='Start teleop_twist_keyboard in a new xterm'
        ),
        launch.actions.IncludeLaunchDescription(
            launch.launch_description_sources.PythonLaunchDescriptionSource(
                [slam_toolbox_dir, '/launch', '/online_async_launch.py']
            ),
            launch_arguments={
                'use_sim_time': use_sim_time,
                'slam_params_file': slam_params_file
            }.items(),
        ),
        launch.actions.IncludeLaunchDescription(
            launch.launch_description_sources.PythonLaunchDescriptionSource(
                [nav2_bringup_dir, '/launch', '/rviz_launch.py']
            ),
            launch_arguments={
                'rviz_config': rviz_config_file,
                'use_namespace': 'false'
            }.items(),
            condition=launch.conditions.IfCondition(rviz),
        ),
        launch_ros.actions.Node(
            condition=launch.conditions.IfCondition(teleop),
            package='teleop_twist_keyboard',
            executable='teleop_twist_keyboard',
            name='teleop_twist_keyboard',
            prefix='xterm -e',
            output='screen',
            remappings=[('/cmd_vel', '/cmd_vel')]
        )
    ])
