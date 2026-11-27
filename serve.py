"""The company wiki as a small local website with search. No internet needed.

    GET /                 home page
    GET /pages/<name>     one page, as plain text (Markdown)
    GET /search?q=words   JSON list of matching pages
"""
import json
import re
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

WIKI = Path(__file__).resolve().parent / "dataset" / "wiki"


def pages():
    return {p.stem: p.read_text(encoding="utf-8") for p in sorted(WIKI.glob("*.md"))}


def search(query, limit=5):
    words = set(re.findall(r"\w+", query.lower()))
    results = []
    for name, text in pages().items():
        low = (name + " " + text).lower()
        score = sum(low.count(w) for w in words) + 10 * sum(w in name for w in words)
        if score:
            first = next((l for l in text.splitlines() if any(w in l.lower() for w in words)), "")
            results.append({"page": name, "url": f"/pages/{name}", "snippet": first[:200], "score": score})
    return sorted(results, key=lambda r: -r["score"])[:limit]


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        url = urlparse(self.path)
        path = unquote(url.path).strip("/")
        if path == "search":
            body = json.dumps(search(parse_qs(url.query).get("q", [""])[0]))
            return self.reply(200, body, "application/json")
        # Pages are looked up by name, so no file path from the request is ever opened.
        name = "home" if path == "" else path.removeprefix("pages/")
        page = pages().get(name)
        if page is None:
            return self.reply(404, "Page not found. Try /search?q=...", "text/plain")
        return self.reply(200, page, "text/plain")

    def reply(self, status, body, kind):
        data = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", f"{kind}; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):
        pass


def start(port=0):
    """Starts the wiki in the background and returns its address. Port 0 picks a free one."""
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{server.server_address[1]}"


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", 8765), Handler)
    print("Wiki running at http://127.0.0.1:8765  (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
