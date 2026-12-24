"""Is the daily bar's open a price the auction could have given? Real picks (5+5, mixed ranks, $50m+) since January 2022: every trade of the first 20 seconds against the bar's open. -> data/auction.parquet"""
import sys, time
import numpy as np, pandas as pd
sys.path.insert(0, "src")
import book4 as B
from lemma.data import lse
D = B.D; n = int(sys.argv[1]); a = B.a[B.a.d >= pd.Timestamp(2022, 1, 5)]; s, l = B.legs(a, "mix", 5); p = pd.concat([s.assign(side=-1), l.assign(side=1)]).merge(pd.read_parquet(D / "pred2.parquet", columns=["sym", "d", "o"], filters=[("d", ">=", pd.Timestamp(2022, 1, 5))]), on=["sym", "d"])
p["ls"] = p.sym.str.replace("-", ".", regex=False); p = p[p.ls.isin(set(pd.read_parquet(D / "pairs.parquet", columns=["symbol"]).symbol))]; p = pd.concat([p[p.nq].sample(n, random_state=1), p[~p.nq].sample(n // 2, random_state=1)]).sample(frac=1, random_state=2)
c = lse.client(); buf = []; miss = 0
for i, (d, s, o, sd, q) in enumerate(p[["d", "ls", "o", "side", "nq"]].itertuples(index=False)):
    t0 = (pd.Timestamp(d) + pd.Timedelta(minutes=570)).tz_localize("America/New_York").tz_convert("UTC"); r = None
    for k in range(12):
        try: r = c.rows("us_stocks", s, "tick", t0.strftime("%Y-%m-%dT%H:%M:%S"), (t0 + pd.Timedelta(seconds=20)).strftime("%Y-%m-%dT%H:%M:%S")); break
        except Exception as e:
            if "404" in str(e) or "No stored" in str(e): break
            if k == 0 and i < 5: print(str(e)[:120], flush=True)
            time.sleep(4)
    if not r: miss += 1; continue
    z = pd.DataFrame(r)[["time", "price", "size"]]; z["s"] = (pd.to_datetime(z.time).dt.tz_localize("UTC") - t0).dt.total_seconds(); buf.append(z.drop(columns="time").assign(d=d, ls=s, o=o, side=sd, nq=q)); time.sleep(1)
    if i % 50 == 0: print(i, len(z), miss, flush=True)
z = pd.concat(buf); z.to_parquet(D / "auction.parquet"); print("rows", len(z), "stock-days", len(buf), "without trades", miss)
z = z[(z.price / z.o - 1).abs() < .1]; g = z.sort_values("s").groupby(["d", "ls"])
f = g.agg(o=("o", "first"), side=("side", "first"), nq=("nq", "first"), first=("price", "first"), t=("s", "first")); i = z.reset_index(drop=True).pipe(lambda x: x.loc[x.groupby(["d", "ls"])["size"].idxmax()]).set_index(["d", "ls"]); f["big"], f["bigt"] = i.price, i.s
for a0, b0 in ((0, 1), (1, 3), (3, 10), (10, 20)): w = z[(z.s >= a0) & (z.s < b0)]; f[f"v{a0}-{b0}"] = (w.price * w["size"]).groupby([w.d, w.ls]).sum() / w.groupby(["d", "ls"])["size"].sum()
print("gain in bps of the pick from the bar's open to ... (positive = the price already went our way, so the bar's open flatters)")
for nm, u in (("Nasdaq short", f[f.nq & (f.side < 0)]), ("Nasdaq long", f[f.nq & (f.side > 0)]), ("NYSE short", f[~f.nq & (f.side < 0)]), ("NYSE long", f[~f.nq & (f.side > 0)])):
    print(nm, len(u), "first trade at second", round(u.t.median(), 2), "|", " ".join(f"{k}: {(u.side * (u[k] / u.o - 1) * 1e4).mean():.1f} (med {(u.side * (u[k] / u.o - 1) * 1e4).median():.1f}, abs {((u[k] / u.o - 1).abs() * 1e4).median():.1f}, n {u[k].notna().sum()})" for k in ("first", "big", "v0-1", "v1-3", "v3-10", "v10-20")))
