"""Claim 3: fifths by chance of beating Bitcoin and by calm, 30-day hold. Log and simple returns, medians, tails, delisting, perps, costs."""
import glob
import json
import os

import numpy as np
import pandas as pd

O, D = "scripts/research/horizons/review_coins/", "data/cache/binance_vision/"
p = pd.read_parquet(O + "panel.parquet", columns=["t", "sym", "n", "listed", "left", "slow", "y1m", "b_1m", "vb"])
p = p[p.listed & (p.n >= 120) & p.y1m.notna() & (p.sym != "BTCUSDT~0")].merge(pd.read_parquet(O + "beat_1m.parquet"), on=["t", "sym"], how="left")
th = pd.read_parquet("data/results/research/horizons/coins_test_beat_1m.parquet")
print("their file cols", list(th.columns), len(th))
th["t"], th["sym"] = th.date.dt.tz_localize("UTC"), [k + "~0" if "#" not in k else k.split("#")[0] + "~" + str(int(k.split("#")[1]) - 1) for k in th.key]
p = p.merge(th[["t", "sym", "mod", "base"]].rename(columns={"base": "their_base"}), on=["t", "sym"], how="left")
p["calm"] = -p.slow
p["log"], p["simple"] = p.b_1m.astype(float), np.expm1(p.y1m.astype(float))
p["simple50"] = np.where(p.left < 30, np.exp(p.y1m) * .5 - 1, p.simple)
rate = {}
for f in glob.glob(D + "funding/*.parquet"):
    r = pd.read_parquet(f)["rate"]
    rate[os.path.basename(f)[:-8]] = (r.index.as_unit("ns").asi8, np.r_[0, r.to_numpy().cumsum()])


def fund(s, t):
    """Funding a long pays over the 30 days after the close of day t; NaN when no perp was trading then."""
    if s not in rate:
        return np.nan
    ix, c = rate[s]
    a = (t + pd.Timedelta(days=1)).value
    if len(ix) == 0 or a < ix[0] or a > ix[-1]:
        return np.nan
    i, j = np.searchsorted(ix, [a, a + 30 * 86400 * 10**9], side="right")
    return c[j] - c[i]


p["fund"] = [fund(s.split("~")[0], t) for s, t in zip(p.sym, p.t, strict=True)]
T = p[p.t >= pd.Timestamp("2022-07-01", tz="UTC")]
DS = p[(p.t < pd.Timestamp("2022-06-01", tz="UTC")) & (p.t >= pd.Timestamp("2019-01-01", tz="UTC"))]


def spread(d, by, ret, agg="mean", net=False):
    d = d.dropna(subset=[by, ret])
    r = d.groupby("t")[by].rank(pct=True, method="first")
    v = d[ret] - (d["fund"] if net else 0)
    a, b = v[r > .8].groupby(d.t).agg(agg), v[r <= .2].groupby(d.t).agg(agg)
    return (100 * (a - b)).dropna(), 100 * a.mean(), 100 * b.mean()


def say(label, d, by, ret, agg="mean", net=False):
    s, a, b = spread(d, by, ret, agg, net)
    m = s.groupby(s.index.strftime("%Y-%m")).mean()
    six = [s.iloc[k::6] for k in range(6)]  # every 30 days, so nothing overlaps
    rng = np.random.default_rng(2)
    mm = m.to_numpy()
    k = [np.mean(np.concatenate([mm[i:i + 2] for i in rng.integers(0, len(mm) - 1, len(mm) // 2)])) for _ in range(3000)]
    cut = m.sort_values().iloc[1:-1]
    print(f"{label:34s} {s.mean():+5.1f} [{np.quantile(k, .05):+.1f} {np.quantile(k, .95):+.1f}] top {a:+.1f} bottom {b:+.1f} | months {len(m)} up {100 * (m > 0).mean():.0f}% median month {m.median():+.1f} "
          f"no best/worst {cut.mean():+.1f} worst {m.min():+.0f} best {m.max():+.0f} | t of 30-day steps {np.mean([v.mean() / v.std() * len(v) ** .5 for v in six]):.1f} | years {m.groupby(m.index.str[:4]).mean().round(1).to_dict()}")


for by, nm in (("mod", "their chance"), ("pr", "my chance"), ("calm", "calm")):
    say(nm + ", log", T, by, "log")
    say(nm + ", simple", T, by, "simple")
    say(nm + ", median coin, simple", T, by, "simple", "median")
    say(nm + ", dead -50%", T, by, "simple50")
    P = T[T.fund.notna()]
    say(nm + ", perp only, simple", P, by, "simple")
    say(nm + ", perp only, after funding", P, by, "simple", net=True)
    if by != "mod":  # their file holds test years only
        say(nm + ", design years, simple", DS, by, "simple")
        say(nm + ", design years, log", DS, by, "log")
P = T[T.fund.notna()]
print("share of listed rows with a perp", round(len(P) / len(T), 2))
for by in ("mod", "calm"):  # the short side's worst 30-day coin moves, and one slice a year without its top 1% of winners
    q = P[P.groupby("t")[by].rank(pct=True, method="first") <= .2].simple
    print(by, "bottom fifth: mean", round(100 * q.mean(), 2), "without its best 1% of coins", round(100 * q[q < q.quantile(.99)].mean(), 2), "99% point", round(100 * q.quantile(.99)), "share up over 100%", round(100 * (q > 1).mean(), 2))
for by in ("mod", "calm"):  # turnover of each side at a 30-day step
    r = P.groupby("t")[by].rank(pct=True, method="first")
    sets = {t: (set(g.sym[r[g.index] > .8]), set(g.sym[r[g.index] <= .2])) for t, g in P.groupby("t")}
    k = sorted(sets)
    print(by, "share replaced each month (top, bottom)", [round(np.mean([1 - len(sets[a][i] & sets[b][i]) / len(sets[a][i]) for a, b in zip(k, k[6:])]), 2) for i in (0, 1)])
# the one-day base rate: theirs counts a coin's forecast days only (every fifth), the page counts every day
for w in ("up", "beat"):
    a = pd.read_parquet(f"data/results/research/horizons/coins_test_{w}_1d.parquet")
    u = ((a.y - 0) > 0).astype(float)
    print(w, "1d: their Brier gain", round(100 * (1 - ((a["mod"] - u) ** 2).mean() / ((a["base"] - u) ** 2).mean()), 2), "spread of their base", round(a["base"].std(), 3),
          "| constant prior share instead", round(100 * (1 - ((a["mod"] - u) ** 2).mean() / ((a["base"].mean() - u) ** 2).mean()), 2))
