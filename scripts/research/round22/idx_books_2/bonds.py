"""Does a coming bond maturity hurt the stock? Fresh years: contract dates from the KSEI month-end files, 2011 on (the lead came from notices of 2023-07 on). Flagged stocks against (a) all tradable stocks, (b) other companies with bonds and none due, both with the same one-year strength group."""
from eng import *
s = D("new"); pool = np.array(s.g("pool")); smp = np.array(s.a["smp"]); pos = {n: j for j, n in enumerate(s.names)}; T, N = s.T, s.N
O = np.asarray(s.a["O"], "float64"); O = pd.DataFrame(np.where(s.a["tr"] & (O > 0), O, np.nan)).ffill().to_numpy(); r = np.zeros_like(O); r[:-1] = np.clip(O[1:] / O[:-1] - 1, -.5, .6); r = np.nan_to_num(r)          # r[t]: open t to open t+1
g = pd.read_parquet(ME / "data/debt_papers.parquet"); sh = pd.read_parquet(ME / "data/ksei_sh.parquet"); sh = sh.drop_duplicates(["Code", "asof"]).pivot(index="asof", columns="Code", values="num")
Rq = np.asarray(s.g("R")); has = np.zeros((T, N), bool); amt = np.zeros((T, N))
def d(x): return int(s.days.searchsorted(pd.Timestamp(x)))
for q in g.itertuples():
    j = pos[q.code]; z = d(q.gone) if pd.notna(q.gone) else T; has[d(q.first):z, j] = True
term = np.array([1.02, 2, 3, 4, 5, 6, 7, 10]); g["contract"] = [pd.notna(x) and abs(term - x).min() < .12 or (pd.notna(x) and f <= pd.Timestamp("2010-10-31")) for x, f in zip(g.life, g["first"])]
def due(win, contract=True, big=0.):
    """flag from win sessions before the month in which the paper falls due until its last month-end in the file"""
    m = np.zeros((T, N), bool)
    for q in g[g.gone.notna() & (g.contract | (not contract))].itertuples():
        e = d(q.last) + 1; j = pos[q.code]
        if big:
            k = min(max(sh.index.searchsorted(q.last, side="right") - 1, 0), len(sh) - 1); cap = sh.iloc[k].get(q.code, np.nan) * Rq[min(e, T - 1), j]
            if not q.num / cap > big: continue
        m[max(e - win, 0):min(e + 10, T), j] = True                                    # the paper is repaid within about a month of its last month-end
    return m
if __name__ == "__main__":
    P5 = np.zeros_like(r); per = {"2011-16": ("2011", "2016"), "2017-23H1": ("2017", "2023-06"), "2023H2-26": ("2023-07", "2026-12-14")}; grp = np.where(smp > .85, 2, np.where(smp > .5, 1, 0))
    print("company-days with debt in the pool", int((has & pool)[d('2011-01-01'):].sum()), "companies", int((has & pool).any(0).sum()))
    for nm, m in ({f"due in {w}": due(w) for w in (20, 40, 60, 120)} | {f"due in {w}, over {b:.0%} of value": due(w, big=b) for w in (20, 60) for b in (.02, .05, .15)}).items():
        o = []
        for ref, base in (("market", pool), ("bond issuers", pool & has & ~m)):
            for gname, ok in (("all", pool), ("strong", pool & (grp == 2))):
                f = m & ok; c = base & ~m & ok; num = np.where(f, r[np.minimum(np.arange(T) + 1, T - 1)], 0).sum(1); nf, nc = f.sum(1), c.sum(1); den = np.where(c, r[np.minimum(np.arange(T) + 1, T - 1)], 0).sum(1); x = np.where((nf > 0) & (nc > 2), num / np.maximum(nf, 1) - den / np.maximum(nc, 1), np.nan); x = pd.Series(x, s.days)
                o.append(f"{ref[:4]}/{gname}: " + " ".join(f"{100 * 243 * x[a:b].mean():+.0f}%({x[a:b].mean() / x[a:b].std() * x[a:b].count() ** .5:+.1f})" for a, b in per.values()))
        print(f"{nm:30s} names a day {(m & pool)[d('2011-01-01'):].sum(1).mean():.1f} | yearly excess (t) in {', '.join(per)} | " + " | ".join(o), flush=True)
