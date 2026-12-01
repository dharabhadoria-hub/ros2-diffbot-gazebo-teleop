import sys
import termios
import tty
import select

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist


# Key -> (linear.x, angular.z) mapping
KEY_BINDINGS = {
    'w': (1.0, 0.0),   # forward
    's': (-1.0, 0.0),  # backward
    'a': (0.0, 1.0),   # rotate left (counterclockwise)
    'd': (0.0, -1.0),  # rotate right (clockwise)
    ' ': (0.0, 0.0),   # stop
}


class KeyboardTeleop(Node):
    def __init__(self):
        super().__init__('keyboard_teleop')

        # Publisher: topic name, message type, queue depth
        self.publisher_ = self.create_publisher(Twist, '/cmd_vel', 10)

        # Tunable speeds — declared as ROS parameters so they can be
        # changed at launch time without editing code
        self.declare_parameter('linear_speed', 0.2)   # m/s
        self.declare_parameter('angular_speed', 1.0)  # rad/s

        self.linear_speed = self.get_parameter('linear_speed').value
        self.angular_speed = self.get_parameter('angular_speed').value

        self.get_logger().info(
            'Keyboard teleop started. Use W/A/S/D to move, SPACE to stop, Q to quit.'
        )

    def publish_velocity(self, lin_scale, ang_scale):
        msg = Twist()
        msg.linear.x = lin_scale * self.linear_speed
        msg.angular.z = ang_scale * self.angular_speed
        self.publisher_.publish(msg)

    def stop(self):
        self.publish_velocity(0.0, 0.0)


def get_key(settings):
    """Read a single keypress from stdin without waiting for Enter."""
    tty.setraw(sys.stdin.fileno())
    rlist, _, _ = select.select([sys.stdin], [], [], 0.1)
    if rlist:
        key = sys.stdin.read(1)
    else:
        key = ''
    termios.tcsetattr(sys.stdin, termios.TCSADRAIN, settings)
    return key


def main(args=None):
    rclpy.init(args=args)
    node = KeyboardTeleop()

    settings = termios.tcgetattr(sys.stdin)

    try:
        while rclpy.ok():
            key = get_key(settings)
            if key == 'q':
                break
            elif key in KEY_BINDINGS:
                lin, ang = KEY_BINDINGS[key]
                node.publish_velocity(lin, ang)
            elif key == '':
                # no key pressed this cycle — do nothing,
                # keep publishing last command is a design choice;
                # here we simply skip, robot keeps last velocity
                continue
    except Exception as e:
        node.get_logger().error(f'Error: {e}')
    finally:
        node.stop()  # always send a stop command before exiting
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, settings)
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
