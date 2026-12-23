"""Keep a computed answer until the files it was read from change (a name, a size or a time)."""

import threading
from collections import defaultdict
from collections.abc import Callable
from pathlib import Path
from typing import Any

_KEPT: dict[str, tuple[Any, Any]] = {}
_LOCKS: defaultdict[str, threading.Lock] = defaultdict(threading.Lock)


def stamp(*places: tuple[Path, str]) -> tuple[tuple[str, int, int], ...]:
    """The fingerprint of every file under (folder, glob) pairs."""
    out = []
    for root, pattern in places:
        for p in root.glob(pattern):
            try:
                s = p.stat()
            except OSError:
                continue  # deleted between the listing and the stat
            out.append((str(p), s.st_mtime_ns, s.st_size))
    return tuple(sorted(out))


def kept(key: str, now: Any, make: Callable[[], Any], keep: Callable[[Any], bool] = lambda _: True) -> Any:
    """`make()`, or its last answer while `now` is unchanged. Callers share the answer: read it, never change it.
    One caller computes at a time, so two screens opening together do the work once."""
    with _LOCKS[key]:
        hit = _KEPT.get(key)
        if hit and hit[0] == now:
            return hit[1]
        value = make()
        if keep(value):
            _KEPT[key] = (now, value)
        return value
