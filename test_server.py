import json
import threading
import tempfile
import sqlite3
from contextlib import closing
import unittest
from http.client import HTTPConnection
from unittest.mock import patch
import server


class ConsultationTest(unittest.TestCase):
    def setUp(self):
        server.attempts.clear()
        self.http = server.ThreadingHTTPServer(("127.0.0.1", 0), server.Handler)
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        db = patch.object(server, "DB", server.Path(temp.name) / "test.sqlite3")
        db.start()
        self.addCleanup(db.stop)
        self.http.origins = {"http://localhost"}
        threading.Thread(target=self.http.serve_forever, daemon=True).start()
        self.addCleanup(self.http.server_close)
        self.addCleanup(self.http.shutdown)

    def submit(self, data, origin="http://localhost"):
        connection = HTTPConnection(*self.http.server_address, timeout=3)
        connection.request("POST", "/api/consult", json.dumps(data),
                           {"Origin": origin, "Content-Type": "application/json"})
        response = connection.getresponse()
        self.assertEqual(json.load(response), {"ok": response.status in (200, 202), "pending": response.status == 202})
        connection.close()
        return response.status

    @patch("server.urlopen")
    def test_consult(self, client):
        response = client.return_value.__enter__.return_value
        response.read.return_value = b'{"success":"true","message":"sent"}'
        data = dict(name="测试", contact="demo", company="公司", scenes=["金融"],
                    needs=["业务诊断"], note="说明", to="other@example.com")
        self.assertEqual(self.submit(data, "https://other.example"), 403)
        self.assertEqual(self.submit({}), 400)
        self.assertEqual(self.submit(dict(data, contact=" ")), 400)
        client.assert_not_called()
        self.assertEqual(self.submit(data), 200)
        request = client.call_args.args[0]
        self.assertEqual(request.full_url, "https://formsubmit.co/ajax/1262500034@qq.com")
        payload = json.loads(request.data)
        self.assertNotIn("to", payload)
        for value in ("测试", "demo", "公司", "金融", "业务诊断", "说明"):
            self.assertIn(value, payload.values())
        response.read.return_value = b'{"success":true,"message":"Activate first"}'
        self.assertEqual(self.submit(data), 202)
        client.side_effect = TimeoutError()
        for _ in range(3):
            self.assertEqual(self.submit(data), 202)
        self.assertEqual(self.submit(data), 429)
        with closing(sqlite3.connect(server.DB)) as db:
            rows = db.execute("SELECT status FROM consultations ORDER BY id").fetchall()
            self.assertEqual(rows, [("accepted",)] + [("pending",)] * 4)
