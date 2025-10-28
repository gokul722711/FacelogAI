# recog_stream.py
import cv2
import time
from pathlib import Path
from utils import append_student_record, show_popup, logger
import config
import numpy as np

def run_capture_stream(enrollment, name, frame_callback=None, status_callback=None, haarcascade_path=None, trainimage_path=None, max_samples=50, timeout_seconds=120):
    """
    Stream from camera, detect faces, save face crops until max_samples or timeout.
    Calls frame_callback(bgr_frame) repeatedly to let GUI render preview.
    Returns the folder path where images were saved.
    """
    enrollment = str(enrollment).strip()
    name = str(name).strip()
    if enrollment == "" or name == "":
        raise ValueError("Enrollment & Name required")

    if trainimage_path is None:
        trainimage_path = config.TRAIN_IMAGE_DIR
    else:
        trainimage_path = Path(trainimage_path)

    detector = cv2.CascadeClassifier(str(config.HAAR_CASCADE))
    if detector.empty():
        logger.warning("Haar cascade failed to load; detection may be unreliable.")

    person_dir = Path(trainimage_path) / f"{enrollment}_{name}"
    person_dir.mkdir(parents=True, exist_ok=True)

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        if status_callback:
            status_callback("Camera not available")
        raise RuntimeError("Camera not available")

    sample_num = 0
    start_time = time.time()

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = detector.detectMultiScale(gray, scaleFactor=1.3, minNeighbors=5)
            for (x, y, w, h) in faces:
                sample_num += 1
                face_crop = gray[y:y+h, x:x+w]
                filename = f"{name}_{enrollment}_{sample_num}.jpg"
                out_path = person_dir / filename
                cv2.imwrite(str(out_path), face_crop)
                if status_callback:
                    status_callback(f"Saved {sample_num}/{max_samples}")
                if sample_num >= max_samples:
                    break
            # send frame to GUI (BGR)
            if frame_callback:
                frame_callback(frame.copy())
            # stop conditions
            if sample_num >= max_samples:
                break
            if time.time() - start_time > timeout_seconds:
                if status_callback:
                    status_callback("Capture timeout")
                break
            # small sleep to reduce CPU
            time.sleep(0.02)
    finally:
        cap.release()

    append_student_record(enrollment, name)
    result_msg = f"Images saved for {enrollment} - {name} (count={sample_num})"
    if status_callback:
        status_callback(result_msg)
    else:
        show_popup("Capture complete", result_msg)
    return str(person_dir)
