"""Use links for risk: at most n holdings from one industry, one business group, or one learned herd, in the strong-stock book."""
from ln import *
import inspect, bk
exec(compile((ME / "i1_filter.py").read_text().split("new, out =")[0].split("from msci_book import events\n")[1], "i1", "exec"))
sub = np.load(D / "sub.npy"); gz = np.load(D / "gmask.npz", allow_pickle=True); grp = np.array(["?" + str(i) for i in range(N)], dtype=object)
for k in gz["names"]: grp[gz[k][-1]] = k
src = inspect.getsource(bk.sim); import re; print([l.strip()[:200] for l in src.split("\n") if "secmax" in l][1:])
t = np.load(D / "twin.npz"); 
def show(nm, P_, **k):
    q = []
    for n in (5, 10, 15): r = sim(P_, S0, a, T - 1, N=n, exit=ex, gate=g, **k); q.append((*met(r), met(r.iloc[int(idx.searchsorted(pd.Timestamp("2019-01-02"))) - a:])[1]))
    print(f"{nm:<24}", " | ".join(f"N{n} {x[0]:.1f}%/y S{x[1]:.2f} dd{x[2]:.0f} (S 19-26 {x[3]:.2f})" for n, x in zip((5, 10, 15), q)), flush=True)
show("no limit", p)
for nm, lab in (("sector", p["sec"]), ("sub-industry", np.where(sub == "?", ["?" + str(i) for i in range(N)], sub)), ("business group", grp.astype(str))):
    for m in (1, 2, 3): show(f"max {m} a {nm}", dict(p, sec=np.asarray(lab)), secmax=m)
log("i2_spread", 9, "links as a spread rule in the strong-stock book")
