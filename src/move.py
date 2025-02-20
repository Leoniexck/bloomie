#!/usr/bin/env python3
import rospy
import time
from std_msgs.msg import String  # Import ROS message type
from pymycobot.mycobot import MyCobot

class GestureControl:
    def __init__(self):
        # ---- Initialize ROS Node ---- #
        rospy.init_node("gesture_control", anonymous=True)
        
        # ---- Initialize MyCobot ---- #
        self.port = rospy.get_param("~port", "/dev/ttyUSB0")  # Adjust your port
        self.baud = rospy.get_param("~baud", 115200)
        self.mc = MyCobot(self.port, self.baud)

        # ---- Movement Configuration ---- #
        self.speed = 20  # Adjust for slower movement (1-100)
        self.running = False  # Control flag
        self.fist_detected = False  # Prevent multiple triggers of fist detection
        self.last_command = None  # Stores the last movement command
        self.last_command_time = 0  # Timestamp of the last command
        self.command_cooldown = 0.2  # Only process new commands every 0.2s (200ms)

        # ---- ROS Subscriber ---- #
        self.subscriber = rospy.Subscriber("/hand_direction", String, self.hand_direction_callback)
        
        rospy.loginfo("GestureControl node started. Listening for hand direction commands.")

    def move_joint(self, joint_id, direction):
        """Move a joint in a direction with jog control."""
        self.running = True
        dir_value = 1 if direction == "down" or direction == "left" else 0  # 1 = Increase, 0 = Decrease
        rospy.loginfo(f"Moving Joint {joint_id} {'UP/LEFT' if dir_value == 1 else 'DOWN/RIGHT'} at speed {self.speed}.")
        self.mc.jog_angle(joint_id, dir_value, self.speed)

    def stop_movement(self):
        """Stops all movement."""
        if self.running:  # Prevent unnecessary stops
            self.running = False
            self.mc.jog_stop()
            rospy.loginfo("Movement stopped.")

    def move_to_zero(self):
        """Move all joints to zero position."""
        rospy.loginfo("Moving to zero position...")
        self.mc.send_angles([0, 0, 0, 0, 0, 0], self.speed)
        time.sleep(2)  # Wait for motion to complete

    def hand_direction_callback(self, msg):
        """Callback function to process received direction (e.g., "up", "down", "fist", "none")."""
        direction = msg.data.lower()
        current_time = time.time()

        # Ignore repeated commands unless cooldown has passed
        if direction == self.last_command and (current_time - self.last_command_time) < self.command_cooldown:
            return  # Ignore repeated commands

        self.last_command = direction  # Update last command
        self.last_command_time = current_time  # Update last command time

        # Handle "fist" gesture (reset to zero position)
        if direction == "fist" and not self.fist_detected:
            self.move_to_zero()
            self.fist_detected = True  # Prevent multiple triggers of fist detection
            return
        elif direction != "fist":
            self.fist_detected = False  # Reset flag when fist is no longer detected

        # Stop movement if "none" is received
        if direction == "none":
            self.stop_movement()
            return

        # Move joints based on direction
        if direction == "up":
            self.move_joint(4, "up")  # Move Joint 4 Up
        elif direction == "down":
            self.move_joint(4, "down")  # Move Joint 4 Down
        elif direction == "left":
            self.move_joint(1, "left")  # Move Joint 1 Left
        elif direction == "right":
            self.move_joint(1, "right")  # Move Joint 1 Right

    def run(self):
        """Keep the node running."""
        rospy.spin()

if __name__ == "__main__":
    gesture_control = GestureControl()
    gesture_control.run()