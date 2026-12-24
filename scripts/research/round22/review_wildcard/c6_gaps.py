"""Explain the gaps: the lab's conventions inside my own simulators, one at a time; then save the rebuilt daily returns."""
import sys
import c1_snapback as A, c2_late as B
from panel import *
stat, ix = A.stat, A.ix; bp = lambda s: (1e4*s).round(0).astype(int).tolist()
LAB = lambda n: pd.read_csv(ROOT/f"round22/wildcard/returns_{n}.csv", parse_dates=["date"]).set_index("date").ret
# claim 1: fill one hour after the reading (lab), 14-day instead of 4-day volume (lab)
def c1(vol14, delay, days=()):
    Q0 = A.Q
    if vol14: A.Q = pd.DataFrame(np.nan_to_num(Q0)).rolling(336, min_periods=72).mean().to_numpy()   # entries() sums 96 bars and divides by 4: mean x 24
    T = A.entries(delay=delay) if not vol14 else ent14(delay); A.Q = Q0
    ALL = [s for s in A.sat if ix[s] >= pd.Timestamp("2026-02-14", tz="UTC") and s+43 < len(ix)]; W = A.weekly(T[T.s0.isin(ALL)], A.CAND).reindex(ALL).fillna(0.); r, pk = A.roll_top3(W); return T, W, r, pk
def ent14(delay):
    v = pd.DataFrame(np.nan_to_num(A.Q)).rolling(336, min_periods=72).mean().to_numpy()*24; out = []
    for s0 in A.sat:
        if s0+43 >= len(ix): continue
        S = A.sat; A.sat = [s0]; q = A.Q; A.Q = np.where(np.isfinite(A.O), 1., np.nan); out.append(A.entries(delay=delay, minq=0, names=v[s0] > 5e5)); A.sat, A.Q = S, q
    return pd.concat([x for x in out if len(x)], ignore_index=True)   # empty frames turn the columns into objects
# claim 2: the lab's Bitcoin filter = beta of 21:00-to-21:00 log changes over 60 days (13 or more), against the move less the median
def beta21(ir, **k):
    k = [i for i in range(ir % 24, ir+1, 24) if i > ir-60*24-24]; lb = np.diff(np.log(B.BO[k])); lo = np.diff(np.log(B.O[k]), axis=0); out = np.zeros(B.O.shape[1])
    for j in range(B.O.shape[1]):
        f = np.isfinite(lb) & np.isfinite(lo[:, j])
        if f.sum() > 12: out[j] = ((lo[f, j]-lo[f, j].mean())*(lb[f]-lb[f].mean())).mean()/lb[f].var(ddof=1)
    return out
if __name__ == "__main__":
    lab = LAB("weekend_snapback_paper_new_exits")
    for v, d in ((0, 0), (0, 1), (1, 1)):
        T, W, r, pk = c1(v, d); mine = pd.Series(r.to_numpy(), [ix[s+50].tz_localize(None).normalize() for s in r.index]); z = pd.concat([lab.reindex(mine.index), mine], axis=1).fillna(0)
        print(f"claim 1: 14-day volume {v}, fill {d}h later | roll", stat(r), "| corr with lab", round(z.corr().iloc[0, 1], 4), "biggest gap bp", round(1e4*(z.iloc[:, 0]-z.iloc[:, 1]).abs().max()), "| paper", stat(W.loc[r.index, [47, 57, 62]].mean(1)))
        p = W.loc[r.index, [47, 57, 62]].mean(1); q = r/r.std()-p/p.std(); print("    equal swings t", round(q.mean()/q.std()*len(q)**.5, 2))
    B.beta = beta21; lab = LAB("weekend_snapback_2"); src = open(Path(__file__).parent/"c2_late.py").read()
    for nm, vs in (("raw move below the line", False), ("move less the median below the line (lab)", True)):
        if vs: src = src.replace("(BO[i]/BO[ir]-1)/mo > .2", "(BO[i]/BO[ir]-1)/z > .2"); exec(compile(src[src.index("def run("):src.index("GRID =")], "run", "exec"), B.__dict__)
        B.run.__defaults__[-1].clear(); G = B.grid(); R, pk = B.roll(G); s, t = B.run(); z = pd.concat([lab.reindex(R.index), R], axis=1).fillna(0)
        print(f"claim 2, daily beta, {nm} | roll", stat(R), "| corr", round(z.corr().iloc[0, 1], 4), "biggest gap bp", round(1e4*(z.iloc[:, 0]-z.iloc[:, 1]).abs().max()), "| simple", stat(s.reindex(R.index)), len(t[t.brk.isin(R.index)]))
    for c in (.0025, .003, .004): print("  cost a side", c, stat(B.roll(B.grid(cost=c))[0]))
    for k in (dict(minv=5e6), dict(minv=2e7), dict(delay=2), dict(fill="worst")): print("  ", k, "roll", stat(B.roll(B.grid(**k))[0]), "| simple", stat(B.run(**k)[0].reindex(R.index).fillna(0)))
    G.to_pickle(OUT/"c6_grid.pkl"); t.to_parquet(OUT/"c6_trades.parquet"); days = pd.date_range("2026-03-30", "2026-12-21"); R.reindex(days).fillna(0).rename("ret").rename_axis("date").to_csv(Path(__file__).parent/"returns_weekend_snapback_2_rebuilt.csv")
    T, W, r, pk = c1(0, 0); pd.Series(r.to_numpy(), [ix[s+50].tz_localize(None).normalize() for s in r.index]).reindex(days).fillna(0).rename("ret").rename_axis("date").to_csv(Path(__file__).parent/"returns_weekend_snapback_new_exits_rebuilt.csv")
