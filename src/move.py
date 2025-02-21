#!/usr/bin/env python3
import rospy
import time
import threading
from std_msgs.msg import String, Bool  # Import ROS message types
from pymycobot.mycobot import MyCobot
from follow_move import FollowMoveControl  # ✅ Import FollowMoveControl

class GestureControl:
    def __init__(self, mc):
        """Initialize Gesture Control"""
        self.mc = mc

        # Movement settings
        self.speed = 20
        self.running = False
        self.last_command = None
        self.last_command_time = 0
        self.command_cooldown = 0.3

        # ROS Subscriber for gesture movement
        self.subscriber = rospy.Subscriber("/gesture_selection", String, self.hand_direction_callback)
        rospy.loginfo("GestureControl node started.")

    def move_joint(self, joint_id, direction):
        """Move joint continuously in direction"""
        dir_value = 1 if direction == "down" or direction == "left" else 0
        self.mc.jog_angle(joint_id, dir_value, self.speed)
        rospy.loginfo(f"Moving Joint {joint_id} {'DOWN/LEFT' if dir_value == 1 else 'UP/RIGHT'}.")

    def stop_movement(self):
        """Stop robot movement"""
        self.mc.jog_stop()
        rospy.loginfo("Movement stopped.")

    def hand_direction_callback(self, msg):
        """Handle received direction commands"""
        direction = msg.data.lower()
        current_time = time.time()

        if direction == self.last_command and (current_time - self.last_command_time) < self.command_cooldown:
            return

        self.last_command = direction
        self.last_command_time = current_time

        if direction == "none":
            self.stop_movement()
        elif direction in ["up", "down", "left", "right"]:
            self.move_joint(4 if direction in ["up", "down"] else 1, direction)

if __name__ == "__main__":
    rospy.init_node("main_control")

    # Initialize MyCobot
    mc = MyCobot("/dev/ttyUSB1", 115200)

    # Initialize gesture and follow movement control
    gesture_control = GestureControl(mc)
    follow_move_control = FollowMoveControl(mc)

    rospy.spin()  # Keep the node running
