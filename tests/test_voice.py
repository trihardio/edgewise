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


def _model(monkeypatch, code: str):
    """The reading process runs `code` instead of whisper."""
    real = subprocess.Popen
    voice.MODEL.parent.mkdir()
    voice.MODEL.write_bytes(b"x")
    monkeypatch.setattr(voice, "_engine", voice.Engine())
    monkeypatch.setattr(voice.subprocess, "Popen", lambda cmd, **kw: real([sys.executable, "-c", code], **kw))


READER = """import json, sys
n = 0
while head := sys.stdin.buffer.readline():
    ask = json.loads(head); got = sys.stdin.buffer.read(ask['bytes']); n += 1
    print('engine chatter')
    print(json.dumps({'parts': [['%d bytes.' % len(got), 1.5], ['Reading %d.' % n, 2.0]]}), flush=True)
"""


def test_one_process_reads_every_piece_and_sentences_keep_a_space(client, monkeypatch):
    _model(monkeypatch, READER)
    r = client.post("/api/voice?live=1", content=b"\0" * 3200)
    assert (r.status_code, r.json()) == (200, {"text": "3200 bytes. Reading 1.", "parts": [["3200 bytes.", 1.5], ["Reading 1.", 2.0]]})
    assert client.post("/api/voice", content=b"\0" * 20).json() == {"text": "20 bytes. Reading 2."}
    proc = voice._engine.proc
    voice._engine.stop()
    assert proc.poll() is not None


def test_no_model_a_crash_a_hang_and_a_bad_recording_each_say_why(client, monkeypatch):
    assert "not downloaded" in client.post("/api/voice", content=b"\0\0").json()["detail"]
    _model(monkeypatch, "import sys; sys.stdin.buffer.readline(); raise SystemExit('no memory left')")
    r = client.post("/api/voice", content=b"\0\0")
    assert r.status_code == 502 and "no memory left" in r.json()["detail"]
    with pytest.raises(RuntimeError):  # the next reading starts a new process
        voice._engine.hear(voice.MODEL, b"", "", timeout=5)
    assert client.post("/api/voice", content=b"\0").status_code == 422
    assert client.post("/api/voice", content=b"\0" * (voice.MAX_BYTES + 2)).status_code == 413


def test_a_reader_that_hangs_is_ended(client, monkeypatch):
    _model(monkeypatch, "import time; time.sleep(60)")
    with pytest.raises(RuntimeError, match="longer than 1 seconds"):
        voice._engine.hear(voice.MODEL, b"", "", timeout=1)


LISTED = ["BBCA", "BUMI", "GOLD", "PLAN", "RAJA", "AALI", "ALII", "DSSA"]


def test_only_names_and_capitals_are_taken_for_a_misheard_ticker():
    assert voice.sounds_like("Tell me about RHAA this week.", LISTED)[0] == "RAJA"
    assert set(voice.sounds_like("Is Ali still cheap?", LISTED)) == {"AALI", "ALII"}
    assert voice.sounds_like("Give me a good plan. Is gold better than BBCA? Wait for the RSI.", LISTED) == []


def _reads(monkeypatch, *texts: str) -> list[str]:
    """Whisper says these in turn; returns the prompts it was given."""
    prompts: list[str] = []
    left = list(texts)
    monkeypatch.setattr(voice, "_listed", lambda: LISTED)
    monkeypatch.setattr(voice, "_asked", lambda listed: [])
    monkeypatch.setattr(voice._engine, "hear", lambda model, pcm, hints, timeout: prompts.append(hints) or [(left.pop(0), 1.0)])
    voice.MODEL.parent.mkdir(exist_ok=True)
    voice.MODEL.write_bytes(b"x")
    return prompts


def test_a_misheard_ticker_is_read_again_with_the_likely_ones_as_hints(client, monkeypatch):
    prompts = _reads(monkeypatch, "Is Ali cheap?", "Is ALII cheap?")
    assert voice.transcribe(b"\0\0", near=["SOL"])["text"] == "Is ALII cheap?"
    assert "SOL" in prompts[0] and prompts[1].index("ALII") < prompts[1].index("BBCA")


def test_a_second_reading_without_a_new_ticker_is_dropped_and_a_live_one_is_never_made(client, monkeypatch):
    _reads(monkeypatch, "Ask Ali about BBCA.", "Ask Ally about BBCA!")
    assert voice.transcribe(b"\0\0")["text"] == "Ask Ali about BBCA."
    prompts = _reads(monkeypatch, "Ask Ali.")
    assert voice.transcribe(b"\0\0", live=True)["text"] == "Ask Ali." and len(prompts) == 1


@pytest.mark.parametrize("good", [True, False])
def test_the_download_counts_only_when_the_file_is_the_right_one(client, monkeypatch, good):
    body = b"model" * 1000
    monkeypatch.setattr(voice, "SHA256", hashlib.sha256(body if good else b"other").hexdigest())
    monkeypatch.setattr(voice._engine, "hear", lambda *a, **k: [])
    transport = httpx.MockTransport(lambda req: httpx.Response(200, content=body))
    monkeypatch.setattr(httpx, "stream", lambda method, url, **kw: httpx.Client(transport=transport).stream(method, url))
    voice._download()
    s = client.get("/api/voice").json()
    assert (s["ready"], s["running"], s["bytes"], bool(s["error"])) == (good, False, len(body), not good)
    assert not voice.MODEL.with_suffix(".part").exists()
