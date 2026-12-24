"""Write a file that another thread or process may be reading."""

import os
import time
import uuid
from pathlib import Path


def replace_text(path: Path, text: str) -> None:
    """The whole file in one step, so a reader never meets half of it. Windows refuses the swap while somebody has the
    old file open, so it is tried for 2 seconds."""
    tmp = path.with_name(f".{uuid.uuid4().hex}.tmp")
    try:
        tmp.write_text(text, encoding="utf-8", newline="")
        for left in range(20, -1, -1):
            try:
                os.replace(tmp, path)
                return
            except PermissionError:
                if not left:
                    raise
                time.sleep(0.1)
    finally:
        tmp.unlink(missing_ok=True)
