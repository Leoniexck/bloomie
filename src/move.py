#!/usr/bin/env python3
import rospy
import sys
import moveit_commander
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint
import math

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

    def move_to_zero(self):
        """ Moves all joints to zero position """
        rospy.loginfo("Moving all joints to zero position...")
        zero_position = [0, 0, 0, 0, 0, 0]  # All joints to zero
        self.arm.set_joint_value_target(zero_position)
        self.arm.go(wait=True)
        rospy.sleep(2)

    def move_last_joint(self):
        """ Moves only the last joint by 30 degrees (converted to radians) """
        rospy.loginfo("Moving last joint...")
        current_joints = self.arm.get_current_joint_values()
        current_joints[-3] = math.radians(30)  # Rotate last joint by 30 degrees
        self.arm.set_joint_value_target(current_joints)
        self.arm.go(wait=True)
        rospy.sleep(2)

    def run(self):
        self.move_to_zero()
        self.move_last_joint()

        # Shutdown MoveIt! properly
        moveit_commander.roscpp_shutdown()

if __name__ == "__main__":
    controller = MoveItController()
    controller.run()