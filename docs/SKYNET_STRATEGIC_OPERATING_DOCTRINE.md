# SKYNET Strategic Operating Doctrine

**Status:** Active decision framework  
**Scope:** Product, engineering, research, funding, communications, partnerships and releases.

This document turns the project's strategic principles into a practical operating system. It is a decision aid, not a claim that planned capabilities already exist.

## 1. Primary objective

Build a dependable, useful and economically sustainable SKYNET ecosystem that creates measurable value for its owner and users. Prefer completed, maintained capabilities over feature count, speculative roadmaps or impressive but unverified claims.

Every initiative must answer:
1. What concrete problem does this solve?
2. Who benefits, and how will that benefit be observed?
3. What is the smallest safe version that can be shipped?
4. What will it cost to build, operate and maintain?
5. What evidence would make us continue, change direction or stop?

## 2. Strategic lenses

### Bernays — communication, reputation and adoption

Use clear positioning, audience understanding, consistent identity, credible evidence and useful public communication. Explain why a capability matters, who it serves, what it can and cannot do, and how people can participate.

**Boundary:** no fabricated testimonials, fake social proof, concealed sponsorship, impersonation, coercive persuasion or misleading claims. Trust is an asset; never trade it for short-term attention.

### Friedman — incentives, competition and resource discipline

Prefer voluntary exchange, clear value propositions, measurable outcomes, low avoidable costs, transparent incentives and sustainable operating models. Compare build-versus-buy options and account for maintenance costs, not just initial implementation.

Funding must remain lawful and transparent. Bank transfer may be offered on private request; account details and donor/payment information must never be committed to public source code, app packages, logs or public pages. Do not describe ordinary project support as tax-deductible charity unless the legal status supports that claim.

### Engineering discipline

Prefer boring, testable foundations: version control, backups, reproducible builds, least privilege, explicit permissions, secure defaults, source provenance, automated tests, human review and rollback. Reuse mature upstream projects when licences and security reviews permit.

## 3. Priority order

1. **Protect the owner and existing devices.** No destructive device actions, bootloader unlocks, wipes, flashing, hidden monitoring or always-on microphone behaviour without a separate explicit approval and recovery plan.
2. **Keep the current product reliable.** Fix regressions, improve install/build success, documentation, accessibility and performance before expanding scope.
3. **Deliver user-visible value.** Prioritise features that solve a repeated real task and can be demonstrated end-to-end.
4. **Strengthen HIVE and knowledge quality.** Preserve source provenance, local-first storage, bounded imports, useful search and clear deletion/export controls.
5. **Improve security and interoperability.** Authentication, encryption, permission boundaries, update integrity, backups and compatibility come before enabling network services.
6. **Grow sustainably.** Improve onboarding, documentation, demos, transparent funding information and community contribution paths only when the product can support the attention generated.
7. **Explore ambitious research.** OS distribution, adaptive algorithms and new AI architectures remain gated experiments until independently tested.

## 4. Decision scorecard

Score each proposed initiative from 0–5 on each dimension:

| Dimension | Question |
|---|---|
| User value | Does it solve a real, recurring problem? |
| Evidence | Can the result be tested and demonstrated? |
| Strategic fit | Does it strengthen the core SKYNET direction? |
| Cost and maintenance | Is the full lifecycle affordable? |
| Security and privacy | Can risk be bounded and explained? |
| Delivery confidence | Can it be completed with available tools and resources? |

Default rule: prioritise high-value, high-evidence, low-risk work. A severe privacy, safety, licensing or data-loss risk is a stop condition regardless of score. Do not use the score as a substitute for human approval on consequential actions.

## 5. Delivery loop

For each work item:
1. Inspect the current repository and module registry; do not assume old phone files exist on a new device.
2. Record the baseline and create a backup or use an isolated branch.
3. Define acceptance criteria before implementation.
4. Implement the smallest coherent change.
5. Run relevant tests, builds and security checks.
6. Update documentation and capability status ('present', 'partial', 'foundation' or 'planned').
7. Review the diff for secrets, personal data, licensing issues and inflated claims.
8. Commit to a named branch and report the exact commit and test result.
9. Merge or publish only after required checks and explicit approval where needed.
10. Keep a rollback path for changes that affect devices, data or services.

## 6. Outcome measures

Track a small set of honest indicators:
- successful clean builds and installs;
- automated test pass rate and unresolved critical defects;
- time to complete the project's most useful user workflows;
- number of modules with verified end-to-end behaviour;
- documented security findings and time to resolution;
- onboarding completion and voluntary repeat use, where measured with consent;
- operating costs, funding received and spending, reported separately and accurately.

Do not invent user counts, revenue, donations, performance gains or security certifications. If a metric is not measured, label it **not measured**.

## 7. Automation and approval boundaries

Automation may safely handle repository inspection, formatting, routine tests, documentation checks, dependency alerts, draft reports and reversible changes on isolated branches.

Require explicit owner approval before:
- merging or publishing a release;
- spending money, opening paid services or making financial commitments;
- publishing personal, banking or donor information;
- collecting or sharing personal data;
- enabling remote access, network listeners, device pairing or background collection;
- changing device partitions, bootloaders, firmware or installed operating systems;
- deploying self-modifying code or allowing an algorithm to approve and deploy its own changes.

Adaptive systems may propose changes and evaluate them against held-out data. They must retain version history, explain the evidence, support rollback and require human approval before production adoption.

## 8. Stop, simplify or reverse

Stop an initiative when it creates unacceptable risk, cannot demonstrate user value, duplicates a better-maintained solution, exceeds available maintenance capacity, or depends on claims that cannot be verified. Simplify rather than adding another subsystem to compensate for a weak foundation.

## 9. Public communication standard

Every public page, release note and funding statement should be:
- accurate about what is shipped versus planned;
- understandable without specialist knowledge;
- specific about limitations and data handling;
- transparent about costs, funding status and conflicts;
- respectful of user choice and privacy.

## 10. Default strategic decision

When evidence is incomplete, choose the reversible, least-cost, privacy-preserving option that produces a testable result. Protect the existing working system, ship one useful improvement at a time, measure it, and only then expand.
