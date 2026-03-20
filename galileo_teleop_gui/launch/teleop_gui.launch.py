from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        Node(
            package='galileo_teleop_gui',
            executable='teleop_gui',
            name='galileo_teleop_gui',
            output='screen',
        ),
    ])
