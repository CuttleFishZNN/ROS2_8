import os
import launch
import launch_ros
from ament_index_python.packages import get_package_share_directory
from launch.launch_description_sources import PythonLaunchDescriptionSource


def generate_launch_description():
    # 获取与拼接默认路径
    firstrobot_navigation2_dir = get_package_share_directory(
        'firstrobot_navigation2'
    )
    nav2_bringup_dir = get_package_share_directory('nav2_bringup')
    rviz_config_dir = os.path.join(
        nav2_bringup_dir, 'rviz', 'nav2_default_view.rviz'
    )

    default_map_file = os.path.join(
        firstrobot_navigation2_dir, 'maps', 'room.yaml'
    )
    default_nav2_params_file = os.path.join(
        firstrobot_navigation2_dir, 'config', 'nav2_params.yaml'
    )

    # 创建 Launch 配置
    use_sim_time = launch.substitutions.LaunchConfiguration('use_sim_time')
    map_yaml_path = launch.substitutions.LaunchConfiguration('map')
    nav2_param_path = launch.substitutions.LaunchConfiguration('params_file')
    use_rviz = launch.substitutions.LaunchConfiguration('rviz')

    return launch.LaunchDescription([
        # 声明新的 Launch 参数
        launch.actions.DeclareLaunchArgument(
            'use_sim_time',
            default_value='true',
            description='Use simulation (Gazebo) clock if true'
        ),
        launch.actions.DeclareLaunchArgument(
            'map',
            default_value=default_map_file,
            description='Full path to map file to load'
        ),
        launch.actions.DeclareLaunchArgument(
            'params_file',
            default_value=default_nav2_params_file,
            description='Full path to param file to load'
        ),
        launch.actions.DeclareLaunchArgument(
            'rviz',
            default_value='true',
            description='Start RViz2 if true'
        ),

        # 启动 Nav2 bringup
        launch.actions.IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                [nav2_bringup_dir, '/launch', '/bringup_launch.py']
            ),
            # 使用 Launch 参数替换原有参数
            launch_arguments={
                'map': map_yaml_path,
                'use_sim_time': use_sim_time,
                'params_file': nav2_param_path
            }.items(),
        ),

        # 启动 RViz2
        launch_ros.actions.Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            arguments=['-d', rviz_config_dir],
            parameters=[{'use_sim_time': use_sim_time}],
            output='screen',
            condition=launch.conditions.IfCondition(use_rviz)
        )
    ])
