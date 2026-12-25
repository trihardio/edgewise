"""Flow Book v2: which coins (rank bands, best coins), long or short leg, momentum or flow, which regimes, and whether it fades."""
from c import *
core, v2, P, G = flow(); di = P.idx.tz_localize(None); Z = np.load(D / "flow_parts.npz"); net, ret, fp = (np.nan_to_num(x.to_numpy()) for x in (P.net, P.ret, P.fp)); m = di >= "2022"; rows = []
W = np.vstack([np.zeros((1, len(P.cols))), Z["v2"][:-1]]); rk = P.rank.shift(1).to_numpy(); H = {}
def pn(T, k=1.): x = core.pnl(P, pd.DataFrame(T, P.idx, P.cols), k); x.index = di; return x[m]
def rep(nm, T, note=""): x = pn(T); s = st(x); g = (x.mean() * 2 - pn(T, 2).mean()) * 36500; print(f"{nm:34s} {s['cagr']:5.1f}% Sh {s['sh']:5.2f} dd {s['dd']:4.1f} | {yrs(x,'s')} | gross pts {g:.1f}{note}", flush=True); rows.append(["autopsy2", nm, round(s["cagr"], 1), round(s["sh"], 2), round(s["dd"], 1), yrs(x, "s")]); H[nm] = x; return x
base = rep("v2 grid", Z["v2"])
rep("long leg", np.where(Z["v2"] > 0, Z["v2"], 0)); rep("short leg", np.where(Z["v2"] < 0, Z["v2"], 0))
c = (W * net)[m].sum(0) * 100; o = np.argsort(-c); print("ten best coins", " ".join(f"{P.cols[i].split(':')[1][:-4]}:{c[i]:.0f}" for i in o[:10]), "worst", " ".join(f"{P.cols[i].split(':')[1][:-4]}:{c[i]:.0f}" for i in o[-6:]), "sum", round(c.sum()), "coins with a gain", (c > 0).sum(), "of", (c != 0).sum())
for n in (10, 20): q = Z["v2"].copy(); q[:, o[:n]] = 0; rep(f"without its {n} best coins", q)
# the flow score alone inside separate bands of coins
def bandbook(S, u, q=.2, H_=(5, 7, 10, 14, 20)): raw = core.fifths(P, pd.DataFrame(S, P.idx, P.cols).where(u), q, min_names=12); return (sum(core.hold(raw, h) for h in H_) / len(H_)).to_numpy()
R = G.R; ok = P.med.ge(2e6) & P.age.ge(30)
def score(u, fs): return np.nanmean([sg * core.rk(np.where(u, R[f], np.nan)) for f, sg in fs], axis=0)
for a, b in ((0, 20), (20, 50), (50, 100), (100, 150), (150, 200), (200, 300)):
    u = (P.rank > a) & (P.rank <= b) & ok & ~np.isnan(R["tk7"])
    x = rep(f"taker flow, ranks {a+1}-{b}", bandbook(score(u, core.GRP["flowM"]), u), f" | with v2 {pn(bandbook(score(u, core.GRP['flowM']), u)).corr(base):.2f}, names {u[m if False else P.idx >= '2022'].sum(axis=1).mean():.0f}")
u = P.uni(100) & ~np.isnan(R["tk7"]); lc = np.log(P.c); mom = {n: (lc - lc.shift(n)).to_numpy() for n in (3, 7, 14, 28)}; S = score(u, core.GRP["flowM"]); M = np.nanmean([core.rk(np.where(u, v, np.nan)) for v in mom.values()], axis=0)
rep("top 100 flow", bandbook(S, u)); rep("top 100 momentum 3-28d", bandbook(M, u)); rep("reversal", bandbook(-M, u))
b = np.nansum(core.rk(S) * core.rk(M), 1) / np.nansum(core.rk(M) ** 2, 1); print("daily rank correlation flow, momentum", round(np.nanmean(b[m]), 2)); rep("flow cleaned of momentum", bandbook(core.rk(S) - b[:, None] * core.rk(M), u))
# regimes, known the evening before
btc = P.c["binance:BTCUSDT"]; al = P.c.pct_change(fill_method=None).where(P.uni(100)); r30 = lc - lc.shift(30); inp = {"btc 30d": btc / btc.shift(30) - 1, "breadth 30d (share of coins up)": (r30 > 0).where(P.uni(100)).mean(axis=1), "alts minus btc 30d": r30.where(P.uni(100)).median(axis=1) - r30["binance:BTCUSDT"],
    "btc vol 30d": btc.pct_change().rolling(30).std(), "spread of coins 7d": (lc - lc.shift(7)).where(P.uni(100)).std(axis=1), "mean funding 7d": P.fund.where(P.uni(100)).mean(axis=1).rolling(7).mean(), "volume trend": P.qv.sum(axis=1).rolling(7).mean() / P.qv.sum(axis=1).rolling(90).mean(), "spread of flow": pd.DataFrame(np.where(u, R["tk7"], np.nan)).std(axis=1).set_axis(P.idx), "book's own last 90d": base.reindex(di).rolling(90).mean().set_axis(P.idx)}
for k, v in inp.items():
    v = v.shift(1).set_axis(di)[m]; t = pd.qcut(v.rank(method="first"), 3, labels=["low", "mid", "high"]); print(f"  {k:32s}", " ".join(f"{z}: {sh(base[t == z]):.2f}" for z in ("low", "mid", "high")), "| 2022-24", " ".join(f"{sh(base[(t == z) & (di[m] < '2025')]):.1f}" for z in ("low", "mid", "high")))
q = base.resample("QE").apply(sh); print("Sharpe by quarter", " ".join(f"{a.year%100}Q{a.quarter}:{v:.1f}" for a, v in q.items())); t = np.arange(len(base)); print("trend of the daily return, t", round(np.polyfit(t, base, 1)[0] / (base.std() / (len(t) ** .5 * t.std())), 2))
sp = pd.DataFrame(np.where(u, R["tk7"], np.nan)).std(axis=1).set_axis(di)[m]; print("spread of the 7-day taker share by year", sp.groupby(sp.index.year).mean().round(4).to_dict()); log(rows)
