"""fcntl_compat (D-203): an exclusive lock blocks a second non-blocking locker until it is released, as flock does.
Runs the POSIX branch here; the Windows branch keeps the same contract (BlockingIOError on a held lock)."""
import pytest

from edgewise.core import fcntl_compat as fcntl


def test_second_locker_is_refused_until_unlock(tmp_path) -> None:
    path = tmp_path / "x.lock"
    with open(path, "a+") as a, open(path, "a+") as b:
        fcntl.flock(a, fcntl.LOCK_EX)
        with pytest.raises(BlockingIOError):
            fcntl.flock(b, fcntl.LOCK_EX | fcntl.LOCK_NB)
        fcntl.flock(a, fcntl.LOCK_UN)
        fcntl.flock(b, fcntl.LOCK_EX | fcntl.LOCK_NB)  # free now
