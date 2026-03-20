from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import Command, LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare

XACRO_ARGS = [
    DeclareLaunchArgument(
        'prefix', default_value='',
        description='Prefix for robot joints and links (multi-robot / namespacing)'
    ),
    DeclareLaunchArgument(
        'use_gazebo', default_value='false', choices=['true', 'false'],
        description='Enable Gazebo-specific tags/plugins inside the Xacro (if implemented)'
    ),
    DeclareLaunchArgument(
        'use_ros2_control', default_value='false', choices=['true', 'false'],
        description='Enable ros2_control tags inside the Xacro (if implemented)'
    ),
]


def generate_launch_description():
    urdf_package = 'sim_galileo_description'
    urdf_filename = 'robot_galileo.xacro'
    rviz_config_filename = 'display.rviz'

    pkg_share = FindPackageShare(urdf_package)

    default_urdf_model_path = PathJoinSubstitution(
        [pkg_share, 'urdf', urdf_filename]
    )

    default_rviz_config_path = PathJoinSubstitution(
        [pkg_share, 'rviz', rviz_config_filename]
    )

    # Launch configurations
    use_sim_time = LaunchConfiguration('use_sim_time')
    use_rviz = LaunchConfiguration('use_rviz')
    use_jsp = LaunchConfiguration('use_jsp')
    jsp_gui = LaunchConfiguration('jsp_gui')
    rviz_config_file = LaunchConfiguration('rviz_config_file')
    urdf_model = LaunchConfiguration('urdf_model')

    prefix = LaunchConfiguration('prefix')
    use_gazebo = LaunchConfiguration('use_gazebo')
    use_ros2_control = LaunchConfiguration('use_ros2_control')

    # Generic args (RViz/JSP)
    declare_use_sim_time = DeclareLaunchArgument(
        'use_sim_time', default_value='false',
        description='Use simulation time (/clock) if true'
    )

    declare_use_rviz = DeclareLaunchArgument(
        'use_rviz', default_value='true', choices=['true', 'false'],
        description='Whether to start RViz2'
    )

    declare_use_jsp = DeclareLaunchArgument(
        'use_jsp', default_value='false', choices=['true', 'false'],
        description='Start joint_state_publisher (non-GUI)'
    )

    declare_jsp_gui = DeclareLaunchArgument(
        'jsp_gui', default_value='true', choices=['true', 'false'],
        description='Start joint_state_publisher_gui'
    )

    declare_rviz_config_file = DeclareLaunchArgument(
        'rviz_config_file', default_value=default_rviz_config_path,
        description='Full path to the RViz config file'
    )

    declare_urdf_model = DeclareLaunchArgument(
        'urdf_model', default_value=default_urdf_model_path,
        description='Full path to the robot Xacro file'
    )

    # Build robot_description by running xacro
    robot_description = ParameterValue(
        Command([
            'xacro', ' ', urdf_model, ' ',
            'prefix:=', prefix, ' ',
            'use_gazebo:=', use_gazebo, ' ',
            'use_ros2_control:=', use_ros2_control,
        ]),
        value_type=str
    )

    # Nodes
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        parameters=[{
            'use_sim_time': use_sim_time,
            'robot_description': robot_description
        }]
    )

    joint_state_publisher = Node(
        package='joint_state_publisher',
        executable='joint_state_publisher',
        name='joint_state_publisher',
        output='screen',
        parameters=[{'use_sim_time': use_sim_time}],
        condition=IfCondition(use_jsp)
    )

    joint_state_publisher_gui = Node(
        package='joint_state_publisher_gui',
        executable='joint_state_publisher_gui',
        name='joint_state_publisher_gui',
        output='screen',
        parameters=[{'use_sim_time': use_sim_time}],
        condition=IfCondition(jsp_gui)
    )

    rviz2 = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        arguments=['-d', rviz_config_file],
        parameters=[{'use_sim_time': use_sim_time}],
        condition=IfCondition(use_rviz)
    )

    # LaunchDescription
    ld = LaunchDescription()

    # Xacro-related args
    for a in XACRO_ARGS:
        ld.add_action(a)

    # Generic args
    ld.add_action(declare_use_sim_time)
    ld.add_action(declare_use_rviz)
    ld.add_action(declare_use_jsp)
    ld.add_action(declare_jsp_gui)
    ld.add_action(declare_rviz_config_file)
    ld.add_action(declare_urdf_model)

    # Nodes
    ld.add_action(joint_state_publisher)
    ld.add_action(joint_state_publisher_gui)
    ld.add_action(robot_state_publisher)
    ld.add_action(rviz2)

    return ld