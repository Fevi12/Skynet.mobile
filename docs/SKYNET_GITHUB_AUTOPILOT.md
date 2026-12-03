# SKYNET GitHub Autopilot

This repository uses GitHub Actions as its repeatable automation layer.

## What runs automatically

- **Android build:** the existing Android workflow builds and verifies a debug APK on pushes to `main` and when manually started.
- **Website deployment:** the existing Pages workflow deploys the contents of `docs/` after website changes are pushed to `main`.
- **Core verification:** the existing core workflow compiles the Python core and runs the unit tests on pushes, pull requests, and manual runs.
- **Daily health check:** the SKYNET Daily Health Check runs every day at 04:20 UTC, and also on pushes, pull requests, or manual dispatch. It checks Python compilation, unit tests, the website entry point, and key documentation.

## Safe operating rules

1. Automation uses read-only repository permissions unless a workflow explicitly needs more.
2. No workflow may invent, claim, or simulate subjective consciousness. SKYNET's self-model is a software representation of identity, capabilities, state, and limitations.
3. No API keys, passwords, personal documents, or private device data belong in Git.
4. APKs produced by the current Android workflow are debug builds for testing, not production-signed releases.
5. A passing workflow proves only the checks it runs; it does not prove every app feature works on a physical phone.

## How to use it

Open the repository's **Actions** tab and select **SKYNET Daily Health Check** to inspect a run or start one manually. Review failed job logs before changing application code.

## Current known boundary

GitHub Actions can build, test, and deploy committed repository content. It cannot read uncommitted files stored only in a phone's Termux home directory. Those changes must first be pushed or otherwise added to the repository before automation can process them.
