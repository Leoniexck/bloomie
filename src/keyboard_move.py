#!/usr/bin/env python3
import rospy
import time
from pymycobot.mycobot import MyCobot
from pynput import keyboard  # Non-root key listener

# ---- Initialize MyCobot ---- #
rospy.init_node("mycobot_controller", anonymous=True)
port = rospy.get_param("~port", "/dev/ttyUSB0")  # Adjust your port
baud = rospy.get_param("~baud", 115200)
mc = MyCobot(port, baud)

# ---- Movement Configuration ---- #
speed = 20  # Adjust for slower movement (1-100)
running = False  # Control flag

# ---- Key Bindings ---- #
key_bindings = {
    "w": (1, "up"),    # Move Joint 1 Up
    "s": (1, "down"),  # Move Joint 1 Down
    "e": (2, "up"),    # Move Joint 2 Up
    "d": (2, "down"),  # Move Joint 2 Down
    "r": (3, "up"),    # Move Joint 3 Up
    "f": (3, "down"),  # Move Joint 3 Down
    "t": (4, "up"),    # Move Joint 4 Up
    "g": (4, "down"),  # Move Joint 4 Down
    "y": (5, "up"),    # Move Joint 5 Up
    "h": (5, "down"),  # Move Joint 5 Down
    "u": (6, "up"),    # Move Joint 6 Up
    "j": (6, "down"),  # Move Joint 6 Down
}

def move_joint(joint_id, direction):
    """Move a joint smoothly in a direction with jog control."""
    global running
    running = True
    dir_value = 1 if direction == "up" else 0  # 1 = Increase, 0 = Decrease
    print(f"Moving Joint {joint_id} {'UP' if direction == 'up' else 'DOWN'} at speed {speed}.")
    mc.jog_angle(joint_id, dir_value, speed)

def stop_movement():
    """Stops all joint movement."""
    global running
    running = False
    mc.jog_stop()
    print("Movement stopped.")

def on_press(key):
    """Handle key press events."""
    try:
        char = key.char  # Get character of the key pressed
        if char in key_bindings:
            joint_id, direction = key_bindings[char]
            move_joint(joint_id, direction)
        elif char == " ":
            stop_movement()
        elif char == "q":
            stop_movement()
            print("Exiting control mode.")
            return False  # Stop listener and exit
    except AttributeError:
        pass  # Ignore special keys

def on_release(key):
    """Handle key release events to stop movement."""
    try:
        char = key.char
        if char in key_bindings:
            stop_movement()
    except AttributeError:
        pass  # Ignore special keys

def keyboard_control():
    """Start listening for keyboard events."""
    print("\n### MyCobot Keyboard Control ###")
    print("Use W/S, E/D, R/F, T/G, Y/H, U/J to control joints 1-6.")
    print("Press SPACE to stop movement. Press 'q' to quit.\n")

    with keyboard.Listener(on_press=on_press, on_release=on_release) as listener:
        listener.join()  # Keep listening for key events

if __name__ == "__main__":
    keyboard_control()