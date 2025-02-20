#!/usr/bin/env python3
from std_msgs.msg import Int32MultiArray  # Subscriber receives message as a list
from pymycobot.mycobot import MyCobot
import rospy
import time


class GestureControl:

    def __init__(self):
        # ---- Initialize ROS Node ---- #
        rospy.init_node("gesture_control", anonymous=True)
        
        # ---- Initialize MyCself.mc.send_angle(4, angles[4 - 2]) obot ---- #
        self.port = rospy.get_param("~port", "/dev/ttyACM1")  # Adjust your port
        self.baud = rospy.get_param("~baud", 115200)
        self.mc = MyCobot(self.port, self.baud)
        

        # ---- Movement Configuration ---- #
        self.speed = 20  # Adjust for slower movement (1-100)
        self.running = False  # Control flag


        # ---- ROS Subscriber ---- #
        self.subscriber = rospy.Subscriber("/hand_direction", Int32MultiArray, self.hand_direction_callback)
    

        # Define a threshold to filter out small noise in hand movement
        self.threshold = 5  # Adjust as needed
        self.rate = rospy.Rate(2)  # Log coordinates every 0.5 seconds (2 Hz)
        rospy.loginfo("GestureControl node started. Listening for hand direction commands.")
        #self.mc.release_all_servos()
        #self.move_to_zero()

    def joints_within_constraints(self):
        """Checks if all joints are within their allowed constraints."""
        angles = self.mc.get_angles()

        if not angles or not isinstance(angles, list):
            rospy.logwarn("Failed to retrieve angles or invalid data received.")
            return False  # Return False if angles cannot be retrieved

        # Ensure angles is a list with at least 6 elements
        if len(angles) < 6:
            rospy.logwarn(f"Incomplete angle data received: {angles}")
            return False

        # Check constraints for different joints
        horizontal_joints = (-90 < angles[1] < 90 and -90 < angles[5] < 90)
        vertical_joints = (-90 < angles[2] < 0 and -90 < angles[3] < 0 and -90 < angles[4] < 0)
        head_joint = (-10 < angles[6] < 10) if len(angles) > 6 else True

        return horizontal_joints and vertical_joints and head_joint

    def stop_movement(self):
        """Stops all movement."""
        self.running = False
        self.mc.jog_stop()
        rospy.loginfo("Movement stopped.")

    def move_to_zero(self):
            """Move all joints to zero position."""
            rospy.loginfo("Moving to zero position...")
            self.mc.send_angles([0, 0, 0, 0, 0, 0], self.speed)
            time.sleep(2)

    def log_coordinates(self):
            """Continuously logs the coordinates of MyCobot."""
            while not rospy.is_shutdown():
                coords = self.mc.get_coords()
                rospy.loginfo(f"Current Coordinates: {coords}")
                self.rate.sleep()

    def log_angles(self):
        while not rospy.is_shutdown():
                angles = self.mc.get_angles()
                rospy.loginfo(f"Current Angles: {angles}")
                self.rate.sleep()    
                

    def move_joint(self, joint_id, direction):
        """Move a joint in a direction with jog control."""
        self.running = True
        dir_value = 1 if direction == "up" or direction == "left" else 0  # 1 = Increase, 0 = Decrease
        rospy.loginfo(f"Moving Joint {joint_id} {'UP/LEFT' if dir_value == 1 else 'DOWN/RIGHT'} at speed {self.speed}.")
        self.mc.jog_angle(joint_id, dir_value, self.speed)


    def hand_direction_callback(self, msg: Int32MultiArray):
        angles = self.mc.get_angles()

        """Callback function to process hand movement vectors."""
        if len(msg.data) < 2:
            rospy.logwarn("Received invalid hand direction data.")
            return

        x, y = msg.data  # Extract movement direction values
        rospy.loginfo(f"Received movement vector: x={x}, y={y}")

        # Stop movement if hand movement is within the threshold
        if abs(x) < self.threshold and abs(y) < self.threshold:
            self.stop_movement()
            return

        #Move joints based on x and y direction
        if y > 0:
            self.mc.send_angle(4, angles[4] + 1, 20)  # Move Joint 4 Up
        elif y < 0:
            self.mc.send_angle(4, angles[4] -1, 20)  # Move Joint 4 Down

        if x > 0:
            self.mc.send_angle(1, angles[1] +1, 20)  # Move Joint 1 Right
        elif x < -self.threshold:
            self.mc.send_angle(1, angles[1] -1, 20)  # Move Joint 1 Left

    

    def run(self):
        """Run the node and log coordinates continuously."""
        rospy.spin()

if __name__ == "__main__":
    gesture_control = GestureControl()
    gesture_control.run()
