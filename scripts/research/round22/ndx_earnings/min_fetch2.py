"""Minute bars for the read-across, second version: EVERY name of ra6.parquet (no cut on the signal) and every reporter, months in the same random order as min_fetch.py (data/min_order.txt).
Kept: the event day 07:00-10:06, 10:30, 12:00, 15:50-16:05 New York and the evening before 15:55-20:00 (k less 1440). Names with |signal| under 1: only 09:20-09:36 and the close (control group). -> data/min3/<month>.parquet"""
import sys, time, fcntl; sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np, pandas as pd, pyarrow as pa, pyarrow.parquet as pq
H = Path(__file__).resolve().parent; D = H / "data"; sys.path.insert(0, str(H.parent / "us_books_2")); import mins; from mins import net, U, Holes, rng, groups
mins.D = D; (D / "foot").mkdir(exist_ok=True); (D / "min3").mkdir(exist_ok=True); order = (D / "min_order.txt").read_text().split(); stop = time.time() + 3600 * float(sys.argv[1]) if len(sys.argv) > 1 else 9e18
o2 = [f"{y}-{m:02d}" for y in range(2013, 2027) for m in (3, 6, 9, 12) if (y, m) <= (2026, 3)]; order += list(np.random.default_rng(23).permutation(o2))
z = np.load(D / "pan.npz"); days = z["days"]; ys = np.load(D / "sym.npz")["ys"]; r = pd.read_parquet(D / "ra6.parquet", columns=["t", "q", "sg"]); r["big"] = r.sg.abs() >= 1; k = pd.read_parquet(D / "ev1.parquet", columns=["q", "rd", "prt", "mc"]); k = k[k.prt & (k.mc >= 5e8)].rename(columns={"rd": "t"}); k["big"] = True; r8 = pd.read_parquet(D / "ra8.parquet", columns=["t", "q", "sg"]); r8 = r8[r8.sg.abs() > 1.5]; r8["big"] = True; COL = ["timestamp", "open"]  # the first months also have close and volume; half the bytes without them
def grab(u, a, b):
    with open(net.LOCK, "w") as l: fcntl.flock(l, fcntl.LOCK_EX); return rng(u, a, b)[0]
for m in order:
    p = D / f"min3/{m}.parquet"
    if p.exists(): continue
    if time.time() > stop: break
    t0 = time.time(); im = np.flatnonzero(days.astype("datetime64[M]") == np.datetime64(m)); a, b = im[0], im[-1]; w = pd.concat([x[x.t.between(a, b)][["t", "q", "big"]] for x in (r, k, r8)]); w = w.groupby(["t", "q"], as_index=False).big.max(); w["s"] = ys[w.q]; w = w[w.s != ""]; w = pd.concat([w, pd.DataFrame([(t, -1, True, x) for t in im for x in ("QQQ", "SPY")], columns=["t", "q", "big", "s"])])
    e1 = pd.DataFrame({"s": w.s, "day": days[w.t].astype("datetime64[D]").astype(int), "t": w.t, "big": w.big, "eve": False}); e2 = e1[e1.big & (e1.t > a)].copy(); e2["day"] = days[e2.t - 1].astype("datetime64[D]").astype(int); e2["eve"] = True; key = pd.concat([e1, e2]); key2 = key.copy(); key2["s"] = key2.s.str.replace("-", ".", regex=False); key = pd.concat([key, key2]).drop_duplicates(); tk = set(key.s)
    s, md, G = groups(m, tk); nm = md.schema.to_arrow_schema().names; o = []; mb = 0
    for g in G:
        rg = md.row_group(g); part = []
        def need(c):
            x = rg.column(nm.index(c)); a_ = x.data_page_offset if x.dictionary_page_offset is None else min(x.dictionary_page_offset, x.data_page_offset); part.append((a_, grab(U % m, a_, a_ + x.total_compressed_size - 1))); return x.total_compressed_size
        mb += need("ticker"); f = pq.ParquetFile(pa.PythonFile(Holes(s, part)), metadata=md); t = f.read_row_group(g, columns=["ticker"]).column(0).to_pandas(); hit = np.flatnonzero(t.isin(tk).values)
        if not len(hit): continue
        for c in COL: mb += need(c)
        f = pq.ParquetFile(pa.PythonFile(Holes(s, part)), metadata=md); x = f.read_row_group(g, columns=COL).to_pandas().iloc[hit]; x["close"] = x["open"]; x["volume"] = np.nan; x["s"] = t.iloc[hit].astype(str).values; ts = pd.to_datetime(x.timestamp, utc=True).dt.tz_convert("America/New_York"); x["k"] = (ts.dt.hour * 60 + ts.dt.minute).values.astype("i4"); x["day"] = ts.dt.tz_localize(None).values.astype("datetime64[D]").astype(int); x = x[x.k.between(420, 606) | x.k.isin([630, 720]) | x.k.between(950, 1200)].merge(key, on=["s", "day"])
        keep = np.where(x.eve, x.k >= 955, (x.k <= 965) & (x.big | (x.k.between(560, 576)) | (x.k >= 950))); x = x[keep]; x["k"] = x.k - 1440 * x.eve; o.append(x[["s", "t", "k", "open", "close", "volume"]].astype({"t": "i4", "k": "i2", "open": "f4", "close": "f4", "volume": "f4"}))
    x = pd.concat(o); x["s"] = x.s.str.replace(".", "-", regex=False).astype("category"); x.to_parquet(p.with_suffix(".tmp")); p.with_suffix(".tmp").rename(p); print(m, "asked", len(w), "stock-days, got", len(x[["s", "t"]].drop_duplicates()), "rows", len(x), f"{mb / 1e6:.0f} MB {time.time() - t0:.0f} s", flush=True)
print("done", len(list((D / "min3").glob("*.parquet"))), "of", len(order), "months")
