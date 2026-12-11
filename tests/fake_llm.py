"""Serveur local qui imite l'API Chat Completions d'OpenAI, pour les tests.

Aucun appel réseau réel : l'application pointe sur ce serveur via OPENAI_BASE_URL.
"""

import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

STATE = {
    # code pandas renvoyé quand l'application demande du code
    "code": "result = df.select_dtypes('number').sum().round(2)",
    "answer": "Réponse de test : le total est stable.",
    "requests": [],
}


def _chunk(content=None, finish=None, empty=False):
    payload = {
        "id": "test",
        "object": "chat.completion.chunk",
        "created": int(time.time()),
        "model": "fake",
        "choices": [] if empty else [
            {"index": 0, "delta": {} if content is None else {"content": content},
             "finish_reason": finish}
        ],
    }
    return f"data: {json.dumps(payload)}\n\n".encode()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):  # silence
        pass

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(length) or b"{}")
        STATE["requests"].append(body)
        system = body.get("messages", [{}])[0].get("content", "")
        text = STATE["code"] if "Tu écris du code" in system else STATE["answer"]

        if body.get("stream"):
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.end_headers()
            words = text.split(" ")
            for i, word in enumerate(words):
                self.wfile.write(_chunk(word + (" " if i < len(words) - 1 else "")))
            self.wfile.write(_chunk(finish="stop"))
            # morceau sans `choices`, comme l'envoient Gemini ou Groq (usage)
            self.wfile.write(_chunk(empty=True))
            self.wfile.write(b"data: [DONE]\n\n")
            return

        payload = {
            "id": "test", "object": "chat.completion", "created": int(time.time()),
            "model": "fake",
            "choices": [{"index": 0, "finish_reason": "stop",
                         "message": {"role": "assistant", "content": text}}],
            "usage": {"prompt_tokens": 1, "completion_tokens": 1, "total_tokens": 2},
        }
        raw = json.dumps(payload).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)


def start() -> tuple[ThreadingHTTPServer, str]:
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, f"http://127.0.0.1:{server.server_address[1]}/v1"
