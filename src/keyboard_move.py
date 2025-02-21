#!/usr/bin/env python3
import rospy
import time
from pymycobot.mycobot import MyCobot
from pynput import keyboard 
from postures import PostureControl

# ---- Initialize MyCobot ---- #
rospy.init_node("mycobot_controller", anonymous=True)
port = rospy.get_param("~port", "/dev/ttyUSB1")  # Adjust your port
baud = rospy.get_param("~baud", 115200)
mc = MyCobot(port, baud)
pc = PostureControl(mc)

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
    "1": "posture1",   # Set Posture to 1
    "2": "posture2"    # Set Posture to 2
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
    print(mc.get_angles())

def on_press(key):
    """Handle key press events."""
    try:
        char = key.char  # Get character of the key pressed

        # If the key is for joint movement
        if char in key_bindings and isinstance(key_bindings[char], tuple):
            joint_id, direction = key_bindings[char]
            move_joint(joint_id, direction)

        # If the key is for setting a posture
        elif char in key_bindings and isinstance(key_bindings[char], str):
            posture = key_bindings[char]
            print(f"Setting posture: {posture}")
            pc.set_posture(posture)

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
    print("Press 1 for Posture 1, Press 2 for Posture 2.")
    print("Press SPACE to stop movement. Press 'q' to quit.\n")

    pc.set_posture("posture1")

    with keyboard.Listener(on_press=on_press, on_release=on_release) as listener:
        listener.join()  # Keep listening for key events

if __name__ == "__main__":
    keyboard_control()