"""Range reads of the public Hugging Face copy of every 8-K document (alea-institute/kl3m-data-edgar-8-k): only the footers, small columns and pages the test needs."""
import sys, time, io, urllib.request
from pathlib import Path
import pyarrow.parquet as pq
H = Path(__file__).parent; D = H / "data"; sys.path.insert(0, str(H.parents[1] / "round20")); import net
U = "https://huggingface.co/datasets/alea-institute/kl3m-data-edgar-8-k/resolve/main/data/train-%05d-of-00112.parquet"
def rng(u, a, z, tries=20):
    for i in range(tries):
        try:
            t0 = time.monotonic(); b = bytearray()
            with urllib.request.urlopen(urllib.request.Request(u, headers={**net.AGENT, "Range": f"bytes={a}-{z}"}), timeout=30) as r:
                size = int(r.headers["Content-Range"].split("/")[1])
                while c := r.read(65536): b += c; time.sleep(max(0., len(b) / net.RATE - (time.monotonic() - t0)))
            if len(b) == min(z, size - 1) - a + 1: return bytes(b), size
        except OSError as e: print("drop", str(e)[:60], flush=True); time.sleep(2 + i)
    raise SystemExit("gave up")
def footer(i):
    """(size, metadata) of shard i, kept on disk"""
    p = D / f"foot/{i:03d}.bin"; p.parent.mkdir(exist_ok=True)
    if not p.exists():
        _, s = rng(U % i, 0, 3); t, _ = rng(U % i, s - 200_000, s - 1); n = int.from_bytes(t[-8:-4], "little")
        if n + 8 > len(t): t, _ = rng(U % i, s - n - 8, s - 1)
        p.write_bytes(s.to_bytes(8, "little") + b"PAR1" + t[-(n + 8):])
    b = p.read_bytes(); return int.from_bytes(b[:8], "little"), pq.read_metadata(io.BytesIO(b[8:]))
