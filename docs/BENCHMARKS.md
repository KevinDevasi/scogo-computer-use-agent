# Performance Benchmarks

## Status

No performance claims are made in this document until measurements are collected on the target Windows 11 machine.

## What the application currently logs

`benchmarks/results.csv` records:
- UTC timestamp,
- instruction text,
- Ollama model inference time in milliseconds,
- number of planned actions.

This is **model inference time**, not complete voice-to-action latency.

## Required test protocol

1. Record hardware: CPU, RAM, GPU, Windows version.
2. Record model tags and configuration from `.env`.
3. Run at least 20 trials for each representative task.
4. Include simple tasks (open a tab), text-entry tasks, and scroll tasks.
5. Measure speech onset to final action completion with timestamps.
6. Report median, p95, minimum, maximum, and failed/ambiguous trials.
7. Compare against a sequential baseline using the same model and tasks.

## Results table (fill only with measured data)

| Metric | Sequential baseline | Concurrent prototype |
|---|---:|---:|
| Median end-to-end latency | Not measured | Not measured |
| p95 end-to-end latency | Not measured | Not measured |
| Median inference latency | Not measured | See results.csv |
| Task success rate | Not measured | Not measured |

## Interpretation

The under-one-second goal may not be achievable with CPU-based local vision and Whisper models on all hardware. The benchmark must state actual results and identify the largest bottleneck. Do not substitute estimates or model-generated numbers for measurements.
