"""KRX years from the public marcap mirror -> data/marcap/<year>.parquet, all stocks (dead ones too), only date, code, open, close, daily change and volume: those columns are read by byte range (7 of 25 MB a year,
the Wi-Fi is weak). Years the asia_stocks lab already holds are read from its folder."""
import sys; sys.dont_write_bytecode = True
import io
from importlib.machinery import SourceFileLoader
from pathlib import Path
import pandas as pd, pyarrow.parquet as pq
ME = Path(__file__).parent; net = SourceFileLoader("r20net", str(ME.parent / "net.py")).load_module(); D = ME / "data/marcap"; D.mkdir(exist_ok=True); theirs = ME.parent / "asia_stocks/data/marcap"; COLS = ["Date", "Code", "Open", "Close", "Changes", "Volume"]


class Part(io.RawIOBase):
    """a remote file of which only some byte ranges were fetched"""
    def __init__(s, size, parts): s.size, s.parts, s.pos = size, parts, 0
    def seek(s, o, w=0): s.pos = o if w == 0 else s.pos + o if w == 1 else s.size + o; return s.pos
    def tell(s): return s.pos
    def readable(s): return True
    def seekable(s): return True
    def read(s, n=-1):
        n = s.size - s.pos if n < 0 else n
        for a, b in s.parts:
            if a <= s.pos and s.pos + n <= a + len(b): r = b[s.pos - a:s.pos - a + n]; s.pos += n; return r
        raise OSError(f"bytes {s.pos}+{n} were not fetched")


def remote(u):
    import urllib.request
    size = int(urllib.request.urlopen(urllib.request.Request(u, headers=net.AGENT, method="HEAD"), timeout=60).headers["Content-Length"]); rng = lambda a, b: net.get(u, headers={"Range": f"bytes={a}-{b - 1}"}, timeout=120, tries=8)
    parts = [(size - 65536, rng(size - 65536, size))]; m = pq.ParquetFile(Part(size, parts)).metadata; want = []
    for g in range(m.num_row_groups):
        for i in range(m.row_group(g).num_columns):
            c = m.row_group(g).column(i)
            if c.path_in_schema in COLS: a = c.dictionary_page_offset or c.data_page_offset; a = min(a, c.data_page_offset); want.append((a, a + c.total_compressed_size))
    for a, b in sorted(want): parts.append((a, rng(a, b)))
    return pq.ParquetFile(Part(size, parts), pre_buffer=False).read(columns=COLS, use_threads=False).to_pandas()


for y in range(2016, 2027) if len(sys.argv) < 2 else map(int, sys.argv[1:]):
    f = D / f"{y}.parquet"
    if f.exists(): continue
    x = pd.read_parquet(theirs / f"{y}.parquet", columns=COLS) if (theirs / f"{y}.parquet").exists() else remote(f"https://raw.githubusercontent.com/Horororong/quant-marcap-runner/main/data/krx_equities/yearly/marcap-{y}.parquet")
    x["Date"] = pd.to_datetime(x.Date)
    for c in ("Open", "Close", "Changes"): x[c] = x[c].astype("f4")
    t = f.with_suffix(".tmp"); x.to_parquet(t); t.rename(f); print(y, len(x), x.Date.nunique(), "names a day", round(len(x) / x.Date.nunique()), "zero open", round((x.Open == 0).mean(), 4), "move past 31%", int(((x.Close / (x.Close - x.Changes) - 1).abs() > .31).sum()), "dups", int(x.duplicated(["Date", "Code"]).sum()), flush=True)
