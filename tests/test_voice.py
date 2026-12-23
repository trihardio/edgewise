"""Speech to text for the Desk's bots (D-227). No model and no download here: the engine's process is replaced."""
import hashlib
import subprocess
import sys

import httpx
import pytest
from fastapi.testclient import TestClient

from lemma.api import app as api
from lemma.core import voice


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(voice, "MODEL", tmp_path / "voice" / "model.bin")
    monkeypatch.setattr(voice, "_setup", {"running": False, "bytes": 0, "error": None})
    return TestClient(api.app)


def _answer(monkeypatch, code: str):
    real = subprocess.run
    monkeypatch.setattr(voice.subprocess, "run", lambda cmd, **kw: real([sys.executable, "-c", code], **kw))


def test_a_recording_becomes_text_and_only_the_last_line_counts(client, monkeypatch):
    voice.MODEL.parent.mkdir()
    voice.MODEL.write_bytes(b"x")
    _answer(monkeypatch, "import sys; n=len(sys.stdin.buffer.read()); print('engine chatter'); print('{\"text\": \"%d bytes\"}' % n)")
    r = client.post("/api/voice", content=b"\0" * 3200)
    assert (r.status_code, r.json()) == (200, {"text": "3200 bytes"})


def test_no_model_a_crash_and_a_bad_recording_each_say_why(client, monkeypatch):
    assert "not downloaded" in client.post("/api/voice", content=b"\0\0").json()["detail"]
    voice.MODEL.parent.mkdir()
    voice.MODEL.write_bytes(b"x")
    _answer(monkeypatch, "raise SystemExit('no memory left')")
    r = client.post("/api/voice", content=b"\0\0")
    assert r.status_code == 502 and "no memory left" in r.json()["detail"]
    assert client.post("/api/voice", content=b"\0").status_code == 422
    assert client.post("/api/voice", content=b"\0" * (voice.MAX_BYTES + 2)).status_code == 413


@pytest.mark.parametrize("good", [True, False])
def test_the_download_counts_only_when_the_file_is_the_right_one(client, monkeypatch, good):
    body = b"model" * 1000
    monkeypatch.setattr(voice, "SHA256", hashlib.sha256(body if good else b"other").hexdigest())
    monkeypatch.setattr(voice, "_run", lambda *a, **k: "")
    transport = httpx.MockTransport(lambda req: httpx.Response(200, content=body))
    monkeypatch.setattr(httpx, "stream", lambda method, url, **kw: httpx.Client(transport=transport).stream(method, url))
    voice._download()
    s = client.get("/api/voice").json()
    assert (s["ready"], s["running"], s["bytes"], bool(s["error"])) == (good, False, len(body), not good)
    assert not voice.MODEL.with_suffix(".part").exists()
