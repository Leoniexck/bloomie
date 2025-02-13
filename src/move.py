from pynput import keyboard
import time
import rospy
from pymycobot.mycobot import MyCobot

# Connection to MyCobot
PORT = "/dev/ttyUSB0"  # Change to /dev/ttyACM0 if needed
BAUD = 115200
ANGLE_STEP = 5  # Angle increment step

# Initialize the robot connection
mc = MyCobot(PORT, BAUD)

# Get the current joint angles from the robot
joint_angles = mc.get_angles()

# If `get_angles()` returns None or incorrect values, set default angles
if joint_angles is None or len(joint_angles) != 6:
    joint_angles = [0, 0, 0, 0, 0, 0]

print(f"Starting Joint Angles: {joint_angles}")

def move_robot():
    """Send updated joint angles to the robot and ensure it's active"""
    if mc.get_fresh_mode() == 1:
        print("⚠️ Robot is in free mode. Disabling...")
        mc.set_fresh_mode(0)
        time.sleep(0.5)

    if mc.is_paused():
        print("⚠️ Robot is paused. Resuming...")
        mc.resume()
        time.sleep(0.5)

    mc.send_angles(joint_angles, 10)
    print(f"New Joint Angles: {joint_angles}")

def reset_robot():
    """ Reset the robot to home position [0,0,0,0,0,0] """
    global joint_angles
    joint_angles = [0, 0, 0, 0, 0, 0]
    move_robot()
    print("🔄 Robot returned to home position!")

def on_press(key):
    """ Handle key press events and update joint angles """
    global joint_angles
    try:
        if key == keyboard.Key.up:
            joint_angles[0] += ANGLE_STEP
        elif key == keyboard.Key.down:
            joint_angles[0] -= ANGLE_STEP
        elif key == keyboard.Key.right:
            joint_angles[1] += ANGLE_STEP
        elif key == keyboard.Key.left:
            joint_angles[1] -= ANGLE_STEP
        elif key == keyboard.Key.space:  # Reset position when Space is pressed
            reset_robot()
        elif key.char == 'q':  # Exit on 'q'
            print("Exiting keyboard control...")
            return False  # Stops the keyboard listener
        move_robot()
    except AttributeError:
        pass

def keyboard_control():
    """ Start the ROS node and listen for keyboard input """
    rospy.init_node("mycobot_keyboard_control", anonymous=True)
    print("🎮 Control the robot with arrow keys.")
    print("🔄 Press 'Space' to reset to [0,0,0,0,0,0]")
    print("❌ Press 'Q' to exit.")

    with keyboard.Listener(on_press=on_press) as listener:
        listener.join()

if __name__ == "__main__":
    keyboard_control()
