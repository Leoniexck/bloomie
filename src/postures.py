#!/usr/bin/env python3
import rospy
import time
from pymycobot.mycobot import MyCobot

class PostureControl:
    def __init__(self, mc):
        self.mc = mc 

        rospy.loginfo("PostureControl module ready.")

        # ---- Define Postures ---- #
        self.postures = {
            "posture1": [0, 0, 0, 93, 0, -123],  # posture 1 ambient
            "posture2": [0, -20, -20, -5, 0.3, 63]  # posture 2 desktop
        }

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