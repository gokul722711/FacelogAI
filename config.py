# config.py
from pathlib import Path

BASE_DIR = Path(__file__).parent.resolve()

HAAR_CASCADE = BASE_DIR / "haarcascade_frontalface_default.xml"

TRAIN_IMAGE_DIR = BASE_DIR / "TrainingImage"
TRAIN_LABEL_DIR = BASE_DIR / "TrainingImageLabel"
TRAIN_LABEL_FILE = TRAIN_LABEL_DIR / "Trainer.yml"

STUDENT_DETAILS_DIR = BASE_DIR / "StudentDetails"
STUDENT_DETAILS_FILE = STUDENT_DETAILS_DIR / "studentdetails.csv"

ATTENDANCE_DIR = BASE_DIR / "Attendance"

UI_IMAGE_DIR = BASE_DIR / "UI_Image"
# --- config.py ---

# Configuration settings for the Attendance System

# Define the log file path relative to the root directory
LOG_FILE = "logs/app.log"
# ensure directories exist
for p in (TRAIN_IMAGE_DIR, TRAIN_LABEL_DIR, STUDENT_DETAILS_DIR, ATTENDANCE_DIR, UI_IMAGE_DIR):
    p.mkdir(parents=True, exist_ok=True)
