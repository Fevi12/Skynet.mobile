# SKYNET automation, release and synchronization plan

## Goal

Keep GitHub source, GitHub Pages, Android test artifacts and future desktop/mobile images consistent without silently changing a user's device or overwriting local data.

## Source-of-truth rules

1. Git main is the source for released source code.
2. Module registry is the source for capability status.
3. Website status is generated or validated from that registry.
4. Every build records the exact commit SHA, toolchain and artifact checksum.
5. Android and desktop artifacts are separate platform outputs from the same approved source revision.
6. User data (HIVE, MIND, health, media, device keys and settings) is never stored in Git or overwritten by an application update.

## Automation lanes

| Lane | Trigger | Automated work | Publication |
|---|---|---|---|
| Pull request | Every PR | Unit tests, schema validation, Android lint/build where relevant, secret checks, docs/link checks, CodeQL | No production release |
| Main push | Merge/push | Full relevant CI, website build/deploy, Android debug artifact | Testing prerelease only |
| Scheduled health | Every 6–12 hours | Compile, tests, workflow health, docs/status consistency | Report only |
| Dependency maintenance | Dependabot schedule | Dependency update PRs and CI | Human-reviewed PR |
| Nightly desktop | Scheduled/manual | VM image build, boot test, SBOM and checksums | Internal CI artifact |
| Release candidate | Explicit tag/approval | Signed build, provenance, compatibility matrix, rollback test | Candidate channel |
| Stable release | Explicit approval | Staged rollout and signed metadata | Stable channel |

## What may be automated without approval

- Run tests and static analysis.
- Build unsigned/debug artifacts.
- Deploy public documentation after a reviewed merge.
- Open dependency/update pull requests.
- Produce checksums, SBOMs and reports.
- Detect stale documentation and create an issue.

## What requires explicit approval

- Merge code or dependency upgrades that change behavior.
- Publish a production release or sign with production keys.
- Enable new network endpoints or peer sync.
- Pair devices or grant data scopes.
- Upload/export personal data.
- Install an APK, OS image, firmware or recovery image.
- Unlock bootloaders, wipe storage, repartition or flash hardware.
- Enable physical actuators or background sensor collection.

## Cross-device synchronization protocol

A sync record must include:
- schema version;
- record type and stable ID;
- origin device ID;
- origin revision / causal metadata;
- content digest;
- creation and update timestamps;
- consent scope and destination peer;
- deletion tombstone when applicable.

The receiver validates peer identity, scope, expiry, schema compatibility, size, digest and replay status before staging. The user can preview and approve a data class before commit. Conflicts are retained as explicit alternatives until resolved. Acknowledgements are signed and durable. Retries are bounded and idempotent.

Do not sync by copying entire SQLite database files while they are active. Use application-level export/import transactions and tested migrations. Exclude health data, biometric data, raw media, secrets, credentials and private keys by default.

## GitHub-to-client update protocol

GitHub Actions is a build and release control plane, not a phone management channel.

A future client updater must:
1. fetch a signed manifest over authenticated TLS;
2. verify signature, product, platform, minimum version and expiry;
3. download a content-addressed artifact;
4. verify checksum and signing identity;
5. stage the update;
6. preserve user data and create a rollback point;
7. request OS/user approval where required;
8. install only through the platform's supported update mechanism;
9. report result and keep a recovery path.

The Android app can receive normal app updates through Android's supported installation/store mechanisms. GitHub Actions cannot silently install an APK on a disconnected phone.

## Failure handling

- No network: keep local features available; queue only explicitly consented data.
- Low storage: stop before destructive work; preserve original files.
- Invalid signature/checksum: reject and log.
- Expired/revoked peer: reject; never fall back to unauthenticated mode.
- Schema mismatch: quarantine record and request compatible client.
- Conflict: preserve both versions.
- Failed update: rollback to last known-good version.
- Lost device: revoke peer identity and rotate affected keys.
- Partial deployment: keep previous site/artifact available and mark release incomplete.

## Existing baseline vs target

Existing repository has GitHub Actions, scheduled health checks, Pages deployment, Android debug builds, testing-only prereleases and Dependabot PRs. The Python code includes synchronization protocol/journal foundations. None of this proves live Android↔Termux↔web↔PC sync, silent installs, a running update daemon or production signing. This document defines the target; implementation is tracked separately.
