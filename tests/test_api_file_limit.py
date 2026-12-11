"""The API raises its open-file limit at start (2026-12-10: the worker hit launchd's 256 and refused every request)."""
import resource

from edgewise.api import app as api


def test_the_soft_limit_rises_from_launchds_256_and_never_falls():
    soft, hard = resource.getrlimit(resource.RLIMIT_NOFILE)
    try:
        resource.setrlimit(resource.RLIMIT_NOFILE, (256, hard))
        want = api.FILE_LIMIT if hard == resource.RLIM_INFINITY else min(api.FILE_LIMIT, hard)
        assert api._raise_file_limit() == want == resource.getrlimit(resource.RLIMIT_NOFILE)[0]
        assert api._raise_file_limit() == want  # already there: unchanged
    finally:
        resource.setrlimit(resource.RLIMIT_NOFILE, (soft, hard))
