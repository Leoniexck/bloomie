#!/usr/bin/env python3
import rospy
import serial  # Used to communicate with external microcontroller
from std_msgs.msg import String

class LightController:
    def __init__(self):
        rospy.init_node("light_controller", anonymous=True)

        # Serial connection to microcontroller (adjust `/dev/ttyUSB1` for your setup)
        self.serial_port = "/dev/ttyUSB0"
        self.baud_rate = 115200

        try:
            self.ser = serial.Serial(self.serial_port, self.baud_rate, timeout=1)
            rospy.loginfo(f"✅ Connected to microcontroller on {self.serial_port}")
        except serial.SerialException as e:
            rospy.logerr(f"❌ Failed to connect to microcontroller: {e}")
            self.ser = None

        # ROS Subscriber for LED commands
        self.sub = rospy.Subscriber("/led_control", String, self.led_callback)

    def led_callback(self, msg):
        """Handles incoming LED control messages and sends them to the microcontroller."""
        command = msg.data.lower()
        rospy.loginfo(f"📩 Received LED command: {command}")

        if self.ser:
            self.ser.write((command + "\n").encode())  # Send command via serial
            rospy.loginfo(f"📡 Sent command to microcontroller: {command}")

    def run(self):
        """Keep the node running."""
        rospy.spin()

if __name__ == "__main__":
    light_controller = LightController()
    light_controller.run()
