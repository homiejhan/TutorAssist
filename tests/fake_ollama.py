"""A stand-in for Ollama: the same HTTP endpoints, with answers chosen by the test."""
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class FakeOllama:
    """``reply(system, user, body)`` returns the model's text (or a list of texts, used in turn)."""

    def __init__(self, reply, models=("test:1b",), vision=False, thinks=True):
        self.reply, self.models, self.vision, self.thinks = reply, list(models), vision, thinks
        self.asked: list[dict] = []
        outer = self

        class H(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def _json(self, d, code=200):
                b = json.dumps(d).encode()
                self.send_response(code)
                self.send_header("Content-Length", str(len(b)))
                self.end_headers()
                self.wfile.write(b)

            def do_GET(self):
                if self.path == "/api/version":
                    return self._json({"version": "0.99"})
                return self._json({"models": [{"name": m, "size": 7_200_000_000, "details": {"families": ["test"]}} for m in outer.models]})

            def do_POST(self):
                body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                if self.path == "/api/show":
                    return self._json({"capabilities": ["completion", *(["vision"] if outer.vision else [])]})
                if self.path == "/api/pull":
                    rows = [{"status": "pulling", "digest": "a", "total": 100, "completed": n} for n in (10, 60, 100)] + [{"status": "success"}]
                    outer.models.append(body["model"])
                else:
                    if "think" in body and not outer.thinks:
                        return self._json({"error": f"{body['model']} does not support thinking"}, 400)
                    outer.asked.append(body)
                    msgs = {m["role"]: m["content"] for m in body["messages"]}
                    text = outer.reply(msgs["system"], msgs["user"], body)
                    text = text if isinstance(text, str) else json.dumps(text)
                    rows = [{"message": {"content": text[i: i + 40]}, "done": False} for i in range(0, len(text), 40)] + [{"message": {"content": ""}, "done": True, "eval_count": 50}]
                self.send_response(200)
                self.end_headers()
                for r in rows:
                    self.wfile.write(json.dumps(r).encode() + b"\n")

        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.port = self.httpd.server_address[1]
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()

    def close(self):
        self.httpd.shutdown()
        self.httpd.server_close()
