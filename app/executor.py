import asyncio
import time
import pyautogui

class ActionExecutor:
    def __init__(self, state, delay=0.05):
        self.state = state
        self.delay = delay
        pyautogui.FAILSAFE = True  # Move mouse to a screen corner to abort PyAutoGUI.
        pyautogui.PAUSE = delay

    async def execute(self, actions, instruction_version):
        for action in actions:
            if instruction_version != self.state.instruction_version:
                print("[executor] stopped: instruction was superseded")
                return
            if not isinstance(action, dict):
                continue
            kind = action.get("type")
            try:
                if kind == "done":
                    print("[executor] task marked done")
                    return
                if kind == "wait":
                    await asyncio.sleep(max(0, min(2, float(action.get("seconds", 0.2)))))
                elif kind in ("click", "double_click", "right_click"):
                    x, y = int(action["x"]), int(action["y"])
                    width, height = pyautogui.size()
                    if not (0 <= x < width and 0 <= y < height):
                        print("[executor] rejected out-of-bounds coordinates")
                        return
                    # Recheck version immediately before the click.
                    if instruction_version != self.state.instruction_version:
                        return
                    if kind == "click":
                        pyautogui.click(x, y)
                    elif kind == "double_click":
                        pyautogui.doubleClick(x, y)
                    else:
                        pyautogui.rightClick(x, y)
                elif kind == "type":
                    value = str(action.get("text", ""))
                    if len(value) > 500:
                        print("[executor] rejected text longer than 500 characters")
                        return
                    pyautogui.write(value, interval=0.01)
                elif kind == "press":
                    key = str(action.get("key", "")).lower()
                    allowed = {"enter", "esc", "tab", "space", "backspace",
                               "up", "down", "left", "right", "home", "end"}
                    if key not in allowed:
                        print(f"[executor] rejected unsupported key: {key}")
                        return
                    pyautogui.press(key)
                elif kind == "hotkey":
                    keys = action.get("keys", [])
                    allowed = {"ctrl", "alt", "shift", "win", "l", "c", "v", "a", "t", "w", "r"}
                    if not isinstance(keys, list) or not keys or any(str(k).lower() not in allowed for k in keys):
                        print("[executor] rejected unsupported hotkey")
                        return
                    pyautogui.hotkey(*[str(k).lower() for k in keys])
                elif kind == "scroll":
                    amount = int(action.get("amount", 0))
                    pyautogui.scroll(max(-8, min(8, amount)))
                else:
                    print(f"[executor] rejected unknown action: {kind}")
                    return
                await asyncio.sleep(self.delay)
            except Exception as exc:
                print(f"[executor] action failed: {exc}")
                return
