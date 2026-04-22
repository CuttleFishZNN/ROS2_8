import os

import launch
import launch_ros
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():
    package_share_dir = get_package_share_directory('autopatrol_robot')
    default_params_file = os.path.join(
        package_share_dir, 'config', 'patrol_config.yaml'
    )

    params_file = launch.substitutions.LaunchConfiguration('params_file')

    return launch.LaunchDescription([
        launch.actions.DeclareLaunchArgument(
            'params_file',
            default_value=default_params_file,
            description='Full path to the patrol node parameters file'
        ),
        launch_ros.actions.Node(
            package='autopatrol_robot',
            executable='patrol_node',
            name='patrol_robot',
            parameters=[params_file],
            output='screen'
        )
    ])
