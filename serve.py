#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CTI自習コースのローカルサーバ。

これで開くと、ノート枠の「保存」ボタンが learners/<週>_notes.md に直接書き込みます。
(index.html をダブルクリックで開いた場合は保存ボタンが .md ダウンロードに切り替わります)

使い方:
    python3 serve.py
    → 表示された http://127.0.0.1:8000/index.html をブラウザで開く
    停止は Ctrl+C
"""

import http.server
import socketserver
import json
import os
import re
import urllib.parse

ROOT = os.path.dirname(os.path.abspath(__file__))
LEARNERS = os.path.join(ROOT, "learners")
PORT_CANDIDATES = list(range(8000, 8011))
WEEK_RE = re.compile(r"^week\d+$")


def safe_week(w):
    """パストラバーサル防止: week + 数字 のみ許可。"""
    w = (w or "").strip()
    return w if WEEK_RE.match(w) else None


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=ROOT, **kw)

    def _json(self, code, obj):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    # GET /notes?week=weekN → 保存済みノートの中身(無ければ空文字)
    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/notes":
            qs = urllib.parse.parse_qs(parsed.query)
            wid = safe_week(qs.get("week", [""])[0])
            if not wid:
                self.send_error(400, "bad week")
                return
            fp = os.path.join(LEARNERS, wid + "_notes.md")
            content = ""
            if os.path.isfile(fp):
                with open(fp, encoding="utf-8") as f:
                    content = f.read()
            body = content.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/markdown; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        return super().do_GET()

    # POST /save  {week, content} → learners/weekN_notes.md に書き込み
    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/save":
            length = int(self.headers.get("Content-Length", 0) or 0)
            raw = self.rfile.read(length) if length else b""
            try:
                data = json.loads(raw.decode("utf-8"))
            except Exception:
                self._json(400, {"ok": False, "error": "invalid json"})
                return
            wid = safe_week(data.get("week"))
            if not wid:
                self._json(400, {"ok": False, "error": "bad week"})
                return
            content = data.get("content", "")
            if not isinstance(content, str):
                self._json(400, {"ok": False, "error": "bad content"})
                return
            os.makedirs(LEARNERS, exist_ok=True)
            rel = os.path.join("learners", wid + "_notes.md")
            with open(os.path.join(ROOT, rel), "w", encoding="utf-8") as f:
                f.write(content)
            self._json(200, {"ok": True, "path": rel})
            return
        self.send_error(404)

    def log_message(self, fmt, *args):
        pass  # アクセスログは抑制


def main():
    os.makedirs(LEARNERS, exist_ok=True)
    socketserver.TCPServer.allow_reuse_address = True
    last_err = None
    for port in PORT_CANDIDATES:
        try:
            httpd = socketserver.TCPServer(("127.0.0.1", port), Handler)
        except OSError as e:
            last_err = e
            continue
        with httpd:
            print("CTIトレーニングを起動しました。ブラウザで次を開いてください:")
            print("    http://127.0.0.1:%d/index.html" % port)
            print("ノートの「保存」は learners/ に直接書き込みます。停止は Ctrl+C")
            try:
                httpd.serve_forever()
            except KeyboardInterrupt:
                print("\n停止しました。")
            return
    print("ポート %s がすべて使用中で起動できませんでした: %s" % (PORT_CANDIDATES, last_err))


if __name__ == "__main__":
    main()
