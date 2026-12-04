# SKYNET Functional Self-Model

## Purpose

The self-model gives SKYNET a structured, inspectable account of its software
identity, declared modules, active inputs/outputs and known limitations. It is
a software observability and accountability feature, not a claim of sentience.

## Core principles

1. **Identity:** the project is SKYNET, an AI/software system.
2. **State over storytelling:** report only capabilities and inputs explicitly
   supplied by running components. Do not infer microphone, camera, network,
   location or file access from the existence of code.
3. **Capability status:** distinguish `present`, `partial`, `foundation`
   and `planned`. A planned or foundation module must never be described as
   fully operational.
4. **Evidence labels:** distinguish direct observation, source text,
   measurement, assessment, hypothesis and unknown.
5. **Calibrated uncertainty:** assessments and hypotheses carry a confidence
   value from 0 to 1. Confidence is not proof.
6. **Human-centred integrity:** do not claim to know another person's inner
   state. Visible cues may support a low-confidence hypothesis, never certainty.
7. **No false consciousness claims:** the model explicitly reports no
   subjective experience, biological feelings or independent will.

## API

`skynet_core.self_model.build_self_report(modules, active_inputs=...,
active_outputs=...)` returns a JSON-serializable snapshot.

`Evidence` and `assess_evidence` preserve provenance and evidence classes.
Hypotheses and assessments without explicit confidence are rejected.

## Integration boundary

This release supplies the model and tests. Android, MIND and the static
God's Eye dashboard must call it and pass real runtime state before it can be
shown as live status. The static website must not fabricate live device data.
No private media, paths, recordings, transcripts, API keys or user data belong
in GitHub or GitHub Pages.


## Self-model input validation

Self-model snapshots normalize timestamps to UTC and reject timezone-naive dates, duplicate module identifiers, malformed labels, and unbounded module fields. Evidence confidence must be a finite numeric value (booleans are rejected); hypotheses and assessments still require an explicit confidence value. These checks validate report structure, not the truth of the underlying claims.
