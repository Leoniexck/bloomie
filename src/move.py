#!/usr/bin/env python3
import rospy
import sys
import moveit_commander
from geometry_msgs.msg import PoseStamped
from tf.transformations import quaternion_from_euler

class MoveItDemo:
    def __init__(self):
        # Initialize MoveIt! and ROS
        moveit_commander.roscpp_initialize(sys.argv)
        rospy.init_node("moveit_demo", anonymous=True)

        # Create MoveIt! scene and arm group
        self.scene = moveit_commander.PlanningSceneInterface()
        self.arm = moveit_commander.MoveGroupCommander("arm_group")

        # Reference frame
        self.reference_frame = "joint1"
        self.arm.set_pose_reference_frame(self.reference_frame)

        # Allow replanning
        self.arm.allow_replanning(True)

        # Set tolerances
        self.arm.set_goal_position_tolerance(0.01)
        self.arm.set_goal_orientation_tolerance(0.05)

    def move_to_pose(self):
        # Move to the initial position
        self.arm.set_named_target("init_pose")
        self.arm.go()
        rospy.sleep(2)

        # Define target pose
        target_pose = PoseStamped()
        target_pose.header.frame_id = self.reference_frame
        target_pose.header.stamp = rospy.Time.now()
        target_pose.pose.position.x = 0.132
        target_pose.pose.position.y = -0.150
        target_pose.pose.position.z = 0.075

        # Convert Euler angles to Quaternion
        quat = quaternion_from_euler(0, 1.0, 0)
        target_pose.pose.orientation.x = quat[0]
        target_pose.pose.orientation.y = quat[1]
        target_pose.pose.orientation.z = quat[2]
        target_pose.pose.orientation.w = quat[3]

        # Plan and execute movement
        self.arm.set_pose_target(target_pose)
        self.arm.go()
        rospy.sleep(2)

    def run(self):
        self.move_to_pose()

        # Shutdown MoveIt! properly
        moveit_commander.roscpp_shutdown()

if __name__ == "__main__":
    demo = MoveItDemo()
    demo.run()