"""Reviewer's own download of full minute bars (high, low, close, volume too) for a random set of report months: (a) the names the rule trades, (b) names of $700m+ with a signal that the lab leaves out because Yahoo has no price for them (mostly dead companies).
All regular minutes are kept for (b), to measure their dollar volume. -> data/hf/<month>.parquet"""
import sys, time, fcntl; sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np, pandas as pd, pyarrow as pa, pyarrow.parquet as pq
H = Path(__file__).resolve().parent; W = H / "data"; sys.path.insert(0, str(H.parent / "us_books_2")); import mins; from mins import net, U, Holes, rng, groups
mins.D = H.parent / "ndx_earnings/data"; (W / "hf").mkdir(exist_ok=True); b = np.load(W / "base.npz"); days = b["days"]
S = pd.read_parquet(W / "sig3.parquet", columns=["t", "i", "pm", "dg", "dv", "mc", "pp", "have"]); S = S[S.have & (S.mc >= 7e8) & (S.pp >= 3) & (S.pm.abs() > 1.5)]; S["b"] = ~np.isfinite(S.dv); S = S[S.b | S.dv.between(5e6, 1e8)]
R = H.parents[1] / "round19/us_factory/data"; tk = pd.read_parquet(R / "tk.parquet"); tk["cik"] = tk.cik.astype(str).str.zfill(10); tk = tk.sort_values("n").drop_duplicates("cik", keep="last").set_index("cik").tk.str.upper().str.replace(".", "-", regex=False); s = b["sym"].astype(str); s = np.where(s == "", [tk.get(str(c), "") for c in b["cik"]], s); S["s"] = s[S.i]; S = S[S.s != ""]
mo = days.astype("datetime64[M]").astype(str); S["m"] = mo[S.t]; S = S[pd.to_datetime(S.m).dt.month.isin([1, 2, 4, 5, 7, 8, 10, 11])]; print("signal rows by kind:", S.groupby([S.m.str[:4], "b"]).size().unstack().fillna(0).astype(int).T.to_dict("list"))
order = list(np.random.default_rng(22122).permutation(sorted(m for m in S.m.unique() if m >= "2014-01" and m <= "2026-02")))[: int(sys.argv[1])]; print(order, flush=True); COL = ["timestamp", "open", "high", "low", "close", "volume"]
def grab(u, a, z):
    with open(net.LOCK, "w") as l: fcntl.flock(l, fcntl.LOCK_EX); return rng(u, a, z)[0]
for m in order:
    p = W / f"hf/{m}.parquet"
    if p.exists(): continue
    t0 = time.time(); w = S[S.m == m]; tks = set(w.s) | set(w.s.str.replace("-", ".", regex=False)) | {"QQQ"}; sz, md, G = groups(m, tks); nm = md.schema.to_arrow_schema().names; o = []; mb = 0; dn = {str(d): t for t, d in enumerate(days)}
    for g in G:
        rg = md.row_group(g); part = []
        def need(c):
            x = rg.column(nm.index(c)); a_ = x.data_page_offset if x.dictionary_page_offset is None else min(x.dictionary_page_offset, x.data_page_offset); part.append((a_, grab(U % m, a_, a_ + x.total_compressed_size - 1))); return x.total_compressed_size
        mb += need("ticker"); f = pq.ParquetFile(pa.PythonFile(Holes(sz, part)), metadata=md); t = f.read_row_group(g, columns=["ticker"]).column(0).to_pandas(); hit = np.flatnonzero(t.isin(tks).values)
        if not len(hit): continue
        for c in COL: mb += need(c)
        f = pq.ParquetFile(pa.PythonFile(Holes(sz, part)), metadata=md); x = f.read_row_group(g, columns=COL).to_pandas().iloc[hit]; x["s"] = t.iloc[hit].astype(str).str.replace(".", "-", regex=False).values; ts = pd.to_datetime(x.timestamp, utc=True).dt.tz_convert("America/New_York"); x["k"] = (ts.dt.hour * 60 + ts.dt.minute).values; x["t"] = ts.dt.strftime("%Y-%m-%d").map(dn).values; o.append(x.drop(columns="timestamp").dropna(subset=["t"]))
    x = pd.concat(o, ignore_index=True); x["t"] = x.t.astype(int); dvol = (x.close * x.volume)[x.k.between(570, 960)].groupby([x.s, x.t]).sum().rename("dvol").reset_index(); q = x.merge(w[["s", "t", "i", "b", "pm"]], on=["s", "t"]); q = q[q.k.isin([570, 571, 572, 573, 574, 575, 600]) | q.k.between(950, 962)]; qq = x[(x.s == "QQQ") & (x.k.isin([570, 571, 575, 600]) | x.k.between(950, 962))].assign(i=-1, b=False, pm=0.)
    pd.concat([q, qq]).to_parquet(p.with_suffix(".tmp")); dvol.to_parquet(W / f"hf/{m}.dv"); p.with_suffix(".tmp").rename(p); print(m, "asked", len(w), "of which no Yahoo", int(w.b.sum()), "got", q.groupby("b").apply(lambda g: g[["s", "t"]].drop_duplicates().shape[0]).to_dict(), f"{mb / 1e6:.0f} MB {time.time() - t0:.0f} s", flush=True)
print("done", len(list((W / "hf").glob("*.parquet"))), "of", len(order))
