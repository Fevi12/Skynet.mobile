# SKYNET AI patent landscape and architecture research

**Research snapshot:** 2026-12-08  
**Purpose:** translate public patent disclosures and the supplied analysis papers into independently designed, testable SKYNET capabilities. This is technical research, not legal advice or a freedom-to-operate opinion.

## Executive direction

Build a local-first, evidence-centred multi-agent platform. Keep the core small and inspectable; add specialist agents as replaceable modules. Let feedback improve retrieval and bounded scoring, but never let a learning loop rewrite its own security policy, permissions, approval rules or release signing.

A patent publication is a disclosure, not proof that an invention works, that a claim is valid, or that it is free to use. Patent claims and jurisdictions require legal review before implementing a feature that may overlap protected claims. The links below are research leads, not permission to copy.

## Patent and publication ideas worth evaluating

| Public disclosure | Relevant technical pattern | SKYNET design response | Guardrail |
|---|---|---|---|
| [US20260105277A1 — Self-learning massive agentic system](https://patents.google.com/patent/US20260105277A1/en) | User/goal context, agent generation, feedback signal and world-model updates; a supervisory layer optimizes specialist agents | Goal-scoped agent profiles; a supervisor evaluates task outcomes and suggests improvements to reusable agent templates | No unconstrained self-deployment; feedback is opt-in, scoped and evaluated offline |
| [US20260278459A1 — Scalable agentic framework](https://patents.google.com/patent/US20260278459A1/en) | Role-specific agents, task decomposition, output critique, ground-truth validation and iterative refinement | Orchestrator, HIVE Librarian, SENTINEL Verifier, MIND Context Manager, God’s Eye Analyst and Evolution Lab | Agents receive only the tools and data scopes needed for their role |
| [US20260075067A1 — Feedback to structured representation for adaptive agent learning](https://patents.google.com/patent/US20260075067A1/en) | Convert human corrections into structured graph knowledge instead of storing feedback only as free text | HIVE feedback records: claim, correction, source, scope, confidence, reviewer and applicable time window | Keep personal/workspace facts partitioned; prevent accidental promotion to shared knowledge |
| [US20260004204A1 — Threshold-based adaptive ontology and knowledge-graph modification](https://patents.google.com/patent/US20260004204A1/en) | Propose graph changes, compare against ground truth and apply only when a quality threshold is met | Evolution Lab proposes schema/relationship changes; run regression and holdout evaluations before a reviewed migration | Candidate graph is separate from production; every change is reversible |
| [US20260127105A1 — Validating action graphs with multi-autonomous models](https://patents.google.com/patent/US20260127105A1/en) | Separate understanding, planning and independent evaluation of an action graph | Require an independent verifier to check plans before consequential tools are offered | Approval gates for writes, exports, network changes, installs and device pairing |
| [US20230113171A1 — Automated orchestration of skills for digital agents](https://patents.google.com/patent/US20230113171A1/en) | Knowledge fabric inventories skills and agents, then composes them for a task | A versioned capability registry with declared inputs, outputs, permissions, dependencies and test evidence | No dynamic tool installation directly into production |

## Lessons extracted from the supplied papers

### 1. The Future of Analysis — Joseph W. Gartin (2019)

The article describes five drivers changing analysis: structured analytic techniques; cognitive science and behavioral economics; quantitative forecasting; dynamic, highly specific analysis; and the explosion of data. Its forward-looking assistant illustrates how a system can surface prior analytic work, competing hypotheses, source reliability, collaboration and calibrated forecasts.

**SKYNET translation**
- A living research workspace with timelines, prior assessments, alternative explanations and change alerts.
- Forecast records with probability, confidence, assumptions, expiry/review date and later outcome.
- Explicit separation of source facts, analyst assessments, hypotheses and unknowns.
- A collaborative knowledge graph where provenance survives every transformation.
- An assistant that challenges stale assumptions rather than merely reinforcing them.

### 2. Lessons from SABLE SPEAR — Craig A. Dudley

The article describes AI finding associations across large datasets, with analysts validating false positives and supplying domain context. It distinguishes the association stage from intervention and human imagination. It also emphasizes showing the evidence behind machine-generated correlations.

**SKYNET translation**
- Correlation discovery is a lead, not a causal conclusion.
- Every proposed relationship includes supporting and contradicting evidence, source references, confidence and a validation state.
- Analysts can label false positives; those corrections become test cases and scoped feedback.
- Keep causal claims separate from association scores.
- Use synthetic or user-authorized data for demonstrations; do not infer wrongdoing from weak associations.

### 3. ODNI Panel on Commercially Available Information (2022)

The report states that commercially available information can have analytic value but creates significant privacy and civil-liberties risks. Its recommendations include cataloguing acquired data, establishing standards for acquisition/use/retention, and more precise protection for sensitive information.

**SKYNET translation**
- Maintain a source/data inventory: owner, origin, collection method, purpose, sensitivity, retention and allowed use.
- Import only user-selected data or sources with a clear lawful basis and purpose.
- Apply retention limits, export controls, deletion and audit logs.
- Do not equate publicly accessible with unrestricted or harmless.
- No covert collection, personal tracking or bulk profiling.

### 4. 1983 AI symposium and recommendations

The historical documents emphasize requirements analysis, coordination between basic AI research and practical applications, diverse computing environments, specialist training and incremental applied projects.

**SKYNET translation**
- Maintain a capability registry and requirements-to-test traceability.
- Keep model/runtime adapters modular so different compute targets can be evaluated.
- Start with bounded useful applications, then expand only when measured.
- Treat research, prototype, foundation and production as different states.

## Proposed SKYNET architecture

1. **HIVE — evidence and knowledge:** local SQLite/FTS first; optional embeddings later. Preserve source, page/line, hash, timestamp, licence/consent and evidence class.
2. **MIND — scoped memory:** separate personal, project and shared spaces; retention and deletion controls; no automatic cross-device replication.
3. **ORCHESTRATOR — task graph:** decompose goals, checkpoint progress, resume safely, cancel and enforce retry budgets.
4. **SPECIALISTS — narrow agents:** document research, code review, mobile OS research, release engineering, UI review and diagnostics.
5. **SENTINEL — independent verification:** validate sources, permissions, output schemas, security policy and test results.
6. **GOD’S EYE — operational picture:** show only observed, timestamped and sourced events; demo data is visibly labelled.
7. **EVOLUTION LAB — controlled learning:** convert explicit feedback to candidate knowledge/parameter updates; evaluate on held-out tests; require review; version and rollback.
8. **CAPABILITY REGISTRY — system inventory:** module state, permissions, dependencies, evidence, supported platforms and known limitations.

## Learning and self-improvement loop

```text
Task + permitted context
        ↓
Planner → specialist agent(s) → evidence-backed result
        ↓                         ↓
Independent verifier ← tool traces and source references
        ↓
User feedback / measured outcome
        ↓
Structured learning candidate
        ↓
Offline regression + held-out evaluation
        ↓
Human review → versioned release → monitored rollback path
```

The learning loop may update retrieval ranking, non-security scoring parameters, agent descriptions and approved workflow templates. It must not update its own permissions, security policy, secrets, approval requirements, signing keys or network exposure. Generated code runs only in a disposable sandbox with no production credentials.

## Delivery backlog

- [ ] Add a versioned agent/task schema and durable checkpoint store.
- [ ] Add a source ledger and evidence/claim relationship graph to HIVE.
- [ ] Add a feedback-to-test-case workflow with scope and reviewer metadata.
- [ ] Add independent plan/action validation before tool execution.
- [ ] Add forecast calibration metrics (Brier score, calibration buckets and outcome review).
- [ ] Add a privacy/retention inventory for every imported source.
- [ ] Add offline evaluation fixtures and a promotion report to Evolution Lab.
- [ ] Add a read-only capability registry API for Android and website dashboards.
- [ ] Add audit export and deletion verification.
- [ ] Conduct patent-claim and open-source licence review before shipping overlapping implementations.

## Research links

- [US20260105277A1](https://patents.google.com/patent/US20260105277A1/en)
- [US20260278459A1](https://patents.google.com/patent/US20260278459A1/en)
- [US20260075067A1](https://patents.google.com/patent/US20260075067A1/en)
- [US20260004204A1](https://patents.google.com/patent/US20260004204A1/en)
- [US20260127105A1](https://patents.google.com/patent/US20260127105A1/en)
- [US20230113171A1](https://patents.google.com/patent/US20230113171A1/en)
