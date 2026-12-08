# SKYNET AI future capability map

**Research snapshot:** 2026-12-08  
**Purpose:** select useful open-source AI engineering patterns for SKYNET without importing unreviewed code or weakening its private-by-default model.

## Design principles
- Local-first: HIVE and MIND continue to function offline.
- Model-agnostic: provider adapters are optional; never hard-wire one vendor into core storage.
- Provenance-first: every retrieved fact retains its source, timestamp and evidence class.
- Least privilege: tools declare exact capabilities; no arbitrary shell tool is exposed to the model.
- Durable execution: long-running work can checkpoint, resume and explain what happened.
- Human-governed improvement: evaluate candidate changes before promotion; retain version history and rollback.
- Explicit sensing: microphone, camera, location and external accounts require visible user action and revocation.

## Curated GitHub patterns and SKYNET fit

| Capability | GitHub project / pattern | SKYNET adaptation | Status |
|---|---|---|---|
| Durable multi-step agents | LangGraph — graph workflows, checkpointing and resumable state | Add a durable task graph around the existing orchestrator, with cancellation and recovery | Planned |
| Personal assistant shell | OpenClaw — extensible personal assistant and tool ecosystem | Keep one SKYNET identity, add reviewed tool adapters and role-specific specialist modules | Research only |
| Guardrails and lifecycle hooks | LightAgent — modular tools, guardrails, tracing and workflow hooks | Add pre-tool policy checks, bounded inputs/outputs, audit events and cancellation | Planned |
| Local long-running agent harness | Agenvoy — local runtime, memory, sandboxing, scheduler and lifecycle hooks | Evaluate its design for Termux/Linux services; do not assume Android compatibility | Research only |
| Agent infrastructure | Awesome Agent Infrastructure — memory, RAG, MCP, sandbox, observability and evaluation catalogs | Select one component per layer after license, security and resource review | Research only |
| Retrieval and memory | SQLite FTS now; optional vector store later | Preserve source/page/line provenance; add embeddings only as an optional local index | Partial |
| Tool protocol | MCP-compatible adapters | Publish narrow read-only HIVE and status tools only after peer authentication | Planned |
| Sandboxed execution | OS-level sandbox / rootless containers / microVM patterns | Isolate any future generated-code testing; disable shell execution in mobile app | Planned |
| Evaluation and observability | Offline test sets, traces, metrics and policy evaluation | Add regression sets for answer grounding, tool authorization, latency and failure recovery | Planned |
| Adaptive improvement | SKYNET AdaptivePolicy | Learn numerical scoring weights from explicit ratings; holdout test, approve, version and roll back | Partial |

## Proposed SKYNET agent roles

1. **SKYNET Orchestrator:** decomposes a user goal into a bounded task graph, tracks state and asks for approval where needed.
2. **HIVE Librarian:** searches selected local documents and returns cited excerpts with source provenance.
3. **SENTINEL Verifier:** checks input integrity, policy compliance, freshness and tool results; cannot silently rewrite facts.
4. **MIND Context Manager:** retrieves only the memory scope the user enabled and supports inspect/export/delete controls.
5. **God's Eye Analyst:** correlates explicitly supplied events and timestamps; labels observations, assessments and hypotheses separately.
6. **Voice Interface:** push-to-talk and text-to-speech, with a visible listening state and no hidden background capture.
7. **Evolution Lab:** evaluates candidate prompts, scoring weights and code changes in a test environment; only reviewed artifacts can be promoted.

## Delivery order

### Gate 1 — trustworthy foundation
- Complete mutual device authentication, platform-protected keys, revocation and replay controls.
- Add authenticated TLS transport over a private overlay; default-deny network policy.
- Add a versioned, consent-bound HIVE sync protocol and idempotent conflict handling.
- Keep the listener disabled until two real devices pass positive and negative interoperability tests.

### Gate 2 — reliable agent runtime
- Introduce a durable task graph with checkpoints, cancellation, retry limits and explicit tool permissions.
- Add structured tool contracts, input validation, output size limits and per-tool audit events.
- Require approval for file writes, exports, network changes and consequential actions.
- Keep generated code in a disposable sandbox with no secrets or unrestricted network access.

### Gate 3 — stronger knowledge and memory
- Add optional local embeddings and hybrid lexical/vector retrieval.
- Preserve source, page, line, hash, timestamp and evidence class through every retrieval stage.
- Add retention, deletion, re-index and backup controls.
- Never train on private documents or send them to a hosted model unless the user explicitly chooses that provider and scope.

### Gate 4 — multimodal assistant
- Improve user-triggered voice interaction and interruption handling.
- Add selected-image and document understanding with local preprocessing where feasible.
- Add optional local transcription/OCR with confidence and timestamp/page provenance.
- Keep speaker identity and sensitive-trait inference out of scope.

### Gate 5 — measured self-improvement
- Build a synthetic evaluation set and a regression gate for every candidate.
- Compare baseline and candidate on held-out cases before promotion.
- Version prompts, numeric parameters and approved tools separately.
- Require reviewer approval for production changes; keep security policy and approval rules immutable to the learning loop.
- Automatically roll back only to a previously verified policy when a monitored regression is detected.

## What is implemented now
- Local HIVE knowledge storage and provenance.
- Existing event-driven core and explicit approval dispatcher.
- AdaptivePolicy in Python with bounded feedback learning, holdout-evaluated proposals, append-only feedback/version history and rollback.
- Browser and Android local adaptive demonstrations (independent state; no cross-device sync).
- HMAC-authenticated mesh message foundation with approved scopes, timestamp checks and replay rejection.
- Local Linux/Termux CLI for status, adaptive feedback, proposal review and rollback.
- Default-deny mesh policy specification; no network listener is enabled.

## What is deliberately not claimed
SKYNET is not a new kernel, sentient system, fully autonomous self-programming AI, active private VPN, encrypted device mesh, synchronized memory service, or live telemetry platform. Those capabilities need the implementation and acceptance tests above. A GitHub repository that demonstrates an idea is not proof that the feature is secure, maintained, licensed for reuse or suitable for Android.

## GitHub research references
- LangGraph: https://github.com/langchain-ai/langgraph
- OpenClaw: https://github.com/openclaw/openclaw
- LightAgent: https://github.com/wanxingai/LightAgent
- Agenvoy: https://github.com/pardnchiu/Agenvoy
- Agent infrastructure index: https://github.com/Amz34/awesome-agent-infrastructure
- Agent ecosystem index: https://github.com/awesome-llms-labs/awesome-ai-agents
- Infrastructure overview: https://github.com/backblaze-labs/awesome-agent-infrastructure

No third-party source code is copied into SKYNET by this roadmap. Before adopting a dependency, inspect its exact license, version, maintenance activity, dependency tree, threat model, storage/network behavior and mobile resource cost.
