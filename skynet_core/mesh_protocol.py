"""Authenticated message envelope for the future SKYNET private mesh.

Verifies message integrity, peer approval, scopes, timestamps and replay. This
is not transport encryption and deliberately does not open network sockets.
"""
from __future__ import annotations
from datetime import datetime, timezone
import hashlib, hmac, json, sqlite3, uuid
from typing import Any, Mapping

MAX_ENVELOPE_BYTES = 256 * 1024
ALLOWED_MESSAGES = {"status.snapshot", "hive.export"}
ALLOWED_SCOPES = {"status.read", "hive.records"}

def _canonical(value: Any) -> bytes:
    try:
        return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False).encode("utf-8")
    except (TypeError,ValueError) as exc:
        raise ValueError("message must be finite JSON data") from exc

def _timestamp(value: Any) -> datetime:
    if not isinstance(value,str) or len(value)>40: raise ValueError("sent_at must be a bounded RFC 3339 timestamp")
    try: parsed=datetime.fromisoformat(value.replace("Z","+00:00"))
    except ValueError as exc: raise ValueError("sent_at must be RFC 3339") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None: raise ValueError("sent_at must include a timezone")
    return parsed.astimezone(timezone.utc)

def _uuid(value: Any, field: str) -> str:
    try: return str(uuid.UUID(value))
    except (ValueError,TypeError,AttributeError) as exc: raise ValueError(f"{field} must be a UUID") from exc

def _secret(value: Any) -> bytes:
    if not isinstance(value,bytes) or len(value)<32: raise ValueError("peer secret must be at least 32 bytes")
    return value

def sign_message(*,sender_id:str,message_type:str,scope:str,payload:Mapping[str,Any],
                 secret:bytes,sent_at:str|None=None,message_id:str|None=None)->dict[str,Any]:
    sender=_uuid(sender_id,"sender_id"); identifier=_uuid(message_id or str(uuid.uuid4()),"message_id")
    key=_secret(secret)
    if not isinstance(message_type,str) or message_type not in ALLOWED_MESSAGES: raise ValueError("unsupported message_type")
    if not isinstance(scope,str) or scope not in ALLOWED_SCOPES: raise ValueError("unsupported data scope")
    if not isinstance(payload,Mapping): raise ValueError("payload must be a JSON object")
    stamp=sent_at or datetime.now(timezone.utc).isoformat().replace("+00:00","Z"); _timestamp(stamp)
    body={"schema_version":1,"message_id":identifier,"sender_id":sender,"message_type":message_type,
          "scope":scope,"sent_at":stamp,"payload":dict(payload)}
    encoded=_canonical(body)
    if len(encoded)>MAX_ENVELOPE_BYTES: raise ValueError("message exceeds 256 KiB")
    signature=hmac.new(key,encoded,hashlib.sha256).hexdigest()
    return {**body,"signature":signature}

class MeshVerifier:
    """Verify approved peers, narrow scopes, signatures, freshness and replay."""
    def __init__(self,peers:Mapping[str,Mapping[str,Any]],db:str|sqlite3.Connection=":memory:",
                 *,max_clock_skew_seconds:int=300)->None:
        if isinstance(max_clock_skew_seconds,bool) or not isinstance(max_clock_skew_seconds,int) or not 1<=max_clock_skew_seconds<=3600:
            raise ValueError("clock skew must be 1 to 3600 seconds")
        self._owns_db=not isinstance(db,sqlite3.Connection)
        self.db=sqlite3.connect(db) if self._owns_db else db
        self.db.execute("""CREATE TABLE IF NOT EXISTS mesh_seen_messages(
            message_id TEXT PRIMARY KEY,sender_id TEXT NOT NULL,seen_at TEXT NOT NULL)""")
        self.db.commit(); self.max_clock_skew_seconds=max_clock_skew_seconds; self.peers={}
        for raw_id,details in peers.items():
            peer_id=_uuid(raw_id,"peer id")
            if not isinstance(details,Mapping) or details.get("approved") is not True: continue
            allowed=details.get("scopes",[])
            if not isinstance(allowed,(list,tuple,set)) or any(x not in ALLOWED_SCOPES for x in allowed):
                raise ValueError("peer scopes must be an allow-listed collection")
            self.peers[peer_id]={"secret":_secret(details.get("secret")),"scopes":set(allowed)}

    def close(self)->None:
        if self._owns_db: self.db.close()

    def verify(self,envelope:Mapping[str,Any],*,now:datetime|None=None)->dict[str,Any]:
        expected={"schema_version","message_id","sender_id","message_type","scope","sent_at","payload","signature"}
        if not isinstance(envelope,Mapping) or set(envelope)!=expected:
            raise ValueError("message envelope has unknown or missing fields")
        if type(envelope["schema_version"]) is not int or envelope["schema_version"]!=1:
            raise ValueError("unsupported mesh schema")
        message_id=_uuid(envelope["message_id"],"message_id"); sender_id=_uuid(envelope["sender_id"],"sender_id")
        peer=self.peers.get(sender_id)
        if peer is None: raise PermissionError("peer is not locally approved")
        message_type,scope=envelope["message_type"],envelope["scope"]
        if not isinstance(message_type,str) or message_type not in ALLOWED_MESSAGES or not isinstance(scope,str) or scope not in ALLOWED_SCOPES:
            raise ValueError("unsupported message type or scope")
        if scope not in peer["scopes"]: raise PermissionError("peer is not approved for this data scope")
        if not isinstance(envelope["payload"],Mapping): raise ValueError("payload must be a JSON object")
        stamp=_timestamp(envelope["sent_at"]); clock=now or datetime.now(timezone.utc)
        if clock.tzinfo is None or clock.utcoffset() is None: raise ValueError("verification clock must be timezone-aware")
        if abs((clock.astimezone(timezone.utc)-stamp).total_seconds())>self.max_clock_skew_seconds:
            raise ValueError("message is outside the allowed clock-skew window")
        body={key:envelope[key] for key in expected if key!="signature"}; encoded=_canonical(body)
        if len(encoded)>MAX_ENVELOPE_BYTES: raise ValueError("message exceeds 256 KiB")
        expected_sig=hmac.new(peer["secret"],encoded,hashlib.sha256).hexdigest()
        supplied=envelope["signature"]
        if not isinstance(supplied,str) or not hmac.compare_digest(expected_sig,supplied):
            raise PermissionError("message authentication failed")
        try:
            with self.db: self.db.execute("INSERT INTO mesh_seen_messages VALUES(?,?,?)",
                (message_id,sender_id,clock.astimezone(timezone.utc).isoformat()))
        except sqlite3.IntegrityError as exc: raise PermissionError("replayed message rejected") from exc
        return {"sender_id":sender_id,"message_id":message_id,"message_type":message_type,
                "scope":scope,"sent_at":stamp.isoformat().replace("+00:00","Z"),
                "payload":dict(envelope["payload"]),"authenticated":True,"encrypted_transport":False}
