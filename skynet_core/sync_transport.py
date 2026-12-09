"""TLS-only HTTPS transport for authenticated SKYNET peer synchronization.

No network activity occurs until a host explicitly creates a server or calls
SyncHTTPSClient.deliver_one/deliver_pending. TLS certificate verification is
always enabled; redirects and non-HTTPS endpoints are rejected.
"""
from __future__ import annotations

import json
import ssl
import threading
import urllib.error
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Callable, Iterable, Mapping

from .authenticated_sync import (
    MAX_ENVELOPE_BYTES,
    AuthenticationError,
    AuthenticatedSyncEngine,
    EnvelopeError,
    ReplayError,
    SyncError,
)

SYNC_PATH = "/v1/sync"
MAX_ACK_BYTES = 16 * 1024


class TransportError(RuntimeError):
    """A TLS transport or peer response failed validation."""


def _https_url(value: str) -> str:
    if not isinstance(value, str) or len(value) > 2048:
        raise TransportError("endpoint must be a bounded HTTPS URL")
    parsed = urllib.parse.urlsplit(value)
    if (
        parsed.scheme.lower() != "https"
        or not parsed.hostname
        or parsed.username is not None
        or parsed.password is not None
        or parsed.fragment
        or parsed.query
        or parsed.path != SYNC_PATH
    ):
        raise TransportError("endpoint must be a credential-free HTTPS /v1/sync URL")
    try:
        port = parsed.port
    except ValueError as exc:
        raise TransportError("endpoint port is invalid") from exc
    if port is not None and not 1 <= port <= 65535:
        raise TransportError("endpoint port is invalid")
    return value


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class SyncHTTPSClient:
    """HTTPS sender with normal CA/hostname validation and optional mTLS."""

    def __init__(
        self,
        timeout: float = 10.0,
        ca_file: str | None = None,
        client_cert: str | None = None,
        client_key: str | None = None,
    ) -> None:
        if not isinstance(timeout, (int, float)) or isinstance(timeout, bool) or not 1 <= timeout <= 60:
            raise ValueError("timeout must be between 1 and 60 seconds")
        if bool(client_cert) != bool(client_key):
            raise ValueError("client_cert and client_key must be supplied together")
        self.timeout = float(timeout)
        self.context = ssl.create_default_context(cafile=ca_file)
        self.context.minimum_version = ssl.TLSVersion.TLSv1_2
        if client_cert:
            self.context.load_cert_chain(client_cert, client_key)
        self._opener = urllib.request.build_opener(
            _NoRedirect(), urllib.request.HTTPSHandler(context=self.context)
        )

    def _post(self, endpoint: str, envelope: Mapping[str, Any]) -> dict[str, Any]:
        url = _https_url(endpoint)
        body = json.dumps(
            envelope, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
            allow_nan=False,
        ).encode("utf-8")
        if len(body) > MAX_ENVELOPE_BYTES:
            raise TransportError("outbound envelope exceeds transport size limit")
        request = urllib.request.Request(
            url, data=body,
            headers={"Content-Type": "application/json", "Accept": "application/json"},
            method="POST",
        )
        try:
            with self._opener.open(request, timeout=self.timeout) as response:
                status = getattr(response, "status", None)
                if status != 200:
                    raise TransportError("peer returned an unexpected HTTP status")
                if response.headers.get_content_type() != "application/json":
                    raise TransportError("peer response is not application/json")
                raw = response.read(MAX_ACK_BYTES + 1)
        except urllib.error.HTTPError as exc:
            if exc.code in (301, 302, 303, 307, 308):
                raise TransportError("HTTPS redirects are not accepted") from exc
            raise TransportError(f"peer returned HTTP {exc.code}") from exc
        except (urllib.error.URLError, TimeoutError, ssl.SSLError, OSError) as exc:
            raise TransportError("HTTPS peer delivery failed") from exc
        if len(raw) > MAX_ACK_BYTES:
            raise TransportError("peer acknowledgement exceeds size limit")
        try:
            acknowledgement = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise TransportError("peer acknowledgement is not valid JSON") from exc
        if not isinstance(acknowledgement, dict):
            raise TransportError("peer acknowledgement must be a JSON object")
        return acknowledgement

    def deliver_one(
        self,
        engine: AuthenticatedSyncEngine,
        envelope: Mapping[str, Any],
        endpoint: str,
        local_peer_id: str,
    ) -> dict[str, Any]:
        """Send one queued envelope; only a valid signed receipt clears its outbox."""
        message_id = envelope.get("message_id")
        sync_id = envelope.get("payload", {}).get("sync_id")
        if (
            not isinstance(message_id, str) or not isinstance(sync_id, str)
            or envelope.get("sender") != local_peer_id
            or not isinstance(envelope.get("recipient"), str)
        ):
            raise TransportError("outbound message identity does not match this device")
        try:
            acknowledgement = self._post(endpoint, envelope)
            if not engine.mark_sent(
                message_id, acknowledgement, local_peer_id=local_peer_id
            ):
                raise TransportError("outbox did not accept the verified acknowledgement")
        except Exception:
            try:
                engine.record_delivery_attempt(sync_id)
            except (ValueError, SyncError):
                pass
            raise
        return {"message_id": message_id, "sync_id": sync_id, "status": "acknowledged"}

    def deliver_pending(
        self,
        engine: AuthenticatedSyncEngine,
        endpoint_for_peer: Callable[[str], str],
        local_peer_id: str,
        limit: int = 50,
    ) -> list[dict[str, Any]]:
        if not callable(endpoint_for_peer):
            raise TypeError("endpoint_for_peer must be callable")
        if type(limit) is not int or not 1 <= limit <= 100:
            raise ValueError("limit must be an integer from 1 to 100")
        results = []
        for envelope in engine.pending_outbound()[:limit]:
            try:
                endpoint = endpoint_for_peer(envelope["recipient"])
                results.append(self.deliver_one(
                    engine, envelope, endpoint, local_peer_id
                ))
            except Exception as exc:
                results.append({
                    "message_id": envelope.get("message_id"),
                    "status": "retry",
                    "error": type(exc).__name__,
                })
        return results


def create_tls_server(
    engine: AuthenticatedSyncEngine,
    bind_address: tuple[str, int],
    certfile: str,
    keyfile: str,
    local_peer_id: str,
    allowed_peers: Iterable[str],
    client_ca_file: str | None = None,
) -> ThreadingHTTPServer:
    """Create a TLS-only receiver; caller owns serve_forever and shutdown.

    If client_ca_file is supplied, mutual TLS is mandatory. Regardless of
    mTLS, every envelope is independently checked against the HMAC peer
    allowlist and per-peer key resolver.
    """
    if not isinstance(local_peer_id, str) or not 1 <= len(local_peer_id) <= 128:
        raise ValueError("local_peer_id must be a bounded string")
    if isinstance(allowed_peers, (str, bytes)):
        raise ValueError("allowed_peers must be a collection of peer IDs")
    approved = frozenset(allowed_peers)
    if not approved or any(not isinstance(peer, str) or not peer for peer in approved):
        raise ValueError("at least one valid approved peer is required")

    class SyncRequestHandler(BaseHTTPRequestHandler):
        server_version = "SKYNETSync/1"
        sys_version = ""

        def log_message(self, format: str, *args: Any) -> None:
            # Never log request bodies, credentials, or peer payload data.
            return

        def _reply(self, status: int, payload: Mapping[str, Any]) -> None:
            raw = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(raw)

        def do_POST(self) -> None:
            if self.path != SYNC_PATH:
                self._reply(404, {"error": "not_found"})
                return
            try:
                length_header = self.headers.get("Content-Length")
                if length_header is None or not length_header.isdecimal():
                    self._reply(411, {"error": "content_length_required"})
                    return
                length = int(length_header)
                if not 1 <= length <= MAX_ENVELOPE_BYTES:
                    self._reply(413, {"error": "payload_too_large_or_empty"})
                    return
                if self.headers.get_content_type() != "application/json":
                    self._reply(415, {"error": "application_json_required"})
                    return
                raw = self.rfile.read(length)
                if len(raw) != length:
                    self._reply(400, {"error": "truncated_request"})
                    return
                try:
                    envelope = json.loads(raw.decode("utf-8"))
                except (UnicodeDecodeError, json.JSONDecodeError):
                    self._reply(400, {"error": "invalid_json"})
                    return
                if not isinstance(envelope, dict):
                    self._reply(400, {"error": "json_object_required"})
                    return
                engine.receive(
                    envelope, local_peer_id, approved
                )
                acknowledgement = engine.create_acknowledgement(
                    envelope, local_peer_id, approved
                )
                self._reply(200, acknowledgement)
            except AuthenticationError:
                self._reply(401, {"error": "peer_authentication_failed"})
            except ReplayError:
                self._reply(409, {"error": "replay_rejected"})
            except EnvelopeError:
                self._reply(400, {"error": "envelope_rejected"})
            except SyncError:
                self._reply(400, {"error": "sync_policy_rejected"})
            except Exception:
                self._reply(500, {"error": "internal_error"})

    class Server(ThreadingHTTPServer):
        daemon_threads = True
        allow_reuse_address = True

    server = Server(bind_address, SyncRequestHandler)
    try:
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.minimum_version = ssl.TLSVersion.TLSv1_2
        context.load_cert_chain(certfile=certfile, keyfile=keyfile)
        if client_ca_file:
            context.load_verify_locations(cafile=client_ca_file)
            context.verify_mode = ssl.CERT_REQUIRED
        server.socket = context.wrap_socket(server.socket, server_side=True)
        return server
    except Exception:
        server.server_close()
        raise
