"""Weekend entries: real order-book depth near the mid at the entry minute, from Binance's daily bookDepth archive (percentage bands around the mid).
Uses the files already fetched plus a random sample of N more trades from the rest (argument 1), one request at a time through net.py."""
import io, sys, zipfile, numpy as np, pandas as pd
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1])); from net import get
OUT = Path(__file__).parent / "data"; CA = OUT / "bookdepth"; CA.mkdir(exist_ok=True); N = int(sys.argv[1]) if len(sys.argv) > 1 else 0
t = pd.read_pickle(OUT / "wk_tr.pkl").reset_index(drop=True); t["f"] = [f"{s}-{x:%Y-%m-%d}.parquet" for s, x in zip(t.s, t.t)]; have = t.f.map(lambda f: (CA / f).exists())
rest = t[~have & (t.t >= "2026-09-01")]; miss = []
for x in rest.sample(min(N, len(rest)), random_state=1).itertuples():
    day = f"{x.t:%Y-%m-%d}"
    try: z = zipfile.ZipFile(io.BytesIO(get(f"https://data.binance.vision/data/futures/um/daily/bookDepth/{x.s}/{x.s}-bookDepth-{day}.zip")))
    except Exception as e: miss.append((x.f, str(e)[:40])); continue
    d = pd.read_csv(z.open(z.namelist()[0])); d["timestamp"] = pd.to_datetime(d.timestamp, utc=True); d = d[d.percentage.abs() <= 1]; d.to_parquet((CA / x.f).with_suffix(".tmp")); (CA / x.f).with_suffix(".tmp").replace(CA / x.f)
    print(x.f, flush=True)
rows = []
for x in t[t.f.map(lambda f: (CA / f).exists())].itertuples():
    d = pd.read_parquet(CA / x.f); w = d[(d.timestamp >= x.t - pd.Timedelta(minutes=2)) & (d.timestamp <= x.t + pd.Timedelta(minutes=5))]; s = w[np.sign(w.percentage) == x.side]
    g = lambda p: s[s.percentage.abs() == p].notional.median()
    rows.append((x.s, x.t, x.side, x.r, g(.2), g(1), len(w)))
r = pd.DataFrame(rows, columns="s t side r d02 d1 n".split()); r.to_parquet(OUT / "wk_depth.parquet"); print("missing files", len(miss), miss[:3])
for lab, q in (("all", r), ("Jul-Aug", r[r.t < "2026-09-01"]), ("Sep-Dec", r[r.t >= "2026-09-01"])):
    print(lab, "trades", len(q), "with a 0.2% band", q.d02.notna().sum(), "| $ within 0.2% of mid, 10/25/50%:", q.d02.quantile([.1, .25, .5]).round(-2).tolist(), "| within 1%:", q.d1.quantile([.1, .25, .5]).round(-2).tolist(), "| share with $10k within 0.2%:", round((q.d02 >= 1e4).mean(), 2), "within 1%:", round((q.d1 >= 1e4).mean(), 2), "| mean result thin (<$10k in 0.2%)", round(q[q.d02 < 1e4].r.mean(), 4), "others", round(q[q.d02 >= 1e4].r.mean(), 4))
