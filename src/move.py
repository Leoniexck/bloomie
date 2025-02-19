import rospy
import sys
import moveit_commander
import math
from std_msgs.msg import String
import threading

class MoveItController:
    def __init__(self):
        # Initialize MoveIt! commander and ROS node
        moveit_commander.roscpp_initialize(sys.argv)
        rospy.init_node("moveit_controller", anonymous=True)

        # Initialize the MoveGroupCommander for the robot arm
        self.arm = moveit_commander.MoveGroupCommander("arm_group")
        self.arm.allow_replanning(True)  # Allow replanning if the initial plan is invalid
        self.arm.set_goal_position_tolerance(0.01)  # Set tolerance for joint positions
        self.arm.set_goal_orientation_tolerance(0.05)  # Set tolerance for joint orientations

        # Define the joint limits for each of the robot's joints
        self.joint_limits = {
            "joint_1": (-2.9, 2.9),
            "joint_2": (-1.5, 1.5),
            "joint_3": (-2.9, 2.9),
            "joint_4": (-1.5, 1.5),
            "joint_5": (-2.9, 2.9),
            "joint_6": (-1.5, 1.5),
        }

        # Subscriber to listen for hand gesture direction commands
        self.subscriber = rospy.Subscriber("/hand_direction", String, self.hand_direction_callback)

        # Direction stores the current movement command (up, down, left, right, etc.)
        self.direction = None
        self.fist_detected = False  # Flag to detect the fist gesture

        # Move the robot arm to the zero position on initialization
        self.move_to_zero()

    def move_to_zero(self):
        # Function to move all joints to the zero position
        rospy.loginfo("Moving all joints to zero position...")
        zero_position = [0, 0, 0, 0, 0, 0]  # Set all joints to zero
        self.arm.set_joint_value_target(zero_position)  # Set the target positions
        self.arm.go(wait=True)  # Execute the movement
        rospy.sleep(2)  # Wait for a short time to ensure the robot reaches the position

    def move_last_joint(self, direction):
        # Function to move the robot arm's last joint based on the direction command
        rospy.loginfo(f"Moving robot {direction.upper()}...")
        current_joints = self.arm.get_current_joint_values()  # Get current joint positions
        step_size = math.radians(20)  # Step size for movement (20 degrees)

        # Determine which joint should move based on the direction (up/down or left/right)
        joint_index = -3 if direction in ["up", "down"] else -6  # Determine joint index
        new_value = current_joints[joint_index] + (step_size if direction in ["up", "left"] else -step_size)

        # Define which joint the direction affects (e.g., joint_4 for up/down)
        joint_name = "joint_4" if direction in ["up", "down"] else "joint_2"

        # Get the joint limits for the selected joint
        min_limit, max_limit = self.joint_limits[joint_name]

        # Check if the new joint value is within the allowed limits
        if min_limit <= new_value <= max_limit:
            current_joints[joint_index] = new_value  # Update the joint position
        else:
            # Log a warning if the movement would exceed the joint's limits
            rospy.logwarn(f"Movement {direction.upper()} for {joint_name} out of bounds: {new_value:.2f} (Limit: {min_limit:.2f} to {max_limit:.2f})")
            return

        # Set the new joint values as the target
        self.arm.set_joint_value_target(current_joints)
        success = self.arm.go(wait=True)  # Execute the movement

    def hand_direction_callback(self, msg):
        # Callback function to process the received direction (e.g., "up", "down", "fist")
        self.direction = msg.data.lower()

        # If "fist" gesture is detected, move the robot to zero position
        if self.direction == "fist" and not self.fist_detected:
            rospy.loginfo("Fist detected. Moving to zero position...")
            self.move_to_zero()
            self.fist_detected = True  # Set flag to prevent multiple triggers of fist detection

        # If the fist gesture is no longer detected, reset the flag
        elif self.direction != "fist":
            self.fist_detected = False

    def move_robot(self):
        # Function to continuously move the robot until a new direction is received
        while not rospy.is_shutdown():
            if self.direction and self.direction != "fist":  # If there is a valid direction (and not a fist gesture)
                self.move_last_joint(self.direction)  # Move the robot based on the direction
                self.direction = None  # Reset direction after movement

    def run(self):
        # Start the movement thread in the background to handle continuous movement
        move_thread = threading.Thread(target=self.move_robot)
        move_thread.daemon = True  # Set the thread as a daemon thread (it will exit when the main program exits)
        move_thread.start()

        rospy.spin()  # Keep the ROS node running, listening for messages

# Start the controller if the script is executed directly
if __name__ == "__main__":
    controller = MoveItController()  # Initialize the controller
    controller.run()  # Start the control loop

