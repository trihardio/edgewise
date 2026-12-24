"""One book of small companies with good figures: R = raises guidance (first in 63 sessions, cap $30m-1bn), J = up over 6% on the earnings release, cap $40-150m, filing rank over 0.8"""
from book22 import *
import raise_book as RB
a5 = int(np.searchsorted(yr, 2016)); R1 = RB.load(); R1 = R1[R1.mc < 1e9][["j", "k", "ent", "io", "hs", "mc", "since"]].assign(kind="R")
e = pd.read_parquet(W / "k8_tab.parquet"); z = np.load(W / f"ml_{sys.argv[1]}.npz"); e["hs"] = z["hs"]; e["r"] = z["all_mix"]; J = e[(e.p0 >= 2) & (e.hs < .015) & (e["i2.02"] == 1) & (e.day0 > .06) & (e.r > .8)]
fd = pd.read_csv(RS / "round21/review_filing_drift_2/returns_fast_hedged_corrected.csv"); FH = np.nan_to_num(pd.Series(fd.ret.values, pd.to_datetime(fd.iloc[:, 0]).values.astype("datetime64[D]")).reindex(days).values)
def go(nm, u, H, n, **k):
    u = u.copy(); u["sc"] = -np.log(u.mc); r, i, t = book(u, H, n, **k); h = hedged(r, i); line(nm, r, i); line("    hedged", h); print("     trades %d win %.2f mean %.3f med %.3f | corr hedged with FD hedged %.2f" % (len(t), (t.ret > 0).mean(), t.ret.mean(), t.ret.median(), np.corrcoef(h[a5:], FH[a5:])[0, 1]), flush=True); return r, i, t
line("IWM", IWM); c = ["j", "k", "ent", "io", "hs", "mc"]
for cap in (1.5e8, 3e8):
    for H in (21, 42, 63): go(f"J <{cap/1e6:.0f}m H{H} n20", J[J.mc < cap], H, 20)
for H, n in ((21, 20), (42, 25), (63, 30), (63, 20), (42, 40)): u = pd.concat([R1[c], J[J.mc < 1.5e8][c]]).sort_values(["j", "ent"]).drop_duplicates(["j", "ent"]); go(f"R + J H{H} n{n}", u, H, n)
