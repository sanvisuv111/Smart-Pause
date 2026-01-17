Attention-Aware Smart Media Controller
Project Overview
This application utilizes computer vision techniques to automate media playback based on user engagement. By analyzing the user's facial orientation and gaze direction in real-time via a webcam, the system automatically pauses media playback when the user looks away and resumes it when attention returns to the screen.

The solution is implemented in Python, leveraging OpenCV for image processing and PyAutoGUI for system-level automation. It is designed to enhance the viewing experience by eliminating the need for manual interaction during interruptions.

Technical Architecture and Methodology
The core logic operates on a frame-by-frame analysis loop using Haar Feature-based Cascade Classifiers. The detection pipeline proceeds as follows:

Face Detection: The system first converts the video feed to grayscale and identifies the primary face within the frame using the haarcascade_frontalface_default.xml classifier.

Region of Interest (ROI) Isolation: Upon detecting a face, the algorithm isolates the facial region to optimize processing speed and accuracy for subsequent feature detection.

Eye Tracking and Gaze Estimation:

The system searches for eyes specifically within the facial ROI using haarcascade_eye.xml.

It calculates the horizontal center of the detected eyes and compares it relative to the horizontal center of the face.

Offset Calculation: An offset value is derived from the difference between the eye center and the face center. A higher offset indicates significant head rotation (looking away), while a lower offset indicates a frontal gaze.

Hysteresis Thresholding: To prevent rapid toggling (flickering) between states, the system employs two distinct thresholds:

LOOK_THRESHOLD_AWAY: The value required to trigger a "pause" action.

LOOK_THRESHOLD_BACK: A lower value required to resume playback.

Temporal Stability: A frame counter (STABILITY_FRAMES) ensures that a change in state is only registered if it persists for a specific number of consecutive frames, filtering out momentary noise or sensor glitches.

System Requirements
To execute this program, the following hardware and software components are required:

Hardware
Webcam: A standard integrated or external USB webcam (default index 0).

Processor: A modern CPU capable of real-time image processing.

Software and Dependencies
Python: Version 3.6 or higher.

OpenCV (opencv-python): Used for video capture, image manipulation, and Haar Cascade detection.

PyAutoGUI (pyautogui): Used to simulate keyboard presses (Spacebar) to control the media player.

Installation
Ensure Python is installed on your system.

Install the necessary dependencies via the terminal or command prompt:

Bash

pip install opencv-python pyautogui
Ensure the Haar Cascade XML files are accessible. Note that cv2.data.haarcascades typically handles this path automatically within the script.

Configuration
The script includes a configuration section at the top of the file allowing for calibration based on specific lighting conditions or camera setups.

LOOK_THRESHOLD_AWAY (Default: 100): Sensitivity for detecting when the user turns their head away. Lower this value to make the system more sensitive to small movements.

LOOK_THRESHOLD_BACK (Default: 50): The threshold required to register that the user has returned their gaze to the screen. This should generally be lower than the "Away" threshold to create a stable hysteresis loop.

FACE_MIN_SIZE (Default: 80): The minimum pixel size for a face to be detected. Increase this if the camera detects background objects as faces.

COOLDOWN (Default: 1.5): The minimum time interval (in seconds) between consecutive pause/play actions to prevent spamming the media player.

STABILITY_FRAMES (Default: 3): The number of consistent frames required to confirm a change in attention state.

Usage
Run the script using Python:

Bash

python attention_player_fixed.py
A window titled "Attention Aware Player" will appear, displaying the live video feed.

Visual Indicators:

Green Box: Indicates the detected face.

Yellow Boxes: Indicate detected eyes.

Status Text: Displays "WATCHING" (Green) or "LOOKING AWAY" (Red) based on real-time analysis.

Open your preferred media player (YouTube, Netflix, VLC, etc.) and ensure it is the active window.

The script will automatically press the Spacebar to pause when you look away and play when you look back.

To terminate the program, press 'q' while the video window is focused.

Limitations
Lighting: Haar Cascades require decent lighting to accurately detect facial features. Performance may degrade in low-light environments.

Eyewear: Users wearing thick-rimmed glasses may experience lower detection accuracy for the eyes.

Head Rotation: Extreme angles (up/down) may cause the face detector to lose tracking temporarily.
