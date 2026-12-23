import csv
import os
import time
from datetime import datetime

class MetricsLogger:
    def __init__(self, path="benchmarks/results.csv"):
        self.path = path
        os.makedirs(os.path.dirname(path), exist_ok=True)
        self.needs_header = not os.path.exists(path) or os.path.getsize(path) == 0

    def record(self, instruction, inference_ms, action_count):
        with open(self.path, "a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            if self.needs_header:
                writer.writerow(["timestamp_utc", "instruction", "model_inference_ms", "planned_action_count"])
                self.needs_header = False
            writer.writerow([datetime.utcnow().isoformat(timespec="seconds") + "Z",
                             instruction, round(inference_ms, 2), action_count])
