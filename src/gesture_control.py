#!/usr/bin/env python3
import rospy
import time
import threading
from std_msgs.msg import String  # Import ROS message type
from pymycobot.mycobot import MyCobot

class GestureControl:
    def __init__(self):
        # ---- Initialize ROS Node ---- #
        rospy.init_node("gesture_control", anonymous=True)
        
        # ---- Initialize MyCobot ---- #
        self.port = rospy.get_param("~port", "/dev/ttyUSB1")  # Adjust your port
        self.baud = rospy.get_param("~baud", 115200)
        self.mc = MyCobot(self.port, self.baud)

        # ---- Movement Configuration ---- #
        self.speed = 20  # Adjust for slower movement (1-100)
        self.running = False  # Control flag
        self.fist_detected = False  # Prevent multiple triggers of fist detection
        self.last_command = None  # Stores the last movement command
        self.last_command_time = 0  # Timestamp of the last command
        self.command_cooldown = 0.3  # Process new commands every 0.3s (300ms)

        # ---- Active Movement Tracking ---- #
        self.active_movement = False  # Keeps track of movement status
        self.movement_thread = None  # Thread to handle continuous jog motion

        # ---- ROS Subscriber ---- #
        self.subscriber = rospy.Subscriber("/gesture_selection", String, self.hand_direction_callback)
        
        rospy.loginfo("GestureControl node started. Listening for hand direction commands.")

    def move_joint(self, joint_id, direction):
        """Continuously move a joint in a direction with jog control."""
        self.running = True
        dir_value = 1 if direction == "down" or direction == "right" else 0  # 1 = Increase, 0 = Decrease
        rospy.loginfo(f"Moving Joint {joint_id} {'DOWN/LEFT' if dir_value == 1 else 'UP/RIGHT'} at speed {self.speed}.")

        # Prevent duplicate movement threads
        if self.active_movement:
            return

        self.active_movement = True

        def jog_movement():
            """Threaded movement execution"""
            while self.active_movement:
                self.mc.jog_angle(joint_id, dir_value, self.speed)
                time.sleep(0.1)  # Small delay to allow continuous smooth movement

        # Start a separate thread for jogging
        self.movement_thread = threading.Thread(target=jog_movement)
        self.movement_thread.start()

    def stop_movement(self):
        """Stops all movement."""
        if self.running:
            self.running = False
            self.active_movement = False  # Stop the movement thread
            if self.movement_thread:
                self.movement_thread.join()  # Ensure thread stops safely
            self.mc.jog_stop()
            rospy.loginfo("Movement stopped.")

    def move_to_zero(self):
        """Move all joints to zero position."""
        rospy.loginfo("Moving to zero position...")
        self.stop_movement()  # Ensure no movement is active before sending angles
        self.mc.send_angles([0, 0, 0, 0, 0, 0], self.speed)
        time.sleep(2)  # Wait for motion to complete

    def hand_direction_callback(self, msg):
        """Callback function to process received direction (e.g., "up", "down", "fist", "none")."""
        direction = msg.data.lower()
        current_time = time.time()

        # Ignore repeated commands unless cooldown has passed
        if direction == self.last_command and (current_time - self.last_command_time) < self.command_cooldown:
            return  # Ignore repeated commands

        self.last_command = direction  # Update last command
        self.last_command_time = current_time  # Update last command time

        # Stop movement if "none" is received
        if direction == "none":
            self.stop_movement()
            return

        # Move joints based on direction
        if direction == "up":
            self.move_joint(4, "up")  # Move Joint 4 Up
        elif direction == "down":
            self.move_joint(4, "down")  # Move Joint 4 Down
        elif direction == "left":
            self.move_joint(1, "left")  # Move Joint 1 Left
        elif direction == "right":
            self.move_joint(1, "right")  # Move Joint 1 Right

    def run(self):
        """Keep the node running."""
        rospy.spin()

if __name__ == "__main__":
    gesture_control = GestureControl()
    gesture_control.run()