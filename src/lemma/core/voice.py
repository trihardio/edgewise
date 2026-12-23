"""Speech to text for the Desk's bots (D-227): whisper.cpp on this computer, so it is free and no recording leaves it or is kept.

The model is one download of 190 MB, made when the person agrees to it. Each recording is read by a short-lived process
(this file run as a module), so the 250 MB it needs are given back as soon as the text is there."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
import sys
import threading
from pathlib import Path
from typing import Any

from lemma.core.registry import ROOT

MODEL = ROOT / "data" / "cache" / "voice" / "ggml-small-q5_1.bin"
URL = "https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-small-q5_1.bin"
SHA256 = "ae85e4a935d7a567bd102fe55afc16bb595bdb618e11b2fc7591bc08120411bb"
SIZE = 190_085_487
RATE = 16_000  # samples a second, 16-bit mono: what whisper reads and what the UI sends
MAX_BYTES = 120 * RATE * 2  # two minutes
WORDS = "Stocks and crypto: IHSG, BBRI, BBCA, TLKM, Bitcoin, Ethereum, funding, gold, breakout. Stop 3% below, first target 2R, then 3R. My account is 5,000."  # spelling hints

_lock = threading.Lock()
_setup: dict[str, Any] = {"running": False, "bytes": 0, "error": None}


def supported() -> bool:
    return importlib.util.find_spec("pywhispercpp") is not None  # no build for Intel Macs


def status() -> dict[str, Any]:
    return {"supported": supported(), "ready": MODEL.exists(), "size": SIZE, **_setup}


def setup() -> dict[str, Any]:
    """Start the one download, unless it is there or on its way."""
    with _lock:
        if supported() and not MODEL.exists() and not _setup["running"]:
            _setup.update(running=True, bytes=0, error=None)
            threading.Thread(target=_download, daemon=True).start()
    return status()


def _download() -> None:
    import httpx

    part = MODEL.with_suffix(".part")
    try:
        part.parent.mkdir(parents=True, exist_ok=True)
        digest = hashlib.sha256()
        with httpx.stream("GET", URL, follow_redirects=True, timeout=30) as r, part.open("wb") as f:
            r.raise_for_status()
            for chunk in r.iter_bytes(1 << 20):
                f.write(chunk)
                digest.update(chunk)
                _setup["bytes"] += len(chunk)
        if digest.hexdigest() != SHA256:
            raise RuntimeError("the file arrived damaged")
        _run(part, b"\0" * RATE * 2, timeout=300)  # the very first load prepares the graphics chip: 51 s on an M3, 1 s after
        part.replace(MODEL)
    except Exception as e:  # noqa: BLE001 - a thread has no caller: the reason goes to the screen
        _setup["error"] = f"The voice download failed: {str(e)[:160]}"
        part.unlink(missing_ok=True)
    finally:
        _setup["running"] = False


def _run(model: Path, pcm: bytes, timeout: int) -> str:
    r = subprocess.run([sys.executable, "-m", "lemma.core.voice", str(model)], input=pcm, cwd=ROOT, capture_output=True, check=False,
                       timeout=timeout)
    if r.returncode:
        raise RuntimeError(r.stderr.decode("utf-8", "replace").strip()[-200:] or f"exit code {r.returncode}")
    return json.loads(r.stdout.splitlines()[-1])["text"]


def transcribe(pcm: bytes) -> str:
    """16-bit mono samples at 16 kHz to text, in the language spoken. Empty when nothing was said."""
    if not MODEL.exists():
        raise RuntimeError("the voice model is not downloaded yet")
    return _run(MODEL, pcm, timeout=90)


def _worker(model: str) -> None:
    import numpy as np
    from pywhispercpp.model import Model

    audio = np.frombuffer(sys.stdin.buffer.read(), "<i2").astype("float32") / 32768
    segments = Model(model, print_progress=False, print_realtime=False).transcribe(audio, language="auto", initial_prompt=WORDS)
    text = " ".join("".join(s.text for s in segments).split())
    print(json.dumps({"text": "" if text.startswith(("[", "(")) and text.endswith(("]", ")")) else text}))  # "[BLANK_AUDIO]", "(music)"


if __name__ == "__main__":
    _worker(sys.argv[1])
