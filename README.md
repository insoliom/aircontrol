# Air Control

Air Control is a gesture-based mouse and keyboard control system built with Python, MediaPipe, OpenCV, and PySide6.

It allows you to control your mouse and type using hand gestures captured from your webcam.

## 🚀 Features

- Hand tracking using MediaPipe
- Gesture-based mouse control
- Virtual gesture keyboard
- Customizable pinch sensitivity
- Overlay window with live camera preview
- Multiple profiles system
- Configurable mouse & keyboard hand assignment
- Smooth mouse movement
- Dark UI interface

---

## 📦 Requirements

- Python 3.10+
- Webcam
- Windows (recommended)

Install dependencies:

```bash

pip install -r requirements.txt

```

## 🧠 How It Works

The system uses **MediaPipe Hand Landmarker** to detect both hands in real time.

You can assign:

- One hand for mouse control  
- One hand for keyboard typing  

Mouse actions are triggered using pinch gestures.  
Keyboard typing is performed using virtual on-screen keys.

The camera feed is processed in real-time and rendered in a transparent overlay window.

## ▶️ Run the Project

```bash
python main.py
```

## ⚙️ Profiles

Profiles are stored inside:

/configs

You can:

- Create new profiles  
- Load existing profiles  
- Modify sensitivity  
- Adjust overlay size & position  
- Change mouse/keyboard hand assignment  

All profile data is saved as JSON files.

---

## 🖱 Mouse Controls

Configurable in profile:

- Left click  
- Right click  
- Hold left  
- Hold right  

All actions are triggered via pinch gestures between thumb and fingers.

Mouse movement uses smoothing and dynamic range normalization for natural control.

---

## ⌨ Keyboard Controls

Supports:

- Typing letters  
- Space  
- Backspace  
- Hover activation delay  
- Key cooldown protection  

Typing is activated by hovering over a virtual key and performing a pinch gesture.

---

## 🛠 Project Structure

main.py # Entry point
ui.py # Main GUI
engine.py # Gesture engine thread
mouse.py # Mouse control logic
keyboard.py # Virtual keyboard logic
overlay.py # Overlay window
config_manager.py # Profile manager
configs/ # Profile JSON files
