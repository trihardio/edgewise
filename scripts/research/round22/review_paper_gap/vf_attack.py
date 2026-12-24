"""Venue Fade: later fills, costs, top events, years, venues, exposure, marks at the hourly highs."""
import warnings; warnings.filterwarnings("ignore")
import vf_sim as V, numpy as np, pandas as pd
from vf_sim import *
f = lambda d: " ".join(f"{k}={float(v)}" for k, v in d.items())
def show(n, x): print(f"{n:34s} {f(stat(x))} | {f(yrs(x))}")
m = pd.read_parquet(D / "vf_min.parquet"); o = {k: PATH[k][0][0] for k in E.index}
def at(mi, col="open"):
    z = m[m.m == mi].set_index("k")[col]; return {k: (z[k] / o[k] if k in z.index else 1.) for k in E.index}
chk = m[m.m == 0].set_index("k").open; r = chk / pd.Series(o).reindex(chk.index) - 1; print("minute open vs hourly open, largest gap", r.abs().max(), "events", len(r))
for a in (1, 5, 15, 30): x = pd.Series(at(a)); print(a, "min: price vs 00:00, mean %.3f%% median %.3f%%" % (100 * (x.mean() - 1), 100 * (x.median() - 1)), end="; ")
print()
base_, tr = allv(); a0 = base_.mean(axis=1); show("00:00 open", a0)
for n, kw in {"00:01 open": dict(fill=at(1)), "00:01 low (worst of minute)": dict(fill=at(1, "low")), "00:05": dict(fill=at(5)), "00:15": dict(fill=at(15)), "01:00": dict(fill=at(60)),
              "00:01, 2x costs": dict(fill=at(1), c1=.003, c2=.002, hf=.0006), "00:01, 1% a side on the coin": dict(fill=at(1), c1=.01)}.items():
    M, t = allv(**kw); x = M.mean(axis=1); show(n, x)
    if n == "00:01 open": M1, tr1, x1 = M, t, x; M.to_parquet(D / "vf_versions_0001.parquet"); t.to_parquet(D / "vf_trades_0001.parquet")
x1.loc["2022":"2026-11-30"].rename("ret").rename_axis("date").to_csv(H / "returns_venue_fade_all128_own.csv")
t = tr1.merge(E, left_on="k", right_index=True); t = t[t.t >= "2022"]; w = t.assign(p=t.ret * t["size"] / 128); ev = w.groupby("k").p.sum().sort_values(ascending=False)
print("events 2022-26:", len(ev), "entry days", t.t.nunique(), "| won %.1f%% by event" % (100 * (ev > 0).mean()), "| summed profit %.1f points, top 20 %.1f, top 5 %.1f" % (100 * ev.sum(), 100 * ev[:20].sum(), 100 * ev[:5].sum()))
print("top:", [(E.coin[k], str(E.t[k])[:7], round(100 * p, 2)) for k, p in ev[:8].items()], "worst:", [(E.coin[k], str(E.t[k])[:7], round(100 * p, 2)) for k, p in ev[-5:].items()])
print("by venue points:", w.groupby("ven").p.sum().mul(100).round(1).to_dict(), "events", t.groupby("ven").k.nunique().to_dict(), "from notices", round(100 * w[w.src == "notice"].p.sum(), 1))
for n in (5, 20): show(f"without the best {n} events", allv(ev=E.drop(ev.index[:n]), fill=at(1))[0].mean(axis=1))
show("without the worst 20 events", allv(ev=E.drop(ev.index[-20:]), fill=at(1))[0].mean(axis=1))
show("without delisted (notice) coins", allv(ev=E[E.src == "list"], fill=at(1))[0].mean(axis=1))
z = x1["2022":"2026-11-30"]
for y in (2025, 2026): show(f"without {y}", z[z.index.year != y])
mo = (1 + z).resample("ME").prod() - 1; print("months: t %.2f, green %.0f%%; without 2025-26 t %.2f" % (mo.mean() / mo.std() * len(mo) ** .5, 100 * (mo > 0).mean(), mo[:"2024"].mean() / mo[:"2024"].std() * 36 ** .5),
    "| days green %.0f%% weeks %.0f%% worst day %.1f%% on %s" % (100 * (z > 0).mean(), 100 * (((1 + z).resample("W").prod() - 1) > 0).mean(), 100 * z.min(), z.idxmin().date()))
b = OP[::24, J["BTCUSDT"]].astype(float); btc = pd.Series(b, T[::24]).pct_change().shift(-1)["2022":"2026-11-29"]; al = pd.Series(np.nan_to_num(np.nanmean(OP[24::24] / OP[:-24:24] - 1, axis=1).clip(-.5, .5)), T[:-24:24])["2022":"2026-11-29"]
q = pd.concat([z, btc, al], axis=1).dropna(); q.columns = list("ybm"); X = np.c_[np.ones(len(q)), q.b, q.m]; c, *_ = np.linalg.lstsq(X, q.y, rcond=None); res = q.y - X @ c; se = (res.var() * np.linalg.inv(X.T @ X).diagonal()) ** .5
print("exposure: alpha %.1f%% a year (t %.1f), beta BTC %.3f, beta all coins %.3f" % (36525 * c[0], c[0] / se[0], c[1], c[2]))
