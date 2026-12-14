 
# SMART GESTURE SYSTEM CONTROLLER

### Real-Time Hand Gesture-Based Computer Control Using Python, OpenCV and MediaPipe

A real-time hand gesture recognition system that allows users to interact with and control computer functionalities through natural hand movements. The system uses computer vision and hand landmark detection to recognize gestures and perform corresponding operations.


## Project Overview

The **Smart Gesture System Controller** is a Python-based application designed to provide a touch-free way of controlling computer operations using hand gestures.

The system captures live video through a webcam, detects hand landmarks using MediaPipe, and analyzes finger positions and movements to identify specific gestures.

Based on the recognized gesture, the system performs the corresponding computer operation, such as volume adjustment, brightness control, media playback control, and other supported actions.

The main objective is to create an intuitive, interactive, and real-time human-computer interaction system.

## Key Features

- **Real-Time Hand Detection:** Detects and tracks hand landmarks using a webcam.
- **Volume Control:** Adjusts system volume through hand gestures.
- **Brightness Control:** Controls screen brightness using a dedicated gesture.
- **Mute Control:** Enables mute functionality through gesture recognition.
- **Play/Pause Control:** Controls media playback.
- **Swipe Detection:** Recognizes directional hand movements.
- **Gesture Activation:** Supports activation and pause states.
- **Gesture Conflict Prevention:** Uses distinct finger configurations to minimize overlap between gesture commands.
- **Stable Gesture Recognition:** Uses gesture stability checks and cooldown mechanisms to reduce accidental triggers.

## Gesture Recognition

The system recognizes different hand configurations and movements to execute corresponding operations.

| Gesture | Hand Configuration | Operation |
| Volume Control | Thumb and index finger extended | Adjust system volume |
| Brightness Control | Thumb, index and middle fingers extended | Adjust screen brightness |
| Play/Pause | Index and pinky fingers extended; remaining fingers folded | Control media playback |
| Mute | All fingers folded | Toggle mute |
| Open Palm | All fingers extended | Swipe gesture recognition |
| Swipe Left | Open-palm movement towards the left | Directional action |
| Swipe Right | Open-palm movement towards the right | Directional action |
| Activate | Thumbs-up gesture | Activate gesture control |
| Pause | Thumbs-down gesture | Pause gesture control |

*Note: Gesture recognition depends on the hand configurations and movement rules implemented in the source code.*

## 🛠️ Technologies Used

**| Technology | Purpose |**
| Python | Core programming language |
| OpenCV | Webcam access and image processing |
| MediaPipe | Hand detection and landmark tracking |
| PyAutoGUI | System and media interaction |
| Computer Vision | Hand gesture analysis |
| NumPy | Numerical operations |

##  System Architecture

The application follows a modular architecture consisting of the following stages:

1. **Video Capture:** Captures real-time video frames through the webcam.
2. **Hand Detection:** Identifies the hand and extracts landmark coordinates.
3. **Gesture Recognition:** Analyzes finger positions and distances to classify gestures.
4. **Gesture Management:** Validates recognized gestures using stability and cooldown conditions.
5. **System Interaction:** Executes the corresponding computer operation.

### Processing Workflow

       Webcam Input
            |
            v
      Frame Capture
            |
            v
     Hand Detection
       (MediaPipe)
            |
            v
    Landmark Extraction
            |
            v
    Gesture Recognition
            |
            v
     Gesture Manager
            |
            v
     Action Execution
            |
     +------+------+
     |      |      |
   Volume Brightness Media
   Control Control  Control

##  Mathematical Concepts

The system uses geometric calculations to analyze hand landmarks.

**1. Euclidean Distance**

The distance between two hand landmarks is calculated using:

D = √((x₂ - x₁)² + (y₂ - y₁)²)

This helps determine the relative positions of fingertips.

**2. Landmark-Based Finger Analysis**

Finger configurations are identified by comparing landmark coordinates and their relative positions.

**3. Volume Mapping**

The distance between the thumb and index finger can be mapped to a volume range:

V = ((D - D_min) / (D_max - D_min)) × 100

The result is constrained to the supported volume range.

**4. Gesture Stability**

A gesture must remain consistent for a defined duration before an action is triggered. This helps minimize accidental recognition.

## Project Structure

Gesture_Controller/
│
├── main.py
│
├── src/
│   ├── hand_detector.py
│   ├── gesture_recognizer.py
│   └── gesture_manager.py
│
├── requirements.txt
├── .gitignore
└── README.md

## Installation and Setup

### Prerequisites

- Python 3.x
- Webcam
- Windows operating system
- Visual Studio Code (recommended)

### Step 1: Clone the Repository

git clone https://github.com/Thinker3261/Gesture_Controller.git

### Step 2: Navigate to the Project Directory

cd Gesture_Controller

### Step 3: Create a Virtual Environment

python -m venv venv

### Step 4: Activate the Virtual Environment

venv\Scripts\activate


### Step 5: Install Dependencies

pip install -r requirements.txt

### Step 6: Run the Application

python main.py

Allow webcam access when prompted.

Press **Q** to exit the application.

## Experimental Evaluation

The project is designed for real-time gesture recognition and system interaction.

Its performance can be evaluated based on:

- Gesture recognition consistency.
- Response time.
- Hand detection stability.
- Accuracy of volume and brightness adjustment.
- Resistance to unintended gesture activation.

*Note: Quantitative accuracy percentages and performance measurements are not included because controlled experimental measurements have not yet been established.*

## Future Improvements

- Support for multiple-hand gesture recognition.
- Customizable gesture configurations.
- Improved recognition under different lighting conditions.
- Integration with additional operating system functionalities.
- Improved gesture classification using machine learning.
- Support for additional operating systems.

## Author

**Ruhul Miya**

GitHub: https://github.com/Thinker3261
