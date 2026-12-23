import asyncio
import time
import cv2
import mss
import numpy as np

class ScreenObserver:
    def __init__(self, state, fps=3, threshold=2.0):
        self.state = state
        self.interval = 1.0 / max(0.2, fps)
        self.threshold = threshold
        self.previous_gray = None

    @staticmethod
    def capture():
        # Capture the primary display. MSS returns BGRA pixels.
        with mss.mss() as sct:
            monitor = sct.monitors[1]
            shot = np.asarray(sct.grab(monitor))
        return cv2.cvtColor(shot, cv2.COLOR_BGRA2BGR)

    def changed(self, frame):
        # Resize for inexpensive change detection; keep full frame for model input.
        small = cv2.resize(frame, (320, 180))
        gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
        if self.previous_gray is None:
            self.previous_gray = gray
            return True
        delta = float(np.mean(cv2.absdiff(gray, self.previous_gray)))
        self.previous_gray = gray
        return delta >= self.threshold

    async def run(self):
        print("[screen] observing desktop")
        while not self.state.stop_event.is_set():
            started = time.perf_counter()
            try:
                frame = await asyncio.to_thread(self.capture)
                if self.changed(frame):
                    self.state.update_frame(frame)
            except Exception as exc:
                print(f"[screen] capture error: {exc}")
                await asyncio.sleep(1)
            elapsed = time.perf_counter() - started
            await asyncio.sleep(max(0, self.interval - elapsed))
