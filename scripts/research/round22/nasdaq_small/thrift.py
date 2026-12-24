"""Overlooked by design: savings banks that sell themselves to their depositors (SIC 6035/6036/6712, first price in the panel after an S-1 and a 424B3), bought 21 sessions after the first price; against IWM and against all small banks"""
from book22 import *
c = duckdb.connect(); c.execute("set memory_limit='700MB'; set threads=2")
b = c.execute(f"select cik, any_value(sic) sic, min(case when form in ('S-1','S-1/A') then fd end) s1, min(case when form in ('424B3','424B1') then fd end) pro, min(case when form in ('8-A12G','8-A12B') then fd end) a8, min(fd) f0 from '{F19}/idx.parquet' where sic in ('6035','6036','6022','6021','6712') group by 1").df()
b["j"] = b.cik.map(JX); b = b.dropna(subset=["j"]); b["j"] = b.j.astype(int); first = {}
for j in b.j: x = np.flatnonzero(np.isfinite(np.array(P[:, j]))); first[j] = x[0] if len(x) else -1
b["k0"] = b.j.map(first); b = b[b.k0 > 20]; b["d0"] = days[b.k0.values]; b["p0"] = [float(P[k, j]) for k, j in zip(b.k0, b.j)]
q = b[b.sic.isin(["6035", "6036"]) & b.s1.notna()]; q = q[(pd.to_datetime(q.d0) - pd.to_datetime(q.s1)).dt.days.between(20, 500)]
print("banks with a first price after 2010", len(b), "conversions", len(q), "near 10 dollars", ((q.p0 > 8.5) & (q.p0 < 16)).sum()); q = q[(q.p0 > 8.5) & (q.p0 < 16)]; print(q.groupby(yr[q.k0]).size().to_dict())
CI_ = np.r_[0, np.cumsum(np.log1p(IWM))]; o = []
for r in q.itertuples():
    c_ = np.array(CL[:, r.j], "f8"); s = r.k0 + 22; L_ = LAST[r.j]
    d = {"j": r.j, "k": s, "end": END[r.j], "dead": L_ < T - 5, "life": L_ - r.k0, "first21": c_[min(s, T)] - c_[r.k0 + 1]}
    for h in (63, 126, 252, 504, 756): x = min(s + h, L_ + 1, T); d[f"x{h}"] = np.expm1(c_[x] - c_[s]) - np.expm1(CI_[x] - CI_[s]) if s + h <= T else np.nan; d[f"r{h}"] = np.expm1(c_[x] - c_[s]) if s + h <= T else np.nan
    o.append(d)
o = pd.DataFrame(o); o["y"] = yr[o.k]; print("dead", o.dead.sum(), "unexplained", ((o.end == 2) & o.dead).sum())
for h in (63, 126, 252, 504, 756): u = o[f"x{h}"].dropna(); print(h, len(u), "minus IWM %.1f med %.1f | abs %.1f med %.1f win %.0f" % (100 * u.mean(), 100 * u.median(), 100 * o[f"r{h}"].mean(), 100 * o[f"r{h}"].median(), 100 * (o[f"r{h}"].dropna() > 0).mean()))
o.to_parquet(W / "thrift.parquet")
def basket(o, a=0, z=756, wk=0):
    """equal weight daily of all names between a and z sessions after the start"""
    num = np.zeros(T); den = np.zeros(T)
    for r in o.itertuples(): s = r.k + a; x = min(r.k + z, LAST[r.j] + 1, T); num[s:x] += rcol(r.j)[s:x]; den[s:x] += 1
    return np.where(den >= 5, num / np.maximum(den, 1), TB), den
for a, z in ((0, 252), (0, 504), (0, 756), (252, 756), (504, 1008)): r, den = basket(o, a, z); line(f"basket {a}-{z}", r); print("   names", den[yr >= 2016].mean().round(0), "corr IWM", np.corrcoef(r[yr >= 2016], IWM[yr >= 2016])[0, 1].round(2))
line("IWM", IWM)
