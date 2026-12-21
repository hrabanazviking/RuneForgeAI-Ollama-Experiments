# Memory Status Schema v1.0 — Ollama-Experiments conformance note (Strix Study F4e)

Producer: `ollama-experiments-memory-status-reporter`
(`tools/memory_status_report.py`), a read-only reporter over an
Ollama-Experiments process tree. This repo
(`hrabanazviking/RuneForgeAI-Ollama-Experiments`) is the experiments
project around Ollama: its runtime surface is the OMF layer
(`forge/layer/omf_layer*.py`, duplicated under
`memory-forge/code/layer/`) plus the batch harness programs
(`forge/harness/omf_harness*.py`, `omf_paired*.py`, `om8_gate.py`).
Ollama itself is an external backend the layer consumes over HTTP; it
is not this repo's process. This producer is a consumer/reporter in
schema terms: the project governs no memory admission. (This repo had
no root `tools/`, `tests/`, or `docs/` directory; those homes are
created fresh here, mirroring the F2/F4c placements. No existing repo
file is modified.)

Declared bounds (schema §2.8): the status document carries at most 64
top-level scalar fields (the exact count is emitted as `field_count`;
19 in the reporter's live /proc self-check); the process list is
hard-capped at 32 entries (target + descendants); fdinfo clients per
process are capped at 8; backend observations are capped at 16. There
is no byte-class table (no classes, backends, or device GUID charges),
no per-tenant / per-region / per-allocation list, and **no grand total
across views is computed or exposed anywhere** — host RSS estimates,
per-client fdinfo totals, and amdgpu device totals are three separate,
labelled evidence sets and are never summed together.

Declared subset / absences (schema §4: absence must be declared, not
silent): only the `resident_estimate` accounting state of §2.4 is
emitted, labelled an estimate wherever it appears; all other schema
concepts for this producer are listed verbatim in the document's
`declared_absences` (18 entries: lease generations/nonce, freshness
window, the other six accounting states, session state, canonical-copy
bytes, token budget, backend internals, pressure rung, byte classes,
reclaim/trim, fence, retirement and op-rate counters, GPU circuit,
refusal object). Two absences are specific to this project:

- **Session state is ABSENT.** The layer's per-session store (pinned
  anchors, fact ledgers, raw shed turns) lives only inside the layer
  process. Its `/omf/stats` HTTP surface carries token counts and
  session counts, not bytes, and this reporter never contacts a process
  over HTTP — so no session figure is emitted, in any unit.
- **Token accounting is not a memory surface.** The layer's token
  budget and assembled-token estimates (and the study's per-session
  canonical-copy bound, which this repo has not implemented as a byte
  surface) are declared ABSENT rather than converted into bytes.

Backend relationship: **consumer observation only.** The tree's
established outbound TCP connections are emitted as
`backend_observations` (`relationship: "consumer_observation"`,
well-known ports labelled: 11434 ollama, 11499 ollama-upstream-by-omf-
default, 11500 omf-layer). Listener sockets are not observations; no
open connection → no observation; configuration, environment and
source-code defaults are never read as observations.

Refusals: Ollama-Experiments issues no memory refusals; the reporter
emits the honest empty form (`refusals: []`,
`refusal_capability: "absent_no_memory_admission"`).

Consumer-side rules implemented in the same module
(`classify_refusal` / `accepts_schema_version`): unknown fields are
ignored; an unknown refusal category maps to `state_error` with the
original `reason` preserved; an unrecognised major schema version is
rejected as `state_error`, never silently downgraded.

Known schema gaps for v1.1 (beyond F2's five, recorded in the F4e slice
record): token-denominated budgets have no schema home (the layer's
real budget is in estimated tokens; v1.0 is bytes-only, so the honest
move is absence, not conversion); declared-but-dormant backends (the
layer's upstream is a source-level default plus an env override — a
consumer-observation reporter sees neither the declaration nor a
connection when idle, and emitting configuration as observation would
be a lie).
