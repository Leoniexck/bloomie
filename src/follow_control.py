#!/usr/bin/env python3
import rospy
from std_msgs.msg import Int32MultiArray
from pymycobot.mycobot import MyCobot

# Movement speed
JOINT_SPEED = 5

# Joint movement limits (degrees)
LIMIT_BY_JOINT_ID = {
    1: (-50, 90),  # Joint 1 (horizontal movement)
}

PORT = '/dev/ttyUSB1'


class FollowControl:
    def __init__(self):
        """Initialize FollowMoveControl with MyCobot instance."""
        # Initialize MyCobot with ROS parameters
        self.port = rospy.get_param("~port", PORT)
        self.baud = rospy.get_param("~baud", 115200)
        self.my_cobot = MyCobot(self.port, self.baud)

        self.speed = JOINT_SPEED
        self.last_joint_directions = {}
        self.threshold = 5
        self.running = False  # Ensure movement state tracking

        # ROS Subscriber for hand movement
        self.subscriber = rospy.Subscriber(
            "/hand_direction", Int32MultiArray, self.hand_direction_callback
        )
        rospy.loginfo("FollowControl started. Listening for hand direction commands.")

        # Move MyCobot to initial position
        self.my_cobot.send_angles([0, -20, -20, -5, 0.3, 63], 20)

    def stop_movement(self):
        """Stops all movement."""
        if self.running:
            self.running = False
            self.my_cobot.jog_stop()
            rospy.loginfo("Movement stopped.")

    def get_joint_angles(self):
        """Safely retrieves the joint angles."""
        angles = self.my_cobot.get_angles()
        if not angles or len(angles) < 6:
            rospy.logwarn("Failed to retrieve angles. Ensure MyCobot is connected.")
            return None
        return angles

    def joint_within_constraints(self, joint_id: int, direction: int):
        """Check if the joint can move in the given direction without exceeding its limits."""
        angles = self.get_joint_angles()
        if angles is None:
            return False  # Prevent movement if angles are unavailable

        current_angle = angles[joint_id - 1]  # Joints are 1-based, list is 0-based
        min_angle, max_angle = LIMIT_BY_JOINT_ID.get(joint_id, (-90, 90))

        # Allow movement **only in the opposite direction** if a limit is reached
        if direction == 0 and current_angle <= min_angle:
            rospy.logwarn(f"Joint {joint_id} at min limit ({min_angle}°). Stopping LEFT but ALLOWING RIGHT.")
            return False if self.last_joint_directions.get(joint_id) == 0 else True

        if direction == 1 and current_angle >= max_angle:
            rospy.logwarn(f"Joint {joint_id} at max limit ({max_angle}°). Stopping RIGHT but ALLOWING LEFT.")
            return False if self.last_joint_directions.get(joint_id) == 1 else True

        return True  # Free to move

    def handle_change_in_direction(self, joint_id: int, new_direction: int) -> bool:
        """Detects if the movement direction for a joint has changed."""
        last_direction = self.last_joint_directions.get(joint_id, None)

        if last_direction is None or last_direction != new_direction:
            sleep
            rospy.loginfo(f"Direction change for Joint {joint_id}: {last_direction} → {new_direction}")
            self.stop_movement()
            self.last_joint_directions[joint_id] = new_direction  # Update direction
            return True  # Direction change detected

        return False  # No change detected

    def move_joints(self, x, y):
        """Moves joints based on hand movement while enforcing constraints."""
        if abs(x) > self.threshold:
            direction = 1 if x > 0 else 0  # 1 = Right, 0 = Left
            if self.joint_within_constraints(1, direction):
                self.jog_angle_wrapper(1, direction, self.speed)

    def hand_direction_callback(self, msg: Int32MultiArray):
        """Receives hand movement vectors and moves joints accordingly."""
        if len(msg.data) < 2:
            rospy.logwarn("Invalid hand direction data.")
            return

        x, y = msg.data  # Extract movement direction values
        rospy.loginfo(f"Received movement vector: x={x}, y={y}")

        self.move_joints(x, y)

    def jog_angle_wrapper(self, joint_id: int, direction: int, speed: int):
        """Moves the robot in a direction while ensuring constraints and direction changes are handled properly."""
        if direction not in [0, 1]:
            rospy.logwarn(f"Invalid direction {direction}. Use 0 (Decrease) or 1 (Increase).")
            return

        try:
            if self.handle_change_in_direction(joint_id, direction):
                return

            self.running = True
            self.my_cobot.jog_angle(joint_id, direction, speed)
            rospy.loginfo(f"Moved Joint {joint_id} {'Right' if direction == 1 else 'Left'}")
        except Exception as e:
            rospy.logerr(f"Error in jog_angle_wrapper: {e}")

if __name__ == "__main__":
    rospy.init_node("main_control")
    follow_subscriber = FollowSubscriber()
    rospy.spin()  # Keep the node running
