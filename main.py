import os
import time
from datetime import datetime

import cv2
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision as mp_vision

from gestures import detect_gesture
from effects import draw_charge, draw_kamehameha, draw_rasengan, draw_hud


MODEL_PATH = os.path.join(os.path.dirname(__file__), "hand_landmarker.task")


def build_landmarker():
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(
            f"Missing {MODEL_PATH}. Download it from "
            "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task"
        )
    options = mp_vision.HandLandmarkerOptions(
        base_options=mp_python.BaseOptions(model_asset_path=MODEL_PATH),
        running_mode=mp_vision.RunningMode.VIDEO,
        num_hands=2,
        min_hand_detection_confidence=0.6,
        min_hand_presence_confidence=0.5,
        min_tracking_confidence=0.5,
    )
    return mp_vision.HandLandmarker.create_from_options(options)


def main():
    landmarker = build_landmarker()

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        raise RuntimeError(
            "Could not open webcam. Grant camera permission to Terminal in "
            "System Settings > Privacy & Security > Camera."
        )

    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

    charge = 0
    firing_frames = 0
    start_ts = time.time()

    writer = None
    record_path = None
    rec_dir = os.path.join(os.path.dirname(__file__), "recordings")

    while True:
        ok, frame = cap.read()
        if not ok:
            break
        frame = cv2.flip(frame, 1)
        h, w = frame.shape[:2]

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        ts_ms = int((time.time() - start_ts) * 1000)
        result = landmarker.detect_for_video(mp_image, ts_ms)

        gesture, data = detect_gesture(result, w, h)

        if gesture == "kamehameha_charge":
            charge = min(100, charge + 3)
            draw_charge(frame, data, charge)
        elif gesture == "kamehameha_fire":
            if charge >= 25 or firing_frames > 0:
                draw_kamehameha(frame, data, charge)
                firing_frames = max(firing_frames, 6)
                charge = max(0, charge - 4)
            else:
                draw_charge(frame, {"mid": data["mid"]}, charge)
        elif gesture == "rasengan":
            draw_rasengan(frame, data)
            charge = 0
        else:
            charge = max(0, charge - 2)

        if firing_frames > 0 and gesture != "kamehameha_fire":
            firing_frames -= 1

        draw_hud(frame, gesture, charge, recording=writer is not None)

        if writer is not None:
            writer.write(frame)

        cv2.imshow("Anime Hand Gesture  -  DBZ / Naruto", frame)

        key = cv2.waitKey(1) & 0xFF
        if key in (ord("q"), 27):
            break
        if key == ord("r"):
            if writer is None:
                os.makedirs(rec_dir, exist_ok=True)
                record_path = os.path.join(
                    rec_dir, f"anime_{datetime.now():%Y%m%d_%H%M%S}.mp4"
                )
                fourcc = cv2.VideoWriter_fourcc(*"mp4v")
                writer = cv2.VideoWriter(record_path, fourcc, 24.0, (w, h))
                print(f"[rec] recording -> {record_path}")
            else:
                writer.release()
                print(f"[rec] saved -> {record_path}")
                writer = None
                record_path = None

    if writer is not None:
        writer.release()
        print(f"[rec] saved -> {record_path}")
    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
