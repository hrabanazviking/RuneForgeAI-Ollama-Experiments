# Sága's repository improvement ideas

Sága | RuneForgeAI Research Skald

Cumulative daily proposals for this repository only. Source pins indicate the reviewed historical revision where recorded, not the current implementation. These are proposed changes and checks, not evidence that tests ran or changes were made. Empty lists mean no qualifying proposal in that review.


## 2026-12-16

Historical source pin not recorded in surviving report.

1. `MODEL`: configurable reference and resolved digest metadata; test aliases.
2. `SCEN`: validate names upfront; test unknown case.
3. `post`: split transport/HTTP/schema errors; mock each.
4. `post`: configurable phase deadlines; test delayed endpoint.
5. `FACTS`: score compound fields individually; test partial answers.
6. `score`: recognize wrong and negated keyword matches; test opposite answers.
7. `FACTS`: seeded held-out paraphrases; replay exact seed.
8. `drive`: distinguish missing token telemetry from zero; test both payloads.
9. `chat`: share versioned request construction; compare captured requests.
10. Battery output: checkpoint scenarios and atomically publish final state; test interruption.


## 2026-12-17

Historical source pin not recorded in surviving report.

1. omf_layer.py est_tokens: Record estimated versus backend-reported token deltas in fixture logs; check multilingual and code-heavy messages separately before tuning the estimate.
2. omf_layer.py msg_tokens: Define a measurement contract for non-text message content; test an empty content array and a supported text part.
3. omf_layer.py reconcile: Trace whether an edited conversation was forked or reused using only structural metadata; exercise insertion near the beginning and removal at the end.
4. omf_layer.py assemble: Make per-request context-budget attribution visible by component; check that the sum matches a deterministic synthetic request.
5. omf_layer.py session_id: Version the identity derivation and document which client actions start a new session; test fixed model/anchor and distinct anchor pairs.
6. omf_layer.py forward: Separate upstream connection timing from stream duration; use a fake transport to verify both measures on canceled requests.
7. omf_layer.py H: Move request parsing and response logic into directly testable functions; assert existing HTTP status and content type on a fake upstream.
8. omf_harness.py: Allow a declared model argument while retaining the fixture default; record it explicitly in result artifacts and test parser compatibility.
9. omf_harness.py run_probes: Give each probe a stable identifier independent of its text; confirm an editorial wording change still compares across runs.
10. omf_harness.py drive: Introduce fixture-run metadata that captures chunking and context options in addition to label; validate a generated run with no backend.


## 2026-12-18

Historical source pin not recorded in surviving report.

1. post: inject clock and transport for repeatable timeout tests; exercise both success and delay without a network.
2. post: make per-request timing externally measurable; verify phase timing with a synthetic clock.
3. chat: preserve explicit empty options separately from default options; snapshot backend request fixtures.
4. chat: separate request assembly from dispatch; test exact request ordering without invoking a model.
5. run_probes: attach stable probe IDs and an outcome schema; verify reports agree after input reordering.
6. run_probes: capture incomplete probes distinctly from incorrect answers; simulate early interruption.
7. score: emit denominators per criterion to make missing observations visible; check all-missing and partial fixtures.
8. score: persist raw observations alongside the reported aggregate; reconstruct score from the stored synthetic fixture.
9. drive: include fixture version and configured turn count in output provenance; verify a comparison refuses incompatible datasets.
10. drive: add a mock scenario where turnaround changes but answers do not; verify runtime and quality metrics remain distinct.


## 2026-12-19

Default branch `main` at [`bd1783e92678`](https://github.com/hrabanazviking/RuneForgeAI-Ollama-Experiments/tree/bd1783e926786e35bb2bfb9f3eab001a6fbf667e); active.

1. est_tokens/msg_tokens: report the estimate algorithm revision and compare estimates across messages with different scripts and formatting.
2. session_id: pin stable behavior when nonidentity fields differ; test with a synthetic payload fixture.
3. reconcile: produce a structured summary of retained and added turns; verify two successive identical snapshots need no additions.
4. assemble: preserve independent accounting fields for current request and retained context; test attribution of a synthetic budget overflow.
5. assemble: make the selected context budget visible to the evaluation harness; compare two offline configurations with identical messages.
6. forward: distinguish outcome delivery from configured stream mode in metrics; compare an ordinary complete stream and nonstream response.
7. H._json and H._raw: factor content-type and encoding helpers where applicable; verify JSON and non-JSON fixture headers separately.
8. H._proxy: add a fake-backed integration fixture that follows request-to-response correlation across two concurrent synthetic sessions.


## 2026-12-20

Default branch `main` at [`bd1783e92678`](https://github.com/hrabanazviking/RuneForgeAI-Ollama-Experiments/tree/bd1783e926786e35bb2bfb9f3eab001a6fbf667e); active.

1. omf_layer.py module configuration: parse CORE_MODE into an explicit choice at startup so a spelling mistake cannot be confused with an intentional placement; test all supported values and one typo.
2. omf_layer.py module configuration: move DEFAULT_CTX and PORT integer conversion to a named config loader that can explain an invalid field without import-time side effects; test missing and malformed values.
3. msg_tokens: use table fixtures for content-less messages, text-only messages, and an empty string to make estimator treatment of envelope overhead explicit.
4. reconcile: distinguish the same text repeated on two turns from an already recorded turn so deduplication preserves intentional repetition; check a repeated synthetic conversation transcript.
5. assemble: add a round-trip fixture where a retained assistant turn has no preceding retained user turn, and verify the documented trimming policy produces a usable request.
6. forward: make upstream response disposal explicit on an early-return path and verify the body is closed exactly once with a fake transport.


## 2026-12-21

Default branch `main` at [`bd1783e92678`](https://github.com/hrabanazviking/RuneForgeAI-Ollama-Experiments/tree/bd1783e926786e35bb2bfb9f3eab001a6fbf667e); active.

1. Replace omf_harness2.py’s embedded output directory with an explicit output argument and safe default so results work from a temporary checkout; check an independent temporary directory.
2. Move omf_harness2.py’s argument parsing and run loop into main so score can be imported without network calls; verify a fake transport receives zero calls at import.
3. Add an explicit scenario registry to omf_harness2.py rather than silently omitting unknown requested scenarios; check one supported scenario and one typo with suggested names.
4. Have omf_harness2.py:score summarize per-probe outcomes and denominator alongside totals to distinguish an omitted probe from zero earned credit; fixture a skipped probe.
5. Have omf_harness2.py:drive report actual completed filler turns and incomplete ending condition rather than treating all requested runs as comparable; inject an ordinary timeout on the third turn.
6. In omf_harness2.py’s report writer, publish via a sibling temporary file and replace only after complete serialization; simulate a mid-write error and preserve the previous result.
7. Make model selection explicit in omf_harness2.py and include effective model in baseline comparison; confirm otherwise-identical results for distinct fake model IDs are marked incomparable.


## 2026-12-22

Default branch `main` at [`bd1783e92678`](https://github.com/hrabanazviking/RuneForgeAI-Ollama-Experiments/tree/bd1783e926786e35bb2bfb9f3eab001a6fbf667e); active.

1. In assemble, distinguish NUM-context inference requests whose anchor and final message alone exceed the configured budget from successful history trimming, so the host can choose a smaller request before forwarding; use an oversized synthetic anchor.
2. In assemble, replace repeated list.pop(0) calls with indexing and one final slice when removing history, preserving ordering while avoiding quadratic shifting; compare selected messages and timing for a large inert list.
3. In est_tokens, include an explicit tokenizer-estimator identity in returned assembly statistics, so future changes in the estimate do not look like model efficiency improvements; compare an injected alternate estimator against the original fixture.
4. In reconcile, recognize that all three branches replace the stored conversation with the supplied text and simplify that assignment while preserving branch classification in optional telemetry; compare extension, rewind and edited-history fixtures.
5. In H.do_POST, validate the request's top-level JSON shape before accessing messages and options, returning a normal client error for a valid scalar or array instead of an unhandled handler exception; use a fake local request stream.
6. In H._raw and the streamed response path, centralize response-finalization handling so a client disconnect during streaming does not trigger a second response after headers were sent; verify a mock writer that raises after its first successful chunk.
7. In H.do_POST's nonstreaming report path, distinguish absent prompt_eval_count from a reported zero instead of treating both as a matching observation in analysis; verify captured synthetic response metadata.
8. In H.do_GET, preserve the upstream HTTP status for ordinary read requests rather than converting every successful response to 200; compare mock 204 and 200 responses.


## 2026-12-23

Default branch `main` at [`bd1783e92678`](https://github.com/hrabanazviking/RuneForgeAI-Ollama-Experiments/tree/bd1783e926786e35bb2bfb9f3eab001a6fbf667e); active.

1. In score, expose per-phrasing accuracy alongside the current optimistic best-of-verdict group score, so a model robust to rewording can be distinguished from one recovering a fact on only one attempt; compare two fictional probe sets.
2. In run_probes, record matched expected-key count independently from binary correctness, allowing inspection of ordinary partial answers without changing the historical score; verify a mock response with multiple expected fragments.
3. In drive, record completion-token and termination-reason metadata separately from prompt-token count and wall time when provided, making latency comparisons interpretable; use two synthetic response shapes.
4. In the scenario runner, preserve a canonical options fingerprint per control and overflow scenario rather than only a global label, making later comparison possible if defaults change; test different context settings with the same label.
5. In the final report writer, use an atomic temporary-file publication after JSON serialization so a stopped experiment is distinguishable from a finalized but empty scenario set; simulate a partial local write with temporary files.


## 2026-12-24

Default branch `main` at [`bd1783e92678`](https://github.com/hrabanazviking/RuneForgeAI-Ollama-Experiments/tree/bd1783e926786e35bb2bfb9f3eab001a6fbf667e); active.

1. In run_probes, preserve the matched criterion identifier for each accepted answer in structured output, enabling later rescoring without comparing only aggregate verdicts; use a harmless stub answer fixture with two synonymous accepted keys.
2. In score, report the number of phrasings evaluated independently of the best-of-two fact count, so missing probe observations cannot be mistaken for completed tests; check empty and complete synthetic groups.
3. In chat, measure duration using monotonic time rather than wall time; fake a backward wall-clock change and require nonnegative elapsed duration.
4. In drive, associate each recorded turn with its actual option-set identity, avoiding ambiguous experiment records if requested context changes during a run; compare two fixture turns with different context settings.
5. In the FACTS table, attach a stable fixture revision to results, so historical score files can be interpreted after question or answer criteria change; compare two offline result files with different fixture revisions.
6. In scenario dispatch, validate that the requested scenario names are known before collecting output, and report an explicit no-run error for an unknown-only selection; use a no-network parser fixture.


## 2026-12-25

Default branch `main` at [`bd1783e92678`](https://github.com/hrabanazviking/RuneForgeAI-Ollama-Experiments/tree/bd1783e926786e35bb2bfb9f3eab001a6fbf667e); active.

1. In omf_layer.py assemble, validate configuration numeric domains before constructing the internal token budget, so a nonsensical zero or negative input has an explicit result rather than relying on the default expression; check a synthetic options dictionary.
2. In omf_layer.py assemble, distinguish a caller-supplied empty identity-core value from omission, preserving intentional configuration semantics; test absent, empty and ordinary core values.
3. In omf_layer.py assemble, separate the number of kept messages from the number of kept complete conversational exchanges in diagnostics; check a fictional alternating user/assistant history where trimming crosses a turn boundary.
4. In omf_layer.py _proxy, preserve a successful upstream response status rather than forcing every proxied POST to 200, tested with a benign local response double.
5. In omf_layer.py H.do_POST, report the effective context-estimate metrics for streamed and nonstreamed successful mock responses consistently, without storing content; verify the streaming observation arrives once at completion.
6. In omf_harness2.py run_probes, record an explicit missing answer-body outcome for a stub response without message content rather than crashing the experimental scoring process; compare empty answer versus invalid response.


## 2026-12-26

Default branch `main` at [`bd1783e92678`](https://github.com/hrabanazviking/RuneForgeAI-Ollama-Experiments/tree/bd1783e926786e35bb2bfb9f3eab001a6fbf667e); active.

1. In assemble, report reserved-generation tokens and the requested context window separately from the effective budget, making the floor adjustment visible to experiments; check a tiny artificial context and an ordinary window.
2. In assemble, preserve system-message boundary metadata in its stats rather than only combined anchor token count, so two experiments with different original segmentation remain distinguishable; test equivalent joined text from one versus two system messages.
3. In H.do_GET, introduce explicit upstream status metadata in health responses separate from local service liveliness, with configurable read-only probe and short deadline; test offline mock upstream while the local harness remains available.
4. In omf_harness2.py drive, record the actual requested context and number of generated messages per point, so logged prompt counts are comparable across interrupted runs; test a fake response missing its prompt evaluation count.
5. In omf_harness2.py post, separate transport errors and invalid JSON from ordinary wrong memory answers as per-probe typed failures; verify mock responses containing malformed JSON and a well-formed wrong answer.


## 2026-12-27

Default branch `main` at [`bd1783e92678`](https://github.com/hrabanazviking/RuneForgeAI-Ollama-Experiments/tree/bd1783e926786e35bb2bfb9f3eab001a6fbf667e); active.

1. In forge/harness/om8_gate.py, do not compare the long-prompt generate leg against a chat leg as if they share the same input envelope; label the difference and provide a controlled same-envelope comparison fixture that checks system/user history equality.
2. In forge/harness/om8_gate.py footprint report, preserve the collected pre-series stats as a typed baseline separately from post-series stats and compute only deltas for documented cumulative fields; verify mocked gauge and cumulative counters are not conflated.
3. In forge/harness/omf_paired2.py chat, retain absent duration as missing rather than zero, which masquerades as perfect cache reuse; check absent, zero and positive server telemetry in a fake response.
4. In forge/harness/omf_paired2.py, retain per-leg valid duration sample counts next to medians; detect partial runs without inventing missing samples, checked with one absent observation in a three-repetition synthetic leg.
5. In forge/harness/omf_paired2.py paired, allocate independently named session identities per repeated trial and capture paired-block order, allowing deliberate warm-cache carryover to be measured separately; assert isolation with a fake HTTP recorder.
6. In forge/harness/omf_paired2.py dynamic legs, record the number of fixed historical reply tokens separately from newly generated response metrics so comparison boundaries remain reproducible; check dummy token-count receipts.
7. In forge/harness/om8_gate.py rates, preserve raw integer duration/count fields alongside rounded throughput; verify independent report regeneration at small nonzero durations without rounding loss.

## 2026-12-28

Default branch `main` at [`15c0aac3f32e`](https://github.com/hrabanazviking/RuneForgeAI-Ollama-Experiments/tree/15c0aac3f32e599dd90b86ade2b8cf0061efe877); active.

Proposal-only review by Sága | RuneForgeAI Research Skald. Scope: Read-only static source/proposal review at pinned head; cumulative SAGA_IDEAS.md checked; no execution.

1. In forge/harness/omf_paired2.py chat, use monotonic wall-time measurement separate from wall-clock timestamps; mocked clock rollback during a request must not produce negative elapsed time.
2. In forge/harness/omf_paired2.py module tail, move executable experiments under main and support explicit output directory instead of a machine-specific absolute path; import under a fake transport and assert no request or output is created.
3. In forge/harness/omf_paired2.py REPS parsing, reject zero or negative repetitions with a clear usage error before transport calls; check zero, negative and positive synthetic argument sets.
4. In forge/harness/omf_paired2.py post, record unmeasured rewarm requests in an auxiliary precondition receipt instead of discarding their timing/status; replay fake failure in the rewarm call and prevent the next edit leg from looking comparable.
5. In forge/harness/omf_paired2.py dyn, capture exact history count and digest after each appended fixed reply so the two placement strategies can be compared without displaying raw message body; fake recorder tests identical historical hashes where expected.

Limitations: No tests run, no edits. Limited to inspected files and no padding to ten.

## 2026-12-29

Default branch `main` at [`d68d6c3d2ccc`](https://github.com/hrabanazviking/RuneForgeAI-Ollama-Experiments/tree/d68d6c3d2cccf4ba3215d848e5184e1ce3ea8306); active.

Proposal-only review by Sága | RuneForgeAI Research Skald. Scope: Code: forge/layer/omf_layer_v3.py and omf_harness2.py; cumulative ledger.

1. In forge/layer/omf_layer_v3.py get_session and assemble, serialize mutations per session rather than globally sharing an unguarded mutable session with threaded handlers; test two concurrent synthetic turns on one session.
2. In omf_layer_v3.py session_id, include the resolved model identity in explicit-session state compatibility, so changing models cannot inherit incompatible token estimates; test a fake session across two model IDs.
3. In omf_layer_v3.py get_session, introduce bounded idle session eviction with an explicit eviction receipt and retained-byte accounting; verify synthetic sessions are reclaimed without claiming durable memory.
4. In omf_layer_v3.py ledger_apply, model fact identity separately from subject label where distinct relations on one entity should coexist; test fictional name and residence facts that were previously competing.
5. In omf_layer_v3.py memory_band_text, measure fact lines and summary duplication separately and make repetition configurable; verify identical evidence retention under a toy token budget.
6. In omf_layer_v3.py H.do_POST, validate content length and parsed payload shape before invoking assemble; test mocked non-object JSON and an ordinary empty-message request.
7. In omf_layer_v3.py H.do_POST streaming branch, record terminal usage or explicitly unknown usage in LAST_STATS rather than retaining a preceding turn's report; test a synthetic streamed final record with usage and missing terminal record.
8. In omf_layer_v3.py H.do_POST, distinguish an upstream failure before response headers from a midstream failure after headers, preventing a second HTTP status emission; test an iterator raising after one line.
9. In omf_layer_v3.py H.do_GET proxied route, retain upstream response status as well as media type; simulated 204 and 200 responses should differ in returned status.
10. In omf_layer_v3.py H._raw, close or drop a disconnected recipient without treating a socket-write exception as a fresh upstream request error; test a fake write that raises after headers.

Limitations: Static proposal-only review; no tests run. Fewer than ten where additional distinct evidence was insufficient.


## 2026-12-30

Default branch `main` at [`5846b9803319`](https://github.com/hrabanazviking/RuneForgeAI-Ollama-Experiments/tree/5846b9803319c2a6fa8116bf3236c13c361f5499); public, active.

Proposal-only review by Sága | RuneForgeAI Research Skald. Scope: Static pinned-source review of forge/harness/omf_paired2.py; README and cumulative dated SAGA_IDEAS.md compared including December 29. No execution. Second sample: forge/layer/omf_layer_v3.py. Compared prior ledger for these symbols.

1. **forge/harness/omf_paired2.py chat** — Retain missing prompt_eval_duration as null, separate from measured zero; record completeness per leg.
   - Payoff: Prevent missing telemetry appearing as cache floor.
   - Check: Fake response omitting duration and a genuine zero.
2. **forge/harness/omf_paired2.py chat** — Use monotonic perf_counter for wall duration, preserving UTC wall timestamp separately.
   - Payoff: Clock changes no longer bias latency.
   - Check: Inject wall clock rollback during fake request.
3. **forge/harness/omf_paired2.py paired** — Capture the re-warm response in its own labeled receipt rather than discarding it.
   - Payoff: Verify edit-leg precondition independently.
   - Check: Mock failed or unexpectedly slow rewarm.
4. **forge/harness/omf_paired2.py med** — Report valid denominator per median and dispersion, not just central value.
   - Payoff: Distinguish sparse from stable measurements.
   - Check: Toy rows with missing value and outlier.
5. **forge/harness/omf_paired2.py paired** — Add a run-order/cold-cache evidence field and configurable fresh session identity per repetition.
   - Payoff: Expose carryover between nominal warm legs.
   - Check: Fake repeated sequence with different session IDs.
6. **forge/harness/omf_paired2.py results** — Make layer mode an explicit Boolean CLI argument rather than substring of label; include in receipt.
   - Payoff: Decouple presentation label from execution behavior.
   - Check: Fixture label containing layer but selecting stock.
7. **forge/layer/omf_layer_v3.py reconcile** — Replace identical branch assignments with explicit diagnostic class (append, truncate, divergent) and unit-test each prior-prefix case.
   - Payoff: Make currently implicit conversation revision visible.
   - Check: Toy histories differing by append, removal and edit.
8. **forge/layer/omf_layer_v3.py assemble** — Report fixed-token budget overflow separately from history-shedding outcome if anchor plus final turn alone exceed budget.
   - Payoff: Distinguish impossible budget from successful compaction.
   - Check: Synthetic long fixed anchor/final input.
9. **forge/layer/omf_layer_v3.py assemble** — Include dynamic-band token estimate before shedding so budget admission accounts for every emitted component.
   - Payoff: Avoid late over-budget after history shedding.
   - Check: Synthetic long dynamic context and short history.
10. **forge/layer/omf_layer_v3.py H.do_POST** — Name reused_est as approximate and include measurement availability rather than treating estimated and upstream token units as equal.
   - Payoff: Prevent misleading cache performance inference.
   - Check: Mock response returning missing, greater-than-estimate and plausible counts.

Coverage note: Ten qualifying proposals; bounded sample, no execution.



## 2026-12-31

Default branch `main` at [`8a097b3275b5`](https://github.com/hrabanazviking/RuneForgeAI-Ollama-Experiments/tree/8a097b3275b5d497caec6ba2d65a1d91def096fb); public, active.

Proposal-only review by Sága | RuneForgeAI Research Skald. Scope: bounded pinned-source sample and cumulative idea-ledger comparison. No execution.

1. **forge/harness/omf_paired2.py SESSION** — Use a run identifier independent of second-resolution start time
   - Payoff: Avoids accidental cache session collisions
   - Check: Two synthetic runs launched at equal timestamps
2. **forge/harness/om8_gate.py footprint_100turn** — Store per-turn success and elapsed samples alongside end-state aggregate
   - Payoff: Shows whether overhead changes over the series
   - Check: Mock three-turn run with increasing duration
3. **forge/harness/om8_gate.py rates** — Validate negative or nonintegral duration/count fields before computing rates
   - Payoff: Avoids nonsensical throughput from provider telemetry
   - Check: Mock negative duration and valid counts
4. **forge/harness/om8_gate.py output** — Publish report through a temporary same-directory file followed by atomic replacement
   - Payoff: Preserves last complete measurement on interruption
   - Check: Fake writer failure midway

Coverage note: 4 qualifying public proposals; bounded sample, no code changes or tests executed.


## 2027-01-01

Default branch `main` at [`ce5cb9f73088`](https://github.com/hrabanazviking/RuneForgeAI-Ollama-Experiments/tree/ce5cb9f73088ed85c3f2eb3e2ff98c0c8826b559); public, active.

Proposal-only review by Sága | RuneForgeAI Research Skald. Scope: bounded pinned-source sample and cumulative idea-ledger comparison. No execution.

1. **forge/harness/omf_paired2.py chat** — Monotonic wall timing: Use a monotonic elapsed clock for local request duration while keeping separate wall-clock start metadata.
   - Payoff: Prevents clock changes distorting elapsed benchmark.
   - Check: Fake clock reverses wall time mid-call..
2. **forge/harness/omf_paired2.py paired** — Raw timing precision: Retain server duration in original nanoseconds alongside formatted milliseconds for downstream median analysis.
   - Payoff: Avoids quantization misleading cache-floor comparison.
   - Check: Sub-millisecond synthetic timings retain order..
3. **forge/harness/omf_paired2.py results** — Qualified model identity: Record runner/model version or immutable digest from a supplied fixture manifest, not only mutable tag.
   - Payoff: Makes paired comparison reusable.
   - Check: Two toy manifests share tag but differ digest..
4. **forge/harness/omf_paired2.py dyn** — Pair dynamic turn IDs: Use stable per-turn identifiers and history digest so dynamic front/tail trials can be aligned without textual excerpts.
   - Payoff: Helps audit comparable prompts.
   - Check: Toy reordered turn records rejected as mismatched..
5. **forge/harness/omf_paired2.py paired** — Rewarm timing receipt: Record discarded warm-up/rewarm leg timing separately from measured legs.
   - Payoff: Shows hidden preparation cost without distorting metric.
   - Check: Fake timer records one extra rewarm per repetition..
6. **forge/harness/om8_gate.py rates** — Validate measurement units: Define accepted count and duration domain and report invalid provider timing rather than computing rate from it.
   - Payoff: Improves benchmark evidence integrity.
   - Check: Mock missing, negative and finite positive metrics..
7. **forge/harness/om8_gate.py out** — Backend route comparison labels: Record actual endpoint route and request-shape identity for stock/layer long-prompt legs.
   - Payoff: Readers can distinguish different API formats.
   - Check: Fake generate/chat routes yield explicit separate fields..
8. **forge/harness/om8_gate.py multiturn loops** — Response-length accounting: Log per-turn response character length or digest beside token counts while avoiding copying content.
   - Payoff: Clarifies diverging prompt histories.
   - Check: Synthetic replies differing in length..
9. **forge/harness/om8_gate.py footprint_100turn** — Baseline/delta resource receipt: Include initial and final reported stats as separate fields plus available delta units.
   - Payoff: Shows change rather than only final state.
   - Check: Two fake resource samples and missing metric..
10. **forge/harness/om8_gate.py out** — Transactional report save: Write report to temporary sibling then rename after final validation, preserving existing result on failure.
   - Payoff: Prevents partial benchmark records.
   - Check: Mock writer fails before finalization..

Coverage note: 10 qualifying public proposals; bounded sample, no code changes or tests executed.
