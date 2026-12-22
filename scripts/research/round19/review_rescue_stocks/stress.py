import sys; from book import *
key = lambda c: (c.split("|")[0], *map(int, c.split("|")[1:]))
def fixed(D, F, picks, **kw):
    """same January picks, other conditions"""
    days = pd.DatetimeIndex(D["days"]); t1 = days.searchsorted(pd.Timestamp("2003-01-01")); use = {v for p in picks.values() for v in p}
    R = {v: pd.Series(run(D, F, key(v), t1, **kw)[0], days).pct_change().fillna(0) for v in use}
    return pd.concat([(lambda w: w / w.shift(1).fillna(1) - 1)((1 + pd.DataFrame({v: R[v][days.year == y] for v in p})).cumprod().mean(axis=1)) for y, p in picks.items()])
if __name__ == "__main__":
    s = sys.argv[1]; D = load(s); F = features(D); R = pd.read_parquet(ME / f"data/grid_{s}.parquet"); x, P = chain(R); stats(x, s + " base")
    lab = pd.read_csv(ME.parent / "rescue_stocks/returns_idx_trend_state_book.csv", index_col=0, parse_dates=True).ret; stats(lab, "lab file")
    j = pd.concat([x, lab], axis=1).dropna(); print("daily corr with lab", round(j.corr().iloc[0, 1], 3), "monthly", round(((1 + j).groupby(j.index.to_period("M")).prod() - 1).corr().iloc[0, 1], 3))
    if s == "yh":
        import json; LP = json.load(open(ME.parent / "rescue_stocks/data/state_picks.json")); xi = {"t60tr3": 0, "t126ma100": 1, "t250ma200": 2, "t250ma100": 3}; rk = {"resmom": "mom", "lowvol": "calm", "reslow": "sum"}
        LP = {int(y): ["|".join(map(str, (rk[a[2]], a[1], int(float(a[4]) > 0), int(a[3] == "bull"), xi[a[0]]))) for a in (v.split("|") for v in p)] for y, p in LP.items()}
        y2 = fixed(D, F, LP); stats(y2, "my sim, lab's January picks"); print("versions shared a year", np.mean([len(set(LP[y]) & set(P[y])) for y in P]))
        D2 = dict(D); D2["tr"] = D["listed"]; stats(fixed(D2, F, P), "fills on zero-volume days allowed")
        del D2
    stats(fixed(D, F, P, cm=2.), "costs x2"); stats(fixed(D, F, P, delay=1), "one session late")
    for e, nm in ((1e9, "Rp 1 bn start"),): stats(fixed(D, F, P, eq0=e, pc=.05, impact=.1), nm + ", 5% of a day, 10% x sqrt(share)")
    stats(fixed(D, F, P, dead=0.), "delisted paid in full")
    a = []
    for k in range(10):
        rs = np.where(F["cand"], np.random.default_rng(k).random(F["cand"].shape, np.float32), np.nan).astype(np.float32); a.append(fixed(D, F, P, score=rs)); 
        if k == 0: stats(a[0], "random order, same state")
    cg = [((1 + z).prod() ** (252 / len(z)) - 1) * 100 for z in a]; print("random picks in same state CAGR", np.percentile(cg, [0, 50, 100]).round(1), "Sharpe", np.median([sharpe(z) for z in a]).round(2))
    x.rename("ret").rename_axis("date").to_csv(ME / f"returns_trend_{s}.csv"); del F
    F = features(D, floor=5e9); stats(fixed(D, F, P), "Rp 5 bn floor"); del F
