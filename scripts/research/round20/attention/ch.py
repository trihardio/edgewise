"""Public ClickHouse playground (user "play", no account): one query at a time, returned as a DataFrame."""
import fcntl, io, sys, time, urllib.request, urllib.error, pandas as pd
from importlib.machinery import SourceFileLoader
from pathlib import Path
_n = SourceFileLoader("r20net", str(Path(__file__).resolve().parents[1] / "net.py")).load_module()
UA = {"User-Agent": "paper-research-reader"}


QLOCK = Path(__file__).parent / "data/.ch.lock"                       # one query at a time for this lab


def q(sql, tries=12, pause=2.0, timeout=240):
    with QLOCK.open("w") as f:
        fcntl.flock(f, fcntl.LOCK_EX); return _q(sql, tries, pause, timeout)


def _q(sql, tries, pause, timeout):
    for k in range(tries):
        try:
            r = urllib.request.urlopen(urllib.request.Request("https://play.clickhouse.com/?user=play", (sql + " format Parquet").encode(), UA), timeout=timeout)
            t, b = time.monotonic(), b""                            # answers are under 3 MB: no shared lock (waiting for it made the server hang up), same speed cap
            while c := r.read(65536): b += c; time.sleep(max(0., len(b) / _n.RATE - (time.monotonic() - t)))
            d = pd.read_parquet(io.BytesIO(b)); d.attrs["mb"] = len(b) / 1e6; time.sleep(pause); return d
        except urllib.error.HTTPError as e:
            msg = e.read()[:300].decode("utf8", "replace")
            if k == tries - 1: raise RuntimeError(msg)
            print("retry", e.code, msg[:200], flush=True)
        except Exception as e:  # noqa: BLE001
            if k == tries - 1: raise
            print("retry", repr(e)[:200], flush=True)
        time.sleep(15 * (k + 1))


esc = lambda s: s.replace("\\", "\\\\").replace("'", "\\'")
