"""More attacks on both claims: average-price fills, price jumps inside a trade, exposure, halves, hourly marks of claim 2, the lab's volume rule, MEXC."""
import sys, warnings; warnings.filterwarnings("ignore")
import c1_snapback as A
from panel import *
stat, ix = A.stat, A.ix; day = lambda s: ix[s].tz_localize(None); sh = lambda r: r.mean()/r.std()*52.18**.5; tt = lambda r: round(r.mean()/r.std()*len(r)**.5, 2)
ALL = [s for s in A.sat if ix[s] >= pd.Timestamp("2026-02-14", tz="UTC") and s+43 < len(ix)]; PAPER, FIX = [47, 57, 62], [49, 51, 52]
def claim1(T, **k): W = A.weekly(T[T.s0.isin(ALL)], A.CAND, **k).reindex(ALL).fillna(0.); r, pk = A.roll_top3(W); return W, r, pk
def eqt(r, p): q = r/r.std()-p/p.std(); return tt(q)
if __name__ == "__main__":
    for d in (0, 1):
        for nm, T, k in (("open", A.entries(delay=d), {}), ("average price of the entry and exit hour", A.entries(delay=d, fill="avg"), dict(avg=True))):
            W, r, pk = claim1(T, **k); p = W.loc[r.index, PAPER].mean(1); print(f"claim 1, fill {d}h after the reading, {nm} | roll", stat(r), "| paper", stat(p), "| equal swings t", eqt(r, p), "raw t", tt(r-p), flush=True)
    T = A.entries(delay=1); T = T[T.s0.isin(ALL)]; W, r, pk = claim1(T)
    # jumps between two bars inside a held trade (possible share splits)
    J = np.abs(np.log(A.O[1:]/A.C[:-1])); hits = {(A.syms[j], str(day(i+1)), round(float(A.O[i+1, j]/A.C[i, j]), 3)) for i, j in zip(*np.where(J > .1)) for g in [T[(T.j == j) & (T.i <= i) & (T.s0+68 >= i+1)]] if len(g)}
    print("claim 1: jumps over 10% between two hours inside a trade:", sorted(hits) or "none")
    h = len(r)//2; print("claim 1 halves | first", stat(r.iloc[:h]), "| second", stat(r.iloc[h:])); p = W.loc[r.index, PAPER].mean(1); print("   paper halves | first", stat(p.iloc[:h]), "| second", stat(p.iloc[h:]))
    b = pd.read_parquet(ROOT/"round22/wildcard/data/btc_1h.parquet"); b = pd.Series(b.o.astype(float).to_numpy(), pd.to_datetime(b.t, unit="ms", utc=True)).reindex(ix).to_numpy(); q = A.syms.index("QQQUSDT")
    X = pd.DataFrame({"r": r, "btc": [b[min(s+51, len(ix)-1)]/b[s+1]-1 for s in r.index], "qqq": [A.OF[min(s+51, len(ix)-1), q]/A.OF[s+1, q]-1 if np.isfinite(A.O[s+1, q]) else np.nan for s in r.index]}); nt = T.groupby("s0").side.sum().div(100).reindex(r.index).fillna(0)
    print("claim 1 exposure: corr with Bitcoin", round(X.r.corr(X.btc), 2), "with QQQ", round(X.r.corr(X.qqq), 2), f"(n {X.qqq.notna().sum()})", "| net position mean", round(nt.mean(), 2), "| best weekend", str(day(r.idxmax()))[:10], "net", round(nt[r.idxmax()], 2), "bp", round(1e4*r.max()), "QQQ that weekend %", round(100*X.qqq[r.idxmax()], 2))
    # same trades, but the market move taken out: each trade less the median name's move from entry to exit
    te = np.array([[min(s+e, len(ix)-1) for e in FIX] for s in T.s0]); med = {}
    def mm(i, e):
        if (i, e) not in med: x = A.OF[e]/A.O[i]-1; med[i, e] = np.nanmedian(x)
        return med[i, e]
    R = np.mean([A.pnl(T, e) - T.side.to_numpy()*np.array([mm(i, x) for i, x in zip(T.i, te[:, n])]) for n, e in enumerate(FIX)], 0)/100; f = pd.Series(R).groupby(T.s0.to_numpy()).sum().reindex(r.index).fillna(0); print("fixed exits:", stat(W.loc[r.index, FIX].mean(1)), "| less the median name's move:", stat(f))
    print("trades: roll-like fixed exits win", round(100*(np.mean([A.pnl(T, e) for e in FIX], 0) > 0).mean()), "% of", len(T), "| zero-volume entry hours", int((T.qh <= 0).sum()), "under $2,000", int((T.qh < 2000).sum()))
    sys.stdout.flush(); import c2_late as B, c6_gaps as G6
    B.beta = G6.beta21; src = open(Path(__file__).parent/"c2_late.py").read(); s2 = src.replace("(BO[i]/BO[ir]-1)/mo > .2", "(BO[i]/BO[ir]-1)/z > .2"); assert s2 != src
    exec(compile(s2[s2.index("def run("):s2.index("GRID =")], "run", "exec"), B.__dict__); lab = G6.LAB("weekend_snapback_2")
    for nm, k in {"lab volume rule": dict(full=True), "lab volume rule, average price of the hour": dict(full=True, fill="avg"), "average price": dict(fill="avg")}.items():
        g = B.grid(**k); R2, pk2 = B.roll(g); s, t = B.run(**k); z = pd.concat([lab.reindex(R2.index), R2], axis=1).fillna(0); print("claim 2,", nm, "| roll", stat(R2), "corr with lab", round(z.corr().iloc[0, 1], 4), "biggest gap bp", round(1e4*(z.iloc[:, 0]-z.iloc[:, 1]).abs().max()), "| simple", stat(s.reindex(R2.index)), "| trades", len(t), "| mean of all 200", stat(g.loc[R2.index].mean(1)), flush=True)
        if nm == "lab volume rule": h = len(R2)//2; print("   halves", stat(R2.iloc[:h]), "|", stat(R2.iloc[h:])); keep = t
    # hourly marks of the simple form of claim 2
    v = np.zeros(len(ix)); wk = np.full(len(ix), -1)
    for n, (bk, g) in enumerate(keep.groupby("brk")):
        a = B.at[pd.Timestamp(bk, tz="UTC")-pd.Timedelta(hours=4)]; j = [B.eq.index(x) for x in g.sym]; e = a+7; prev = 0.
        for i in range(a, e+1): now = float((g.w.to_numpy()*g.side.to_numpy()*(B.OF[i, j]/g.p.to_numpy()-1)).sum()-(.004 if i == e else .002)*g.w.sum()); v[i] = now-prev; prev = now
    E = pd.Series(1+np.cumsum(v), ix); print("claim 2 simple, marked every hour: fall", round(100*(1-E/E.cummax()).max(), 2), "% | sum", round(100*v.sum(), 1))
    # MEXC: the change of exits for the paper rule
    P = {k: {} for k in "ohlcq"}; US = {x[:-4] for x in B.eq}
    for f in sorted((ROOT/"round22/wildcard/data/mexc").glob("*.parquet")):
        if f.stem.replace("STOCK_USDT", "").replace("_USDT", "") not in US: continue
        x = pd.read_parquet(f).drop_duplicates("time"); x.index = pd.to_datetime(x.time, unit="s", utc=True); x = x[(x.index < "2026-12-23")]; x.loc[x.amount <= 0, ["open", "high", "low", "close"]] = np.nan
        for k, c in zip("ohlcq", ("open", "high", "low", "close", "amount")): P[k][f.stem] = x[c].astype(float)
    D = {k: pd.DataFrame(x) for k, x in P.items()}; jx = pd.date_range(D["o"].index.min(), D["o"].index.max(), freq="h"); D = {k: x.reindex(jx) for k, x in D.items()}; print("MEXC names", D["o"].shape, jx[0], jx[-1])
    A.O, A.H, A.L, A.C, A.Q = (D[k].to_numpy() for k in "ohlcq"); A.OF = D["o"].ffill().to_numpy(); A.CF = np.zeros((len(jx)+1, A.O.shape[1])); A.ix = jx; A.syms = list(D["o"].columns); A.sat = [i for i, t in enumerate(jx) if t.dayofweek == 5 and t.hour == 0]
    for d in (0, 1):
        T = A.entries(delay=d, minq=2e5); T = T[T.nok >= 8]; W = A.weekly(T, A.CAND); p, f = W[PAPER].mean(1), W[FIX].mean(1); print(f"MEXC, fill {d}h later | paper", stat(p), "| Monday 01, 03, 04", stat(f), "| equal swings t", eqt(f, p), "raw t", tt(f-p), "| rolling", stat(A.roll_top3(W)[0]), "| first", jx[W.index[0]].date())
