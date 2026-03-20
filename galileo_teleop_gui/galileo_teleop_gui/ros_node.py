import threading

from geometry_msgs.msg import TwistStamped
import rclpy
from rclpy.node import Node


class TeleopNode(Node):
    """Nodo ROS2 de teleoperación que publica TwistStamped al diff_drive_controller."""

    def __init__(self):
        super().__init__('galileo_teleop_gui')
        self._lock = threading.Lock()
        self._linear = 0.0
        self._angular = 0.0

        # En Jazzy, diff_drive_controller escucha TwistStamped en .../cmd_vel
        self._topic_name = '/diff_drive_controller/cmd_vel'
        self._publisher = self.create_publisher(TwistStamped, self._topic_name, 10)

        self._timer = self.create_timer(1.0 / 15.0, self._publish_twist)
        self._spin_thread = None

    def _publish_twist(self):
        msg = TwistStamped()
        # Puedes rellenar stamp con el reloj del nodo (sim time si /clock está)
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = ""  # normalmente vacío; opcional

        with self._lock:
            msg.twist.linear.x = self._linear
            msg.twist.angular.z = self._angular

        self._publisher.publish(msg)

    def set_velocity(self, linear, angular):
        with self._lock:
            self._linear = float(linear)
            self._angular = float(angular)

    def stop(self):
        self.set_velocity(0.0, 0.0)

    def set_topic(self, name: str):
        """Cambia el tópico de publicación en runtime (TwistStamped)."""
        if name == self._topic_name:
            return
        self.stop()
        self.destroy_publisher(self._publisher)
        self._topic_name = name
        self._publisher = self.create_publisher(TwistStamped, self._topic_name, 10)
        self.get_logger().info(f'Topic changed to: {self._topic_name}')

    def start_spinning(self):
        self._spin_thread = threading.Thread(target=self._spin_loop, daemon=True)
        self._spin_thread.start()

    def _spin_loop(self):
        while rclpy.ok():
            rclpy.spin_once(self, timeout_sec=0.05)