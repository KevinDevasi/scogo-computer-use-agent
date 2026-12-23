import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

@dataclass
class Config:
    ollama_host: str = os.getenv("OLLAMA_HOST", "http://localhost:11434").rstrip("/")
    ollama_model: str = os.getenv("OLLAMA_MODEL", "qwen2.5vl:3b")
    whisper_model: str = os.getenv("WHISPER_MODEL", "tiny.en")
    whisper_device: str = os.getenv("WHISPER_DEVICE", "cpu")
    whisper_compute_type: str = os.getenv("WHISPER_COMPUTE_TYPE", "int8")
    screen_fps: float = float(os.getenv("SCREEN_FPS", "3"))
    screen_change_threshold: float = float(os.getenv("SCREEN_CHANGE_THRESHOLD", "2.0"))
    audio_seconds: float = float(os.getenv("AUDIO_SECONDS", "3.5"))
    audio_sample_rate: int = int(os.getenv("AUDIO_SAMPLE_RATE", "16000"))
    action_delay: float = float(os.getenv("ACTION_DELAY", "0.05"))
    max_actions: int = int(os.getenv("MAX_ACTIONS_PER_RESPONSE", "6"))

CONFIG = Config()
