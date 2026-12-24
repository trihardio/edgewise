"""Weekend Snap-Back as an account of its own: caps, fees, slippage, funding, hedge, settings chosen month by month from earlier weekends only."""
import sys
from t01b_weekend import *
import warnings; warnings.filterwarnings("ignore")
W = Path(__file__).parent / "data"; H = pd.Timedelta(hours=1); LEV = set("SOXL SOXS TQQQ SQQQ UVXY KORU MUU SNXX INTW TSLL NVDL MSTU MSTX CONL SPXL UPRO TNA BITX NVDX AMDL PLTU SMCX CRCG".split())
O, V, F = load(); O, V, F = O.asfreq("h"), V.asfreq("h"), F.asfreq("h").fillna(0); v = V.fillna(0).rolling(336, min_periods=72).mean() * 24
def weekend(f, thr=.01, s=46, e=47, x=54, lo=1e6, cap=.10, gross=1.0, slip=5e-4, fee=5e-4, hedge=False, drop=(), side=0, fund=True):
    """one weekend's return on the account, before leverage: equal parts, at most `cap` a name"""
    if f + x * H > O.index[-1]: return None
    m = O.loc[f + s * H] / O.loc[f] - 1; g = O.loc[f + x * H] / O.loc[f + e * H] - 1; k = (v.loc[f] > lo) & m.notna() & g.notna(); m, g = m[k], g[k]
    if len(m) < 8: return None
    d = m - m.median(); q = d.abs() > thr; q &= ~q.index.isin(drop)
    if side: q &= np.sign(-d) == side
    if q.sum() < 1: return (0., 0, 0., 0., 0.)
    p = -np.sign(d[q]); w = p * min(cap, gross / q.sum()); fu = F.loc[f + (e + 1) * H:f + x * H, w.index].sum() if fund else 0 * w; r = float((w * g[q]).sum() - (w * fu).sum()); c = 2 * w.abs().sum() * (fee + slip); net = w.sum()
    if hedge and "QQQUSDT" in O: r -= net * (O.loc[f + x * H, "QQQUSDT"] / O.loc[f + e * H, "QQQUSDT"] - 1); c += 2 * abs(net) * (fee + 1e-4)
    return (r - c, int(q.sum()), float(w.abs().sum()), float(net), float(-(w * fu).sum()))
fri = [x for x in O.index if x.dayofweek == 4 and x.hour == 21]
def series(**k): z = {f: weekend(f, **k) for f in fri}; z = {a: b for a, b in z.items() if b is not None}; return pd.DataFrame(z.values(), index=pd.DatetimeIndex(z.keys()), columns="r n gross net fund".split())
def line(lab, r):
    r = r.dropna(); c = (1 + r).cumprod(); print(f"{lab:46s} n{len(r)} a weekend {r.mean()*1e4:+.0f}bp sd {r.std()*1e4:.0f} t {t(r):.1f} | a year {((1+r.mean())**52-1)*100:.0f}% sharpe {r.mean()/r.std()*52**.5:.1f} worst weekend {r.min()*100:.1f}% fall {(1-c/c.cummax()).max()*100:.1f}% won {(r>0).mean():.0%}", flush=True)
if __name__ == "__main__":
    b = series(); print("signals a weekend", b.n.mean().round(1), "gross", b.gross.mean().round(2), "net", b.net.mean().round(2), "funding a weekend bp", (b.fund.mean() * 1e4).round(1)); line("frozen, 5bp fee + 5bp slip a side", b.r)
    for lab, k in {"slip 10bp": dict(slip=1e-3), "2x costs (10+10)": dict(slip=1e-3, fee=1e-3), "slip 20bp": dict(slip=2e-3), "index hedge of the net": dict(hedge=True), "names over $5m": dict(lo=5e6), "names over $20m": dict(lo=2e7), "no leveraged funds": dict(drop=[k + "USDT" for k in LEV]), "only longs (fallers)": dict(side=1), "only shorts (risers)": dict(side=-1), "cap 5%": dict(cap=.05), "threshold 2%": dict(thr=.02), "threshold 3%": dict(thr=.03)}.items(): line(lab, series(**k).r)
    tr = pd.read_parquet(W / "t20_bin_tr.parquet"); top = tr.groupby("s").raw.sum().nlargest(10).index.tolist(); line("without its ten best names", series(drop=top).r)
    print("by month %", (b.r.groupby(b.index.to_period("M")).apply(lambda z: ((1 + z).prod() - 1) * 100)).round(1).to_dict())
    G = {(th, s, x): series(thr=th, s=s, e=s + 1, x=x).r for th in (.005, .01, .015, .02, .03) for s in (38, 42, 46, 48) for x in (52, 53, 54, 55, 57)}; M = pd.DataFrame(G); print("grid of", M.shape[1], "versions: share positive", (M.mean() > 0).mean(), "median a weekend bp", round(M.mean().median() * 1e4), "worst", round(M.mean().min() * 1e4))
    M = M.dropna(how="all"); o = [];
    for i in range(6, len(M)): p = M.iloc[:i].fillna(0); sc = p.mean() / p.std(); c = sc.nlargest(5).index; o.append((M.index[i], M.iloc[i][c].fillna(0).mean()))
    o = pd.Series(dict(o)); line("ROLLING: best five of earlier weekends", o); line("  frozen rule on the same weekends", b.r.reindex(o.index)); o.to_frame("r").to_parquet(W / "t22_roll.parquet"); b.to_parquet(W / "t22_frozen.parquet")
    hol = {"2026-02-13", "2026-05-22", "2026-09-04"}; pr = {}
    for f in fri:
        q = [weekend(f, x=x, slip=0, fee=0, fund=False) for x in (50, 52, 54, 58, 66, 74, 76, 78)] if f + 78 * H <= O.index[-1] else None
        if q and all(q): pr[f] = [z[0] * 1e4 for z in q]
    pr = pd.DataFrame(pr, index=["Su23", "Mo01", "Mo03", "Mo07", "Mo15", "Mo23", "Tu01", "Tu03"]).T; h = pr.index.strftime("%Y-%m-%d").isin(hol); print("profile, ordinary weekends", pr[~h].mean().round(0).to_dict(), "\nMonday holidays (shares stay shut until Monday night)", int(h.sum()), pr[h].mean().round(0).to_dict())
    rng = np.random.default_rng(1); z = []
    for _ in range(300):   # luck: same weekends, same number of names, random names and sides
        q = []
        for f in b.index:
            g = (O.loc[f + 54 * H] / O.loc[f + 47 * H] - 1)[v.loc[f] > 1e6].dropna(); n = int(b.n[f])
            if n: c = rng.choice(g.values, min(n, len(g)), replace=False); q.append((c * rng.choice([-1, 1], len(c))).mean() * b.gross[f] - 2 * b.gross[f] * 1e-3)
        z.append(np.mean(q))
    print("luck: random names and sides, 300 runs: mean bp", round(np.mean(z) * 1e4), "best", round(np.max(z) * 1e4))
