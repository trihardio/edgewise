"""One slow, polite downloader with a disk cache."""
import hashlib, time, urllib.request
from pathlib import Path
D = Path(__file__).parent / "data"; RAW = D / "raw"; RAW.mkdir(parents=True, exist_ok=True)
def get(url, name=None, tries=4, wait=.5, timeout=60, fresh=False):
    f = RAW / (name or hashlib.md5(url.encode()).hexdigest())
    if f.exists() and not fresh: return f.read_bytes()
    for k in range(tries):
        try:
            b = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "paper-research-reader"}), timeout=timeout).read()
            f.parent.mkdir(parents=True, exist_ok=True); f.write_bytes(b); time.sleep(wait); return b
        except Exception as e:
            err = e
            if getattr(e, "code", 0) in (403, 404): raise
            time.sleep(3 * (k + 1))
    raise err
