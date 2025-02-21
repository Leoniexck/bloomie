#!/usr/bin/env python3

import rospy
import numpy as np
from pymycobot import MyCobot
from sensor_msgs.msg import JointState

# Initialize MyCobot connection
def init_cobot():
    port = rospy.get_param("~port", "/dev/ttyUSB0")
    baud = rospy.get_param("~baud", 115200)
    print(f"Connecting to MyCobot on {port} at {baud} baud")
    
    mc = MyCobot(port, baud)
    rospy.sleep(0.5)
    
    mc.set_fresh_mode(1)
    rospy.sleep(0.5)

    return mc

# Callback to sync MoveIt! joint states with the real robot
def callback(data):
    global last_data

    joint_positions = [round(np.degrees(angle), 2) for angle in data.position[:6]]  # Convert to degrees

    # Prevent redundant commands
    if last_data == joint_positions:
        return
    last_data = joint_positions

    # Send to MyCobot
    mc.send_angles(joint_positions, 25)  # Adjust speed if needed
    rospy.loginfo(f"Sent angles: {joint_positions}")

# Main function
def main():
    global mc, last_data
    last_data = None

    rospy.init_node("mycobot_sync", anonymous=True)
    mc = init_cobot()

    rospy.Subscriber("/joint_states", JointState, callback, queue_size=1)
    rospy.loginfo("Subscribed to /joint_states")

    rospy.spin()

if __name__ == "__main__":
    main()