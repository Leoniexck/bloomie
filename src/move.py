#!/usr/bin/env python3
import time
import rospy
# import math
# from sensor_msgs.msg import JointState
from std_msgs.msg import Float32MultiArray  # For finger coordinates
import pymycobot
from pymycobot.mycobot import MyCobot

# Callback function to handle received finger coordinates
def finger_coordinates_callback(msg):
    # Assuming the message contains the index finger's X, Y, and distance
    index_x = msg.data[0]  # X coordinate of the index finger
    index_y = msg.data[1]  # Y coordinate of the index finger
    distance = msg.data[2]  # Distance value (could be used for scaling robot movement)

    # Log the received coordinates
    rospy.loginfo(f"Received Finger Coordinates: X={index_x}, Y={index_y}, Distance={distance}")

    # Convert finger coordinates to robot joint angles (this is an example mapping)
    joint_angles = map_finger_to_joint_angles(index_x, index_y, distance)
    
    # Send the calculated joint angles to the robot
    move_robot_mock(joint_angles)

# Function to map finger coordinates to joint angles (example mapping)
def map_finger_to_joint_angles(index_x, index_y, distance):
    # Example logic for mapping coordinates to joint angles
    # You can adjust this mapping to suit the specific robot configuration and desired movements
    joint_angles = [
        index_x * 5,     # First joint (X-coordinate scaled)
        index_y * -5,    # Second joint (Y-coordinate scaled)
        distance * 2,    # Third joint (Distance value scaled)
        0, 0, 0          # Remaining joints (set to zero for simplicity)
    ]
    return joint_angles

# # Function to move the robot using given joint angles
# def move_robot(angles):
#     try:
#         # Initialize the MyCobot object
#         port = rospy.get_param("~port", "/dev/ttyUSB0")
#         baud = rospy.get_param("~baud", 115200)
#         mc = MyCobot(port, baud)
        
#         # Wait for robot to initialize
#         time.sleep(0.5)
        
#         # Move the robot with the given joint angles
#         mc.send_angles(angles, 10)
        
#         # Optionally log the current angles to verify the position
#         current_angles = mc.get_angles()
#         rospy.loginfo(f"Robot joint angles: {current_angles}")
        
#     except Exception as e:
#         rospy.logerr(f"Error moving robot: {e}")

def move_robot_mock(angles):
    rospy.loginfo(f"Simulating robot movement with angles: {angles}")

def main():
    # Initialize the ROS node
    rospy.init_node("mycobot_control_subscriber", anonymous=True)

    # Subscribe to the topic where the camera publishes finger coordinates
    rospy.Subscriber("/finger_coordinates", Float32MultiArray, finger_coordinates_callback)

    # Keep the node running to listen for incoming messages
    rospy.spin()

if __name__ == "__main__":
    main()

# def main():
#     # Initialize ROS node
#     rospy.init_node("mycobot_control", anonymous=True)
    
#     # Initialize robot connection
#     port = rospy.get_param("~port", "/dev/ttyUSB0")
#     baud = rospy.get_param("~baud", 115200)
#     mc = MyCobot(port, baud)
    
#     # Wait for robot to initialize
#     time.sleep(0.5)
    
#     # Set the robot mode
#     mc.set_fresh_mode(1)
#     time.sleep(0.5)
    
#     # Example angles for each joint (in degrees)
#     target_angles = [0, 0, 0, 0, 0, 0]  # Home position
    
#     try:

#         positions = [
#         [30, -30, 0, 0, 0, 0],   # Position 1
#         [-30, -30, 0, 0, 0, 0],  # Position 2
#         [0, 0, 0, 0, 0, 0],      # Home
#         [30, -30, 0, 0, 0, 0],   # Position 1
#         [-30, -30, 0, 0, 0, 0],  # Position 2
#         [0, 0, 0, 0, 0, 0], 
#         ]

#         for position in positions:
#             mc.send_angles(position, 10)
#             time.sleep(2)
        
#         # Get current angles to verify position
#         current_angles = mc.get_angles()
#         rospy.loginfo("Current joint angles: {}".format(current_angles))
        
#     except Exception as e:
#         rospy.logerr("An error occurred: {}".format(str(e)))

# if __name__ == "__main__":
#     main()