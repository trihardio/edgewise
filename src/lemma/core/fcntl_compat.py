"""`fcntl.flock` on Mac and Linux, the same calls on Windows (the Windows app, D-203).

Callers import it as `fcntl` and keep `fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)` as written. On Windows the lock is
one byte far past the end of the file: Windows locks are mandatory, so locking real bytes would make other readers of
the file fail, while a byte past the end blocks only other lockers, which is what flock does."""
from __future__ import annotations

import os
from typing import IO, Any

if os.name != "nt":
    from fcntl import LOCK_EX, LOCK_NB, LOCK_SH, LOCK_UN, flock
else:
    import msvcrt
    import time

    LOCK_SH, LOCK_EX, LOCK_NB, LOCK_UN = 1, 2, 4, 8
    _AT = 0x7FFFFFFE  # the locked byte: beyond any file this app writes

    def flock(f: IO[Any] | int, op: int) -> None:
        fd = f if isinstance(f, int) else f.fileno()
        here = os.lseek(fd, 0, os.SEEK_CUR)
        try:
            os.lseek(fd, _AT, os.SEEK_SET)
            if op & LOCK_UN:
                msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)
            elif op & LOCK_NB:
                try:
                    msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
                except OSError as e:
                    raise BlockingIOError(*e.args) from e  # what fcntl raises, so callers' except clauses still match
            else:
                while True:  # LK_LOCK gives up after 10 s; flock waits as long as it takes
                    try:
                        msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
                        break
                    except OSError:
                        time.sleep(0.05)
        finally:
            os.lseek(fd, here, os.SEEK_SET)
