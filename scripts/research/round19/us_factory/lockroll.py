"""Lock-up Fade rolling proof: each January the best five of 90 versions on earlier years (Sharpe) trade the next year. 25% a trade, at most four at once (gross short 1x at most)."""
from lockbook import *
V = list(itertools.product((10, 15, 20), (-1, 0, 3), ("big", "win", "either", "both", "all"), (2e6, 1e7))); TR = [trades(*v) for v in V]; d = pd.DatetimeIndex(days[a0:]); ys = d.year.values
def grid(**k): return np.array([book(t, w=.25, slots=4, **k).values for t in TR]).T
def chain(M, y0=2014, top=5, pick=None):
    out = []; P_ = {}
    for Y in range(y0, 2027):
        p = (pick if pick is not None else M)[ys < Y]; q = np.argsort(-(p.mean(0) / (p.std(0) + 1e-9)))[:top]; P_[Y] = q; out.append(pd.Series(M[ys == Y][:, q].mean(1), d[ys == Y]))
    return pd.concat(out), P_
if __name__ == "__main__":
    B = grid(); s, q = chain(B); print("ROLL", stats(s), by_year(s)); print({y: [V[i] for i in v[:3]] for y, v in q.items() if y in (2014, 2018, 2022, 2026)}); s.rename("ret").rename_axis("date").round(6).to_csv(D / "lock_roll.csv"); np.save(D / "lock_B.npy", B)
    for nm, k in {"2x cost": dict(mult=2), "borrow 50%": dict(borrow=.5), "borrow 100%": dict(borrow=1.0), "no hedge": dict(hedge=False), "4x cost": dict(mult=4)}.items(): x, _ = chain(grid(**k), pick=B); print(nm, stats(x))
    by = by_year(s); b = max(by, key=by.get); print("without best year", b, stats(s[s.index.year != b])); print("top 1/10/20", [stats(chain(B, top=t)[0]) for t in (1, 10, 20)]); print("start 2016", stats(chain(B, 2016)[0]))
    LT = [trades(v[0] - 1, *v[1:]) for v in V]; print("one session late", stats(chain(np.array([book(t, w=.25, slots=4).values for t in LT]).T, pick=B)[0])); z_ = s[~s.index.year.isin([2020, 2021])]; print("without 2020 and 2021", stats(z_)); sp = pd.Series(etf("SPY")[a0:], d)["2014":]; print("SPY at the same vol", stats(sp * s.std() / sp.std()), "vol", round(s.std() * 252 ** .5, 3)); g_ = pd.Series(np.mean([book(t, w=.25, slots=4, detail=True)[2] for t in TR], 0), d); print("mean gross short, all versions", round(g_["2014":].mean(), 3), "own version count of trades 2014 on", int(np.mean([(yr[t.ent] >= 2014).sum() for t in TR])))
    # luck: same names, same rules, but short the same number of sessions at another time of their first year (day 180 moved)
    C0 = C.e.copy()
    import lockbook as lb
    for sh in (-60, -45, 30, 50, 70):
        lb.C = C.assign(e=C0 + sh); lb.C = lb.C[(lb.C["last"] > lb.C.e - 21)]; r = [trades(*v) for v in V]; M = np.array([book(t, w=.25, slots=4).values for t in r]).T; x, _ = chain(M); f = book(trades(15, 0, "both", 2e6), detail=True)[1]; w_ = book(trades(15, 0, "win", 2e6), detail=True)[1]; print("fake expiry", sh, stats(x), "both: tr %", round(100 * f.ret.mean(), 2), len(f), "win:", round(100 * w_.ret.mean(), 2), len(w_), flush=True)
    lb.C = C; s, tr, G = book(trades(15, 0, "both", 2e6), detail=True); nm = duckdb.sql(f"select cik,arg_max(tk,b) tk from '{D}/tk.parquet' group by 1").df().set_index("cik").tk; tr["tk"] = [nm.get(ciks[j]) for j in tr.j]; tr["y"] = yr[tr.ent]; print(tr.groupby("y").ret.agg(["size", "mean"]).round(3).T.to_string()); print([(str(days[r.ent]), r.tk, round(r.ret, 2)) for r in tr.sort_values("ret").itertuples()][:7], [(str(days[r.ent]), r.tk, round(r.ret, 2)) for r in tr.sort_values("ret").itertuples()][-7:])
