#!/usr/bin/env python3
import rospy
import time
from pymycobot.mycobot import MyCobot
from pynput import keyboard
from postures import PostureControl
from std_msgs.msg import String  # Import ROS message type for LED control

# ---- Initialize ROS Node ---- #
rospy.init_node("mycobot_controller", anonymous=True)

# ---- Initialize MyCobot ---- #
port = rospy.get_param("~port", "/dev/ttyACM0")  # Adjust your port if necessary
baud = rospy.get_param("~baud", 115200)
mc = MyCobot(port, baud)
pc = PostureControl(mc)

# ---- Movement Configuration ---- #
speed = 20  # Movement speed (1-100)
running = False  # Control flag

# ---- LED Control Variables ---- #
brightness = 255  # Start at full brightness (0-255)

# ---- ROS Publisher for LED control ---- #
led_pub = rospy.Publisher("/led_control", String, queue_size=5)
rospy.sleep(1)  # Allow time for the publisher to register

# ---- Preset Colors ---- #
color_presets = {
    "5": "toggle",        # Toggle Light ON/OFF
    "6": "set_color 255 0 0",  # 🔴 Red
    "7": "set_color 0 0 255",  # 🔵 Blue
    "8": "set_color 255 165 0",  # 🟠 Orange
    "9": "set_color 0 255 0",  # 🟢 Green
    "0": "set_color 0 0 0"  # ⚫ Off
}

# ---- Move Joint Function ---- #
def move_joint(joint_id, direction):
    """Move a joint in a direction using jog control."""
    global running
    running = True
    dir_value = 1 if direction == "up" else 0  # 1 = Increase, 0 = Decrease
    print(f"🎯 Moving Joint {joint_id} {'UP' if direction == 'up' else 'DOWN'} at speed {speed}.")
    mc.jog_angle(joint_id, dir_value, speed)

# ---- Stop Movement ---- #
def stop_movement():
    """Stops all joint movement."""
    global running
    if running:
        running = False
        mc.jog_stop()
        print("🛑 Movement stopped.")

# ---- LED Control Function ---- #
def control_led(command):
    """Publish LED control command to ROS topic."""
    led_pub.publish(command)
    print(f"💡 LED Command Sent: {command}")

# ---- Adjust Brightness ---- #
def adjust_brightness(increase=True):
    """Increase or decrease LED brightness"""
    global brightness
    step = 25  # Change brightness by 25 per step

    if increase:
        brightness = min(brightness + step, 255)  # Ensure it doesn't go above 255
    else:
        brightness = max(brightness - step, 0)    # Ensure it doesn't go below 0

    led_pub.publish(f"brightness {brightness}")  # Send brightness update
    print(f"💡 Brightness set to: {brightness}")

# ---- Keyboard Press Handler ---- #
def on_press(key):
    """Handle key press events."""
    try:
        char = key.char  # Get character of key pressed

        # ---- Joint Movement ---- #
        if char in "wsedrftgyhuj":
            move_joint({"w": (1, "up"), "s": (1, "down"), "e": (2, "up"), "d": (2, "down"),
                        "r": (3, "up"), "f": (3, "down"), "t": (4, "up"), "g": (4, "down"),
                        "y": (5, "up"), "h": (5, "down"), "u": (6, "up"), "j": (6, "down")}[char])

        # ---- LED Controls (Using Predefined Colors) ---- #
        elif char in color_presets:
            control_led(color_presets[char])

        # ---- Brightness Control ---- #
        elif char == "i": adjust_brightness(True)   # Increase Brightness
        elif char == "k": adjust_brightness(False)  # Decrease Brightness

        # ---- Stop Movement ---- #
        elif char == " ":
            stop_movement()

        # ---- Quit ---- #
        elif char == "q":
            stop_movement()
            print("🚪 Exiting control mode.")
            return False  # Stop listener

    except AttributeError:
        pass  # Ignore special keys

# ---- Main Control Function ---- #
def keyboard_control():
    """Start listening for keyboard events."""
    print("\n### 🦾 MyCobot Keyboard Control ###")
    print("🎮 Use W/S, E/D, R/F, T/G, Y/H, U/J to control joints 1-6.")
    print("📌 Press 1 for Posture 1, Press 2 for Posture 2.")
    print("💡 LED Controls: Press 5 (Toggle), 6 (Red), 7 (Blue), 8 (Off), 9 (Green), 0 (Orange)")
    print("🔆 Brightness Control: Press I (Increase), K (Decrease)")
    print("🔄 Press SPACE to stop movement.")
    print("❌ Press Q to quit.\n")

    # Set initial posture
    pc.set_posture("posture1")

    with keyboard.Listener(on_press=on_press) as listener:
        listener.join()

# ---- Run Script ---- #
if __name__ == "__main__":
    keyboard_control()
