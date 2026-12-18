# SKYNET — public launch, software and sustainability audit

**Audit date:** 18 December 2026  
**Repository:** [Fevi12/Skynet.mobile](https://github.com/Fevi12/Skynet.mobile)  
**Audited baseline:** `main` at `cc118088445ab3963471e0bc13654cfe8b6f6844`  
**Scope:** public repository metadata, recursive source tree, Android manifest/build configuration, website source, public release metadata, open pull requests, recent GitHub Actions runs, public funding/press pages, and relevant official platform guidance.

> This is a point-in-time remote audit. It does not claim access to the user's phone, Termux files, private accounts, live production server, or physical Android hardware. CI success is not proof of real-device operation. Findings below distinguish observed facts from recommendations.

## 1. Executive assessment

SKYNET has a substantial public software foundation: a native Android project, a GitHub Pages website, a Python/SQLite core, documentation, tests, and GitHub Actions workflows. The repository is public and Pages is enabled.

**It is not yet one unified online product.** The Android app, browser site and Termux/Python core use separate data stores. There is no verified production backend providing shared accounts, real-time messaging, unified memory or cross-device synchronization. Several capabilities are explicitly foundations or partial implementations.

The most important near-term work is not adding more feature names. It is to make the current user journeys reliable, correct the download path, finish and test the online AI path, protect the main branch, and publish releases with trustworthy provenance.

## 2. Verified repository and CI snapshot

- Repository visibility: public; default branch: `main`; Pages enabled.
- Repository description is generic (`Ai artificial intelligence`); no homepage URL or repository topics were configured in the inspected metadata.
- Main head at audit time: `cc118088445ab3963471e0bc13654cfe8b6f6844`, dated 9 December 2026. The repository had activity on feature branches on 18 December, but those changes were not yet part of main.
- Main branch protection: not enabled; the branch API reported `protected: false`, and no repository rulesets were returned.
- Six pull requests were open at audit time: #32, #31, #30, #29, #28 and #17.
- The scheduled Daily Health Check run #608 on 18 December passed. Its steps covered Python compilation/tests, Termux shell syntax, website entry-point checks, support-page/navigation checks and required documentation. This does not test every browser interaction, external API, Android runtime or physical device.
- PR #32's latest observed head had successful Android APK build, Android PR verification, Core Verification, Documentation Validation, Daily Health Check and CodeQL runs. It remains a draft and has not been installed on a physical phone.
- The public release endpoint currently resolves to stable tag `android-203`, published 8 December. It contains a debug APK, not a production-signed release.

## 3. Critical findings and required fixes

### P0 — Website download points to an old debug release

The website links to:

`https://github.com/Fevi12/Skynet.mobile/releases/latest/download/SKYNET-debug.apk`

GitHub's `releases/latest` endpoint resolves to the latest non-prerelease release. At audit time this was `android-203` from 8 December, not the newest testing prerelease or the latest feature-branch build. The website therefore risked labelling an old debug APK as the latest app. **This PR corrects the two main-page download actions to open the Releases page**, where the user can select the newest published build rather than receiving an old stable debug asset. The visible wording now directs users to choose a release. A future release API-backed download page may discover the newest eligible asset dynamically, show its version, commit and SHA-256, and fall back safely to the Releases page. Do not silently present a debug build as a stable release.

### P0 — No shared online runtime

The static website can call Google's Gemini API directly when a user supplies a key. The main Android branch does not yet contain the AI chat activity shown in PR #32. The main website, Android app and Termux HIVE do not share a production API, identity system, conversation store or synchronized memory.

**Fix:** define and deploy one small, authenticated HTTPS API before promising unified online features. Use provider keys only on the server, per-user authentication, rate limits, request-size limits, timeouts, audit-safe logs, deletion/export controls and explicit consent before external model calls. Never put provider secrets in the APK, website source, URL query strings, Git history or client-side persistent storage. Treat Android, web and Termux as separate clients of versioned API contracts.

### P0 — Public client-side API key handling needs hardening

The main website currently stores its Gemini key in `localStorage` and sends it in the request URL query string. URLs can be copied into logs, diagnostics or browser history in ways that headers avoid. Browser storage is accessible to scripts running on the same origin.

PR #32 proposes using an API-key header and per-tab `sessionStorage` for the website. This is a useful reduction in exposure, but it is still a browser-held credential, not a substitute for a server-side provider gateway. Review the final diff and test key removal, error paths and XSS exposure before merging.

### P0 — Main branch has no enforced protection

The main branch is currently unprotected. This makes accidental or compromised direct pushes a larger risk.

**Fix:** configure a GitHub ruleset/branch protection requiring pull requests, successful Core Verification, Documentation Validation, Android build/lint where Android files change, CodeQL, and at least one review where practical. Block force pushes and deletion. Require conversation resolution. Keep release publishing permissions isolated to the release job. The current audit connection could read branch state but did not apply repository administration settings.

### P1 — Android candidate needs device verification and release signing

PR #32 adds an Android Gemini chat, encrypted-at-rest key storage using Android Keystore, a user-triggered assistant route, speech input/output, and a DFIR evidence helper. Its CI passed on the observed head. Its own description correctly states that no physical OnePlus installation or smoke test has been performed.

**Release gates:** install on a selected supported phone; test fresh install and upgrade, online/offline transitions, invalid or revoked API keys, no network, denied permissions, process recreation, small screen, accessibility, low storage, crash logs, and data deletion. Then build a non-debug release variant, sign it with a user-controlled protected key, verify package/signature/checksum and test the signed artifact. Do not distribute the debug APK as production.

Android's official release guidance requires signed APKs and recommends testing the release build on real handset/tablet form factors and ensuring remote services are production-ready.

### P1 — Open pull requests need a controlled integration sequence

- **#32 Android AI chat / assistant entry / DFIR:** strongest immediate user-facing candidate; draft, CI green on observed head, no physical device validation. Review provider model availability and key handling; then test on-device.
- **#30 Gemini + OpenAI provider bridge:** draft, adds a local Termux server route and explicit consent. Do not call it “online for everyone” until a reachable production HTTPS deployment, auth lifecycle, abuse controls, provider billing limits and operational monitoring exist. It currently requires local server setup and secrets.
- **#29 SKYNET OS 4.0:** draft blueprint and feature work. Keep future OS/distribution language separate from current Android app capabilities.
- **#28 Android Gradle / AGP major migration:** keep isolated. Rebase on current main, verify the exact supported AGP/Gradle/Kotlin/JDK combination against official compatibility documentation, run clean build/lint/tests and compare signed outputs. Do not merge based only on an older green run.
- **#31 setup-python update:** small dependency update; verify workflow tests and merge independently.
- **#17 research/mobile distribution proposal:** stale draft with non-mergeable status at audit time; preserve its research content, but do not merge wholesale without rebasing and reviewing against current architecture.

Do not merge all open PRs in one batch. Integrate one workstream at a time, rerun checks on the final head, and keep a rollback point.

### P1 — Website is a static app, not a hosted account service

The current Pages site is a static client. Conversation history and local HIVE documents are browser-local. Browser-local history does not automatically appear on another phone or in the Android app. A static website cannot itself host a durable authenticated messaging service.

**Fix:** make the product modes explicit:
1. Offline/local mode: browser-local and device-local data.
2. Connected mode: user signs into the SKYNET API; server-backed conversations and community data are available according to permissions.
3. Private/local network mode: optional Termux HIVE server, authenticated and explicitly configured.
4. Degraded mode: provider unavailable, network offline or API quota exceeded; show a useful error and preserve local drafts.

Use one API schema and shared contract tests across clients. Add health, readiness and version endpoints, migrations, backups, rate limits, observability and incident response before calling the service production-ready.

## 4. Functional completion matrix

Use the module registry as the source of truth. Do not mark a feature “present” merely because a menu item or mock screen exists.

| Area | Observed status | Completion evidence still required |
|---|---|---|
| Android assistant shell | Present | Physical-device navigation and accessibility tests |
| Android cloud AI chat | Candidate in PR #32, not on main | Merge after review, device test, server/client key policy |
| Website chat | Present, local-first with optional Gemini | API key hardening; backend and shared account model for sync |
| HIVE/PDF knowledge | Local foundation | OCR for scans, robust ingestion, deletion/export and cross-client API |
| Voice | Partial | Supported-device/language tests, permission denial and lifecycle |
| God's Eye | Foundation | Clearly distinguish synthetic demo data from authenticated live telemetry |
| Community/Messenger | Partial/foundation | Public account service, moderation, realtime delivery, abuse controls, attachment scanning |
| Smart Home | Foundation | Real adapter, authenticated hub, safe allowlists, confirmation and physical-device test |
| Wearable Bridge | Partial | Vendor data availability, physical watch test, attribution and permissions |
| Device mesh/sync | Foundation | Peer enrollment, secure key provisioning, TLS/mTLS deployment, revocation and end-to-end integration tests |
| Adaptive core | Partial | Cross-client persistence, evaluation evidence and human-approved rollback |
| Android distribution | Debug testing prereleases | Release signing, provenance, SHA-256, upgrade test and stable channel |

## 5. Security, privacy and supply-chain controls

1. Adopt a workflow dependency lockfile or pin third-party GitHub Actions to verified full commit SHAs. GitHub documents that tags can move and that a lockfile can cover transitive action dependencies.
2. Keep workflow permissions minimal. Use read-only defaults; grant release write permission only to the job that publishes releases.
3. Add full-history secret scanning and dependency review. The current Core Verification scans tracked current files for selected high-confidence patterns; it is not a complete historical secret scanner.
4. Add automated web checks for local links, JavaScript errors, accessibility basics, broken navigation, stale download assets and external service failure handling.
5. Add API tests for authentication, authorization, request limits, rate limiting, CORS, CSRF where relevant, injection, logging redaction and data deletion.
6. Maintain an SBOM, dependency inventory, APK checksum, source commit, build environment and release notes for every public build.
7. Keep private PDFs, memory databases, API keys, access tokens, device identifiers, personal records and backups out of public GitHub and Pages.
8. Publish only the minimum founder profile needed for project accountability: chosen public name, project role, public GitHub handle and a dedicated project contact. Do not publish home address, private phone, identity numbers, personal records, passwords, recovery codes or banking credentials as “marketing.”
9. The current public support page contains personal recipient/bank-transfer details. This is a material privacy and fraud-risk surface. Prefer a dedicated payment provider or verified sponsorship channel, and do not copy those details into other pages, posts or marketing assets. Review whether the current page should be changed before broader promotion.

## 6. Public relations, search visibility and distribution

The goal is discoverability and trust, not indiscriminate posting or spam.

### Public project identity

Use the same product name, short description, logo, project URL and feature-status language everywhere:
- Name: **SKYNET**
- One-line description: **An open, local-first AI assistant ecosystem for Android, web and Linux/Termux.**
- Official website: https://fevi12.github.io/Skynet.mobile/
- Source and issue tracker: https://github.com/Fevi12/Skynet.mobile
- Releases: https://github.com/Fevi12/Skynet.mobile/releases
- Status: https://fevi12.github.io/Skynet.mobile/status.html
- Press page: https://fevi12.github.io/Skynet.mobile/press.html

The repository description should be rewritten from the generic “Ai artificial intelligence” to the same factual one-line description. Add relevant topics (for example `android`, `ai-assistant`, `local-first`, `open-source`, `termux`, `knowledge-management`) only where they accurately describe code in main. Set the repository homepage to the official Pages URL.

### Search and press readiness

- Add accurate page titles, meta descriptions, Open Graph/Twitter cards, canonical URLs, favicon, sitemap.xml and robots.txt.
- Use structured data only for facts that can be verified; never invent downloads, users, ratings, revenue, endorsements or partner relationships.
- Maintain a press kit with logo assets, screenshots from real builds, a short demo video, installation steps, supported Android versions, privacy summary, license, release history and contact.
- Publish a monthly engineering update with shipped work, failed/rolled-back work, known limitations, security fixes and next milestones.
- Share targeted, useful posts in relevant open-source/Android/AI communities, developer forums and product directories only where promotion is allowed. Tailor each post, disclose that this is an independent project, invite testing and issue reports, and avoid repetitive cross-posting.
- Ask for independent reviews and accessibility/security feedback. Never buy fake stars, downloads, reviews or followers.

### Suggested 90-day outreach measures

Track monthly: unique website visitors, GitHub visitors, stars/forks, issue response time, release downloads, successful install reports, crash-free sessions, verified contributors, support income, operating costs and resolved security findings. Establish a baseline before setting growth targets. Do not treat clicks or social impressions as evidence that the software works.

## 7. Economic sustainability — Norway

This is a product strategy, not legal, tax or financial advice.

### Recommended sequence

1. **Open-source trust first:** publish code, license, status, roadmap, issue process and reproducible test evidence.
2. **Voluntary individual sponsorship:** consider GitHub Sponsors. Norway is listed as a supported region; approval, identity, bank and tax onboarding are still required. Do not imply that sponsorship is a tax-deductible charitable donation.
3. **One small paid service only when deliverable:** e.g. installation/configuration support or a clearly scoped integration. Publish price, scope, response time, refund/cancellation terms and support limits before accepting payment.
4. **Business structure only when justified:** if activity becomes ongoing commercial work, assess registration, accounting, tax, consumer and VAT obligations before scaling.
5. **Institutional partnerships later:** only after a stable product, privacy/security documentation, support capacity and a clear service-level model exist.

### Norway-specific checks

- Skatteetaten describes donation-based crowdfunding as gifts; gifts to private individuals generally do not provide the donor with a tax deduction. Deduction rules apply to qualifying approved organisations and conditions.
- Income from activity carried out with the objective of earning money can be taxable. Keep records of receipts, costs, invoices and what was delivered.
- The VAT registration threshold is generally NOK 50,000 of VAT-liable turnover over a rolling 12-month period for most businesses/organisations. This is not a tax-free income threshold; VAT treatment depends on the type of sale.
- A sole proprietorship has personal liability. Registration and legal structure should be considered before recurring paid services.

### Funding transparency

Use NOK as the reporting currency. Publish only aggregate, documented figures: amount received, platform fees, project costs, refunds and remaining project balance. Do not publish donor names or transaction details without consent. Separate voluntary support from payment for services and from investment; do not promise equity, returns or guaranteed outcomes.

## 8. Release and continuous update design

Recommended pipeline:

1. Every pull request: formatting/static checks, unit tests, docs/link validation, Android build/lint for app changes, CodeQL and secret/dependency checks.
2. Merge to main: build Android candidate, generate checksum/SBOM/provenance, deploy Pages, update public status from the same module registry.
3. Testing channel: publish a clearly labelled prerelease; provide changelog, supported devices, known issues, source commit and SHA-256.
4. Stable channel: require production signing, release checklist, real-device smoke tests, upgrade/rollback test, privacy/security review and maintainer approval.
5. Scheduled health check: verify website availability, API readiness, release links, certificates, stale dependencies, broken external links and expired credentials without exposing secrets.
6. Rollback: preserve previous known-good APK and website deployment; never auto-install a new APK on a user's phone without explicit approval.

Do not promise silent app updates. Android distribution must use an approved store or a user-initiated download/install flow. Website deployment can be automated after merge; app installation remains user-controlled.

## 9. Ordered execution backlog

### P0 — before broad promotion
- [ ] Fix website download route so it cannot advertise an old debug build as “latest.”
- [ ] Add clear testing/stable channel labels and release checksum/source metadata.
- [ ] Harden browser key handling; prioritize server-side provider gateway.
- [ ] Protect main with required checks and review.
- [ ] Complete PR #32 review and physical-device test before merge.
- [ ] Audit public support-page personal/banking disclosure before further advertising.
- [ ] Publish a truthful capability matrix and known-limitations page.

### P1 — make it a real connected product
- [ ] Deploy authenticated HTTPS API with monitoring, backups and abuse controls.
- [ ] Integrate Android and website through the same versioned API.
- [ ] Add account/session management, consent, export and deletion.
- [ ] Implement shared conversation persistence and explicit sync conflict handling.
- [ ] Finish Community backend and moderation before opening public sign-ups.
- [ ] Release a signed production APK and test install/upgrade on target devices.

### P2 — reliability and growth
- [ ] Add browser E2E tests, Android instrumentation tests and API integration tests.
- [ ] Add accessibility, performance, battery, offline and low-storage test suites.
- [ ] Add action lockfile/SHA pinning, full-history secret scan, SBOM and dependency review.
- [ ] Improve repository metadata, SEO, press kit and monthly release communications.
- [ ] Evaluate one paid service and GitHub Sponsors only after the project can reliably support users.

## 10. Definition of “working”

A feature is complete only when:
- the visible control is connected to a real implementation;
- success and failure states are handled;
- permissions and consent are respected;
- data is stored, transmitted and deleted according to documented rules;
- unit, integration and end-to-end tests pass;
- the supported physical device/browser has been tested;
- security and privacy review is complete;
- public status, release notes and documentation match the actual build.

No audit can guarantee that every present or future defect has been found. The practical safeguard is a continuous, evidence-based release process that detects regressions, blocks unsafe releases and supports rollback.

---

## Official references used

- GitHub Actions dependency lockfiles: https://docs.github.com/en/actions/concepts/security/workflow-dependency-lockfiles
- GitHub Actions secure use: https://docs.github.com/en/actions/reference/security/secure-use
- Android release preparation: https://developer.android.com/studio/publish/preparing
- Android publishing and website distribution: https://developer.android.com/studio/publish
- GitHub Sponsors supported regions and fees: https://docs.github.com/en/sponsors/getting-started-with-github-sponsors/about-github-sponsors
- GitHub Sponsors onboarding: https://docs.github.com/en/sponsors/receiving-sponsorships-through-github-sponsors/setting-up-github-sponsors-for-your-personal-account
- Norwegian crowdfunding and gifts: https://www.skatteetaten.no/person/skatt/hjelp-til-riktig-skatt/bank-og-lan/crowdfunding/
- Norwegian VAT registration: https://www.skatteetaten.no/en/business-and-organisation/vat-and-duties/vat/register-change-delete
- Registering a sole proprietorship: https://www.brreg.no/en/sole-proprietorship-2/registering-a-sole-proprietorship/
