"""Own Day Picks account from data/picks.parquet: 120 versions a half, each January the 20 best (Sharpe at 1.5x costs, all earlier years from 2013) share the money; one account, floor 2.7%, cap 4%, short bought back at +50% (filled +87.5%)."""
import sys; sys.dont_write_bytecode = True
import numpy as np, pandas as pd, itertools
from pathlib import Path
H = Path(__file__).resolve().parent; LOSS = .0085; US = 37000.
VERS = list(itertools.product(("both", "short", "long"), (3, 5, 7, 10), (0, 20, 40, 60, 90), (50, 200)))
def picks(draw):
    p = pd.read_parquet(H / "data/picks.parquet", filters=[("draw", "==", draw)]); p["edge"] = np.where(p.side > 0, p.x0, -p.x0); p = p[p.edge >= 0].copy()
    p["g"] = p.side * (p.ret - p.sday); p["gs"] = np.where((p.side < 0) & (p.up >= .5), -.875 + p.sday, p.g); return p
def net(p, mult=1., stop=True, lossx=False): return (p.gs if stop else p.g) - (mult if lossx else 1) * LOSS * p.atr - mult * (.0010 + .0002)
def mask(p, v): s, M, g, big = v; return (p.big == big) & (p.k <= M) & (p.edge >= g) & ((s == "both") | (p.side == (1 if s == "long" else -1)))
def table(p, days, mult, stop=True, lossx=False):
    n = net(p, mult, stop, lossx); return pd.DataFrame({i: (n[m] / (2 * v[1])).groupby(p.d[m]).sum().reindex(days).fillna(0) for i, v in enumerate(VERS) for m in [mask(p, v)]})
def sr(z): return z.mean() / z.std() * 252 ** .5 if z.std() > 0 else -9
def weights(p, days, K=20, y0=2015, stop=False, lossx=False, w0=1.):
    """share of the US money per name, summed over the K versions of the year. stop=False: versions are judged without the buy-back"""
    out = []
    for hf in ("nq", "ny"):
        q = p[p.half == hf]; T = table(q, days, 1.5, stop, lossx)
        for y in range(y0, 2027):
            t = T[T.index.year < y]; top = t.apply(sr).nlargest(K).index; z = q[q.d.dt.year == y]
            for i in top: m = mask(z, VERS[i]); out.append(z.loc[m, ["d", "sym", "side"]].assign(w=w0 / (2 * VERS[i][1]) / K, half=hf))
    return pd.concat(out).groupby(["d", "sym", "side", "half"], observed=True).w.sum().reset_index()
def account(p, w, days, mult=1., floor=.027, cap=.04, stop=True, size=1., fee=True, lossx=False):
    b = p.drop_duplicates(["d", "sym", "side"])[["d", "sym", "side", "atr", "sday", "g", "gs", "gone", "ret", "up", "px", "adv", "edge"]]; x = w.merge(b, on=["d", "sym", "side"]); x["w"] = x.w * size; x = x[x.w >= floor]; x["w"] = x.w.clip(upper=cap)
    x["n"] = net(x, mult, stop, lossx) - (mult * .70 / (US * x.w) if fee else 0); x["pl"] = x.w * x.n; return x.groupby("d").pl.sum().reindex(days).fillna(0), x
def stat(z, n=""):
    q = (1 + z).cumprod(); y = z.groupby(z.index.year).apply(lambda v: (1 + v).prod() - 1); print(f"{n:42s} {100*(q.iloc[-1]**(252/len(z))-1):5.1f}% SR {sr(z):5.2f} dd {100*(q/q.cummax()-1).min():5.1f} worst {100*z.min():5.1f} | " + " ".join(f"{100*v:.0f}" for v in y), flush=True)
if __name__ == "__main__":
    lab = pd.read_csv(H.parent / "day_overlays/returns_day_picks_all_us.csv", index_col=0, parse_dates=True).iloc[:, 0]; stat(lab, "LAB file"); cal = pd.read_parquet(H / "data/picks.parquet", columns=["d"]).d.drop_duplicates().sort_values(); days = pd.DatetimeIndex(cal); d15 = days[days >= "2015"]
    for i in range(5):
        p = picks(i); w = weights(p, days); a, x = account(p, w, d15); stat(a, f"draw {i} mine"); stat(account(p, w, d15, 2.)[0], "   2x costs"); a.rename("ret").rename_axis("date").to_csv(H / f"data/mine_{i}.csv")
        z = pd.concat([a, lab], axis=1).dropna(); print("   corr lab", round(z.corr().iloc[0, 1], 2), "picks/day", round(len(x) / len(d15), 2), "gross", round(x.w.sum() / len(d15), 3), "max", round(x.groupby('d').w.sum().max(), 2), "gone share", round(x.gone.mean(), 3), "bps/pick net", round(1e4 * x.n.mean(), 1), flush=True)
        x.to_parquet(H / f"data/x_{i}.parquet")
