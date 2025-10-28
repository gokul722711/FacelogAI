# attendance_backend.py
import cv2
import pandas as pd
import datetime
import time
from pathlib import Path
from utils import logger, show_popup
import config

def _load_recognizer(path: Path):
    if not path.exists():
        raise FileNotFoundError("Trained model not found. Please train the model first.")
    recognizer = cv2.face.LBPHFaceRecognizer_create()
    recognizer.read(str(path))
    return recognizer

def _subject_filename(subject: str, when_ts: float = None):
    when_ts = when_ts or time.time()
    dt = datetime.datetime.fromtimestamp(when_ts)
    date = dt.strftime("%Y-%m-%d")
    timepart = dt.strftime("%H-%M-%S")
    subject_dir = Path(config.ATTENDANCE_DIR) / subject
    subject_dir.mkdir(parents=True, exist_ok=True)
    filename = f"{subject}_{date}_{timepart}.csv"
    return subject_dir / filename

def open_camera():
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        return None
    return cap

def run_attendance_stream(subject: str, frame_callback=None, status_callback=None, duration_seconds: int = 20):
    """
    Run recognition for duration_seconds. Calls frame_callback(bgr_frame) for GUI preview.
    Returns path to saved CSV.
    """
    subject = str(subject).strip()
    if not subject:
        raise ValueError("Subject required")
    if status_callback:
        status_callback("Loading recognizer...")
    recognizer = _load_recognizer(config.TRAIN_LABEL_FILE)
    face_cascade = cv2.CascadeClassifier(str(config.HAAR_CASCADE))
    if face_cascade.empty():
        logger.warning("Haar cascade failed to load; detection may be unreliable.")

    try:
        students_df = pd.read_csv(config.STUDENT_DETAILS_FILE)
    except Exception:
        students_df = pd.DataFrame(columns=["Enrollment", "Name"])

    attendance_df = pd.DataFrame(columns=["Enrollment", "Name"])

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        raise RuntimeError("Camera not available")
    if status_callback:
        status_callback("Camera opened. Starting capture...")

    start_time = time.time()
    timeout = start_time + duration_seconds
    FONT = cv2.FONT_HERSHEY_SIMPLEX

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = face_cascade.detectMultiScale(gray, scaleFactor=1.2, minNeighbors=5)
            for (x, y, w, h) in faces:
                face = gray[y:y+h, x:x+w]
                try:
                    Id, conf = recognizer.predict(face)
                except Exception as e:
                    logger.warning("Recognition error: %s", e)
                    Id, conf = -1, 999
                if conf < 70:
                    name_vals = students_df.loc[students_df["Enrollment"] == Id, "Name"].values if not students_df.empty else []
                    name_str = name_vals[0] if len(name_vals) > 0 else "Unknown"
                    attendance_df.loc[len(attendance_df)] = [Id, name_str]
                    label = f"{Id} - {name_str} ({int(conf)})"
                    color = (0, 255, 0)
                else:
                    label = "Unknown"
                    color = (0, 0, 255)
                cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)
                cv2.putText(frame, label, (x, y - 10), FONT, 0.8, color, 2)
            # push frame to GUI preview
            if frame_callback:
                frame_callback(frame.copy())
            # dedupe
            attendance_df = attendance_df.drop_duplicates(subset=["Enrollment"], keep="first")
            # break conditions
            if time.time() > timeout:
                break
            # small sleep
            time.sleep(0.02)
    finally:
        cap.release()

    if attendance_df.empty:
        if status_callback:
            status_callback("No faces recorded.")
        raise RuntimeError("No faces recorded for attendance")
    ts = time.time()
    out_file = _subject_filename(subject, ts)
    attendance_df[datetime.datetime.fromtimestamp(ts).strftime("%Y-%m-%d")] = 1
    attendance_df.to_csv(out_file, index=False)
    if status_callback:
        status_callback(f"Saved: {out_file}")
    show_popup("Attendance Saved", f"Attendance saved to\n{out_file}")
    return str(out_file)
