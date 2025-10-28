# FACELOG AI - Intelligent Attendance System

A modern, offline desktop attendance system that uses face recognition (LBPH) with a polished **CustomTkinter** UI.  
Capture training samples, train an LBPH recognizer, take attendance from a live camera feed, and generates per-subject attendance summaries (CSV).

---

## Table of contents
- [Features](#features)  
- [Quick Start](#quick-start)  
- [Usage (GUI flow)](#usage-gui-flow)      
- [Configuration](#configuration)  
- [Dependencies](#dependencies)  
- [Troubleshooting & Tips](#troubleshooting--tips)  
- [Design notes & limitations](#design-notes--limitations)  

---

# Features
- 🎯 **Modern CustomTkinter UI** with tabs for:
  - Register New Student  
  - Capture Images  
  - Train Model  
  - Take Attendance  
  - View Attendance  
  - Manual CSV Entry  
- 🧠 **LBPH (Local Binary Patterns Histograms)** face recognition for offline, real-time identification.
- 📷 **Camera-based live detection** using Haar Cascade frontal face classifiers.  
- 💾 **Auto-save attendance** per subject in timestamped CSV files:
- 📊 **Attendance summary generation** and percentage calculations in `attendance_summary.csv`.
- 🧩 **Threaded operations** for smooth UI and responsive camera handling.
- 🛠️ **Manual correction mode** to edit attendance files offline.
- 🔐 **Completely offline operation** — no cloud or internet dependency.

---

# Quick Start
### Install dependencies
pip install -r requirements.txt

### Run the application
python attendance.py

# Usage (GUI Flow)

### 🧍‍♂️ Register Student
- Enter **student name**, **roll number**, and **subject**.  
- Click **“Capture Images”** to collect 20–30 samples per student.  
  > 💡 Ensure good lighting and proper face alignment for better accuracy.

### 🧠 Train Model
- Click **“Train Images”** to train the LBPH recognizer using captured samples.  
- A model file `Trainer.yml` will be generated inside the `TrainingImageLabel/` folder.

### 🎥 Take Attendance
- Select the **subject** and start the **camera**.  
- The system detects faces in real time and automatically logs attendance with timestamps.

### 📊 View Attendance / Manual Entry
- View per-subject attendance reports.  
- Use the **Manual Entry** tab to correct or add attendance records offline.

---

# Configuration

| Parameter | Location | Description |
|------------|-----------|-------------|
| **Haar Cascade** | `haarcascade_frontalface_default.xml` | Used for face detection |
| **Recognizer model** | `TrainingImageLabel/Trainer.yml` | Trained LBPH model data |
| **Dataset path** | `TrainingImage/` | Stores cropped face samples |
| **Attendance CSVs** | `Attendance/<subject>/` | Individual subject attendance logs |

---

# Dependencies
-numpy==1.26.0
-opencv-contrib-python==4.8.1.78
-pandas==2.2.0
-openpyxl==3.1.2
-Pillow==10.1.0
-pyttsx3==2.90
-customtkinter==6.0.0


> 📝 **Note:**  
> - If you face camera-related issues, ensure that the correct OpenCV build (`opencv-contrib-python`) is installed and the webcam is accessible.

---

# Troubleshooting & Tips

| Issue | Possible Fix |
|-------|---------------|
| ❌ **No module named 'cv2.face'** | Install `opencv-contrib-python` instead of `opencv-python`. |
| 📸 **Camera not opening** | Check webcam permissions or close other apps using the camera. |
| ⚠️ **Recognizer fails to identify** | Re-capture images under consistent lighting and clear frontal face view. |
| 🧾 **Attendance CSV missing columns** | Ensure all registration fields are filled before capturing. |
| 🔄 **Old data not refreshing** | Restart the app after retraining a new model. |

---

# Design Notes & Limitations

- ⚙️ Works completely **offline** — no internet or cloud dependencies.  
- 💡 **LBPH recognizer** performs well for small to medium datasets but may show reduced accuracy under poor lighting or side angles.  
- 🎨 **CustomTkinter UI** provides a modern aesthetic but can slightly increase load time.  
- 🧵 Video capture runs in the main thread — may cause slight lag on low-end systems.

---
