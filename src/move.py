#!/usr/bin/env python3
import rospy
import sys
import moveit_commander
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint
import math
import termios
import tty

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

    def move_to_zero(self):
        """ Moves all joints to zero position """
        rospy.loginfo("Moving all joints to zero position...")
        zero_position = [0, 0, 0, 0, 0, 0]  # All joints to zero
        self.arm.set_joint_value_target(zero_position)
        self.arm.go(wait=True)
        rospy.sleep(2)
    
    def move_last_joint(self, direction):
        """ Moves the last joint based on keyboard input """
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

    def get_key(self):
        """ Reads a single character from keyboard without pressing enter """
        fd = sys.stdin.fileno()
        old_settings = termios.tcgetattr(fd)
        try:
            tty.setraw(fd)
            key = sys.stdin.read(1)

            if key == '\x1b' : key += sys.stdin.read(2)
            return key
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)

    def run(self):
        self.move_to_zero()
        self.move_last_joint()

        # Shutdown MoveIt! properly
        moveit_commander.roscpp_shutdown()

    def run(self):
        self.move_to_zero()  # Start by setting joints to zero
        rospy.loginfo("Use UP arrow (↑) to move last joint up, DOWN arrow (↓) to move down. Press ESC to exit.")

        while not rospy.is_shutdown():
            key = self.get_key()

            if key == 'q':  # ESC key to exit
                rospy.loginfo("Exiting...")
                break
            elif key == '\x1b[A':  # Up arrow key
                self.move_last_joint("up")
            elif key == '\x1b[B':  # Down arrow key
                self.move_last_joint("down")

        # Shutdown MoveIt! properly
        moveit_commander.roscpp_shutdown()

if __name__ == "__main__":
    controller = MoveItController()
    controller.run()