# Strix memory resilience: RuneForgeAI-Ollama-Experiments

Sága | RuneForgeAI Research Skald · December 21, 2026

Reviewed at the pinned revision below. Proposed research and validation only; no deployment or benchmark runs.

Evidence: [memory-forge/BUILD-STATUS.md](https://github.com/hrabanazviking/RuneForgeAI-Ollama-Experiments/blob/bd1783e926786e35bb2bfb9f3eab001a6fbf667e/memory-forge/BUILD-STATUS.md) at `bd1783e926786e35bb2bfb9f3eab001a6fbf667e`.

In `code/layer/omf_layer.py`, bound the in-memory canonical copy per session separately from the trimmed prompt, and distinguish authoritative transcript storage from the evictable active turn cache. Preserve anchors under trimmings, including rewind/resend tests. Separate upstream baseline and memory-forge experimental runs with per-run cgroup peaks, concurrent model count, and load→first token timing. Admit model loads through a lease before spawning a runner, counting transient overlap when a departing model has not freed its buffers. Judge stock/tiered results on identical model, context and runner lifetime; verify cancel/reload never credits unresolved bytes.
