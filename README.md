# Bloomie

## Overview
The `Bloomie` repository contains ROS nodes and scripts to control the MyCobot robotic arm. It provides functionality for gesture-based control, keyboard-based control, light management, and predefined postures.

## Features
- **Gesture-Based Control**: Move the robotic arm based on hand movement directions.
- **Keyboard Control**: Use keyboard inputs to control the robot's joints and LED lights.
- **Light Control**: Toggle and change light colors using ROS topics.
- **Predefined Postures**: Set the robotic arm to predefined positions.
- **MoveIt! Synchronization**: Sync joint states from MoveIt! with the real robot.

## Files
- `follow_move.py`: Subscribes to `/hand_direction` topic to control the robotic arm based on hand movement directions.
- `keyboard_move_light.py`: Provides keyboard-based control of joints and LED lights.
- `keyboard_move.py`: Offers basic keyboard-based joint control.
- `light_control.py`: Manages LED light toggling and color changes via ROS topics.
- `light.py`: Sends LED commands to an external microcontroller via serial communication.
- `move.py`: Handles gesture-based movement of the robotic arm.
- `posture_control.py`: Sets the robot to predefined postures using ROS topics.
- `postures.py`: Contains predefined postures for the robotic arm.
- `sync.py`: Synchronizes joint state data from ROS topics with the MyCobot robotic arm, ensuring real-time movement updates.

## Setup

### Prerequisites
Ensure you have the following installed:
- Python 3.x
- ROS (Robot Operating System)
- Required Python libraries: `pymycobot`, `pynput`, `rospy`, `std_msgs`

### Installation
1. Clone this repository:
- git clone <https://gitlab.lrz.de/pem-hri25/bloomie.git>
- cd bloomie

2. Install the required Python dependencies:
- pip install pymycobot pynput rospy std_msgs


3. Connect your MyCobot robotic arm to your system.

## Usage

### Running a Node
1. Start a ROS master node:
- roscore


2. Use gestures or keyboard inputs to control the robotic arm.
#### Gesture-based control:
- rosrun bloomie follow_move.py
- rosrun bloomie light_control.py
- rosrun bloomie light.py
- rosrun bloomie posture_control.py
- rosrun bloomie move.py

#### Keyboard-based control:
- rosrun bloomie keyboard_move_light.py
- rosrun bloomie keyboard move.py

### Topics Used

| Topic Name        | Type              | Description                                  |
|-------------------|-------------------|----------------------------------------------|
| `/hand_direction` | `Int32MultiArray` | Publishes hand movement directions.          |
| `/led_control`    | `String`          | Publishes LED commands (e.g., toggle, color).|
| `/posture_selection` | `Bool`         | Toggles between predefined postures.         |
| `/gesture_selection` | `String`       | Publishes detected gestures (e.g., up, down).|

### Predefined Postures

| Posture Name  | Joint Angles (Degrees)                  |
|---------------|-----------------------------------------|
| Posture 1     | `[0, 0, 0, 93, 0, -123]`               |
| Posture 2     | `[0, -20, -20, -5, 0.3, 63]`           |

---

## Troubleshooting

### MyCobot Not Detected
If you encounter an error stating that the MyCobot cannot be found:
1. Ensure the correct port is specified in your script (e.g., `/dev/ttyUSB0`).
2. Confirm that your system has permissions to access the port.
3. Verify that the MyCobot is powered on and connected properly.

### Dependencies Not Found
If Python dependencies are missing, ensure you’ve installed them using:
- pip install pymycobot pynput rospy std_msgs


