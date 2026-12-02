
# GestureVolumeAI | Real-Time AI Hand Gesture Control System

## Project Overview

GestureVolumeAI is an AI-powered computer vision application
that enables touchless human-computer interaction through
real-time hand gesture recognition.

The system processes live webcam video, extracts 21 hand
landmarks using MediaPipe, and analyses hand movements
to execute operating system commands.

The application runs on standard CPU hardware without
requiring a dedicated GPU.

## Key Features

- Real-time hand gesture recognition
- 21-point hand landmark detection
- Touchless system volume control
- Screen brightness adjustment
- Gesture-based screenshot capture
- Real-time video data processing
- On-screen display (OSD)
- Offline gesture processing
- CPU-based execution

## Technologies Used

| Technology | Purpose |
|---|---|
| Python 3.10.11 | Core programming language |
| OpenCV | Real-time video processing |
| MediaPipe | Hand detection and landmark extraction |
| NumPy | Numerical and coordinate calculations |
| Pycaw | Windows system volume control |
| Comtypes | Windows COM API integration |
| Screen Brightness Control | Display brightness adjustment |
| Pillow | Screenshot capture |

## Gesture Controls

| Hand | Gesture | System Action |
|---|---|---|
| Right Hand | Spread thumb and index finger | Increase Volume |
| Right Hand | Pinch thumb and index finger | Decrease Volume |
| Right Hand | Index and middle finger gesture | Capture Screenshot |
| Left Hand | Open palm with thumb down | Increase Brightness |
| Left Hand | Closed fist | Decrease Brightness |

## System Architecture

    Webcam Input
         |
         v
    Video Frame Preprocessing
         |
         v
    MediaPipe Hand Detection
         |
         v
    21 Hand Landmark Extraction
         |
         v
    Feature Extraction and Data Processing
         |
         v
    Gesture Recognition
         |
         v
    System Action Mapping
         |
         v
    Volume / Brightness / Screenshot

## Installation and Setup

### System Requirements

- Windows 10 or Windows 11
- Python 3.10
- Functional webcam
- Compatible audio and display hardware
- No dedicated GPU required

### Step 1: Clone the Repository

    git clone https://github.com/harshaj21/Gesture-System-Control-AI.git

    cd Gesture-System-Control-AI

### Step 2: Create Virtual Environment

    py -3.10 -m venv .venv

### Step 3: Install Dependencies

    .venv\Scripts\python.exe -m pip install -r requirements.txt

### Step 4: Run the Application

    .venv\Scripts\python.exe app.py

The application activates the webcam and processes
hand gestures in real time.

## Project Structure

    GestureVolumeAI/
    |
    |-- app.py
    |-- requirements.txt
    |-- README.md
    |-- .gitignore
    |-- screenshots/

## Project Screenshots

Application screenshots demonstrating gesture recognition
and system control are available in the screenshots folder.

## Applications

- Touchless human-computer interaction
- Smart computer control
- Accessibility assistance
- Computer vision automation
- Contactless user interfaces

## Limitations

- Recognition accuracy depends on lighting conditions.
- Hand distance from the webcam may affect measurements.
- Brightness control depends on display compatibility.
- Gesture recognition may be affected by hand occlusion.

## Future Enhancements

- Dynamic gesture recognition using LSTM
- Depth-aware hand tracking
- Custom gesture configuration
- Improved gesture classification
- Enhanced accessibility features

## Skills Demonstrated

- Python Programming
- Artificial Intelligence
- Computer Vision
- Real-Time Data Processing
- Data Analysis
- Numerical Computing
- Feature Extraction
- Pattern Recognition
- Gesture Classification
- Problem-Solving

## Author

Harsha J

GitHub: https://github.com/harshaj21
