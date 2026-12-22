"""Second round: later fills from hourly bars, tokenised stocks in the universe, absent coins, random coins, plain BTC trend."""
import json, time, urllib.request
from rot import *
import rot
R = np.load(H / "data/grid.npz")["R"]; a0 = ybounds(2020)[0]; dd = dates[a0:]; Zc = np.load(H / "data/chain.npz"); r, WW = Zc["r"], Zc["WW"].astype(np.float64)
a22 = ybounds(2022)[0] - a0; root = H.parents[3] / "data/cache/binance_vision"
def show(n, x): s, t = stats(x, dd), stats(x[a22:], dd[a22:]); print(f"{n:34} {s['cagr']:6.1f} sh {s['sh']:.2f} dd {s['dd']:.0f} | 2022 on {t['cagr']:6.1f} sh {t['sh']:.2f} dd {t['dd']:.0f} |", " ".join(f"{v:.0f}" for v in s["yr"].values()), flush=True); return x
btcr = np.r_[0, cl[1:, btc] / cl[:-1, btc] - 1]; gb = np.r_[0.0, GATE["btc100"][:-1].astype(float)]; bt = btcr * gb - np.abs(np.diff(np.r_[0.0, gb])) * COST[btc]
show("BTC trend 100d", bt[a0:])
for n, a in (("all", a0), ("2022 on", a0 + a22)):
    y, X = r[a - a0:], np.column_stack([np.ones(T - a), bt[a:]]); b, *_ = np.linalg.lstsq(X, y, rcond=None); e = y - X @ b; se = np.sqrt(e.var() * np.linalg.inv(X.T @ X)[0, 0]); print(n, "beta to BTC trend", round(b[1], 2), "alpha %/yr", round(b[0] * 36500, 1), "t", round(b[0] / se, 2), "corr", round(np.corrcoef(y, bt[a:])[0, 1], 2))
# later fills
held = np.vstack([np.zeros((1, N)), WW[:-1]]); used = np.flatnonzero(held.any(0)); lag = {k: op.copy() for k in (1, 3)}; miss = 0
ds = {s: i for i, s in enumerate(Z["dates"])}
for i in used:
    f = root / f"spot_1h/{base[i]}.parquet"
    if not f.exists(): miss += int((held[:, i] > 0).sum()); continue
    q = pd.read_parquet(f, columns=["open"])["open"]
    for k in lag:
        x = q[q.index.hour == k]; t = np.array([ds.get(s, -1) for s in x.index.strftime("%Y-%m-%d")]); v = x.to_numpy(float); ok = t >= 0; t, v = t[ok], v[ok]
        ok = np.isfinite(op[t, i]); lag[k][t[ok], i] = v[ok]
print("coin-days without hourly", miss)
for k in lag: show(f"fill {k}h after the open", sim(WW, o=lag[k])[0][a0:])
# tokenised stocks: no hourly history and a trailing B, listed in 2026
first = np.array([np.flatnonzero(np.isfinite(cl[:, i]))[0] for i in range(N)])
h1 = {f.stem for f in (root / "spot_1h").glob("*.parquet")}; tok = [i for i in range(N) if base[i] not in h1 and base[i][:-4].endswith("B") and dates[first[i]].year == 2026]
print("tokenised stocks", len(tok), [str(names[i])[:-4] for i in tok][:12], "held weight-days", round(held[:, tok].sum(), 2), "pnl", round(float(np.nansum(held[:, tok] * (cl / op - 1)[:, tok])), 3))
WX = WW.copy(); WX[:, tok] = 0; show("tokenised stocks left as cash", sim(WX)[0][a0:])
