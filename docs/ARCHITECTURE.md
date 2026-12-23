# Architecture and Implementation

## Goal

Prototype a voice-driven computer-use agent that observes the desktop, interprets spoken instructions, plans UI actions from a screenshot, and executes a constrained action set.

## Components

### Screen observer
`app/observer.py` captures the primary monitor using MSS. OpenCV downsizes frames for change detection. Only changed frames update the latest-frame slot. The observer runs independently from voice capture and inference.

### Voice listener
`app/voice.py` records short microphone windows with SoundDevice and transcribes them using Faster-Whisper. It publishes non-empty transcripts as the newest instruction. This is a chunked prototype; it is not continuous streaming speech recognition.

### Shared state
`app/state.py` stores the latest frame and latest instruction, with version counters and an asyncio event. A latest-value design avoids queueing every screenshot and allows the brain to use recent state.

### AI brain
`app/brain.py` sends the screenshot and instruction to a local Ollama vision model. The model is prompted to return JSON actions. If a newer instruction arrives while inference is running, the old plan is discarded.

### Action executor
`app/executor.py` accepts only a small allowlist of PyAutoGUI actions. It bounds coordinates, text length, scroll amount, wait duration, and key names. It checks the instruction version before each action and leaves PyAutoGUI's corner fail-safe enabled.

## Data flow

1. Observer samples the desktop.
2. Changed frame replaces `latest_frame`.
3. Voice listener records and transcribes audio.
4. Transcript replaces `latest_instruction` and increments its version.
5. Brain snapshots the latest frame and instruction.
6. Ollama returns a JSON action plan.
7. Brain discards stale plans if a newer instruction was received.
8. Executor validates and runs supported actions.
9. Inference timing is written to `benchmarks/results.csv`.

## Concurrency and back pressure

The observer, voice listener, and brain run as independent asyncio tasks. CPU-bound capture, audio recording/transcription, and HTTP inference are moved to worker threads with `asyncio.to_thread`. A single latest-frame slot naturally drops intermediate frames rather than building an unbounded queue.

## Stale state

Instruction versioning prevents a plan from executing after a newer voice instruction arrives. The prototype does not yet revalidate screen coordinates against a fresh screenshot immediately before every click; this is a known improvement area. A production implementation should bind each plan to a frame version and verify the relevant UI region before executing.

## Latency

The code logs Ollama inference duration. This is not end-to-end latency. A complete benchmark should separately measure:
- speech capture window duration,
- speech-to-text duration,
- inference duration,
- executor duration,
- speech-onset-to-action-completion duration.

Report median and p95 over repeated trials, with device, OS, model tag, and settings.
