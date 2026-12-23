import importlib
import requests
from app.config import CONFIG

modules = ["mss", "cv2", "numpy", "sounddevice", "faster_whisper", "pyautogui"]
failed = False
for name in modules:
    try:
        importlib.import_module(name)
        print(f"[OK] {name}")
    except Exception as exc:
        failed = True
        print(f"[FAIL] {name}: {exc}")

try:
    r = requests.get(CONFIG.ollama_host + "/api/tags", timeout=3)
    r.raise_for_status()
    names = [m.get("name", "") for m in r.json().get("models", [])]
    print("[OK] Ollama reachable")
    if any(CONFIG.ollama_model in n or n.startswith(CONFIG.ollama_model.split(":")[0]) for n in names):
        print(f"[OK] configured model appears installed: {CONFIG.ollama_model}")
    else:
        print(f"[WARN] model not found. Run: ollama pull {CONFIG.ollama_model}")
except Exception as exc:
    print(f"[WARN] Ollama is not reachable at {CONFIG.ollama_host}: {exc}")

sys_exit = 1 if failed else 0
raise SystemExit(sys_exit)
