import asyncio
import os
import tempfile
import numpy as np
import sounddevice as sd
from scipy.io.wavfile import write
from faster_whisper import WhisperModel

class VoiceListener:
    def __init__(self, state, model_name="tiny.en", device="cpu", compute_type="int8",
                 seconds=3.5, sample_rate=16000):
        self.state = state
        self.seconds = seconds
        self.sample_rate = sample_rate
        print(f"[voice] loading Faster-Whisper model: {model_name}")
        self.model = WhisperModel(model_name, device=device, compute_type=compute_type)
        print("[voice] model ready")

    def record_transcribe(self):
        print(f"\n[voice] listening for up to {self.seconds:g} seconds...")
        audio = sd.rec(int(self.seconds * self.sample_rate),
                       samplerate=self.sample_rate, channels=1, dtype="int16")
        sd.wait()
        # Ignore near-silence so the app doesn't repeatedly infer on empty audio.
        if float(np.abs(audio.astype(np.int32)).mean()) < 90:
            return ""
        path = None
        try:
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
                path = f.name
            write(path, self.sample_rate, audio)
            segments, _ = self.model.transcribe(path, beam_size=1, vad_filter=True)
            return " ".join(s.text.strip() for s in segments).strip()
        finally:
            if path and os.path.exists(path):
                os.remove(path)

    async def run(self):
        while not self.state.stop_event.is_set():
            try:
                text = await asyncio.to_thread(self.record_transcribe)
                if text:
                    print(f"[voice] heard: {text}")
                    self.state.update_instruction(text)
            except Exception as exc:
                print(f"[voice] microphone/transcription error: {exc}")
                await asyncio.sleep(1)
