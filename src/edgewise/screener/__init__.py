"""Screener: the Screener screen's tables (crypto.py, stocks.py) and, later, the bot's presets from
config/screens.yaml (Phase 5)."""

from __future__ import annotations

import json
import threading
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

from edgewise.core.jsonsafe import sanitize

CACHE = Path(__file__).resolve().parents[3] / "data" / "cache" / "screener"
DISK_MAX_AGE = 86_400.0


class ScreenerError(RuntimeError):
    """No table could be built at all (the route answers 502)."""


class Lazy:
    """Stale-while-revalidate: the first call builds and waits; later calls get the last table at once and,
    when it is older than `ttl`, start one rebuild in the background. Nothing is fetched while nobody asks.
    With `name`, the last table is mirrored to data/cache/screener/<name>.json: after a restart the screen opens
    on it (marked stale) while the first rebuild runs, instead of waiting a minute for Yahoo."""

    def __init__(self, build: Callable[[], dict[str, Any]], ttl: float, name: str | None = None) -> None:
        self.build, self.ttl = build, ttl
        self.path = CACHE / f"{name}.json" if name else None
        self.value: dict[str, Any] | None = None
        self.at = 0.0
        self.error: str | None = None
        self.from_disk = False
        self._lock = threading.Lock()
        if self.path:
            try:
                saved = json.loads(self.path.read_text(encoding="utf-8"))
                if time.time() - saved["saved_at"] < DISK_MAX_AGE:
                    self.value, self.at, self.from_disk = saved["table"], -ttl, True  # due for a rebuild at once
            except (OSError, ValueError, KeyError, TypeError):
                pass

    def _run(self) -> None:
        try:
            value = sanitize(self.build())
        except Exception as e:  # noqa: BLE001 — keep the last good table, report the failure with it
            self.error = str(e)[:300]
            return
        self.value, self.at, self.error, self.from_disk = value, time.monotonic(), None, False
        if self.path:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            tmp = self.path.with_suffix(".tmp")
            tmp.write_text(json.dumps({"saved_at": time.time(), "table": value}), encoding="utf-8")
            tmp.replace(self.path)

    def _background(self) -> None:
        try:
            self._run()
        finally:
            self._lock.release()

    def get(self) -> dict[str, Any]:
        if self.value is not None:
            out = {**self.value, "stale": self.from_disk or self.error is not None, "error": self.error}
            if time.monotonic() - self.at >= self.ttl and self._lock.acquire(blocking=False):
                threading.Thread(target=self._background, daemon=True).start()
            return out
        with self._lock:
            if self.value is None:
                self._run()
        if self.value is None:
            raise ScreenerError(self.error or "no data")
        return {**self.value, "stale": False, "error": None}
