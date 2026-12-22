"""Rotation decided every 4 hours on perps (top-100 coins only), against the same grid decided once a day at 00:00 UTC."""
from lab import *
P4 = {k: pd.read_parquet(HERE / f"data/p4_{k}.parquet") for k in ("open", "close", "qv", "fund")}
cm = P4["close"]; m30 = P4["qv"].rolling(180, min_periods=120).median(); rk = m30.rank(axis=1, ascending=False)
keep = (rk <= 100).any(); P4 = {k: v.loc[:, keep].astype(np.float32) for k, v in P4.items()}; rk = rk.loc[:, keep].astype(np.float32); cm = P4["close"]; o = P4["open"]
lc = np.log(cm); vol = lc.diff().rolling(180, min_periods=120).std().astype(np.float32); age = cm.notna().cumsum()
RET = ((o.shift(-1) / o - 1).fillna(cm / o - 1).fillna(0) - P4["fund"].where(cm.notna()).fillna(0)).to_numpy(np.float32); NO = np.isnan(o.to_numpy())
SIDE = np.array([5e-4 + (2e-4 if x.split(":")[1] in MAJ else 1e-3) for x in cm.columns], np.float32)
b = cm["binance:BTCUSDT"]; ex = np.array([x.split(":")[1] in ("BTCUSDT", "ETHUSDT") for x in cm.columns])
alt = (1 + (cm / cm.shift(1) - 1).where((rk.shift(1) <= 50) & ~ex).clip(-.9, 3).mean(axis=1).fillna(0)).cumprod()
g1 = b > b.rolling(600, min_periods=360).mean(); GATE = {"btc100": g1, "both": g1 & (alt > alt.rolling(300, min_periods=180).mean())}
LB = {"3": (18,), "7": (42,), "14": (84,), "30": (180,), "fast": (42, 84, 168)}; midnight = np.asarray(cm.index.hour == 20)
def pnl(W, k=1.):
    W = np.vstack([np.zeros((1, W.shape[1]), np.float32), W[:-1]]); W[NO] = 0; d = np.abs(np.diff(W, axis=0, prepend=np.zeros((1, W.shape[1]), np.float32))); return (W * RET).sum(1) - k * (d * SIDE).sum(1)
rows, X, X2 = [], {}, {}
for lb, L in LB.items():
    m = sum((lc - lc.shift(n)) / n**.5 for n in L) / len(L); s0 = m / vol
    for U in (10, 20, 50, 100):
        for gt in GATE:
            u = (rk <= U) & (age >= 180) & (m > 0) & GATE[gt].to_numpy()[:, None]; r = s0.where(u).rank(axis=1, ascending=False)
            for K in (3, 5, 10):
                for vt in (0, 1):
                    w = (r <= K).astype(np.float32) / K
                    if vt: w = w * (.60 / (vol * 2190**.5)).clip(upper=1).fillna(0)
                    w = w.to_numpy(np.float32)
                    for mode in ("4h", "4h over a day", "daily"):
                        z = w if mode == "4h" else pd.DataFrame(w).rolling(6, min_periods=1).mean().to_numpy(np.float32) if mode == "4h over a day" else pd.DataFrame(np.where(midnight[:, None], w, np.nan)).ffill().fillna(0).to_numpy(np.float32)
                        i = str(len(rows)); X[i] = pnl(z); X2[i] = pnl(z, 2.); rows.append(dict(lb=lb, U=U, gate=gt, K=K, vt=vt, mode=mode))
D = pd.DataFrame(X, index=cm.index); D2 = pd.DataFrame(X2, index=cm.index); f = lambda D: np.expm1(np.log1p(D).groupby(D.index.floor("D")).sum())  # noqa: E731
D, D2 = f(D), f(D2); m = pd.DataFrame(rows); D.to_parquet(HERE / "data/sw_rot4h.parquet"); D2.to_parquet(HERE / "data/sw_rot4h_2x.parquet"); m.to_pickle(HERE / "data/sw_rot4h.pkl")
st = [stat(D[i]) for i in D]; log("rotation 4h", [(str(g), s, years(D[i])) for i, (g, s) in zip(D, zip(rows, st))]); m["sr"] = [s["sr"] for s in st]; m["cagr"] = [s["cagr"] for s in st]; m["sr2"] = [stat(D2[i])["sr"] for i in D]
for mode in ("4h", "4h over a day", "daily"):
    q = [str(i) for i in m.index[m["mode"] == mode]]; print(mode, "median sr", round(m.sr[m["mode"] == mode].median(), 2), "2x", round(m.sr2[m["mode"] == mode].median(), 2))
    for how in ("sharpe", "mar"): x, p = rolling(D[q], 2021, k=10, how=how); x2 = pd.concat([D2.loc[D2.index.year == y, b_].mean(axis=1) for y, b_ in p.items()]); print("  ", how, {a: round(float(v), 2) for a, v in stat(x).items()}, years(x), "| 2x", round(stat(x2)["cagr"]), "| from 2022", round(stat(x["2022":])["cagr"]))
for ax in ("lb", "U", "gate", "K", "vt"): print(ax, m.groupby([ax, "mode"]).sr.median().unstack().round(2).to_dict("index"))
