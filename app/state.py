import asyncio
from dataclasses import dataclass, field
import time
from typing import Optional
import numpy as np

@dataclass
class SharedState:
    latest_frame: Optional[np.ndarray] = None
    frame_version: int = 0
    latest_instruction: str = ""
    instruction_version: int = 0
    instruction_time: float = 0.0
    stop_event: asyncio.Event = field(default_factory=asyncio.Event)
    changed: asyncio.Event = field(default_factory=asyncio.Event)
    inference_lock: asyncio.Lock = field(default_factory=asyncio.Lock)

    def update_frame(self, frame):
        self.latest_frame = frame
        self.frame_version += 1
        self.changed.set()

    def update_instruction(self, instruction: str):
        self.latest_instruction = instruction.strip()
        self.instruction_version += 1
        self.instruction_time = time.perf_counter()
        self.changed.set()
