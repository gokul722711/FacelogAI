# model_training.py
import cv2
import numpy as np
from PIL import Image
from pathlib import Path
from utils import logger, show_popup
import config

def getImagesAndLabels(base_path=None):
    if base_path is None:
        base_path = config.TRAIN_IMAGE_DIR
    base_path = Path(base_path)

    image_paths = []
    for student_dir in base_path.iterdir():
        if not student_dir.is_dir():
            continue
        for f in student_dir.iterdir():
            if f.suffix.lower() in (".jpg", ".jpeg", ".png"):
                image_paths.append(f)

    faces = []
    ids = []
    for p in image_paths:
        try:
            pil_img = Image.open(p).convert("L")
            img_np = np.array(pil_img, 'uint8')
            parts = p.name.split("_")
            if len(parts) >= 2:
                try:
                    id_ = int(parts[1])
                except ValueError:
                    id_ = int(''.join(filter(str.isdigit, parts[1])) or 0)
            else:
                id_ = 0
            faces.append(img_np)
            ids.append(id_)
        except Exception as e:
            logger.warning("Failed to process image %s: %s", p, e)
    return faces, ids

def TrainImage(haarcascade_path=None, trainimage_path=None, trainimagelabel_path=None, text_widget=None, tts=None):
    if trainimagelabel_path is None:
        trainimagelabel_path = config.TRAIN_LABEL_FILE
    try:
        faces, Ids = getImagesAndLabels(trainimage_path)
        if not faces or not Ids:
            raise RuntimeError("No training images found. Please add faces first.")
        recognizer = cv2.face.LBPHFaceRecognizer_create()
        recognizer.train(faces, np.array(Ids))
        trainimagelabel_path.parent.mkdir(parents=True, exist_ok=True)
        recognizer.save(str(trainimagelabel_path))
        show_popup("Training", "Model trained successfully.")
        return True
    except Exception as e:
        logger.exception("Training failed")
        show_popup("Training failed", str(e))
        return False
