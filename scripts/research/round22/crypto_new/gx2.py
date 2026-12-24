"""Fresh proof without picking by the future: every Gate perp on the days it was NOT in the universe the Gate Crowd Book was built on (Binance top 100 or 200 of that day), Gate's own prices. And the original coins on Gate's prices, as a check of the engine."""
import gx1
from gx1 import *
class GA(GP):
    def __init__(s, **k):
        import shutil, os; O = D / "gx_all"; O.mkdir(exist_ok=True)
        for f in [*(D / "gx_crypto").glob("*.parquet"), *(D / "gate_all").glob("*.parquet")]:
            q = O / f.name
            if q.exists() or q.is_symlink(): continue
            if f.parent.name == "gate_all": x = pd.read_parquet(f); x = x.set_index("t") if "t" in x else x; x.to_parquet(q)
            else: q.symlink_to(os.path.relpath(f, O))
        super().__init__("all", **k)
def bad(c): return c in STK or (c[-1] == "X" and c[:-1] in STK) or (c[:1] == "A" and c[1:] in STK and len(c) > 4)
def prep():
    P = GA(); B = Pan("2023-08-01"); a = B.idx.get_indexer(P.idx); j = {c: i for i, c in enumerate(P.cols)}; M = {}
    for n in (50, 100, 200):
        u = B.uni(n); m = np.zeros(P.o.shape, bool)
        for i, c in enumerate(B.coin):
            if c in j: m[a >= 0, j[c]] |= u[a[a >= 0], i]
        M[n] = m
    on = np.zeros(P.o.shape, bool); first = np.full(len(P.cols), np.nan)
    for i, c in enumerate(B.coin):
        if c in j: on[a >= 0, j[c]] |= ~np.isnan(B.o[a[a >= 0], i])
    ok = np.array([not bad(c) for c in P.cols]); return P, M, on, ok
if __name__ == "__main__":
    P, M, on, ok = prep(); a = "2023-11-01"; print(len(P.cols), "perps", P.idx[0].date(), P.idx[-1].date(), "ended", int((P.last < P.idx[-5]).sum())); rows = []
    # drop days with an impossible price step that comes straight back (a broken mark price)
    r = np.nan_to_num(P.ret); bk = (np.abs(r) > .5) & (np.abs((1 + r) * (1 + np.vstack([r[1:], np.zeros((1, r.shape[1]))])) - 1) < .1); print("spike and back", int(bk.sum()), [(P.cols[i], str(P.idx[t].date()), round(r[t, i], 2)) for t, i in np.argwhere(bk)[:8]])
    base_ = P.uni(2000, 0) & ok; e = lambda q: P.uni(2000, q) & ok
    US = {"original: Binance top 100": (M[100] & base_, .0012), "Gate 1m+, not in Binance top 100": (e(1e6) & ~M[100], .0025), "Gate 300k+, not in top 100": (e(3e5) & ~M[100], .0025), "Gate 300k+, not in top 200": (e(3e5) & ~M[200], .003), "Gate 300k+, not on Binance that day": (e(3e5) & ~on, .0035), "Gate 100k+, not on Binance that day": (e(1e5) & ~on, .0035)}
    for un, (u, side) in US.items():
        P.side = np.full(len(P.cols), side); X, good = facts(P, u); has = u & good; print(un, "| side", side, "| coins a day", {int(y): round(float(has[P.idx.year == y].sum(1).mean())) for y in sorted(set(P.idx.year))}, "| the basket itself % a year", {int(y): round(100 * float((np.where(u, P.net, 0).sum(1) / np.maximum(u.sum(1), 1))[P.idx.year == y].sum())) for y in sorted(set(P.idx.year))})
        for ks in (["forced"], ["per_head"], ["oi_vol"], ["fade_crowd"], list(X)):
            F = np.where(has, sum(X[k] for k in ks), np.nan); nm = "ALL FOUR" if len(ks) == 4 else ks[0]; y = line(P, sleeves(F, has, 14), f"   {nm}", a); s = st(y); rows.append(["gate_fresh_coins", f"{nm}|{un}|14", round(s["cagr"], 1), round(s["sh"], 2), round(s["dd"], 1), "", ""])
    log(rows)
