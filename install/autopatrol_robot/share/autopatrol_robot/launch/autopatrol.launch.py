import os

import launch
import launch_ros
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():
    autopatrol_dir = get_package_share_directory('autopatrol_robot')
    navigation_dir = get_package_share_directory('firstrobot_navigation2')

    patrol_params_file = os.path.join(
        autopatrol_dir, 'config', 'patrol_config.yaml'
    )
    nav2_map_file = os.path.join(navigation_dir, 'maps', 'room.yaml')
    nav2_params_file = os.path.join(
        navigation_dir, 'config', 'nav2_params.yaml'
    )

    use_sim_time = launch.substitutions.LaunchConfiguration('use_sim_time')
    gazebo_gui = launch.substitutions.LaunchConfiguration('gui')
    rviz = launch.substitutions.LaunchConfiguration('rviz')
    patrol_delay = launch.substitutions.LaunchConfiguration('patrol_delay')
    patrol_params = launch.substitutions.LaunchConfiguration(
        'patrol_params_file'
    )
    nav2_map = launch.substitutions.LaunchConfiguration('map')
    nav2_params = launch.substitutions.LaunchConfiguration('nav2_params_file')

    gazebo_launch = launch.actions.IncludeLaunchDescription(
        launch.launch_description_sources.PythonLaunchDescriptionSource([
            get_package_share_directory('firstrobot_description'),
            '/launch',
            '/gazebo_sim.launch.py'
        ]),
        launch_arguments={
            'gui': gazebo_gui,
        }.items(),
    )

    navigation_launch = launch.actions.IncludeLaunchDescription(
        launch.launch_description_sources.PythonLaunchDescriptionSource([
            get_package_share_directory('firstrobot_navigation2'),
            '/launch',
            '/navigation2.launch.py'
        ]),
        launch_arguments={
            'use_sim_time': use_sim_time,
            'map': nav2_map,
            'params_file': nav2_params,
            'rviz': rviz,
        }.items(),
    )

    patrol_node = launch_ros.actions.Node(
        package='autopatrol_robot',
        executable='patrol_node',
        name='patrol_robot',
        parameters=[patrol_params],
        output='screen'
    )

    delayed_patrol_node = launch.actions.TimerAction(
        period=patrol_delay,
        actions=[patrol_node]
    )

    return launch.LaunchDescription([
        launch.actions.DeclareLaunchArgument(
            'use_sim_time',
            default_value='true',
            description='Use simulation clock if true'
        ),
        launch.actions.DeclareLaunchArgument(
            'gui',
            default_value='true',
            description='Start Gazebo client GUI if true'
        ),
        launch.actions.DeclareLaunchArgument(
            'rviz',
            default_value='true',
            description='Start RViz2 if true'
        ),
        launch.actions.DeclareLaunchArgument(
            'map',
            default_value=nav2_map_file,
            description='Full path to the map yaml file'
        ),
        launch.actions.DeclareLaunchArgument(
            'nav2_params_file',
            default_value=nav2_params_file,
            description='Full path to the Nav2 parameters file'
        ),
        launch.actions.DeclareLaunchArgument(
            'patrol_delay',
            default_value='15.0',
            description='Seconds to wait before starting patrol_node'
        ),
        launch.actions.DeclareLaunchArgument(
            'patrol_params_file',
            default_value=patrol_params_file,
            description='Full path to the patrol node parameters file'
        ),
        gazebo_launch,
        navigation_launch,
        delayed_patrol_node,
    ])
