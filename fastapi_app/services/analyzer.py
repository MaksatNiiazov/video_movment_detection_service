import tempfile
import time
from pathlib import Path

import cv2
import numpy as np
from fastapi import UploadFile


class VideoAnalyzer:
    def __init__(self, movement_threshold: float = 25.0, min_motion_frames: int = 3) -> None:
        self.movement_threshold = movement_threshold
        self.min_motion_frames = min_motion_frames

    async def analyze(self, upload_file: UploadFile) -> tuple[bool, float]:
        start = time.monotonic()
        movement_detected = await self._has_movement(upload_file)
        processing_time = time.monotonic() - start
        return movement_detected, processing_time

    async def _has_movement(self, upload_file: UploadFile) -> bool:
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            content = await upload_file.read()
            tmp.write(content)
            temp_path = Path(tmp.name)

        cap = cv2.VideoCapture(str(temp_path))
        previous_frame: np.ndarray | None = None
        motion_counter = 0

        try:
            while True:
                success, frame = cap.read()
                if not success:
                    break

                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                gray = cv2.GaussianBlur(gray, (21, 21), 0)

                if previous_frame is None:
                    previous_frame = gray
                    continue

                frame_delta = cv2.absdiff(previous_frame, gray)
                thresh = cv2.threshold(frame_delta, 25, 255, cv2.THRESH_BINARY)[1]
                motion_pixels = cv2.countNonZero(thresh)

                if motion_pixels > self.movement_threshold * 100:
                    motion_counter += 1
                    if motion_counter >= self.min_motion_frames:
                        return True

                previous_frame = gray

            return False
        finally:
            cap.release()
            if temp_path.exists():
                temp_path.unlink()


analyzer = VideoAnalyzer()
