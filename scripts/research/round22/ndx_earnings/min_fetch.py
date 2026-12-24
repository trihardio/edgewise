"""Minute bars for the read-across test. Months in an order drawn once (seed 22) from the report months 2013-01 to 2026-03, so any stopping point is a fair sample.
Names: every reporter of the day and every linked name with |signal| > 1.5 (ra4.parquet). Kept per ticker-day: 07:00 to 10:35 and 15:50 to 16:05 New York, open and close of each bar, volume. -> data/min/<month>.parquet. min_fetch.py [max months]"""
import sys, time, fcntl; sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np, pandas as pd, pyarrow as pa, pyarrow.parquet as pq
H = Path(__file__).resolve().parent; D = H / "data"; sys.path.insert(0, str(H.parent / "us_books_2")); import mins; from mins import net, U, Holes, rng, groups
mins.D = D; (D / "foot").mkdir(exist_ok=True); (D / "min").mkdir(exist_ok=True)
al = [f"{y}-{m:02d}" for y in range(2013, 2027) for m in (1, 2, 4, 5, 7, 8, 10, 11) if (y, m) <= (2026, 3)]; order = list(np.random.default_rng(22).permutation(al)); (D / "min_order.txt").write_text(" ".join(order))
z = np.load(D / "pan.npz"); days = z["days"]; ys = np.load(D / "sym.npz")["ys"]; r = pd.read_parquet(D / "ra4.parquet", columns=["t", "q", "sg"]); r = r[r.sg.abs() > 1.5]; k = pd.read_parquet(D / "ev1.parquet", columns=["q", "rd", "prt"]); k = k[k.prt]; n = int(sys.argv[1]) if len(sys.argv) > 1 else 99; COL = ["timestamp", "open", "close", "volume"]
def grab(u, a, b):
    with open(net.LOCK, "w") as l: fcntl.flock(l, fcntl.LOCK_EX); return rng(u, a, b)[0]
for m in order[:n]:
    p = D / f"min/{m}.parquet"
    if p.exists(): continue
    t0 = time.time(); im = days.astype("datetime64[M]") == np.datetime64(m); a, b = np.flatnonzero(im)[[0, -1]]; w = pd.concat([r[r.t.between(a, b)][["t", "q"]], k[k.rd.between(a, b)].rename(columns={"rd": "t"})[["t", "q"]]]).drop_duplicates(); w["s"] = ys[w.q]; w = w[w.s != ""]; w["d"] = days[w.t]; v = {(s.replace("-", "."), d) for s, d in zip(w.s, w.d.astype(str))} | {(s, d) for s, d in zip(w.s, w.d.astype(str))}; v |= {(x, str(d)) for x in ("QQQ", "SPY") for d in days[a:b + 1]}; tk = {s for s, _ in v}; key = pd.MultiIndex.from_tuples(sorted(v))
    s, md, G = groups(m, tk); nm = md.schema.to_arrow_schema().names; o = []; mb = 0
    for g in G:
        rg = md.row_group(g); part = []
        def need(c):
            x = rg.column(nm.index(c)); a_ = x.data_page_offset if x.dictionary_page_offset is None else min(x.dictionary_page_offset, x.data_page_offset); part.append((a_, grab(U % m, a_, a_ + x.total_compressed_size - 1))); return x.total_compressed_size
        mb += need("ticker"); f = pq.ParquetFile(pa.PythonFile(Holes(s, part)), metadata=md); t = f.read_row_group(g, columns=["ticker"]).column(0).to_pandas(); hit = np.flatnonzero(t.isin(tk).values)
        if not len(hit): continue
        for c in COL: mb += need(c)
        f = pq.ParquetFile(pa.PythonFile(Holes(s, part)), metadata=md); x = f.read_row_group(g, columns=COL).to_pandas().iloc[hit]; x["s"] = t.iloc[hit].astype(str).values; ts = pd.to_datetime(x.timestamp, utc=True).dt.tz_convert("America/New_York"); x["k"] = (ts.dt.hour * 60 + ts.dt.minute).values.astype("i2"); x["d"] = ts.dt.strftime("%Y-%m-%d").values; x = x[x.k.between(420, 635) | x.k.between(950, 965)]; x = x[pd.MultiIndex.from_arrays([x.s, x.d]).isin(key)]; o.append(x[["s", "d", "k", "open", "close", "volume"]].astype({"open": "f4", "close": "f4", "volume": "f4"}))
    x = pd.concat(o); x.to_parquet(p.with_suffix(".tmp")); p.with_suffix(".tmp").rename(p); print(m, "asked", len(w), "stock-days, got", len(x[["s", "d"]].drop_duplicates()), "rows", len(x), f"{mb / 1e6:.0f} MB {time.time() - t0:.0f} s", flush=True)
print("done", len(list((D / "min").glob("*.parquet"))), "of", len(order), "months")
