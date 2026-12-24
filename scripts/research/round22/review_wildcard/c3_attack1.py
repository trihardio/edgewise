"""Attacks on claim 1: marks inside the weekend, late fills, luck of the exits, concentration, exposure."""
from c1_snapback import *
T = pd.read_parquet(OUT/"c1_trades.parquet"); W = pd.read_parquet(OUT/"c1_weekly.parquet"); W.columns = [int(c) for c in W.columns]
ALL = [s for s in sat if ix[s] >= pd.Timestamp("2026-02-14", tz="UTC") and s+43 < len(ix)]; T = T[T.s0.isin(ALL)]; W = W.reindex(ALL).fillna(0.)   # weekends with 8 or more names; no trade = 0
r, pk = roll_top3(W); idx = r.index; PAPER = [47, 57, 62]; FIX = [49, 51, 52]
def curve(T, picks):
    """Hourly equity steps of the book: {hour index: return on the account at the weekend's start}."""
    V = np.zeros(len(ix)+1)
    for s0, g in T.groupby("s0"):
        if s0 not in picks: continue
        for e in picks[s0]:
            te = min(s0+e, len(ix)-1); prev = np.zeros(len(g)); ii = g.i.to_numpy(); j = g.j.to_numpy(); p = g.p.to_numpy(); sd = g.side.to_numpy()
            for h in range(ii.min(), te+1):
                on = ii <= h; now = np.where(on, sd*(OF[h, j]/p-1) - sd*(CF[h+1, j]-CF[np.minimum(ii+1, h+1), j]) - .002, 0)
                if h == te: now -= .002*OF[h, j]/p
                V[h] += (now-prev).sum()/100/3; prev = now
    return pd.Series(V[:-1], ix)
def hourly(T, picks, nm):
    v = curve(T, picks).loc["2026-03-28":"2026-12-22"]; eq = 1+v.cumsum() ; # simple sum inside, compounding by weekend below
    wk = v.groupby(((v.index-ix[sat[0]]).days//7)); E = []; a = 1.
    for _, g in wk: E += list(a*(1+g.cumsum())); a = E[-1]
    E = pd.Series(E, v.index); pkv = E.cummax(); d = E.groupby(E.index.floor("D")).last().pct_change(); d.iloc[0] = E.groupby(E.index.floor("D")).last().iloc[0]-1
    print(nm, "total", round(100*(E.iloc[-1]-1), 1), "hourly DD", round(100*(1-E/pkv).max(), 2), "at", (1-E/pkv).idxmax(), "daily-marked Sharpe", round(d.mean()/d.std()*365**.5, 2), "daily DD", round(100*(1-(1+d).cumprod()/(1+d).cumprod().cummax()).max(), 2), "green days of moving", round(100*(d[d != 0] > 0).mean()))
    return d
if __name__ == "__main__":
    print("39 weekends: roll", stat(r), "triple", stat(roll_triple(W)[0]), "paper", stat(W.loc[idx, PAPER].mean(1)), "fixed", stat(W.loc[idx, FIX].mean(1))); dd = r-W.loc[idx, PAPER].mean(1); print("raw diff bp", round(1e4*dd.mean(), 1), "t", round(dd.mean()/dd.std()*len(dd)**.5, 2), "first", ix[idx[0]], "last picks", pk[idx[-1]])
    d = hourly(T, {s: pk[s] for s in idx}, "roll "); d.rename("ret").rename_axis("date").to_csv(OUT/"c1_daily_roll.csv"); dp = hourly(T, {s: PAPER for s in idx}, "paper"); hourly(T, {s: FIX for s in idx}, "fixed")
    for nm, k in {"1h late": dict(delay=1), "worst price of the entry hour": dict(fill="worst"), "qv>5m": dict(minq=5e6), "qv>20m": dict(minq=2e7)}.items():
        t = entries(**k); w = weekly(t, CAND).reindex(W.index).fillna(0); print(nm, len(t), "roll", stat(roll_top3(w)[0]), "paper", stat(w.loc[idx, PAPER].mean(1)))
    U = weekly(T, range(44, 73)).reindex(ALL).fillna(0.); rng = np.random.default_rng(0); pass
    hrs = list(range(44, 73)); S = np.array([[(x := U.loc[idx, list(rng.choice(hrs, 3, False))].mean(1)).mean()/x.std()*52.18**.5, x.sum()] for _ in range(3000)])
    print("random exits 44..72: Sharpe median", round(np.median(S[:, 0]), 2), "share >= roll", round((S[:, 0] >= r.mean()/r.std()*52.18**.5).mean(), 3), "sum>=", round((S[:, 1] >= r.sum()).mean(), 3)); print("roll over all 29 hours", stat(roll_top3(U)[0]), "triple", stat(roll_triple(U)[0]))
    print("curve by exit", {e: round(1e4*U.loc[idx, e].mean()) for e in hrs})
    for warm in (3, 6, 10, 15): print("warm", warm, stat(roll_top3(W, warm)[0]))
    for k in (1, 2, 4, 5): 
        o = [W.iloc[n][(W.iloc[:n].mean()/W.iloc[:n].std()).sort_values(ascending=False).index[:k]].mean() for n in range(6, len(W))]; print("top", k, stat(o))
    p = W.loc[idx, PAPER].mean(1); f = W.loc[idx, FIX].mean(1); s = r.sort_values()
    print("without best 3 weekends", stat(r.drop(s.index[-3:])), "sum of best 3", round(100*s[-3:].sum(), 1), [str(ix[i])[:10] for i in s.index[-3:]], "t", round(r.mean()/r.std()*len(r)**.5, 2))
    q = r/r.std()-p/p.std(); print("equal swings: diff t", round(q.mean()/q.std()*len(q)**.5, 2)); q = f/f.std()-p/p.std(); print("fixed equal swings t", round(q.mean()/q.std()*len(q)**.5, 2))
    sg = rng.choice([-1, 1], (20000, len(r))); print("sign flip p", ((sg*r.to_numpy()).mean(1) >= r.mean()).mean())
    # by name, by asset, side
    R = np.mean([pnl(T, e) for e in (49, 51, 52)], 0)/100; TT = T.assign(R=R, sym=[syms[j] for j in T.j])[T.s0.isin(idx)]; m = meta().underlyingType; b = TT.groupby("sym").R.sum().sort_values()
    print("fixed: best names", (100*b.tail(8)).round(1).to_dict(), "worst", (100*b.head(5)).round(1).to_dict()); print("by type", (100*TT.groupby(TT.sym.map(m)).R.sum()).round(1).to_dict(), "side", (100*TT.groupby("side").R.sum()).round(1).to_dict())
    crypto = [k for k in ("MSTRUSDT", "MSTUUSDT", "BMNRUSDT", "COINUSDT", "CRCLUSDT", "HOODUSDT", "SBETUSDT", "MARAUSDT", "RIOTUSDT", "STRCUSDT", "CONLUSDT", "BITFUSDT", "CLSKUSDT", "IRENUSDT", "GLXYUSDT") if k in syms]
    nk = ~np.isin(np.array(syms), crypto); t = entries(names=nk); w = weekly(t, CAND).reindex(W.index).fillna(0); print("without crypto stocks", len(crypto), stat(roll_top3(w)[0]), "paper", stat(w.loc[idx, PAPER].mean(1)))
    net = TT.groupby("s0").side.sum()/100; print("net exposure mean", round(net.mean(), 2), "gross mean", round(TT.groupby("s0").size().mean()/100, 2), "max gross", TT.groupby("s0").size().max()/100, "max a name", TT.groupby(["s0", "sym"]).size().max()/100)
    lab = pd.read_csv(ROOT/"round22/wildcard/returns_weekend_snapback_paper_new_exits.csv", parse_dates=["date"]).set_index("date").ret; mine = pd.Series(r.to_numpy(), [ix[s+50].tz_localize(None).normalize() for s in r.index]); z = pd.concat([lab.reindex(mine.index), mine], axis=1, keys=["lab", "mine"]).fillna(0)
    print("lab file", stat(z.lab), "corr", round(z.corr().iloc[0, 1], 3), "lab nonzero days", int((lab != 0).sum()), "lab days not mine", [str(x)[:10] for x in lab[lab != 0].index if x not in mine.index]); print((1e4*z).round(0).astype(int).T.to_string(header=False))
