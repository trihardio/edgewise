"""Claim 1: the 80% range, rebuilt. Frozen mixes from REPORT_coins.md, family quantiles centred on zero, refreshed each January."""
import numpy as np
import pandas as pd

O = "scripts/research/horizons/review_coins/"
H = {"1d": 1, "1w": 7, "1m": 30, "3m": 91, "1y": 365, "3y": 1095}
MIX = {"1d": (.7, 0, "all"), "1w": (.35, 0, "slow"), "1m": (.1, .15, "all"), "3m": (.2, 0, "all"), "1y": (0, 0, "all"), "3y": (0, 0, "all")}
NORM = np.array([-1.2816, -.6745, 0, .6745, 1.2816])
LV = np.array([.1, .25, .5, .75, .9])
p = pd.read_parquet(O + "panel.parquet", columns=["t", "sym", "n", "listed", "left", "fast", "medium", "slow", "all", "own"]
                    + ["y" + s for s in H] + [f"q{s}{i}" for s in H for i in range(5)])
end = pd.Timestamp("2026-11-27", tz="UTC")
T0 = pd.Timestamp("2022-07-01", tz="UTC")


def pin(y, q):
    e = y[:, None] - q
    return np.maximum(LV * e, (LV - 1) * e).mean(1)


def held(d, q):
    y = d["y"].to_numpy(float)
    return (y >= q[:, 0]) & (y <= q[:, 4])


def boot(day, a, b, h):
    """Low and high end, 90%, of the gain; whole dates in blocks of at least h days."""
    g = pd.DataFrame({"a": a, "b": b, "n": 1.0}).groupby(np.asarray(day)).sum().to_numpy()
    k = max(int(np.ceil(h / 5)), 1)
    rng = np.random.default_rng(3)
    v = []
    for _ in range(600):
        i = (rng.integers(0, len(g), int(np.ceil(len(g) / k)))[:, None] + np.arange(k)).ravel() % len(g)
        z = g[i].sum(0)
        v.append(100 * (1 - z[0] / z[1]))
    return np.quantile(v, [.05, .95]).round(1)


ok = p.listed & (p.n >= 120)
for s, h in H.items():
    a, b, c = MIX[s]
    d = p[ok & (p.t >= "2018-01-01") & (p.t + pd.Timedelta(days=h) <= end)].assign(y=p["y" + s]).dropna(subset=["y", "slow"])
    sg = np.sqrt(h * (a * d.fast + b * d.medium.fillna(d["own"]) + (1 - a - b) * d[c])).to_numpy(float)
    s1 = np.sqrt(h * d.fast).clip(lower=1e-6).to_numpy(float)
    y = d.y.to_numpy(float)
    q, q1, qr, qp = (np.full((len(d), 5), np.nan) for _ in range(4))
    for yr in range(2022, 2027):
        now = ((d.t.dt.year == yr) & (d.t >= T0)).to_numpy()
        past = (d.t + pd.Timedelta(days=h) < pd.Timestamp(f"{yr}-01-01", tz="UTC")).to_numpy()
        if not now.any() or past.sum() < 200:
            continue
        z = np.quantile((y / sg)[past], LV)
        qr[now] = z * sg[now, None]  # not centred
        q[now] = (NORM if s in ("1y", "3y") else z - z[2]) * sg[now, None]
        q1[now] = np.quantile((y / s1)[past], LV) * s1[now, None]
        qp[now] = np.quantile(y[past], LV)
    m = np.isfinite(q[:, 0])
    q0 = d[[f"q{s}{i}" for i in range(5)]].to_numpy(float)
    e, q, q1, qr, qp, q0, yy = d[m], q[m], q1[m], qr[m], qp[m], q0[m], y[m]
    hit = held(e, q)
    L = pin(yy, q)
    k = np.isfinite(q0[:, 0])
    line = f"{s}: n {len(e)} held {hit.mean():.3f} below10 {(yy < q[:, 0]).mean():.3f} above90 {(yy > q[:, 4]).mean():.3f} abovemid {(yy > 0).mean():.3f}"
    if k.any():
        line += f" | gain B0own {100 * (1 - L[k].mean() / pin(yy, q0)[k].mean()):.1f} {boot(e.t[k], L[k], pin(yy, q0)[k], h)}"
    if np.isfinite(q1).any():
        line += f" B1 {100 * (1 - L.mean() / pin(yy, q1).mean()):.1f} {boot(e.t, L, pin(yy, q1), h)} B0pool {100 * (1 - L.mean() / pin(yy, qp).mean()):.1f} uncentred {100 * (1 - L.mean() / pin(yy, qr).mean()):.1f} held_unc {held(e, qr).mean():.3f}"
    print(line)
    by = pd.Series(hit, e.t.dt.year.to_numpy()).groupby(level=0).mean().round(2).to_dict()
    dy = pd.Series(hit).groupby(e.t.to_numpy()).mean()
    dead = (e.left < h).to_numpy()
    y50 = e.y.to_numpy(float) + np.where(dead, np.log(.5), 0)
    vol = np.sqrt(e.slow.to_numpy(float))
    print("   years", by, "date-mean", round(dy.mean(), 3), "dates<60%", round((dy < .6).mean(), 2), "ran past delisting", round(dead.mean(), 4),
          "held there", round(hit[dead].mean(), 2) if dead.any() else None, "with -50%", round(((y50 >= q[:, 0]) & (y50 <= q[:, 4])).mean(), 3),
          "calm/usual/wild", [round(hit[w].mean(), 2) for w in (vol < .07, (vol >= .07) & (vol < .086), vol >= .086)],
          "survivors only", round(hit[(e.left > 9999).to_numpy()].mean(), 3))
