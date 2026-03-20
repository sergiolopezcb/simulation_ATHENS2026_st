import os

from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, DeclareLaunchArgument
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
from launch.conditions import IfCondition

def generate_launch_description():

    pkg_gazebo = 'sim_galileo_gazebo'
    pkg_description = 'sim_galileo_description'

    use_sim_time = LaunchConfiguration('use_sim_time')

    world = PathJoinSubstitution([
        FindPackageShare(pkg_gazebo),
        'worlds',
        'laboratory.sdf'
    ])

    description = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution([
                FindPackageShare(pkg_description),
                'launch',
                'robot_display.launch.py'
            ])
        ),
        launch_arguments={
            'use_sim_time': 'true',
            'use_gazebo': 'true',
            'use_ros2_control': 'true',
            'use_rviz': 'false',
            'use_jsp': 'false',
            'jsp_gui': 'false'
        }.items()
    )

    # --- Lanzar Gazebo ---
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            os.path.join(
                FindPackageShare('ros_gz_sim').find('ros_gz_sim'),
                'launch',
                'gz_sim.launch.py'
            )
        ]),
        launch_arguments={'gz_args': [' -r ', world]}.items()
    )

    # --- Spawn robot ---
    spawn = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=[
            '-topic', '/robot_description',
            '-name', 'galileo',
            '-z', '0.0'
        ],
        output='screen'
    )

    # --- Bridge  ---
    bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        parameters=[{
            'config_file': PathJoinSubstitution([
                FindPackageShare(pkg_gazebo),  # o el paquete donde tengas el yaml
                'config',
                'ros_gz_bridge.yaml'
            ])
        }],
        output='screen'
    )

    use_teleop_gui = LaunchConfiguration('use_teleop_gui')

    teleop_gui = Node(
        package='galileo_teleop_gui',
        executable='teleop_gui',
        name='teleop_gui',
        output='screen',
        condition=IfCondition(use_teleop_gui),
        parameters=[{'use_sim_time': True}],
        remappings=[('cmd_vel', '/diff_drive_controller/cmd_vel_unstamped')],
    )

    spawner_jsb = Node(
        package="controller_manager",
        executable="spawner",
        arguments=["joint_state_broadcaster", "--controller-manager", "/controller_manager"],
        output="screen",
    )

    spawner_dd = Node(
        package="controller_manager",
        executable="spawner",
        arguments=["diff_drive_controller", "--controller-manager", "/controller_manager"],
        output="screen",
    )

    return LaunchDescription([
        DeclareLaunchArgument(
            'use_sim_time',
            default_value='true'
        ),
        DeclareLaunchArgument(
            'use_teleop_gui',
            default_value='true',
            description='Launch the teleoperation GUI'
        ),
        description,
        gazebo,
        bridge,
        spawn,
        teleop_gui,
        spawner_jsb,
        spawner_dd
    ])