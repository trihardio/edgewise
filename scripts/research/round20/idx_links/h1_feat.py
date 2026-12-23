"""Link facts for every row of round 19's long table: only what OTHER stocks and commodities did, plus a few gaps to them. No hand-made groups. All known at the close."""
from ln import *
p = load("2005-01-01", ("O", "Cf", "U", "v20", "sec", "X", "br")); idx, U = p["idx"], p["U"]; T, N = U.shape; z = np.load(R19 / "ml_idx/data/px.npz"); off = len(z["idx"]) - T; C = pd.DataFrame(p["Cf"]); lg = np.log(p["Cf"]); r = np.clip(C.pct_change().to_numpy("float32"), -.35, .35)
mv = {n: np.vstack([np.full((n, N), np.nan, "float32"), lg[n:] - lg[:-n]]).astype("float32") for n in (1, 5, 20, 60, 120)}; m50 = C.rolling(50, min_periods=45).mean().to_numpy("float32"); up = np.where(np.isfinite(m50), p["Cf"] > m50, np.nan).astype("float32")
L = pd.read_parquet(R19 / "ml_idx/data/long.parquet", columns=["i", "j"]); keep = (L.i >= off).to_numpy(); ii, jj = L.i.to_numpy()[keep] - off, L.j.to_numpy()[keep]; out = {}
def put(n, A): d = pd.DataFrame(np.where(U & np.isfinite(A), A, np.nan)).rank(axis=1, pct=True).to_numpy("float32"); v = np.full(len(L), np.nan, "float32"); v[keep] = d[ii, jj]; out[n] = v
q = np.load(D / "peers.npz")
for n in (1, 5, 20, 60): put(f"peer{n}", q[f"p10_{n}"]); put(f"peer5k{n}", q[f"p5_{n}"])
put("g_peer20", q["p10_20"] - mv[20]); put("g_peer60", q["p10_60"] - mv[60]); h = np.load(D / "herd.npz")
for k in ("tight", "tight120", "hup"): put(k, h[k])
t = np.load(D / "twin.npz"); TW, CR = t["TW"], t["CR"]; ri = np.arange(T)[:, None]
for n in (5, 20, 60): w = np.where(TW >= 0, mv[n][ri, np.maximum(TW, 0)], np.nan); put(f"twin{n}", w); put(f"g_twin{n}", np.where(CR > .35, w - mv[n], np.nan))
sub = np.load(D / "sub.npy"); sec = p["sec"]
def others(lab, A, need):
    o = np.full((T, N), np.nan, "float32")
    for g in np.unique(lab):
        if g in ("", "?"): continue
        js = np.where(lab == g)[0]; m = U[:, js] & np.isfinite(A[:, js]); a = np.where(m, A[:, js], 0); n = m.sum(1)[:, None]; o[:, js] = np.where(n >= need + 1, (a.sum(1)[:, None] - a) / np.maximum(n - 1, 1), np.nan)
    return o
for n in (1, 5, 20, 60, 120): put(f"sub{n}", others(sub, mv[n], 1)); put(f"secx{n}", others(sec, mv[n], 3))
put("sub_up", others(sub, up, 1)); put("sec_up", others(sec, up, 3))
big = np.where(p["v20"] >= np.nanpercentile(np.where(U, p["v20"], np.nan), 80, axis=1)[:, None], 1., np.nan)                        # large names of the sector lead the small ones
for n in (5, 20): put(f"secbig{n}", others(sec, mv[n] * big, 1))
for k in (1, 3, 5): put(f"world{k}", np.load(D / f"ridge_h{k}.npy"))
W = pd.read_parquet(D / "complex.parquet").to_numpy("float32"); F = [np.load(D / "peers.npz")] and None
wx = []
for s in ("EIDO", "FXI", "SPY", "EWM"):
    d = pd.read_parquet(D / f"world/{s}.parquet").set_index("date").adj; d.index = d.index.astype("datetime64[ns]"); wx.append(np.nan_to_num(np.log(d.reindex(d.index.union(idx)).ffill(limit=7).reindex(idx)).diff().clip(-.2, .2).to_numpy("float32")) * 60)
W = np.column_stack([W] + wx); lev = W.cumsum(0); K = W.shape[1]; e = np.nan_to_num(r - np.nan_to_num(np.nanmedian(np.where(U, r, np.nan), 1))[:, None]); W1 = np.vstack([np.zeros((1, K), "float32"), W[:-1]]); W2 = W + W1                # same-day and overnight move together
for h_ in (20, 60, 120):
    A = np.full((T, N), np.nan, "float32"); S = np.vstack([np.full((h_, K), np.nan), lev[h_:] - lev[:-h_]]); S = S / np.maximum(pd.DataFrame(S).rolling(750, min_periods=250).std().to_numpy(), 1e-6)
    for t0 in range(260, T, 21):
        w = W2[t0 - 250:t0]; y = e[t0 - 250:t0]; c = ((w - w.mean(0)) / (w.std(0) + 1e-9)).T @ ((y - y.mean(0)) / (y.std(0) + 1e-9)) / 250; b = slice(t0, min(T, t0 + 21)); A[b] = np.nan_to_num(S[b]) @ np.where(np.abs(c) > .08, c, 0)      # commodity and market trends, weighted by each stock's own past link to them
    put(f"cx{h_}", A)
mk = np.nan_to_num(np.nanmedian(np.where(U, r, np.nan), 1)); lag = pd.Series(mk).rolling(5).sum().to_numpy(); A = np.full((T, N), np.nan, "float32")
for t0 in range(260, T, 21): x = np.concatenate([[0], lag[t0 - 250:t0 - 1]]); y = np.nan_to_num(r[t0 - 250:t0]); b = ((x - x.mean())[:, None] * (y - y.mean(0))).mean(0) / (x.var() + 1e-9); A[t0:t0 + 21] = b[None] * lag[t0:t0 + 21][:, None]
put("delay", A); put("linkcorr", CR); X = pd.DataFrame(out); X.to_parquet(D / "links_long.parquet"); print(X.shape, "filled", X[keep].notna().mean().round(2).to_dict())
