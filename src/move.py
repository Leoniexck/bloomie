#!/usr/bin/env python3
import rospy
import sys
import moveit_commander
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint
import math
import termios
import tty
from std_msgs.msg import String  # Um die String-Nachricht zu empfangen

class MoveItController:
    def __init__(self):
        # Initialize MoveIt! and ROS
        moveit_commander.roscpp_initialize(sys.argv)
        rospy.init_node("moveit_controller", anonymous=True)

        # Create MoveIt! arm group
        self.arm = moveit_commander.MoveGroupCommander("arm_group")

        # Allow replanning
        self.arm.allow_replanning(True)

        # Set tolerances
        self.arm.set_goal_position_tolerance(0.01)
        self.arm.set_goal_orientation_tolerance(0.05)

        rospy.loginfo("MoveItController initialized!")

        # Subscriber zum Empfangen der Handbewegungsrichtung
        self.subscriber = rospy.Subscriber("/hand_direction", String, self.hand_direction_callback)

    def move_to_zero(self):
        """ Moves all joints to zero position """
        rospy.loginfo("Moving all joints to zero position...")
        zero_position = [0, 0, 0, 0, 0, 0]  # All joints to zero
        self.arm.set_joint_value_target(zero_position)
        self.arm.go(wait=True)
        rospy.sleep(2)

    def move_last_joint(self, direction):
        """ Moves the last joint based on direction received from subscriber """
        rospy.loginfo(f"Moving last joint {'UP' if direction == 'up' else 'DOWN'}...")

        current_joints = self.arm.get_current_joint_values()
        step_size = math.radians(5)

        if direction == "up":
            current_joints[-3] += step_size
        elif direction == "down":
            current_joints[-3] -= step_size

        self.arm.set_joint_value_target(current_joints)
        success = self.arm.go(wait=True)

        if success:
            rospy.loginfo("Last joint moved successfully!")
        else:
            rospy.logwarn("MoveIt! failed to move last joint.")

        rospy.sleep(0.1)  # Small delay to avoid spamming movements

    def hand_direction_callback(self, msg):
        """ Callback-Funktion für den Subscriber, der die Handbewegungsrichtung verarbeitet """
        direction = msg.data  # Die empfangene Richtung: 'up', 'down', 'left', 'right'
        rospy.loginfo(f"Received hand direction: {direction}")

        # Basierend auf der Handbewegungsrichtung eine entsprechende Bewegung auslösen
        if direction == 'up':
            self.move_last_joint("up")
        elif direction == 'down':
            self.move_last_joint("down")
        # Hier kannst du bei Bedarf weitere Richtungen implementieren (links, rechts)
        elif direction == 'left':
            rospy.loginfo("Hand direction is left. Implement movement logic if necessary.")
        elif direction == 'right':
            rospy.loginfo("Hand direction is right. Implement movement logic if necessary.")

    def run(self):
        self.move_to_zero()  # Start by setting joints to zero
        rospy.loginfo("Use Hand Movement Directions to Control the Arm")

        rospy.spin()  # Wartet auf neue Nachrichten im Subscriber

        # Shutdown MoveIt! properly
        moveit_commander.roscpp_shutdown()

if __name__ == "__main__":
    controller = MoveItController()
    controller.run()