# Scogo AI – Voice-Controlled Computer-Use Agent

A Windows-friendly prototype for the Scogo AI engineering challenge. It combines screen observation, voice transcription, local multimodal inference, and constrained mouse/keyboard execution in concurrent Python tasks.

> **Performance note:** sub-second latency is a target, not a verified result. Actual performance depends on hardware, model size, screen complexity, and speech recognition. Do not claim the target is met unless your own measurements support it.

## What it does

- Captures the primary display and detects visual changes.
- Records short microphone windows and transcribes them with Faster-Whisper.
- Sends the latest screenshot and newest instruction to a local Ollama vision model.
- Expects a JSON action plan and executes a small allowlist of mouse/keyboard actions.
- Discards a plan if a newer voice instruction arrives during inference.
- Logs model inference duration and planned action count to `benchmarks/results.csv`.

## Architecture

Three asynchronous tasks run concurrently:
1. **Observer** samples the screen and updates a latest-frame slot.
2. **Voice listener** records short windows, transcribes speech, and updates the latest instruction.
3. **AI brain** consumes the newest instruction and latest frame, calls Ollama, validates the response through the executor, and logs inference timing.

The implementation uses a latest-value state rather than an unbounded screenshot queue. This reduces stale-frame backlog. The voice implementation is chunked-window speech recognition, not true streaming STT. The observer defaults to 3 FPS; it is configurable.

## Requirements

- Windows 10/11, 64-bit.
- Python 3.11 or 3.12 recommended.
- Microphone.
- Ollama installed and running locally.
- Enough RAM/VRAM for the selected vision model. `qwen2.5vl:3b` is a starting option; hardware requirements vary.

## Setup on Windows PowerShell

```powershell
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd scogo-computer-use-agent

py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
pip install -r requirements.txt

Copy-Item .env.example .env
```

Install Ollama from https://ollama.com/ and open it. Then pull a vision model:

```powershell
ollama pull qwen2.5vl:3b
```

If that tag is unavailable in your Ollama installation, check `ollama list` and use a currently supported vision model tag in `.env` as `OLLAMA_MODEL`.

Check dependencies and Ollama:

```powershell
python scripts/check_setup.py
```

Run:

```powershell
python -m app.main
```

On first run, Faster-Whisper downloads the configured speech model. Allow microphone access in Windows Privacy settings.

## Example voice instructions

Start with low-risk tasks:
- "Open Chrome."
- "Open a new tab."
- "Search for Python documentation."
- "Scroll down."

The model may return an empty plan if it cannot confidently identify an action. This is intentional.

## Safety

- PyAutoGUI fail-safe is enabled: move the mouse to a screen corner to abort an automation call.
- Only click, double-click, right-click, type, a restricted set of key presses/hotkeys, scroll, wait, and done are supported.
- No shell, terminal, arbitrary code, file deletion, purchase, send, or destructive action is supported by the executor.
- Do not use this prototype for banking, payments, confidential data, or other sensitive workflows.
- Review the model's planned actions before using it on important applications. A vision model can misread UI elements.

## Benchmarks

The CSV records **model inference time only**, not full voice-to-action latency. Measure full end-to-end latency separately by timestamping speech onset, transcript availability, inference start/end, and action completion. Run repeated trials and report median and p95, along with hardware and model details. Do not fill benchmark values with estimates.

## Known limitations

- Voice capture uses fixed short windows, so an instruction may be split across windows.
- Speech recognition and model inference may take several seconds on CPU.
- Screenshot sampling is not 30 FPS.
- The model is local through Ollama; no cloud API is used.
- This is a functional starter prototype, not a guarantee of sub-second performance or production-grade reliability.

## Project layout

```text
app/
  brain.py
  config.py
  executor.py
  main.py
  metrics.py
  observer.py
  state.py
  voice.py
benchmarks/
docs/
scripts/
tests/
```

## Troubleshooting

- **Ollama connection refused:** open Ollama and verify `http://localhost:11434`.
- **Model not found:** run `ollama pull <model-tag>` and check `.env`.
- **Microphone error:** select/enable a Windows input device and allow microphone access.
- **PyAutoGUI failsafe:** move the mouse away from the screen corners and restart.
- **Whisper download issue:** verify internet access for the initial model download.
