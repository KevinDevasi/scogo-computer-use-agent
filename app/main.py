import asyncio
import sys

from app.config import CONFIG
from app.state import SharedState
from app.observer import ScreenObserver
from app.voice import VoiceListener
from app.executor import ActionExecutor
from app.brain import AIBrain
from app.metrics import MetricsLogger

async def main():
    print("=" * 62)
    print(" SCOGO AI - LOCAL VOICE-CONTROLLED COMPUTER-USE AGENT")
    print("=" * 62)
    print("Safety: actions are restricted; PyAutoGUI corner fail-safe is enabled.")
    print("Stop with Ctrl+C. Move mouse to a screen corner to trigger fail-safe.\n")

    state = SharedState()
    observer = ScreenObserver(state, CONFIG.screen_fps, CONFIG.screen_change_threshold)
    voice = VoiceListener(state, CONFIG.whisper_model, CONFIG.whisper_device,
                          CONFIG.whisper_compute_type, CONFIG.audio_seconds,
                          CONFIG.audio_sample_rate)
    executor = ActionExecutor(state, CONFIG.action_delay)
    brain = AIBrain(state, CONFIG.ollama_host, CONFIG.ollama_model,
                    CONFIG.max_actions, MetricsLogger())

    tasks = [
        asyncio.create_task(observer.run(), name="screen-observer"),
        asyncio.create_task(voice.run(), name="voice-listener"),
        asyncio.create_task(brain.run(executor), name="ai-brain")
    ]
    try:
        await asyncio.gather(*tasks)
    finally:
        state.stop_event.set()
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n[main] stopped by user")
    except pyautogui.FailSafeException:
        print("\n[main] PyAutoGUI fail-safe triggered; stopped.")
