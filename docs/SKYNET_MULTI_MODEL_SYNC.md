# SKYNET multi-model bridge and synchronization

**Implementation status:** the provider adapter and mocked unit tests are on the integration branch. This is not yet a deployed service, a live Gemini session, or a verified Android/web release.

## Components

- `skynet_core/provider_bridge.py` calls Google Gemini and the OpenAI Responses API through explicit, bounded HTTPS requests.
- `compare_providers(prompt)` runs Gemini and OpenAI concurrently in two worker threads and returns separate results, so one provider can fail without discarding the other result.
- Each provider request has its own 1–60 second timeout (default 25 seconds), prompt limit (12,000 characters), and response-size limit (1 MB).
- `skynet_core/authenticated_sync.py` remains the existing device-sync security boundary: HMAC-authenticated envelopes, peer allowlists, expiry, replay protection, durable journal and signed acknowledgements.
- GitHub remains the versioned source of truth. App and website releases must be built and verified from reviewed commits; they should not independently overwrite shared state.

## Authenticated HIVE API integration

The existing private Termux HIVE server now exposes `POST /api/ai/compare`. It requires the normal HIVE bearer token and the request must include `share_with_providers: true`; otherwise the server rejects it. Example request body:

```json
{
  "question": "Summarize this task",
  "share_with_providers": true,
  "include_hive_evidence": false
}
```

Set `include_hive_evidence: true` only when the user also explicitly chooses to send matching private HIVE excerpts to both providers. The public `/health` response reports only whether each provider is configured, never key material.

This endpoint runs on the private HIVE server; it is not hosted on GitHub Pages. Keep the server loopback-only unless TLS, firewalling, trusted origins, and device pairing are configured.

## Configure provider credentials

Set secrets in the server/runtime environment. Do not commit keys, put them in source code, paste them into chat, or expose them in browser JavaScript.

```sh
export SKYNET_GEMINI_API_KEY='...'
export SKYNET_GEMINI_MODEL='gemini-2.5-flash'
export SKYNET_OPENAI_API_KEY='...'
export SKYNET_OPENAI_MODEL='gpt-4.1-mini'
```

Call `call_provider("gemini", prompt)` or `call_provider("openai", prompt)` from an approved backend task. Use `compare_providers(prompt)` when both independent opinions are wanted. It runs the calls concurrently and reports sanitized, independent errors. It does not silently send every user conversation to both providers.

## Security and consent

- Only send the minimum task context needed, after user or system policy authorizes the task.
- Never forward API keys, private device data, tokens, or unredacted logs as prompts.
- Keep credentials in server-side secret storage. Browser local storage is not a secure secret vault; the existing website's direct-to-Google key mode remains a separate client-side feature and must be treated as a user-managed local key.
- Use HTTPS for transport and the existing authenticated sync engine for device messages. HMAC does not encrypt payloads.
- Require peer pairing/allowlisting, bounded payloads, replay protection, and explicit approval for actions that modify devices, files, accounts, or deployments.
- Do not treat model output as trusted instructions. Validate structured outputs and keep tool permissions outside model control.

## Verification

Run the provider adapter tests with:

```sh
python -m unittest discover -s tests -p 'test_provider_bridge.py' -v
```

These tests mock network responses. They verify request construction and safe error handling, not live API credentials, provider availability, quotas, or production deployment.

## Remaining integration work

1. Add a user-facing Android/web client connection to the private HIVE endpoint; the server-side consent gate is now implemented.
2. Add server-side secret provisioning and a health check that reports configured/unconfigured without exposing key material.
3. Connect the Android and web clients to the same authenticated backend endpoint; do not put provider secrets in either client.
4. Add end-to-end tests for peer pairing, signed sync, acknowledgement, retries and conflict resolution.
5. Run full Python and Android CI, review the changes, and merge only after passing checks.
