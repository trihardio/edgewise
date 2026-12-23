"""US part from the claim text: 288 versions (four measures), yearly best five. Close-of-day list, next open, daily parts."""
import sys, time
from rv import *
U = RS / "round19/us_factory/data"; z = np.load(U / "meta.npz", allow_pickle=True); days = pd.DatetimeIndex(z["days"].astype("datetime64[ns]")); a = days.searchsorted(pd.Timestamp("2014-06-01"))
m = pd.read_csv(AT / "map_us.csv"); J = np.sort(m.j.unique()); D = days[a:]; ld = lambda k: np.array(np.load(U / f"{k}.npy", mmap_mode="r")[a:, J], dtype="f4"); END, LAST = z["END"][J], z["LAST"][J] - a
R, Of, DV, MC, P = ld("R"), ld("O"), ld("DV20"), ld("MC"), ld("P"); T, N = R.shape; q = np.flatnonzero((END == 2) & (LAST < T - 1) & (LAST >= 0)); R[LAST[q] + 1, q] = -.5; R = np.nan_to_num(R)
Of = np.where((Of > .2) & (Of < 5), Of, 1); px = np.cumprod(1 + R.astype("f8"), 0); op = px * Of; oo = np.zeros((T, N), "f4"); oo[:-1] = op[1:] / op[:-1] - 1      # open t to open t+1
alive = np.arange(T)[:, None] <= LAST[None]; Pf = pd.DataFrame(P).ffill(limit=5).to_numpy(); uni = alive & (MC > 1e9) & (Pf > 5) & (np.nan_to_num(DV, nan=0) > 5e6)
lp = np.log(px); sh = lambda x, n: np.vstack([np.full((n, N), np.nan), x[:-n]]); ret1 = pd.DataFrame(R); vol = ret1.rolling(126).std().to_numpy()
MOM = {"r126": lp - sh(lp, 126), "r252_21": sh(lp, 21) - sh(lp, 252), "hi52": lp - pd.DataFrame(lp).rolling(252).max().to_numpy()}; MOM["rv"] = MOM["r126"] / vol; MOM = {k: x.astype("f4") for k, x in MOM.items()}
fs = sorted((AT / "wiki_us").glob("*.parquet")) + sorted((AT / "wiki_us_top").glob("*.parquet")); pos = {int(j): i for i, j in enumerate(J)}


def usviews():
    cal = pd.date_range("2015-05-02", D[-1] + pd.Timedelta(days=1)); V = np.full((len(cal), N), np.nan, "f4"); got = set()
    for f in fs:
        x = pd.read_parquet(f, columns=["d", "h", "id"]); dd = (pd.to_datetime(x.d) - cal[0]).dt.days.values; k = x.id.astype(float).astype(int).map(pos).values; ok = (dd >= 0) & (dd < len(cal)) & ~np.isnan(k); got |= set(k[ok]); V[dd[ok], k[ok].astype(int)] = x.h.values[ok]
    print("issuers", N, "with views", len(got)); v = pd.DataFrame(V, cal); return v.fillna(0).where(v.notna().cumsum() > 0)


def book(sel, H, k=1.0):
    T_ = sel / np.maximum(sel.sum(1), 1)[:, None]; W = np.zeros_like(T_, dtype="f4"); c = np.cumsum(T_, 0, dtype="f8"); W[:] = c; W[H:] -= c[:-H].astype("f4"); W /= H; W = np.vstack([np.zeros((1, N), "f4"), W[:-1]])  # held from the open of the next day
    g = (W * oo).sum(1); pv = np.vstack([np.zeros((1, N), "f4"), W[:-1] * (1 + oo[:-1])]) / np.r_[1, 1 + g[:-1]][:, None]; return pd.Series(g - 5e-4 * k * np.abs(W - pv).sum(1), D)


def rk(x, u): return pd.DataFrame(np.where(u, x, np.nan)).rank(axis=1, pct=True).to_numpy("f4")


def feats():
    v = usviews(); return {k: x.reindex(D).to_numpy("f4") for k, x in measures(v).items()}


def grid(A, ok, k=1.0, wid=(.05, .1, .2), base=False):
    out = {}; u = uni & ok
    for mn, mo in MOM.items():
        r = rk(mo, u & np.isfinite(mo))
        for w in wid:
            win = r > 1 - w
            if base:
                for H in (5, 21, 63): out[f"{mn} {w} none 1 H{H}"] = book(win.astype("f4"), H, k)
                continue
            Q = {an: rk(x, win) for an, x in A.items()}; Q["mix"] = rk(sum(Q[x] for x in A) / len(A), win)
            for an, x in Q.items():
                for s in (3, 5):
                    sel = (x > 1 - 1 / s).astype("f4")
                    for H in (5, 21, 63): out[f"{mn} {w} {an} 1/{s} H{H}"] = book(sel, H, k)
    return pd.DataFrame(out)


if __name__ == "__main__":
    t0 = time.time(); y = D.year
    A = feats(); ok = np.isfinite(A["yoy28"]) & np.isfinite(A["a3"]) & np.isfinite(A["a28"]); print("names a day over $1bn", {t: (int(uni[y == t].sum(1).mean()), int((uni & ok)[y == t].sum(1).mean())) for t in range(2015, 2027)})
    G = grid(A, ok)["2016-07":].iloc[:-1]; G.to_parquet(ME / "data/us_grid.parquet"); s = G.apply(lambda x: st(x)["sr"]); print(G.shape, round(time.time() - t0), "family", s.describe().round(2).to_dict()); print(s.groupby(s.index.str.split().str[2]).mean().round(2).to_dict())
    B = grid(A, ok, base=True)["2016-07":].iloc[:-1]; B.to_parquet(ME / "data/us_base.parquet"); M = pd.Series((np.where(uni & ok, oo, 0).sum(1) / np.maximum((uni & ok).sum(1), 1)), D)["2016-07":].iloc[:-1]; M.to_frame("ret").to_csv(ME / "data/us_equal.csv")
    x, pk = chain(G, 2019); line("US chain", x); print(pk[2019], pk[2024]); line("US all versions", G.mean(axis=1)["2019":]); line("US winners, no attention chain", chain(B, 2019)[0]); line("US winners all", B.mean(axis=1)["2019":]); line("US equal weight list", M["2019":])
    x.to_csv(ME / "data/us_chain.csv")
