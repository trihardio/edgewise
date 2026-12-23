"""Claim 2, rebuilt: ridge logistic (own Newton solver), refitted each January on finished outcomes, against always naming one side.
Saves my own chance of beating Bitcoin over a month for lead.py."""
import numpy as np
import pandas as pd

O = "scripts/research/horizons/review_coins/"
H = {"1d": 1, "1w": 7, "1m": 30, "3m": 91, "1y": 365}
S1, S6 = ["r1m", "r3m", "r12m", "d200", "vr"], ["b1m", "b3m", "b12m", "dv", "age", "vb"]
BT = ["B_r1m", "B_r3m", "B_d200", "B_vr"]
SETS = {"S1": S1, "S6": S6, "S2": S1 + BT, "S3": S1 + BT + S6}
CHOSEN = {("up", "1d"): "S6", ("up", "1w"): "S6", ("up", "1m"): "S2", ("up", "3m"): "S2", ("up", "1y"): "S6",
          ("beat", "1d"): "S1", ("beat", "1w"): "S6", ("beat", "1m"): "S6", ("beat", "3m"): "S6", ("beat", "1y"): "S3"}
p = pd.read_parquet(O + "panel.parquet", columns=["t", "sym", "n", "listed"] + S1 + S6 + ["y" + s for s in H] + ["b_" + s for s in H]
                    + [k + s for k in ("up", "bt", "cnt") for s in H])
bt = p[p.sym == "BTCUSDT~0"].set_index("t")[["r1m", "r3m", "d200", "vr"]].add_prefix("B_")
p = p[p.listed & (p.n >= 120)].join(bt, on="t")


def newton(x, y, lam):
    x = np.c_[np.ones(len(x)), x]
    b, r = np.zeros(x.shape[1]), np.r_[0, np.full(x.shape[1] - 1, lam)]
    for _ in range(12):
        m = 1 / (1 + np.exp(-x @ b))
        b -= np.linalg.solve((x * (m * (1 - m))[:, None]).T @ x / len(y) + np.diag(r), x.T @ (m - y) / len(y) + r * b)
    return b


def boot(day, g, h):
    s = pd.DataFrame({"g": g, "n": 1.0}).groupby(pd.DatetimeIndex(day)).sum()
    b = ((s.index - s.index[0]).days // max(h, 30)).astype(int)
    v = s.groupby(b).sum().to_numpy()
    i = np.random.default_rng(1).integers(0, len(v), (2000, len(v)))
    return np.quantile(v[i, 0].sum(1) / v[i, 1].sum(1), [.05, .95])


for what in ("up", "beat"):
    for s, h in H.items():
        yc = ("y" if what == "up" else "b_") + s
        d = p[p[yc].notna() & ((p.sym != "BTCUSDT~0") | (what == "up"))]
        u, t = (d[yc] > 0).to_numpy(float), d.t
        for name, cols in SETS.items():
            if name != CHOSEN[what, s] and not (what == "beat" and s == "1m"):
                continue
            x, mod, fam = d[cols].clip(-6, 6).to_numpy(float) if name != "S6" else d[cols].to_numpy(float), np.full(len(d), np.nan), np.full(len(d), np.nan)
            for yr in range(2019, 2027):
                past = (t + pd.Timedelta(days=h) < pd.Timestamp(f"{yr}-01-01", tz="UTC")).to_numpy()
                now = (t.dt.year == yr).to_numpy()
                if past.sum() < 200 or not now.any():
                    continue
                m, sd = np.nanmean(x[past], 0), np.nanstd(x[past], 0) + 1e-9
                z = np.nan_to_num((x - m) / sd).clip(-4, 4)
                b = newton(z[past], u[past], .1)
                mod[now], fam[now] = 1 / (1 + np.exp(-(b[0] + z[now] @ b[1:]))), u[past].mean()
            own = d[("up" if what == "up" else "bt") + s].fillna(0).to_numpy(float) / h
            base = (own + 10 * fam) / (d["cnt" + s].fillna(0).to_numpy(float) / h + 10)
            pr = (mod + base) / 2
            i = np.isfinite(pr) & (t >= pd.Timestamp("2022-07-01", tz="UTC")).to_numpy()
            g = ((base - u) ** 2 - (pr - u) ** 2)[i]
            sc = 100 / ((base - u)[i] ** 2).mean()
            lo, hi = boot(t[i], g, h)
            share, hit = u[i].mean(), ((pr > .5) == (u > 0))[i]
            al = u[i] == (share > .5)
            glo, ghi = boot(t[i], hit.astype(float) - al, h)
            conf = np.abs(pr[i] - .5) >= np.quantile(np.abs(pr[i] - .5), .9)
            print(f"{what} {s} {name} n {i.sum()} yes {100 * share:.1f} hit {100 * hit.mean():.1f} basehit {100 * ((base > .5) == (u > 0))[i].mean():.1f} always {100 * al.mean():.1f} "
                  f"lead over always {100 * (hit.mean() - al.mean()):+.1f} [{100 * glo:.1f} {100 * ghi:.1f}] brier {g.mean() * sc:+.2f} [{lo * sc:.2f} {hi * sc:.2f}] "
                  f"surest tenth hit {100 * hit[conf].mean():.1f} vs always {100 * al[conf].mean():.1f} said yes {100 * (pr[i] > .5).mean():.0f}%")
            if what == "beat" and s == "1m" and name == "S6":
                d.assign(pr=pr)[["t", "sym", "pr"]].to_parquet(O + "beat_1m.parquet")
