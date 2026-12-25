"""Anything that earns while the market is weak (breadth under 40%)? 26 traits of a liquid stock, each at both ends: the ten most extreme names, bought at the next open, held only while the market is weak, looked at every fifth session on all five
start days in one account. Then a ridge on all ranks, fitted on weak days of earlier years only. Against rupiah bills and against ten random liquid stocks on the same days."""
from recovery import *
s = setup(); T, N = s.T, s.N; F = lambda x: pd.DataFrame(np.asarray(x, "float32")); C = F(s.C_).ffill(limit=60); r = C / C.shift(1) - 1; X = {}; x = s.X.pct_change(); q = pd.read_parquet(RR / "round21/slow_money/data/rets.parquet"); q.index = pd.DatetimeIndex(q.index).tz_localize(None)
def on(z): c = (1 + z).cumprod(); c = c.reindex(c.index.union(s.days)).ffill().reindex(s.days); return (c / c.shift(1) - 1).fillna(0).reset_index(drop=True)
idr, gld = on(q.IDR["2005":].fillna(0)), on(q.GLD["2005":].fillna(0))
for n in (5, 20, 60, 252): X[f"return {n}"] = C / C.shift(n) - 1
X["volatility"] = r.rolling(60, min_periods=40).std(); X["distance from high"] = C / C.rolling(250, min_periods=120).max(); X["distance from low"] = C / C.rolling(250, min_periods=120).min(); X["above 200-day"] = C / C.rolling(200, min_periods=150).mean()
def beta(f, n=120): f = pd.Series(np.asarray(f)); m = r.rolling(n, min_periods=80).mean(); return (r.mul(f, axis=0).rolling(n, min_periods=80).mean() - m.mul(f.rolling(n, min_periods=80).mean(), axis=0)).div(f.rolling(n, min_periods=80).var(), axis=0)
X["beta to the index"] = beta(x); X["beta to the dollar"] = beta(idr); X["beta to gold"] = beta(gld); up = x > 0; X["fall days beta"] = beta(x.where(~up, 0))
v20 = F(s.a["v20"]); X["turnover"] = np.log(v20.where(v20 > 0)); X["turnover growth"] = v20 / v20.shift(60); X["size of a move per rupiah"] = r.abs().rolling(20).mean() / v20
adj = F(np.asarray(s.a["adj"])).ffill(); st_ = adj / adj.shift(1) - 1; dv = st_.where((st_ > .001) & (st_ < .15), 0).fillna(0); X["dividend yield"] = dv.rolling(243, min_periods=200).sum(); X["years with a dividend"] = (dv > 0).astype("float32").rolling(1215, min_periods=400).sum()
BUMN = set("BBRI BMRI BBNI BBTN TLKM PGAS ANTM PTBA TINS JSMR SMGR SMBR WIKA WSKT PTPP ADHI KRAS GIAA INAF KAEF BRIS WTON WEGE PPRE ELSA MTEL PGEO IPCC IPCM BJBR BJTM AGRO SMCB PEHA GMFI WSBP".split()); X["state-owned"] = F(np.tile([1. if n[:4] in BUMN else 0. for n in s.names], (T, 1))) + F(s.a["smp"]).fillna(0) * .01
e = pd.read_parquet(RR / "round21/idx_reports/data/events.parquet", columns=["code", "t", "roe", "ttm_p", "cfo_a", "lev", "sue_p", "bm"]); ni = pd.DatetimeIndex(np.load(RR / "round20/idx_improve/data/np/idx.npy")); pos = {n[:4]: j for j, n in enumerate(s.names)}; e = e[(e.t >= 0) & e.code.isin(pos)]; ed = s.days.searchsorted(ni[e.t.to_numpy()]); ej = e.code.map(pos).to_numpy()
for c in ("roe", "ttm_p", "cfo_a", "lev", "sue_p", "bm"): m = np.full((T, N), np.nan, "float32"); k = ed < T; m[ed[k], ej[k]] = e[c].to_numpy()[k]; X["report " + c] = F(m).ffill(limit=140)
pool = s.pool & (np.asarray(v20) >= 2e9); weak = s.br_ < .4; P = {k: v.where(pool).rank(axis=1, pct=True).to_numpy("float32") for k, v in X.items()}; O = pd.DataFrame(np.where(s.a["tr"], s.a["O"], np.nan)).ffill(limit=60); fw = (O.shift(-6) / O.shift(-1) - 1).clip(-.5, 1).to_numpy("float32"); cash = s.ser(s.rate)
def book(score, K=10, cx=1.):
    W = np.zeros((T, N), "float32"); o = np.where(pool & np.isfinite(score), score, -np.inf); H = [None] * 5
    for t in range(s.at("2010-12-01"), T):
        if not weak[t]: H = [None] * 5; continue
        i = np.argpartition(-o[t], K)[:K]; H[t % 5] = i[np.isfinite(o[t][i])]
        for h in H:
            if h is not None: W[t, h] += .2 / K
    return s.account(W, band=.004, cx=cx)["ret"]
def show(n, z, y0="2011"):
    d = (z - cash)[y0:]; w = pd.Series(np.r_[False, weak[:-1]], s.days)[y0:]; m = d.groupby([d.index.year, d.index.month]).sum(); yy = " ".join(f"{100 * v:+.0f}" for v in d.groupby(d.index.year).sum()); print(f"{n:34s} over bills {100 * d.mean() * 243:+5.1f} a year, Sh {d.mean() / d.std() * 243 ** .5:+.2f} (t {d.mean() / d.std() * len(d) ** .5:+.1f}) | {yy}", flush=True); return d.mean() / d.std() * 243 ** .5
if __name__ == "__main__":
    print("weak days by year", {int(y): int(weak[s.yr == y].sum()) for y in range(2011, 2027)}); rng = np.random.default_rng(3); z = np.array([show(f"random {k}", book(rng.random((T, N)))) for k in range(6)]); Z = {}
    for k in P:
        a = "2020" if k.startswith("report") else "2011"
        for w, sc in (("high", P[k]), ("low", 1 - P[k])): b = book(sc); Z[f"{k}: {w}"] = b; show(f"{k}: {w}", b, a)
    pd.DataFrame(Z).astype("float32").to_parquet(ME / "data/weak_traits.parquet"); base = [k for k in P if not k.startswith("report")]; A = np.stack([np.nan_to_num(P[k] - .5) for k in base], -1); y = pd.DataFrame(fw).where(pool); y = y.to_numpy("float32")
    for lab, tgt in (("ridge, next five sessions", y), ("ridge, against the pool", y - np.nanmean(y, 1, keepdims=True))):
        sc = np.full((T, N), np.nan, "float32")
        for yr in range(2013, 2027):
            tr = (s.days < f"{yr}-01-01") & weak; tr[-0:] = tr; tr[max(0, s.at(f"{yr}-01-01") - 8):] = False; m = tr[:, None] & pool & np.isfinite(tgt); a = A[m]; g = a.T @ a + 300 * np.eye(a.shape[1]); w = np.linalg.solve(g, a.T @ (tgt[m] - tgt[m].mean())); u = s.yr == yr; sc[u] = A[u] @ w
        show(lab, book(sc), "2013"); show(lab + ", 5 names", book(sc, 5), "2013")
