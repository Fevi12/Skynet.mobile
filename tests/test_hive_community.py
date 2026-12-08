import json
import tempfile
import threading
import unittest
from pathlib import Path
from urllib.request import Request, urlopen

from skynet_core.hive_server import Handler, HiveHTTPServer


class HiveCommunityApiTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.server = HiveHTTPServer(
            ("127.0.0.1", 0), Handler, token="community-test-token-" * 3,
            db_path=Path(self.tmp.name) / "hive_knowledge.db",
            allowed_origins={"https://fevi12.github.io"},
        )
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.url = "http://127.0.0.1:%d/api/community" % self.server.server_address[1]
        self.token = "community-test-token-" * 3

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=3)
        self.tmp.cleanup()

    def call(self, payload):
        request = Request(
            self.url, data=json.dumps(payload).encode(),
            headers={"Content-Type": "application/json", "Authorization": "Bearer " + self.token},
            method="POST",
        )
        with urlopen(request, timeout=3) as response:
            return json.loads(response.read().decode())

    def test_forum_post_reply_and_reaction(self):
        created = self.call({"action": "post", "author": "Test", "body": "Hello SKYNET"})
        post_id = created["id"]
        self.assertEqual(created["status"], "created")
        self.call({"action": "reply", "author": "Tester", "post_id": post_id, "body": "Svar"})
        self.call({"action": "react", "author": "Tester", "post_id": post_id})
        feed = self.call({"action": "feed"})["posts"]
        self.assertEqual(feed[0]["body"], "Hello SKYNET")
        self.assertEqual(feed[0]["likes"], 1)
        self.assertEqual(feed[0]["replies"][0]["body"], "Svar")

    def test_rooms_and_messages(self):
        self.call({"action": "create_room", "name": "Utvikling"})
        self.call({"action": "send_message", "author": "Test", "room": "Utvikling", "body": "Status OK"})
        rooms = self.call({"action": "rooms"})["rooms"]
        self.assertIn("Utvikling", [room["name"] for room in rooms])
        messages = self.call({"action": "messages", "room": "Utvikling"})["messages"]
        self.assertEqual(messages[0]["body"], "Status OK")

    def test_invalid_post_is_rejected(self):
        from urllib.error import HTTPError
        request = Request(
            self.url, data=json.dumps({"action": "post", "body": ""}).encode(),
            headers={"Content-Type": "application/json", "Authorization": "Bearer " + self.token},
            method="POST",
        )
        with self.assertRaises(HTTPError) as caught:
            urlopen(request, timeout=3)
        self.assertEqual(caught.exception.code, 400)


if __name__ == "__main__":
    unittest.main()
