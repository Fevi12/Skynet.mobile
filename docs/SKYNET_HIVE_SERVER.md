# SKYNET private HIVE API (Termux)

This service exposes the existing HIVE SQLite knowledge base to paired clients.
It does not expose the database file itself.

## Install on the designated Termux server

From the SKYNET repository root:

\`\`\`sh
python -m pip install --upgrade pip
python -m pip install pypdf
python -m skynet_core.hive_server --init-token
\`\`\`

The token is generated once under \`~/.skynet_private/hive_api.token\` with owner-only permissions. Never paste it into GitHub, chat, source code, issue trackers, or a URL. Enter it only in the official SKYNET client you intentionally use, on a device/browser you control; the Community client keeps it in session storage for that browser tab session.

## Start locally (safe default)

\`\`\`sh
python -m skynet_core.hive_server
\`\`\`

The API binds to 127.0.0.1:8766 by default. Endpoints:
- \`GET /health\`
- \`POST /api/ask\` JSON: \`{"question":"..." }\`
- \`POST /api/import-pdf\` JSON: \`{"filename":"manual.pdf","pdf_base64":"..." }\`
- \`POST /api/sources\`

All POST routes require \`Authorization: Bearer <token>\`. Requests are bounded. PDF import stores extracted page text and SHA-256 provenance in the existing HIVE SQLite database. Duplicate pages are skipped. Scanned/image-only and encrypted PDFs are reported, not silently treated as indexed.

## LAN mode

LAN access is deliberately disabled unless TLS certificate and private key are supplied. Never expose the API with plain HTTP over Wi-Fi. Use a certificate trusted by every paired client, a firewall restricted to the private subnet, and a strong private token. Supply exact website origins with repeated \`--allow-origin https://...\`; no wildcard origins are accepted.

Example (only after a trusted certificate is provisioned):

\`\`\`sh
python -m skynet_core.hive_server --host 0.0.0.0 --tls-cert /path/to/fullchain.pem --tls-key /path/to/private-key.pem --allow-origin https://fevi12.github.io
\`\`\`

Do not upload private keys or token files to GitHub.

## Important boundaries

- This API retrieves source excerpts. It is not yet a generative LLM and will not invent a prose answer unsupported by source text.
- The HIVE website has an optional connection panel. On the same phone as Termux, it can target `http://127.0.0.1:8766`, import selected PDFs, and query the Termux database. For browser requests from GitHub Pages, the server must allow the exact origin with `--allow-origin https://fevi12.github.io`; without it, browser CORS checks reject the request. Chrome may also ask permission for local-network access. A loopback-only server can be started with `python -m skynet_core.hive_server --allow-origin https://fevi12.github.io`. The Android HIVE screen can query `http://localhost:8766` with the same token; Android's network security config permits cleartext only to `localhost` and denies it elsewhere. The Android app retains a separate offline index for documents imported directly into the app.
- Do not put PDF files, extracted text, SQLite databases, exports, tokens, certificates, or personal device paths in the public repository.
- The API must be paired with the website and Android client using a secure HTTPS origin and explicit user-provided server address/token.


## Bulk import from a PDF folder

After extracting the user's private PDF archive into a local folder, run this from the repository root in Termux:

```sh
bash tools/import_pdf_folder_termux.sh "$HOME/storage/downloads/SKYNET_PDF_LIBRARY"
```

The helper creates and verifies a SQLite backup before import, then calls `skynet_core.pdf_import`. Each PDF page becomes a separately searchable HIVE source. Identical documents are naturally deduplicated by content hash; original files are never changed. The importer accepts files up to 40 MiB and 2,500 pages. Scanned/image-only PDFs are skipped with an explicit OCR-required reason.

## Private community API (same Termux service)

The authenticated server also provides a small SQLite-backed community API. It shares the same bearer-token gate and loopback/TLS binding policy as HIVE; it is not a public social network. Routes use `POST /api/community` with one of these JSON actions:

- `{"action":"feed"}` — list the latest 100 posts and their replies.
- `{"action":"post","author":"...","body":"..."}` — create a post.
- `{"action":"reply","author":"...","post_id":1,"body":"..."}` — reply to a post.
- `{"action":"react","author":"...","post_id":1}` — add one reaction per author and post.
- `{"action":"rooms"}` / `{"action":"create_room","name":"..."}` — list or create rooms.
- `{"action":"messages","room":"Generelt"}` — retrieve recent room messages.
- `{"action":"send_message","author":"...","room":"Generelt","body":"..."}` — send a message.

Community records are stored separately in `~/.skynet_private/hive_knowledge_community.db` (derived from the configured HIVE DB path). The same token protects these routes. The Community website calls these endpoints after the user enters the server address and bearer token; its connection check now verifies an authenticated API request before reporting success. The website stores the server address and token in session storage for the current browser session. The Community client persists only the display-name preference in localStorage; server posts, replies and messages are not written there, and the previous cached community-record key is cleared during migration. The server uses one shared bearer token, not individual accounts: author/profile names are caller-supplied labels and are not authenticated identities. Anyone holding the shared token can read and modify all community records. This is a private single-trust-group prototype, not a public or multi-tenant community. Server-side per-user accounts, roles/permissions, realtime delivery, moderation, abuse controls, and file transfer are not implemented. Back up the community SQLite database separately; browser-local cached state is not a backup.
