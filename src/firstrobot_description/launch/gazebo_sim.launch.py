import os

import launch
import launch_ros
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():
    # 获取功能包的 share 路径
    urdf_package_path = get_package_share_directory('firstrobot_description')
    gazebo_gui = launch.substitutions.LaunchConfiguration('gui')

    default_xacro_path = os.path.join(
        urdf_package_path, 'urdf', 'firstRobot', 'firstRobot.urdf.xacro'
    )

    default_gazebo_world_path = os.path.join(
        urdf_package_path, 'world', 'world'
    )

    # 声明一个 urdf 模型路径参数，方便修改
    action_declare_arg_mode_path = launch.actions.DeclareLaunchArgument(
        name='model',
        default_value=str(default_xacro_path),
        description='加载的模型文件路径'
    )

    action_declare_arg_gazebo_gui = launch.actions.DeclareLaunchArgument(
        name='gui',
        default_value='true',
        description='是否启动 Gazebo 图形界面'
    )

    # 通过 xacro 处理模型文件，并转换成参数值对象，传入 robot_state_publisher
    substitutions_command_result = launch.substitutions.Command([
        'xacro ',
        launch.substitutions.LaunchConfiguration('model')
    ])

    robot_description_value = launch_ros.parameter_descriptions.ParameterValue(
        substitutions_command_result,
        value_type=str
    )

    action_robot_state_publisher = launch_ros.actions.Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{'robot_description': robot_description_value}]
    )

    action_launch_gazebo = launch.actions.IncludeLaunchDescription(
        launch.launch_description_sources.PythonLaunchDescriptionSource(
            [
                get_package_share_directory('gazebo_ros'),
                '/launch',
                '/gazebo.launch.py'
            ]
        ),
        launch_arguments={
            'world': default_gazebo_world_path,
            'verbose': 'true',
            'gui': gazebo_gui
        }.items()
    )

    # 在 Gazebo 中生成机器人
    action_spawn_entity = launch_ros.actions.Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        arguments=[
            '-topic', 'robot_description',
            '-entity', 'firstRobot'
        ],
        output='screen'
    )

    action_load_joint_state_controller = launch_ros.actions.Node(
        package='controller_manager',
        executable='spawner',
        arguments=[
            'joint_state_broadcaster',
            '--controller-manager', '/controller_manager',
            '--controller-manager-timeout', '60',
        ],
        output='screen'
    )

    action_load_diff_driver_controller = launch_ros.actions.Node(
        package='controller_manager',
        executable='spawner',
        arguments=[
            'diff_drive_controller',
            '--controller-manager', '/controller_manager',
            '--controller-manager-timeout', '60',
        ],
        output='screen'
    )

    return launch.LaunchDescription([
        action_declare_arg_mode_path,
        action_declare_arg_gazebo_gui,
        action_robot_state_publisher,
        action_launch_gazebo,
        action_spawn_entity,

        # 机器人生成完成后，再加载控制器
        launch.actions.RegisterEventHandler(
            event_handler=launch.event_handlers.OnProcessExit(
                target_action=action_spawn_entity,
                on_exit=[
                    action_load_joint_state_controller,
                    action_load_diff_driver_controller
                ],
            )
        )
    ])
