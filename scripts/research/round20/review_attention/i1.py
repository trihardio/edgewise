"""IDX part from the claim text: prep once, 640 versions, yearly best five."""
import ctypes, sys, itertools
from rv import *
Z = np.load(RS / "round19/review_idx52w/data/panel.npz", allow_pickle=True); days = pd.DatetimeIndex(Z["days"]); names = Z["names"]
a = days.searchsorted(pd.Timestamp("2006-06-01")); n0 = days.searchsorted(pd.Timestamp("2020-01-02"))
al = (Z["val"][a:] > 0).any(0); J = np.flatnonzero(al); g = lambda k: Z[k][a:][:, J]
O, H, L, C, val, tr = g("O"), g("H"), g("L"), g("C"), g("val"), g("traded"); adj = g("adj"); fac = adj.copy(); cr = Z["craw"][a:][:, J]; m0 = n0 - a
with np.errstate(all="ignore"): fac[:m0] = np.where(cr[:m0] > 0, C[:m0] / cr[:m0], adj[:m0])
D, N = days[a:], pd.Index(names[J]); F = lambda x: pd.DataFrame(x, D, N); c = F(C); print(c.shape, D[0].date(), D[-1].date())
mv = F(val).rolling(20).median(); r = c.pct_change(fill_method=None); sd = r.rolling(60, min_periods=40).std().shift(1)
ma = {k: c.rolling(k).mean() for k in (20, 50)}; hi = {k: (c >= c.rolling(k).max() * .99999) & F(tr) for k in (50, 250)}; jump = (r > 2.5 * sd) & F(tr) & (sd > 0)
trig = {"h250": hi[250], "h50": hi[50], "jump": jump, "h50|jump": hi[50] | jump}
liq = mv >= 2e9; br = (c > ma[50]).where(liq).mean(axis=1) > .5
lib = ctypes.CDLL(str(ME / "idx.so")); P = lambda x, t=ctypes.c_float: x.ctypes.data_as(ctypes.POINTER(t))
cont = lambda x, t="f4": np.ascontiguousarray(np.asarray(x), t)
O, H, L, C, fac = (cont(x) for x in (O, H, L, C, fac)); tr = cont(tr, "u1"); MA = {k: cont(ma[k]) for k in ma}


def run(S, ex, slots, k=1.0, cash=1e8, trades=False):
    T, n = O.shape; ret = np.zeros(T); nt = ctypes.c_int(); mt = 20000; tret = np.zeros(mt); tc = np.zeros(mt * 3, "i4"); S = cont(S)
    m = P(MA[int(ex[2:])]) if ex.startswith("ma") else None
    lib.sim(T, n, P(O), P(H), P(L), P(C), P(fac), P(tr, ctypes.c_ubyte), P(S), m, int(ex[1:]) if ex[0] == "h" else 0, slots, ctypes.c_double(k), ctypes.c_double(cash), P(ret, ctypes.c_double), ctypes.byref(nt), P(tret, ctypes.c_double), P(tc, ctypes.c_int), mt)
    x = pd.Series(ret, D); return (x, tret[:nt.value], tc[:nt.value * 3].reshape(-1, 3)) if trades else x


def att(old=False):
    fs = [AT / f"wiki_idx_{l}{'_old' if old else ''}.parquet" for l in ("id", "en")]; v = views(fs); M = measures(v)
    return {k: x.reindex(D).reindex(columns=N) for k, x in M.items()}


def grid(R, k=1.0, rnd=None, only=None):
    out = {}
    for tn, t in trig.items():
        for an, A in R.items():
            for th in (.6, .8):
                S0 = A.where(t & (A > th)).fillna(0) if rnd is None else rnd.where(t & (A > th)).fillna(0)
                for b in (0, 1):
                    S = S0.mul(br.astype(float), axis=0) if b else S0; S = cont(S)
                    for ex in ("h5", "h10", "h21", "ma20", "ma50"):
                        for s in (5, 10):
                            key = f"{tn} {an} {th} b{b} {ex} s{s}"
                            if only is None or key in only: out[key] = run(S, ex, s, k)
    return pd.DataFrame(out)


if __name__ == "__main__":
    import time; t0 = time.time(); M = att(); ok = M["yoy28"].notna() & M["a3"].notna() & M["a28"].notna(); R = ranked(M, liq & ok); print("names a day", ((liq & ok).sum(axis=1)).groupby(D.year).median().to_dict(), "breadth on", round(br.mean(), 2))
    G = grid(R)["2016-07":]; G.to_parquet(ME / "data/idx_grid.parquet"); print(G.shape, round(time.time() - t0), "s"); s = G.apply(lambda x: st(x)["sr"]); print("family sharpe", s.describe().round(2).to_dict()); print(s.groupby(s.index.str.split().str[1]).mean().round(2).to_dict())
    Mo = att(True); oko = Mo["yoy28"].notna() & Mo["a3"].notna(); Ro = ranked(Mo, liq & oko); print("old names", ((liq & oko).sum(axis=1)).groupby(D.year).median().loc[2008:2013].to_dict())
    Go = grid(Ro)["2008-12":"2013-08"]; Go.to_parquet(ME / "data/idx_grid_old.parquet"); print("old family", Go.apply(lambda x: st(x)["sr"]).describe().round(2).to_dict())
    for nm, pre in (("own chain", None), ("with 2008-13", Go)):
        x, pk = chain(G, 2017 if pre is not None else 2018, pre=pre); line("IDX " + nm, x); line("  from 2019", x["2019":]); x.to_csv(ME / f"data/idx_chain_{'pre' if pre is not None else 'own'}.csv")
    print(pk[2024], pk[2026]); line("all versions", G.mean(axis=1)["2017":])
