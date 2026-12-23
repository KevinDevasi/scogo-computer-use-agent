import asyncio
import base64
import json
import time
from io import BytesIO

import cv2
import requests

SYSTEM_PROMPT = '''You are a careful desktop automation planner. You receive a screenshot and one user instruction.
Return ONLY valid JSON with this exact shape:
{"actions":[{"type":"click","x":100,"y":200},{"type":"type","text":"hello"}],"reason":"short explanation"}
Allowed action types:
- click: x and y pixel coordinates in the screenshot
- double_click: x and y
- right_click: x and y
- type: text
- press: key (examples: enter, esc, tab)
- hotkey: keys (array, examples: ["ctrl","l"])
- scroll: amount (positive means up, negative means down)
- wait: seconds (0 to 2)
- done: no extra fields
Never output shell commands, scripts, passwords, purchases, or destructive actions.
Never click a submit, purchase, delete, send, or irreversible confirmation button without asking the user first.
If the request is unclear or the screenshot is insufficient, return {"actions":[],"reason":"ask the user for clarification"}.
Use at most the requested action sequence needed. Coordinates must be within the screenshot dimensions.
'''

class AIBrain:
    def __init__(self, state, host, model, max_actions=6, csv_logger=None):
        self.state, self.host, self.model = state, host, model
        self.max_actions = max_actions
        self.csv_logger = csv_logger
        self.last_instruction_version = 0

    @staticmethod
    def encode_frame(frame):
        # Downscale to reduce payload size while retaining readable UI text.
        original_h, original_w = frame.shape[:2]
        scale = min(1.0, 1280 / max(original_w, original_h))
        if scale < 1:
            frame = cv2.resize(frame, (int(original_w * scale), int(original_h * scale)))
        encoded_h, encoded_w = frame.shape[:2]
        ok, encoded = cv2.imencode(".jpg", frame, [int(cv2.IMWRITE_JPEG_QUALITY), 75])
        if not ok:
            raise RuntimeError("Could not encode screenshot")
        payload = base64.b64encode(encoded.tobytes()).decode("ascii")
        return payload, encoded_w, encoded_h, original_w, original_h

    def infer(self, frame, instruction):
        image_b64, width, height = self.encode_frame(frame)
        prompt = (f"Screen dimensions in this image: {width}x{height}. "
                  f"User instruction: {instruction}\nReturn the JSON action plan.")
        response = requests.post(
            f"{self.host}/api/chat",
            json={
                "model": self.model,
                "stream": False,
                "format": "json",
                "messages": [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": prompt, "images": [image_b64]}
                ],
                "options": {"temperature": 0}
            },
            timeout=120
        )
        response.raise_for_status()
        content = response.json()["message"]["content"]
        result = json.loads(content)
        actions = result.get("actions", [])
        if not isinstance(actions, list):
            raise ValueError("Model response actions must be a list")

        # Convert coordinates from the model image back to native screen pixels.
        scale_x = original_width / width
        scale_y = original_height / height
        for action in actions:
            if isinstance(action, dict) and action.get("type") in {"click", "double_click", "right_click"}:
                if "x" in action and "y" in action:
                    action["x"] = round(float(action["x"]) * scale_x)
                    action["y"] = round(float(action["y"]) * scale_y)

        return actions[:self.max_actions], result.get("reason", "")

    async def run(self, executor):
        print(f"[brain] using local Ollama model: {self.model}")
        while not self.state.stop_event.is_set():
            await self.state.changed.wait()
            self.state.changed.clear()
            instruction_version = self.state.instruction_version
            instruction = self.state.latest_instruction
            frame = self.state.latest_frame
            if not instruction or frame is None or instruction_version == self.last_instruction_version:
                continue
            self.last_instruction_version = instruction_version
            started = time.perf_counter()
            try:
                actions, reason = await asyncio.to_thread(self.infer, frame.copy(), instruction)
                inference_ms = (time.perf_counter() - started) * 1000
                print(f"[brain] plan ({inference_ms:.0f} ms): {reason}")
                # Discard plans if a newer voice instruction arrived during inference.
                if instruction_version != self.state.instruction_version:
                    print("[brain] discarded stale plan: newer instruction arrived")
                    continue
                if self.csv_logger:
                    self.csv_logger.record(instruction, inference_ms, len(actions))
                if actions:
                    await executor.execute(actions, instruction_version)
            except requests.RequestException as exc:
                print(f"[brain] Ollama request failed: {exc}")
                print("[brain] Check Ollama is running and the vision model is installed.")
            except Exception as exc:
                print(f"[brain] inference/plan error: {exc}")
