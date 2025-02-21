#!/usr/bin/env python3
import rospy
import time
from std_msgs.msg import Bool
from std_msgs.msg import String
from pymycobot.mycobot import MyCobot

class LightControl:
    def __init__(self):
        # ---- Initialize ROS Node ---- #
        rospy.init_node("light_control", anonymous=True)
        
        # ---- Initialize MyCobot ---- #
        self.port = rospy.get_param("~port", "/dev/ttyUSB1")  # Adjust your port
        self.baud = rospy.get_param("~baud", 115200)
        self.mc = MyCobot(self.port, self.baud)

        self.color_presets = {
            "5": "set_color 255 255 255",        # Toggle Light ON/OFF
            "6": "set_color 255 0 0",  # 🔴 Red
            "7": "set_color 0 0 255",  # 🔵 Blue
            "8": "set_color 255 165 0",  # 🟠 Orange
            "9": "set_color 0 255 0",  # 🟢 Green
            "0": "set_color 0 0 0"  # ⚫ Off
        }

        rospy.loginfo("LightControl node started.")

        self.subscriber = rospy.Subscriber("/light_selection", Bool, self.light_selection_callback)
        self.led_pub = rospy.Publisher("/led_control", String, queue_size=5)

    def setLight(self, light):
        if light:
            self.led_pub.publish(self.color_presets["5"])
        else:
            self.led_pub.publish(self.color_presets["0"])


    def light_selection_callback(self, msg):
        light = msg.data
        self.setLight(light)

    def run(self):
        """Keep the node running."""
        rospy.spin()

if __name__ == "__main__":
    pc = LightControl()
    pc.run()
    