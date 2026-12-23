"""Big tables kept in a file and mapped into memory instead of loaded: macOS and Windows read only the parts a screen
touches, can drop them at any time without writing to swap, and a restart has them at once (D-227).

Building pandas tables leaves hundreds of MB of scrap that Python never gives back to the system, so the build belongs in
a process of its own that ends (`research/stock.py` context). Files here are pickles we wrote ourselves: never open one
from elsewhere."""
from __future__ import annotations

import mmap
import os
import pickle
from pathlib import Path
from typing import Any

ALIGN = 64


def dump(obj: Any, path: Path) -> None:
    buffers: list[pickle.PickleBuffer] = []
    body = pickle.dumps(obj, protocol=5, buffer_callback=buffers.append)
    raws = [b.raw() for b in buffers]
    head = pickle.dumps((body, [r.nbytes for r in raws]))
    part = path.with_name(f"{path.name}.{os.getpid()}.part")
    with part.open("wb") as f:
        f.write(len(head).to_bytes(8, "little") + head)
        for r in raws:
            f.write(b"\0" * (-f.tell() % ALIGN))
            f.write(r)
    part.replace(path)


def load(path: Path) -> Any:
    """The object, its arrays backed by the file. Writing into one changes this process's copy only, never the file."""
    with path.open("rb") as f:
        view = memoryview(mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_COPY))
    end = 8 + int.from_bytes(view[:8], "little")
    body, sizes = pickle.loads(view[8:end])
    buffers = []
    for n in sizes:
        start = end + (-end % ALIGN)
        end = start + n
        buffers.append(view[start:end])
    return pickle.loads(body, buffers=buffers)
