import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from jevbench.client import JevClient, build_question


class MockJevHandler(BaseHTTPRequestHandler):
    def _send(self, code: int, payload: dict) -> None:
        data = json.dumps(payload).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:  # noqa: N802 - stdlib naming
        self.server.last_auth = self.headers.get("Authorization")  # type: ignore[attr-defined]
        if self.path == "/health":
            self._send(200, {"status": "ok", "model_sha256": "abc"})
        else:
            self._send(404, {"error": "not found"})

    def do_POST(self) -> None:  # noqa: N802 - stdlib naming
        length = int(self.headers.get("Content-Length", "0"))
        body = json.loads(self.rfile.read(length) or b"{}")
        self.server.last_request = body  # type: ignore[attr-defined]
        self.server.last_auth = self.headers.get("Authorization")  # type: ignore[attr-defined]
        self._send(200, {"output_tokens": 0, "questions": [{"p_yes": 0.9}]})

    def log_message(self, *_args: object) -> None:
        pass


@pytest.fixture
def mock_server():
    server = ThreadingHTTPServer(("127.0.0.1", 0), MockJevHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    url = f"http://127.0.0.1:{server.server_address[1]}"
    try:
        yield url, server
    finally:
        server.shutdown()
        server.server_close()


def test_build_question_accepts_string_and_dict():
    assert build_question("Is it true?") == {"type": "yesno", "text": "Is it true?"}
    question = {"question": "Is it true?", "type": "yesno"}
    assert build_question(question) == {"type": "yesno", "text": "Is it true?"}


def test_health_and_decide(mock_server):
    url, server = mock_server
    with JevClient(base_url=url, timeout=5) as client:
        assert client.health()["status"] == "ok"
        elapsed_ms, payload = client.decide("some text", ["Is it true?"])
    assert elapsed_ms >= 0
    assert payload["output_tokens"] == 0
    assert server.last_request["state"] == "some text"
    assert server.last_request["questions"] == [{"type": "yesno", "text": "Is it true?"}]


def test_api_key_is_sent(mock_server):
    url, server = mock_server
    with JevClient(base_url=url, timeout=5, api_key="secret") as client:
        client.health()
    assert server.last_auth == "Bearer secret"
