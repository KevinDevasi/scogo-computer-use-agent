# Challenges Faced and Solutions

This document is a template to complete after hands-on testing. Keep only challenges that were actually encountered.

## 1. Screen frame backlog
**Challenge:** A model can process fewer frames than the display produces. Queuing every screenshot creates stale work.
**Approach implemented:** Keep one latest-frame slot and overwrite it when a changed frame is observed.
**Validation to add:** Compare memory use and frame age against a queued baseline.

## 2. Voice and inference concurrency
**Challenge:** Audio recording/transcription should not block screen observation.
**Approach implemented:** Run voice, observer, and brain as independent asyncio tasks; move blocking work to worker threads.
**Validation to add:** Measure observer sampling while transcription and inference are active.

## 3. Stale instructions
**Challenge:** A user may change the instruction while the model is generating a plan.
**Approach implemented:** Increment an instruction version and discard a plan if a newer instruction arrives.
**Remaining limitation:** Screen state can still change after inference. Add frame-version and UI-region revalidation before clicks.

## 4. Local model latency
**Challenge:** Local vision models can be slow on CPU and may require substantial memory.
**Approach implemented:** Use configurable Ollama model tags and downscale/ JPEG-compress screenshots.
**Validation to add:** Benchmark multiple model sizes on the target hardware.

## 5. Unsafe or invalid actions
**Challenge:** A model may output unsupported actions or invalid coordinates.
**Approach implemented:** Restrict the executor to an allowlist, bound inputs, and keep PyAutoGUI fail-safe enabled.
**Remaining limitation:** Human review is still recommended for important workflows.
