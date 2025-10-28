# utils.py
import tkinter as tk
from tkinter import messagebox
import threading
import logging
import csv
from functools import wraps
from pathlib import Path
import config

# ------------------ LOGGER SETUP ------------------
logger = logging.getLogger("attendance_app")
handler = logging.StreamHandler()
fmt = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
handler.setFormatter(fmt)
if not logger.handlers:
    logger.addHandler(handler)
logger.setLevel(logging.INFO)

# ------------------ POPUP MESSAGES ------------------
def show_popup(title="Notification", message="Operation completed"):
    """Show an info popup in a background thread to avoid blocking UI threads."""
    def _popup():
        try:
            root = tk.Tk()
            root.withdraw()  # hide main window
            messagebox.showinfo(title, message, parent=root)
            root.destroy()
        except Exception as e:
            logger.warning("Popup failed: %s", e)
    threading.Thread(target=_popup, daemon=True).start()

# ------------------ CSV UTILITIES ------------------
def ensure_student_csv(header=("Enrollment", "Name")):
    STUDENT_DETAILS_FILE = config.STUDENT_DETAILS_FILE
    STUDENT_DETAILS_FILE.parent.mkdir(parents=True, exist_ok=True)
    if not STUDENT_DETAILS_FILE.exists():
        with open(STUDENT_DETAILS_FILE, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow(header)

def append_student_record(enrollment: str, name: str):
    ensure_student_csv()
    STUDENT_DETAILS_FILE = config.STUDENT_DETAILS_FILE
    enrollment, name = str(enrollment).strip(), str(name).strip()
    if not enrollment or not name:
        raise ValueError("Enrollment and Name are required")

    exists = False
    if STUDENT_DETAILS_FILE.exists():
        with open(STUDENT_DETAILS_FILE, "r", newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r.get("Enrollment") == enrollment:
                    exists = True
                    break

    if not exists:
        with open(STUDENT_DETAILS_FILE, "a", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow([enrollment, name])
        show_popup("Student Added", f"Student {name} ({enrollment}) added successfully.")
        logger.info(f"Added student: {name} ({enrollment})")
        return True

    show_popup("Duplicate Entry", f"Student {name} ({enrollment}) already exists.")
    logger.info(f"Duplicate entry ignored for: {name} ({enrollment})")
    return False

# ------------------ THREAD DECORATOR ------------------
def run_in_thread(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        t = threading.Thread(target=fn, args=args, kwargs=kwargs, daemon=True)
        t.start()
        return t
    return wrapper
