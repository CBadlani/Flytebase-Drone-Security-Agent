
import cv2
from pathlib import Path


def extract_frames(video_path, output_folder, interval=5):

    output_folder = Path(output_folder)
    output_folder.mkdir(parents=True, exist_ok=True)

    cap = cv2.VideoCapture(str(video_path))

    if not cap.isOpened():
        raise ValueError("Could not open video")

    fps = cap.get(cv2.CAP_PROP_FPS)

    if fps <= 0:
        cap.release()
        raise ValueError("Invalid video FPS")

    frame_interval = int(fps * interval)

    frames = []
    frame_number = 0
    saved_count = 0

    while True:
        success, frame = cap.read()

        if not success:
            break

        if frame_number % frame_interval == 0:

            timestamp = frame_number / fps

            filename = f"frame_{saved_count + 1:04d}.jpg"
            frame_path = output_folder / filename

            cv2.imwrite(str(frame_path), frame)

            frames.append({
                "frame_number": saved_count + 1,
                "timestamp": round(timestamp, 2),
                "image_path": str(frame_path)
            })

            saved_count += 1

        frame_number += 1

    cap.release()

    return frames
