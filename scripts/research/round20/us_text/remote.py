"""Read chosen columns of a remote parquet file by byte ranges: one request at a time, at the labs' shared lock and speed cap (net.py)."""
import fcntl, io, sys, time, urllib.request
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent)); import net
class Remote(io.RawIOBase):
    def __init__(s, url, lock=True):
        s.url, s.pos, s.lock, s.got = url, 0, lock, 0; r = s._req("bytes=0-0"); s.size = int(r.headers["Content-Range"].split("/")[1]); s.url = r.url; r.read()
    def _req(s, rng, tries=8):
        for i in range(tries):
            try: return urllib.request.urlopen(urllib.request.Request(s.url, headers={**net.AGENT, "Range": rng}), timeout=40)
            except OSError as e:
                if i == tries - 1: raise
                time.sleep(4 * (i + 1))
    def seekable(s): return True
    def readable(s): return True
    def tell(s): return s.pos
    def seek(s, o, w=0): s.pos = o if w == 0 else (s.pos + o if w == 1 else s.size + o); return s.pos
    def read(s, n=-1):
        n = s.size - s.pos if n < 0 else min(n, s.size - s.pos); b = b""
        while len(b) < n:   # a dropped connection goes on from where it stopped
            with net.LOCK.open("w") as l:
                if s.lock and n > 1_000_000: fcntl.flock(l, fcntl.LOCK_EX)
                try:
                    with s._req(f"bytes={s.pos + len(b)}-{s.pos + n - 1}") as r:
                        t0, k = time.monotonic(), 0
                        while c := r.read(65536): b += c; k += len(c); time.sleep(max(0., k / net.RATE - (time.monotonic() - t0)))
                except OSError: time.sleep(5)
        s.pos += n; s.got += n; return b
    def readinto(s, m): b = s.read(len(m)); m[:len(b)] = b; return len(b)
