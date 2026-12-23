"""Two last ideas on the finished votes: total foreign flow as a throttle (2020 on), and holding less over long exchange holidays. Plus the simple fixed forms."""
from chain2 import *; import glob
S = "17 last"; q = lambda W, **k: run([], W=W, **{**KW, **k})["2011":]
R = table(); z = R["2011":]; print("== the sixteen plain ways to join the votes (two families, no streak rule, no risk cap)"); c16 = [c for c in z if c[1] == "." and c.split("|")[2:4] == ["full", "none"]]
for c in c16: print(f"{c:36s}", st(z[c])["cagr"], st(z[c])["sh"], st(z[c])["dd"], st(z[c])["mar"], xs(z[c]))
W16 = sum(target(tuple([*c.split("|")[:4], float(c.split("|")[4])])) for c in c16) / len(c16); np.save(ME / "data/W16.npy", W16); full("average of the sixteen", q(W16)); full("  Rp 1 bn", q(W16, cap=1e9), False); full("  2x costs, same", q(W16, k=2.), False)
B = base("L.5 N.5", "sized", "full"); 
for x in (1., 1.25, 1.5): full(f"half L, half N, sized, x{x}", q(g(B, x)), False)
print("== foreign flow throttle, 2020-07 on"); ROOT = ME.parents[3]
f = pd.concat([pd.read_parquet(p, columns=["date", "close", "fbuy", "fsell"]) for p in sorted(glob.glob(str(ROOT / "scripts/research/round18/idx_new/cache/ss_2*.parquet")))] + [pd.read_parquet(ROOT / "data/cache/brief/idx_official.parquet", columns=["date", "close", "fbuy", "fsell"])]); f["date"] = pd.to_datetime(f.date).astype("datetime64[ns]"); f["n"] = (f.fbuy - f.fsell) * f.close; fl = f.groupby("date").n.sum().reindex(IDX.astype("datetime64[ns]")).fillna(0); fl.index = IDX
for n in (10, 20, 60):
    s = fl.rolling(n).sum(); lo = (s < s.rolling(250, min_periods=60).median()).to_numpy() & (IDX >= "2020-05-01")
    for y in (.5, 0.): show(f"flow {n}d under its yearly median: x{y}", q(W16 * np.where(lo, y, 1.)[:, None].astype("float32"))["2020-07":])
    show(f"  REVERSED {n}d: x.5 when over", q(W16 * np.where(~lo & (IDX >= "2020-05-01"), .5, 1.)[:, None].astype("float32"))["2020-07":], False)
show("no throttle", q(W16)["2020-07":])
print("== long closures"); r = q(W16); d = pd.Series(IDX, IDX).diff().dt.days.reindex(r.index)
for a, b in ((1, 1), (3, 3), (4, 4), (5, 20)): x = r[(d >= a) & (d <= b)]; print(f"first session after {a}-{b} days shut: n {len(x)}, mean {100 * x.mean():+.2f}%, worst {100 * x.min():.1f}%, 5th percentile {100 * x.quantile(.05):.1f}%")
nx = pd.Series(IDX, IDX).diff().dt.days.shift(-1).fillna(1).to_numpy(); show("half before a closure of 5 days or more", q(W16 * np.where(nx >= 5, .5, 1.)[:, None].astype("float32")), False)
