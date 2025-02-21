#!/usr/bin/env python3
import rospy
import time
from std_msgs.msg import Bool
from pymycobot.mycobot import MyCobot

class PostureControl:
    def __init__(self):
        # ---- Initialize ROS Node ---- #
        rospy.init_node("posture_control", anonymous=True)
        
        # ---- Initialize MyCobot ---- #
        self.port = rospy.get_param("~port", "/dev/ttyUSB1")  # Adjust your port
        self.baud = rospy.get_param("~baud", 115200)
        self.mc = MyCobot(self.port, self.baud)

        rospy.loginfo("PostureControl node started.")

        # ---- Define Postures ---- #
        self.postures = {
            "posture1": [0, 0, 0, 93, 0, -123],  # posture 1 ambient
            "posture2": [0, -20, -20, -5, 0.3, 63]  # posture 2 desktop
        }

        self.subscriber = rospy.Subscriber("/posture_selection", Bool, self.posture_selection_callback)

    def set_posture(self, posture):
        """Move the robot to a predefined posture."""
        if posture in self.postures:
            rospy.loginfo(f"Setting robot to {posture}.")
            angles = self.postures[posture]
            self.mc.send_angles(angles, 30)  # Speed set to 30 (adjustable)
            time.sleep(2)  # Wait for motion to complete
            rospy.loginfo(f"{posture} achieved.")
        else:
            rospy.logwarn(f"Unknown posture: {posture}. Available: {list(self.postures.keys())}")

    def posture_selection_callback(self, msg):
        posture = msg.data
        if posture:
            pc.set_posture("posture2")
        else:
            pc.set_posture("posture1")

    def run(self):
        """Keep the node running."""
        rospy.spin()

if __name__ == "__main__":
    pc = PostureControl()
    pc.run()
    