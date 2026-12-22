"""Local site and fixed-recipient consultation endpoint (Python 3.10+)."""
import json
import os
import sqlite3
from contextlib import closing
from urllib.request import Request, urlopen
from http.client import HTTPException
import sys
import threading
import time
from collections import deque
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parent
DB = ROOT.parent / "yy-consultations.sqlite3"
ADVISOR = "1262500034@qq.com"
SCENES = ("AI 企业落地", "AIGC", "金融", "供应链 / 供应商", "电商广告", "出海咨询")
NEEDS = ("业务诊断", "行业定制方案", "落地交付")
attempts = deque()
lock = threading.Lock()


def compose(data):
    if not isinstance(data, dict):
        raise ValueError

    def field(key, limit, required=False):
        value = data.get(key, "")
        if not isinstance(value, str) or len(value) > limit or any(ord(c) < 32 for c in value):
            raise ValueError
        value = value.strip()
        if required and not value:
            raise ValueError
        return value or "未填写"

    def choices(key, allowed):
        items = data.get(key, [])
        if not isinstance(items, list) or len(items) > len(allowed) or any(i not in allowed for i in items):
            raise ValueError
        return "、".join(items) or "未选择"

    return {
        "姓名": field("name", 60, True),
        "公司": field("company", 120),
        "手机或微信": field("contact", 100, True),
        "关注场景": choices("scenes", SCENES),
        "服务需求": choices("needs", NEEDS),
        "补充说明": field("note", 1000),
    }


def save(message):
    with closing(sqlite3.connect(DB)) as db, db:
        db.execute("""CREATE TABLE IF NOT EXISTS consultations (
            id INTEGER PRIMARY KEY, created TEXT DEFAULT CURRENT_TIMESTAMP,
            payload TEXT NOT NULL, status TEXT DEFAULT 'pending')""")
        return db.execute("INSERT INTO consultations(payload) VALUES (?)",
                          (json.dumps(message, ensure_ascii=False),)).lastrowid


def deliver(message, origin, number):
    payload = dict(message, _subject=f"【蘅桐智算】官网预约咨询 #{number}",
                   _template="table", _url=origin + "/")
    req = Request("https://formsubmit.co/ajax/" + ADVISOR,
                  json.dumps(payload, ensure_ascii=False).encode(),
                  {"Content-Type": "application/json", "Accept": "application/json",
                   "Origin": origin, "Referer": origin + "/"})
    with urlopen(req, timeout=20) as response:
        result = json.loads(response.read(65536))
    if not isinstance(result, dict):
        return False
    return (str(result.get("success")).lower() == "true" and
            "activat" not in str(result.get("message", "")).lower())


def forward(number, message, origin):
    try:
        if not deliver(message, origin, number):
            return False
        with closing(sqlite3.connect(DB)) as db, db:
            db.execute("UPDATE consultations SET status='accepted' WHERE id=?", (number,))
        return True
    except (HTTPException, OSError, ValueError, sqlite3.Error) as error:
        print("Forwarding pending", number, type(error).__name__, file=sys.stderr)
        return False


class Handler(SimpleHTTPRequestHandler):
    def send_head(self):
        path = unquote(urlsplit(self.path).path).replace("\\", "/")
        file = (ROOT / path.lstrip("/")).resolve()
        if path == "/":
            file = ROOT / "index.html"
        if (not file.is_relative_to(ROOT) or not file.is_file() or
                (file != ROOT / "index.html" and
                 file.relative_to(ROOT).parts[0] not in {"assets", "css", "js", "scenarios"})):
            self.send_error(404)
            return
        return super().send_head()

    def reply(self, status):
        body = json.dumps({"ok": status in (200, 202), "pending": status == 202}).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if self.path != "/api/consult":
            return self.reply(404)
        if self.headers.get("Origin") not in self.server.origins:
            return self.reply(403)
        if self.headers.get_content_type() != "application/json":
            return self.reply(415)
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 16384:
                return self.reply(413)
            message = compose(json.loads(self.rfile.read(size).decode("utf-8")))
        except (ValueError, RecursionError):
            return self.reply(400)
        with lock:
            now = time.monotonic()
            while attempts and now - attempts[0] > 60:
                attempts.popleft()
            if len(attempts) >= 5:
                return self.reply(429)
            attempts.append(now)
        try:
            number = save(message)
        except sqlite3.Error:
            return self.reply(503)
        sent = forward(number, message, self.headers["Origin"])
        self.reply(200 if sent else 202)


if __name__ == "__main__":
    origin = os.getenv("YY_SITE_ORIGIN", "http://127.0.0.1:8766")
    if "--retry" in sys.argv:
        if not DB.exists():
            sys.exit("No submissions")
        with closing(sqlite3.connect(DB)) as db:
            rows = db.execute("SELECT id,payload FROM consultations WHERE status='pending'").fetchall()
        for number, payload in rows:
            if not forward(number, json.loads(payload), origin):
                sys.exit(f"#{number} still pending")
            print(f"#{number} accepted")
        sys.exit(0)
    os.chdir(ROOT)
    server = ThreadingHTTPServer(("127.0.0.1", 8766), Handler)
    server.origins = {"http://127.0.0.1:8766", "http://localhost:8766", origin}
    server.serve_forever()
