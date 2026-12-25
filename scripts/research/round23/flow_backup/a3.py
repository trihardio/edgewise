"""Does calm help every hedged coin book? Spread of coin moves over 7 days, and market volume against its 90-day mean: terciles from the past only (2 years rolling), on Flow Book v2 back to 2020 and on the other books."""
from c import *
core, v2, P, G = flow(); di = P.idx.tz_localize(None); lc = np.log(P.c); u = P.uni(100); Z = np.load(D / "flow_parts.npz")
sp7 = (lc - lc.shift(7)).where(u).std(axis=1); sp7r = (lc - lc.shift(7)).where(u).quantile(.9, axis=1) - (lc - lc.shift(7)).where(u).quantile(.1, axis=1); tot = P.qv.sum(axis=1); vt_ = tot.rolling(7).mean() / tot.rolling(90, min_periods=60).mean(); bt = P.c["binance:BTCUSDT"].pct_change().rolling(30).std(); d1 = P.c.pct_change(fill_method=None).where(u).std(axis=1).rolling(7).mean()
S = {"spread 7d": sp7, "spread 7d 10-90": sp7r, "daily spread, mean 7d": d1, "volume / 90d": vt_, "btc vol 30d": bt}
S = {k: v.shift(1).set_axis(di) for k, v in S.items()}; pc = {k: v.rolling(730, min_periods=180).rank(pct=True) for k, v in S.items()}; pd.DataFrame(S).to_parquet(D / "calm.parquet")
R = pd.read_parquet(RS / "round22/portfolio/data/R.parquet"); f = core.pnl(P, pd.DataFrame(Z["full"], P.idx, P.cols)); f.index = di; gridx = core.pnl(P, pd.DataFrame(Z["v2"], P.idx, P.cols)); gridx.index = di
B = {"flow grid 20-21": gridx["2020-12":"2021"], "flow grid 22-26": gridx["2022":], "flow v2 full 20-21": f["2020-12":"2021"], "flow v2 full 22-26": f["2022":]} | {n: R[n].dropna() for n in ("lean_hist", "leanokx2", "gate", "crowdf", "picker", "miner", "mlbook", "rotcore", "listing2", "bounce", "teamexit", "venue", "pickbook", "crash_new")}
for k, p in pc.items():
    print(k); agg = []
    for n, x in B.items():
        q = p.reindex(x.index); s = [sh(x[(q > a) & (q <= b)]) for a, b in ((-1, 1 / 3), (1 / 3, 2 / 3), (2 / 3, 1))]; c = np.corrcoef(x[q.notna()], q.dropna())[0, 1] * q.notna().sum() ** .5; agg.append(c); print(f"   {n:20s} low {s[0]:5.2f} mid {s[1]:5.2f} high {s[2]:5.2f}  t of return on rank {c:+.1f}")
