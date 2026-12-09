# SKYNET — Public presence and distribution strategy

**Status:** staged publishing plan; destinations are not claimed as active unless a live link and release evidence are recorded.  
**Canonical identity:** SKYNET  
**Canonical source:** https://github.com/Fevi12/Skynet.mobile  
**Current public site:** https://fevi12.github.io/Skynet.mobile/

## 1. Objective

Make SKYNET discoverable and usable beyond a single code-hosting website. Build a consistent public presence with one canonical identity, clear project description, transparent capability status, reproducible releases and links back to the canonical source.

"Everywhere on the internet" is a long-term distribution goal, not a literal promise that every platform can be controlled or that every service accepts third-party publishing.

## 2. Canonical public entry points

| Channel | Purpose | Publication gate |
|---|---|---|
| Official website | Main introduction, downloads, docs, status and contact | Public Pages deployment succeeds |
| Source repository | Source, issues, roadmap, security policy and contributions | CI and review |
| Releases | Versioned Android testing and stable artifacts | Testing builds labelled; stable requires production signing |
| API documentation | Integration contract and SDK entry points | Stable, versioned API actually exists |
| Developer documentation | Architecture, setup, contribution and security | Reproducible instructions |
| Project announcement | Concise overview and demo links | Claims checked against status registry |

The website is a public entry point; it is not a live backend or a substitute for an installed client.

## 3. Candidate distribution channels

Only publish when the artifact, account ownership, policy and maintenance responsibilities are ready.

### Android
- Google Play: production application, privacy disclosures, signing, support and store review.
- F-Droid: only if the build is reproducible, source and dependencies meet inclusion policy, and release automation is compatible.
- Obtainable APK: publish signed artifacts, SHA-256, source commit and testing/stable labels.

### Desktop and Linux
- Flathub, Snap Store and distro repositories after a real desktop client exists.
- Homebrew, winget and Scoop only for supported CLI/tools with tested update and uninstall behavior.
- Container registries only for a documented server component with a secure default configuration.

### Developer ecosystem
- PyPI for a stable Python package with clean dependency metadata and release provenance.
- npm only for a real web SDK or CLI package.
- GitHub Marketplace only for a functioning, reviewed Action or integration.
- Hugging Face only for models, datasets or demos that are genuinely publishable and licensed.
- OpenAPI specification and SDK examples only after an actual stable API is deployed.

### Community and discovery
- Reddit, Hacker News, relevant forums, Mastodon, Bluesky, YouTube and technical blogs.
- Use transparent project-owner accounts, disclose affiliations, respect community rules and answer criticism honestly.
- Never spam, impersonate users, buy fake engagement, fabricate testimonials or present roadmap items as working features.

## 4. Required public package for every channel

- Consistent name: SKYNET.
- One-sentence description and a longer factual overview.
- Official website and canonical source links.
- Current version, supported platforms and install instructions.
- Capability labels: present, partial, foundation, planned.
- Privacy model, permissions, network behavior and data retention.
- Security contact and vulnerability-reporting instructions.
- Release checksum, signing identity and source commit.
- Clear support status, known issues and compatibility matrix.
- License and third-party attribution.

## 5. Search and discoverability

- Use a stable title, page descriptions, canonical URLs, Open Graph metadata and a sitemap.
- Add structured project metadata where accurate; do not add fake ratings, downloads or endorsements.
- Publish focused technical articles showing real demos, architecture decisions, benchmarks and limitations.
- Keep documentation internally linked and run link checks in CI.
- Use descriptive repository topics and release notes.
- Track search indexing and broken links without collecting unnecessary visitor data.

## 6. Release and synchronization rules

- main is the canonical source branch; reviewed tags identify releases.
- GitHub Pages deploys reviewed website content from the approved branch.
- Android, desktop and server artifacts must identify the same source commit when released together.
- Build outputs are not automatically production releases.
- Never upload user databases, HIVE/MIND content, health records, credentials, device identifiers or private keys to public channels.
- Client updates must be signed, verified, staged, user-approved where the platform requires it, and recoverable.
- Do not promise cross-platform synchronization until authenticated transport, peer enrollment, consent scopes, conflict handling and end-to-end tests are complete.

## 7. Staged rollout

### Stage A — Foundation
- Maintain the official site, repository, status page and transparent release notes.
- Add consistent identity, metadata, sitemap and link validation.
- Publish a concise press kit and contributor guide.

### Stage B — Developer adoption
- Stabilize Python package boundaries and versioned API contracts.
- Publish SDKs and package registry entries only after tests and ownership are established.
- Add reproducible example deployments.

### Stage C — Platform distribution
- Build and test a genuine desktop client.
- Prepare Android store packaging and production signing.
- Submit to suitable distribution channels and maintain their release requirements.

### Stage D — Community
- Publish demonstrations and engineering write-ups.
- Establish public issue triage and security disclosure.
- Maintain a predictable release cadence and changelog.

## 8. Success measures

Measure real outcomes: successful installs, verified downloads, active contributors, issue response time, documentation task completion, reproducible builds, release failure rate, crash-free sessions and user-reported usefulness. Separate measured data from estimates. Do not collect personal telemetry without informed consent.

## 9. Current limitation

The current repository and Pages site provide public source, documentation, status, and testing APK releases. This does not establish presence on app stores, package registries, social networks, third-party AI directories, or a production API. Those require separate accounts, review, actual platform artifacts and ongoing maintenance.
