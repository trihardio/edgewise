"""Speech to text for the Desk's bots (D-227): whisper.cpp on this computer, so it is free and no recording leaves it or is kept.

The model is one download of 190 MB, made when the person agrees to it. A process of its own (this file run as a module)
reads the recording: it stays while someone talks, so the words can follow the voice, and gives its 250 MB back half a minute later.

Tickers are what it gets wrong, since no speech model knows ALII. A prompt of likely tickers fixes most, but only about forty fit, so a
finished recording is read twice when a word resembles a listed ticker: those tickers are the second prompt, and the sound
decides. On 44 tickers in four synthetic voices (2026-12-25): 30 right before, 40 with this, no ticker heard in 32 ordinary
sentences. A model three times the size got 32 and took four times as long."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import re
import subprocess
import sys
import tempfile
import threading
import time
from collections.abc import Iterable
from pathlib import Path
from typing import Any

from lemma.core.registry import ROOT

MODEL = ROOT / "data" / "cache" / "voice" / "ggml-small-q5_1.bin"
URL = "https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-small-q5_1.bin"
SHA256 = "ae85e4a935d7a567bd102fe55afc16bb595bdb618e11b2fc7591bc08120411bb"
SIZE = 190_085_487
RATE = 16_000  # samples a second, 16-bit mono: what whisper reads and what the UI sends
MAX_BYTES = 120 * RATE * 2  # two minutes
IDLE_S = 30
HINTS = 42  # tickers in a prompt: whisper reads its last 224 tokens only
PHRASES = "Bitcoin, Ethereum, Solana, funding, gold, breakout. Stop 3% below, first target 2R, then 3R. My account is 5,000."
LISTED = ROOT / "data" / "cache" / "brief" / "universe.json"  # every Jakarta stock, biggest first (brief/data.py)
NOT_TICKERS = {"IHSG", "IDX", "RSI", "MACD", "EMA", "SMA", "ATR", "CPI", "PPI", "GDP", "FOMC", "ETF", "IPO", "USD", "IDR", "EUR", "JPY", "BTC", "ETH", "SOL", "USDT"}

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
        _engine.stop()
        _engine.hear(part, b"\1\7" * RATE, "", timeout=300)  # not silence, which is skipped. The very first load prepares the graphics chip: 51 s on an M3, 1 s after
        _engine.stop()  # Windows does not rename an open file
        part.replace(MODEL)
    except Exception as e:  # noqa: BLE001 - a thread has no caller: the reason goes to the screen
        _setup["error"] = f"The voice download failed: {str(e)[:160]}"
        part.unlink(missing_ok=True)
    finally:
        _setup["running"] = False


class Engine:
    """The process that reads recordings, one at a time."""

    def __init__(self) -> None:
        self.lock = threading.Lock()
        self.proc: subprocess.Popen[bytes] | None = None
        self.log: Any = None  # its messages, read only when it fails
        self.used = 0.0

    def hear(self, model: Path, pcm: bytes, hints: str, timeout: int) -> list[tuple[str, float]]:
        """The sentences heard, each with the second it ends."""
        with self.lock:
            if self.proc is None or self.proc.poll() is not None:
                self._end()
                self.log = tempfile.TemporaryFile()  # noqa: SIM115 - lives as long as the process
                self.proc = subprocess.Popen([sys.executable, "-m", "lemma.core.voice", str(model)], cwd=ROOT, stdin=subprocess.PIPE,
                                             stdout=subprocess.PIPE, stderr=self.log)
            proc = self.proc
            slow = threading.Event()
            late = threading.Timer(timeout, lambda: (slow.set(), proc.kill()))
            late.start()
            try:
                proc.stdin.write(json.dumps({"bytes": len(pcm), "hints": hints}).encode() + b"\n" + pcm)  # type: ignore[union-attr]
                proc.stdin.flush()  # type: ignore[union-attr]
                answer = next((ln for ln in proc.stdout if ln.startswith(b'{"parts"')), None)  # type: ignore[union-attr] # whisper chats on stdout too
            except OSError:  # it died before it read everything
                answer = None
            finally:
                late.cancel()
            if answer is None:
                code = proc.wait()
                self.log.seek(0)
                why = self.log.read().decode("utf-8", "replace").strip()[-200:]
                self._end()
                if slow.is_set():
                    raise RuntimeError(f"it took longer than {timeout} seconds")
                raise RuntimeError(why or f"the speech reader stopped (code {code})")
            self.used = time.monotonic()
        idle = threading.Timer(IDLE_S, self._rest)
        idle.daemon = True
        idle.start()
        return [(t, s) for t, s in json.loads(answer)["parts"]]

    def _rest(self) -> None:
        with self.lock:
            if time.monotonic() - self.used >= IDLE_S - 1:  # a later recording set its own timer
                self._end()

    def stop(self) -> None:
        with self.lock:
            self._end()

    def _end(self) -> None:
        if self.proc is not None:
            self.proc.kill()
            self.proc.communicate()
            self.log.close()
        self.proc = None


_engine = Engine()


def _listed() -> list[str]:
    """Jakarta tickers, biggest first, from the saved list: a recording never waits for the network."""
    try:
        return [r["ticker"] for r in json.loads(LISTED.read_text(encoding="utf-8"))]
    except (OSError, ValueError):
        from lemma.data import heatmap

        return [r["symbol"] for r in heatmap.load_universe("lq45")[0]]


def _asked(listed: set[str]) -> list[str]:
    """Tickers in the last questions to the bots: what someone asked about, they ask about again."""
    from lemma.core import claude_cli, run_log

    words = re.findall(r"\b[A-Z]{4}\b", " ".join(r["question"] for r in run_log.listing(claude_cli.runs_dir(), claude_cli.RUNS, 40)))
    return [w for w in dict.fromkeys(words) if w in listed][:12]


def _prompt(first: Iterable[str], then: Iterable[str]) -> str:
    return "Stocks and crypto: IHSG, " + ", ".join(list(dict.fromkeys([*first, *then]))[:HINTS]) + ", " + PHRASES


_VOWELS = set("AEIOUY")


def _apart(a: str, b: str) -> float:
    """How far two spelled words are from each other: vowels are mixed up more easily than consonants."""
    row = [0.7 * j for j in range(len(b) + 1)]
    for i, x in enumerate(a, 1):
        prev, row = row, [0.7 * i]
        for j, y in enumerate(b, 1):
            swap = 0 if x == y else 0.5 if x in _VOWELS and y in _VOWELS else 1
            row.append(min(prev[j] + 0.7, row[j - 1] + 0.7, prev[j - 1] + swap))
    return row[-1]


def sounds_like(text: str, listed: list[str]) -> list[str]:
    """Listed tickers that a name or a run of capitals in the text may have been, the spelled ones first."""
    known, found = set(listed) | NOT_TICKERS, []
    for word in re.findall(r"[A-Za-z.]*[A-Za-z]", text):
        w = word.replace(".", "")
        if not 2 <= len(w) <= 6 or not w[0].isupper() or w in known or w.upper() in listed:  # "Gold", "Plan" and "Good" are tickers too: as words they stay words
            continue
        spelled = w.isupper()
        near = sorted((_apart(w.upper(), t), i, t) for i, t in enumerate(listed))[:12]
        found += [(not spelled, d, t) for d, _, t in near if d <= (2.2 if spelled else 0.8)]
    return list(dict.fromkeys(t for _, _, t in sorted(found)))[:24]


def transcribe(pcm: bytes, near: Iterable[str] = (), live: bool = False) -> dict[str, Any]:
    """16-bit mono samples at 16 kHz to `text`, in the language spoken. Empty when nothing was said.
    `near`: tickers on screen. `live`: a quick first reading while someone still talks, with `parts` ([sentence, second it ends])."""
    if not MODEL.exists():
        raise RuntimeError("the voice model is not downloaded yet")
    listed = _listed()
    usual = [*near, *_asked(set(listed)), *listed]
    parts = _engine.hear(MODEL, pcm, _prompt([], usual), timeout=90)
    text = " ".join(t for t, _ in parts)
    if live:
        return {"text": text, "parts": parts}
    maybe = sounds_like(text, listed)
    if maybe:
        again = " ".join(t for t, _ in _engine.hear(MODEL, pcm, _prompt(maybe, usual), timeout=90))
        named = lambda x: {w for w in re.findall(r"\b[A-Z]{4}\b", x) if w in listed}
        if named(again) > named(text):
            text = again
    return {"text": text}


def _worker(model: str) -> None:
    import numpy as np
    from pywhispercpp.model import Model

    engine = Model(model, print_progress=False, print_realtime=False)
    while head := sys.stdin.buffer.readline():
        ask = json.loads(head)
        audio = np.frombuffer(sys.stdin.buffer.read(ask["bytes"]), "<i2").astype("float32") / 32768
        quiet = not len(audio) or float(np.abs(audio).max()) < 0.01  # whisper hears "Thank you." in silence
        heard = [] if quiet else engine.transcribe(audio, language="auto", initial_prompt=ask["hints"], no_context=True)
        parts = [(s.text, s.t1 / 100) for s in heard if s.text and not re.fullmatch(r"[\[(].*[\])]", s.text)]  # "[BLANK_AUDIO]", "(music)"
        print(json.dumps({"parts": parts}), flush=True)


if __name__ == "__main__":
    _worker(sys.argv[1])
