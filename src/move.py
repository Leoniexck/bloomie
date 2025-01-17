#!/usr/bin/env python3
import time
import rospy
import math
from sensor_msgs.msg import JointState
import pymycobot
from pymycobot.mycobot import MyCobot

def main():
    # Initialize ROS node
    rospy.init_node("mycobot_control", anonymous=True)
    
    # Initialize robot connection
    port = rospy.get_param("~port", "/dev/ttyUSB0")
    baud = rospy.get_param("~baud", 115200)
    mc = MyCobot(port, baud)
    
    # Wait for robot to initialize
    time.sleep(0.5)
    
    # Set the robot mode
    mc.set_fresh_mode(1)
    time.sleep(0.5)
    
    # Example angles for each joint (in degrees)
    target_angles = [0, 0, 0, 0, 0, 0]  # Home position
    
    try:

        positions = [
        [30, -30, 0, 0, 0, 0],   # Position 1
        [-30, -30, 0, 0, 0, 0],  # Position 2
        [0, 0, 0, 0, 0, 0],      # Home
        [30, -30, 0, 0, 0, 0],   # Position 1
        [-30, -30, 0, 0, 0, 0],  # Position 2
        [0, 0, 0, 0, 0, 0], 
        ]

        for position in positions:
            mc.send_angles(position, 10)
            time.sleep(2)
        
        # Get current angles to verify position
        current_angles = mc.get_angles()
        rospy.loginfo("Current joint angles: {}".format(current_angles))
        
    except Exception as e:
        rospy.logerr("An error occurred: {}".format(str(e)))

if __name__ == "__main__":
    main()