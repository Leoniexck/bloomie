#!/usr/bin/env python3
import rospy
from std_msgs.msg import Int32MultiArray

# Movement speed
JOINT_SPEED = 5

# Joint movement limits (degrees)
LIMIT_BY_JOINT_ID = {
    1: (-180, 0),  # Joint 1 (horizontal movement)
    4: (0, -90)    # Joint 4 (vertical movement)
}

class FollowMoveControl:
    def __init__(self, mc):
        """Initialize FollowMoveControl with MyCobot instance."""
        self.mc = mc
        self.speed = JOINT_SPEED
        self.last_joint_directions = {}  
        self.threshold = 5

        # ROS Subscriber for hand movement
        self.subscriber = rospy.Subscriber("/hand_direction", Int32MultiArray, self.hand_direction_callback)
        rospy.loginfo("FollowMoveControl node started. Listening for hand direction commands.")

    def stop_movement(self):
        """Stops all movement."""
        self.mc.jog_stop()
        rospy.loginfo("Movement stopped.")

    def joint_within_constraints(self, joint_id: int, direction: int):
        """Check if the joint can move in the given direction without exceeding its limits."""
        angles = self.mc.get_angles()
        rospy.logwarn(f"Current Angles: {angles}")

        if not angles or len(angles) < 6:
            rospy.logwarn("Failed to retrieve angles or invalid data received.")
            return False  # Prevent movement if angles are unavailable

        current_angle = angles[joint_id - 1]  # Joints are 1-based, list is 0-based
        min_angle, max_angle = LIMIT_BY_JOINT_ID.get(joint_id, (-180, 180))  # Default limits if not found

        # Check if the joint is about to exceed its constraints
        if direction == 0 and current_angle <= min_angle:
            rospy.logwarn(f"Joint {joint_id} is at min limit ({min_angle}°), cannot move further left/down.")
            return False

        if direction == 1 and current_angle >= max_angle:
            rospy.logwarn(f"Joint {joint_id} is at max limit ({max_angle}°), cannot move further right/up.")
            return False

        return True 

    def handle_change_in_direction(self, joint_id: int, new_direction: int) -> bool:
        """Detects if the movement direction for a joint has changed."""
        last_direction = self.last_joint_directions.get(joint_id, None)

        if last_direction is None:
            self.last_joint_directions[joint_id] = new_direction
            return False  # No direction change detected

        if last_direction != new_direction:
            rospy.loginfo(f"Direction change detected for Joint {joint_id}: {last_direction} → {new_direction}")
            self.last_joint_directions[joint_id] = new_direction  # Update direction
            return True  # Direction change detected

        return False  # No change detected

    def move_joints(self, x, y):
        """Moves joints 1 (horizontal) and 4 (vertical) based on hand movement while enforcing constraints."""

        # Move Joint 1 (horizontal) based on x movement
        if abs(x) > self.threshold:
            direction = 1 if x > 0 else 0  # 1 = Right, 0 = Left

            # Check if movement is allowed within constraints
            if self.joint_within_constraints(1, direction):
                self.jog_angle_wrapper(1, direction, self.speed)

        # Move Joint 4 (vertical) based on y movement
        if abs(y) > self.threshold:
            direction = 1 if y > 0 else 0  # 1 = Up, 0 = Down

            if self.joint_within_constraints(4, direction):
                self.jog_angle_wrapper(4, direction, self.speed)

    def hand_direction_callback(self, msg: Int32MultiArray):
        """Receives hand movement vectors and moves joints accordingly."""
        if len(msg.data) < 2:
            rospy.logwarn("Received invalid hand direction data.")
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
                rospy.loginfo(f"Change in direction detected. Stopping Joint {joint_id}.")
                self.stop_movement()
                return

            self.mc.jog_angle(joint_id, direction, speed)
            rospy.loginfo(f"Moved Joint {joint_id} {'Right' if direction == 1 else 'Left'} (Direction: {direction})")
        except Exception as e:
            rospy.logerr(f"Exception in jog_angle_wrapper: {e}")

