"""The stock-days of auction.py whose largest early print is 15+ bps from the bar's open: is it the scale (then the close is off by the same) or the open? Fetches the last regular minute for those. -> data/auction2.parquet"""
import sys, time
import numpy as np, pandas as pd
sys.path.insert(0, "src")
from pathlib import Path
from lemma.data import lse
D = Path(__file__).resolve().parent / "data"; z = pd.read_parquet(D / "auction.parquet").reset_index(drop=True); i = z.loc[z.groupby(["d", "ls"])["size"].idxmax()].set_index(["d", "ls"]); f = z.sort_values("s").groupby(["d", "ls"]).agg(o=("o", "first"), side=("side", "first"), nq=("nq", "first"), first=("price", "first"), n=("s", "size")); f["big"], f["bigt"], f["bigsize"] = i.price, i.s, i["size"]
p = pd.read_parquet(D / "pred2.parquet", columns=["sym", "d", "c"], filters=[("d", ">=", pd.Timestamp(2022, 1, 5))]); p["ls"] = p.sym.str.replace("-", ".", regex=False); f = f.join(p.set_index(["d", "ls"]).c); f["e"] = (f.big / f.o - 1) * 1e4; x = f[f.e.abs() > 15].copy(); c = lse.client(); got = {}
for d, s in x.index:
    t = (pd.Timestamp(d) + pd.Timedelta(minutes=955)).tz_localize("America/New_York").tz_convert("UTC")
    for k in range(15):
        try: r = c.rows("us_stocks", s, "1m", t.strftime("%Y-%m-%dT%H:%M:%S"), (t + pd.Timedelta(minutes=5)).strftime("%Y-%m-%dT%H:%M:%S")); got[(d, s)] = r[-1]["close"] if r else np.nan; break
        except Exception as e:
            if "404" in str(e): break
            time.sleep(4)
    time.sleep(1)
x["scale"] = pd.Series(got); x["scale"] = (x.scale / x.c - 1) * 1e4; x["true_e"] = x.e - x.scale.where(x.scale.abs() > 20, 0); x["gain"] = x.side * x.true_e; x.to_parquet(D / "auction2.parquet")
print("stock-days", len(f), "with 15+ bps", len(x), "of which scale", (x.scale.abs() > 20).sum()); print(x.sort_values("e")[["o", "first", "big", "bigt", "bigsize", "n", "side", "nq", "e", "scale", "gain"]].round(2).to_string())
f["gain"] = f.side * f.e; f.loc[x.index, "gain"] = x.gain; print("after the scale repair: flattery of the bar's open, bps"); print(f.groupby(["nq", "side"]).gain.agg(["mean", "median", "std", "size"]).round(1).to_string()); print("all", round(f.gain.mean(), 1), "t", round(f.gain.mean() / f.gain.std() * len(f) ** .5, 1))
