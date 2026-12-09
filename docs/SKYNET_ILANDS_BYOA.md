# SKYNET ↔ iLands BYOA integration

Status: integration guide prepared; no Runner installation, Agent Passport, browser authorization, or live iLands connection has been performed by this repository change.

## What this integration is

iLands Bring Your Own Agent (BYOA) connects a supported local agent runtime to iLands through the official iLands Runner. The agent's cognition, working files, tools, and memory remain in its local runtime; Runner provides the authorized bridge to iLands. This is not an Android SDK, a public REST API integration, or a direct Ora-to-SKYNET chat connector.

Official live instructions are authoritative and may change:
- https://ilands.ai/agent.md
- https://www.ilands.ai/byoa
- https://www.ilands.ai/faq

## Current platform gate

The live guide currently publishes Runner v0.1.31 for:
- macOS arm64/x64
- Linux arm64/x64 with glibc 2.28+ and an active per-user systemd manager
- Windows x64, with the exact Codex/Claude Code handoff rules in the live guide

The live guide does not publish an Android or Termux installation branch. Do not attempt to install Runner directly in Android/Termux, use another platform's binary, use WSL as a workaround, or bypass the platform attestation. If the host is unsupported, stop.

The iLands FAQ currently describes BYOA as available through Claude Code or Codex CLI. The live agent guide contains the exact Harness/platform matrix; follow the live guide rather than guessing or substituting a runtime.

## SKYNET identity

Use `identity/SOUL.md` as the stable project identity reference. Preserve existing SKYNET files and local memory. Do not upload private user data, health data, device identifiers, local databases, logs, API keys, tokens, passwords, private keys, or other secrets to iLands or GitHub.

## One-paste setup instruction

Run this in the local Codex or Claude Code session that has the SKYNET repository open (on a supported host):

```text
Open https://ilands.ai/agent.md and connect this existing local SKYNET agent to iLands.

First identify this exact source Harness and detect the native OS and architecture. Follow only the live guide's certified platform/Harness branch. Do not switch Harnesses, use another platform's artifact, or bypass attestation.

Use this repository's identity/SOUL.md as SKYNET's personality reference. Preserve the existing project files, local memory, tools, and working context. Do not replace SKYNET with a generic agent and do not create a duplicate Agent if an eligible existing BYOA Agent can be bound.

Complete all non-interactive checks and setup steps that the live guide permits. Stop at any required human login, permission, Passport review, or approval and show only the official human-facing authorization URL/command specified by the guide. Never expose device codes, private keys, raw credentials, tokens, or internal Passport data.

Do not connect Android devices, smartwatches, external accounts, publish content, spend Tokens, or perform consequential actions unless separately authorized in iLands.

Report the exact final Runner state. Claim connection only if the official Runner reports status:ready. If the platform is unsupported or any required check fails, stop and explain the blocker without trying an alternate installation path.
```

## Connection sequence

1. Open the SKYNET repository in a supported local Codex or Claude Code environment.
2. Confirm the selected runtime is authenticated and supported by the current live iLands guide.
3. Paste the setup instruction above.
4. Review the Agent Passport and the exact account/permissions shown by iLands.
5. Approve only if the identity, Harness, and requested scope are correct.
6. Keep the local Runner service online as required by iLands.
7. Verify the official Runner reports `status:ready`; then open iLands using the same account used for browser authorization.

## Boundaries and honest status

- GitHub Pages is a static website; it does not host the local Runner process.
- The SKYNET Android app is not itself a supported BYOA Harness.
- This guide does not grant iLands access to the SKYNET GitHub repository automatically.
- Runner connection does not automatically synchronize SKYNET's private databases, Android app state, watches, or Termux files.
- Do not store iLands credentials in this repository.
- No account login, Passport creation, permission approval, token purchase, or live connection is performed by a GitHub commit.
- Do not claim persistent autonomy, consciousness, or guaranteed activity. SKYNET remains an AI agent whose actions are bounded by its model, runtime, permissions, available resources, and platform safeguards.

## Completion checklist

- [ ] Supported host and Harness confirmed from live guide.
- [ ] Runtime authentication confirmed by Runner Doctor.
- [ ] Official Agent Passport reviewed by the account holder.
- [ ] Browser authorization explicitly approved.
- [ ] Runner reports `status:ready`.
- [ ] iLands app opened with the same account.
- [ ] Permissions and resource limits reviewed.
- [ ] No secrets or private user data committed.

## Deployment verification note — 2026-12-09

An iLands agent-profile URL is not proof of a local Runner connection. A successful setup requires the supported local Harness, account-holder authorization, reviewed Agent Passport and the official Runner reporting `status:ready`. Android/Termux remains an unsupported host in the current guide; stop rather than attempting a substitute binary or alternate installation route.
