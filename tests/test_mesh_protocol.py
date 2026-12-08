import unittest, uuid
from datetime import datetime, timezone
from skynet_core.mesh_protocol import MeshVerifier, sign_message

class MeshProtocolTests(unittest.TestCase):
    def setUp(self):
        self.sender=str(uuid.uuid4()); self.secret=b"S"*32
        self.now=datetime(2026,12,8,12,0,tzinfo=timezone.utc)
        self.verifier=MeshVerifier({self.sender:{"secret":self.secret,"approved":True,"scopes":["status.read"]}})
        self.addCleanup(self.verifier.close)
    def message(self,**kwargs):
        values=dict(sender_id=self.sender,message_type="status.snapshot",scope="status.read",
                    payload={"state":"online"},secret=self.secret,sent_at="2026-12-08T12:00:00Z")
        values.update(kwargs); return sign_message(**values)
    def test_valid_message_is_authenticated_but_not_encrypted(self):
        result=self.verifier.verify(self.message(),now=self.now)
        self.assertTrue(result["authenticated"]); self.assertFalse(result["encrypted_transport"])
    def test_replay_rejected(self):
        msg=self.message(); self.verifier.verify(msg,now=self.now)
        with self.assertRaisesRegex(PermissionError,"replayed"): self.verifier.verify(msg,now=self.now)
    def test_tampering_rejected(self):
        msg=self.message(); msg["payload"]["state"]="changed"
        with self.assertRaisesRegex(PermissionError,"authentication"): self.verifier.verify(msg,now=self.now)
    def test_unapproved_peer_and_wrong_scope_rejected(self):
        unknown=str(uuid.uuid4())
        msg=sign_message(sender_id=unknown,message_type="status.snapshot",scope="status.read",
                         payload={},secret=self.secret,sent_at="2026-12-08T12:00:00Z")
        with self.assertRaises(PermissionError): self.verifier.verify(msg,now=self.now)
        with self.assertRaises(PermissionError): self.verifier.verify(self.message(scope="hive.records"),now=self.now)
    def test_stale_and_future_messages_rejected(self):
        for stamp in ("2026-12-08T11:50:00Z","2026-12-08T12:10:00Z"):
            with self.assertRaisesRegex(ValueError,"clock-skew"):
                self.verifier.verify(self.message(sent_at=stamp),now=self.now)
    def test_rejects_weak_secrets_and_arbitrary_commands(self):
        with self.assertRaisesRegex(ValueError,"32 bytes"):
            sign_message(sender_id=self.sender,message_type="status.snapshot",scope="status.read",payload={},secret=b"weak")
        with self.assertRaisesRegex(ValueError,"message_type"):
            sign_message(sender_id=self.sender,message_type="shell.exec",scope="status.read",payload={},secret=self.secret)
    def test_exact_envelope_schema(self):
        msg=self.message(); msg["extra"]=True
        with self.assertRaisesRegex(ValueError,"unknown or missing"): self.verifier.verify(msg,now=self.now)
if __name__=="__main__": unittest.main()
