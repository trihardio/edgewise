"""A coin book with no taker buying in it. 40 facts (price of the perp against spot, funding, crowd ratios, open interest, swings, momentum, size), each long or short; every January the best ones by the past alone, then Flow Book v2's own grid of 45 cells and holds. 2022 to November 2026."""
from c import *
core, v2, P, G = flow(); di = P.idx.tz_localize(None); f32 = lambda x: np.asarray(x, np.float32); m = lambda x, n: x.rolling(n, min_periods=max(1, int(n * .7))).mean(); F = {k: G.R[k] for k in ("fu1", "fu3", "fu7", "fu14", "pr1", "pr7", "ls7", "ls_chg", "oi7", "oi30", "tta7")}
r = P.c.pct_change(fill_method=None); btc = r["binance:BTCUSDT"]; beta = r.rolling(60, min_periods=30).cov(btc).div(btc.rolling(60, min_periods=30).var(), axis=0); res = r - beta.shift(1).mul(btc, axis=0)
F |= {"fu30": m(P.fund, 30), "vol30": P.vol, "vol7": r.rolling(7).std(), "ivol30": res.rolling(30, min_periods=20).std(), "beta60": beta, "max30": r.rolling(30, min_periods=20).max(), "min30": r.rolling(30, min_periods=20).min(), "res7": res.rolling(7, min_periods=7).sum(), "res30": res.rolling(30, min_periods=25).sum(), "resmom": res.shift(7).rolling(23, min_periods=18).sum(),
      "high90": P.c / P.h.rolling(90, min_periods=30).max(), "low90": P.c / P.l.rolling(90, min_periods=30).min(), "clv5": ((P.c - P.l) / (P.h - P.l)).where(P.h > P.l).rolling(5, min_periods=4).mean(), "volshock": np.log(m(P.qv, 3) / P.med), "qvtrend": np.log(P.med / P.med.shift(60)), "size": P.med, "age": P.age} | {f"ret{n}": P.c / P.c.shift(n) - 1 for n in (1, 3, 7, 14, 30, 90)}
F = {k: f32(v) for k, v in F.items()}; del res, beta
x = P.fact("prem"); F["pr28"] = f32(m(x, 28)); x = P.fact("ttp_mean"); F["ttp7"] = f32(m(x, 7)); y = P.fact("ls_mean"); F["smart7"] = f32(np.log(m(x, 7) / m(y, 7))); F["smart_chg"] = f32(np.log(x / y) - np.log(m(x, 30) / m(y, 30))); x = P.fact("tta_mean"); F["tta_chg"] = f32(x / m(x, 30)); F["oi_qv"] = f32(P.fact("oiv_last") / P.med); del x, y
nb = pd.read_parquet(D / "bybit_new.parquet") if (D / "bybit_new.parquet").exists() else pd.DataFrame(); yb = pd.read_parquet(CB / "data/bybit_ls.parquet"); yb = yb.combine_first(nb.reindex(columns=[c for c in nb if c in yb])); yb.index = yb.index - pd.Timedelta(days=1); yb = yb.reindex(di); yb.columns = ["binance:" + c for c in yb]; yb = yb.reindex(columns=P.cols); F["yls7"] = f32(m(yb, 7)); F["yls_chg"] = f32(yb / m(yb, 30))
for k, v in F.items(): v[~np.isfinite(v)] = np.nan
names = list(F); U = P.uni(100).to_numpy(); X = {}
def pn(T, k=1.): z = core.pnl(P, T, k); z.index = di; return z
for k in names:
    S = pd.DataFrame(np.where(U, F[k], np.nan), P.idx, P.cols); T = core.fifths(P, S); T = (core.hold(T, 7) + core.hold(T, 14)) / 2; a, b = pn(T), pn(T, 2); X[k + "|1"] = a; X[k + "|-1"] = -(2 * a - b) + (b - a)                     # the other side of the book: minus the gross, less the same costs
X = pd.DataFrame(X)["2020-09":]; X.astype("float32").to_parquet(D / "n1_facts.parquet"); s = X.apply(lambda z: sh(z["2022":])); print("facts", len(names), "from 2022, best:", s.nlargest(12).round(2).to_dict())
Y = range(2021, 2027); rows = []
def chain(K, look):
    pk = {}
    for y in Y:
        h = X[:f"{y-1}-12-31"]; h = h[f"{y-look}-01-01":] if look else h; q = h.apply(lambda z: sh(z[z != 0]) if (z != 0).sum() > 120 else -9); pk[y] = list(q.nlargest(K).index)
    return pk
def score(pk, top):
    u = P.uni(top).to_numpy(); S = np.full(u.shape, np.nan)
    for y, ks in pk.items():
        t = di.year == y; t = np.flatnonzero(t | ((di >= f"{y-1}-12-10") & (di < f"{y}-01-01")) if y == 2021 else t); S[t] = np.where(u[t], sum(np.nan_to_num(int(k.split("|")[1]) * core.rk(np.where(u[t], F[k.split("|")[0]][t], np.nan))) for k in ks), np.nan)
    return pd.DataFrame(S, P.idx, P.cols)
def grid(pk):
    out = 0
    for top, wt in v2.UNI.items(): S = score(pk, top); raw = sum(core.fifths(P, S, q) for q in v2.QS) / 3; out = out + wt * sum(w * core.hold(raw, H) for H, w in v2.HOLDS.items())
    return out
fl = pd.read_parquet(D / "a1.parquet")["v2 grid"]; avg = 0
for K, look in ((5, 0), (10, 0), (15, 0), (5, 2), (10, 2), (15, 2)):
    pk = chain(K, look); T = grid(pk); avg = avg + T / 6; a, b = pn(T)["2022":], pn(T, 2)["2022":]; s = line(f"best {K} by {'all the past' if not look else '2 years'}", a, b); print("     with the flow grid", round(a.corr(fl), 2)); rows.append(["nonflow machine", f"{K}|{look}", *(round(s[k], 2) for k in ("cagr", "sh", "dd")), ""])
    if K == 10: print("     ", {y: " ".join(v[:10]) for y, v in pk.items() if y > 2021})
a = pn(avg)["2022":]; line("mean of the six", a, pn(avg, 2)["2022":]); W = core.vol_target(P, avg); line("mean of the six, 15% swings", pn(W)["2022":], pn(W, 2)["2022":]); print("     with the flow grid", round(a.corr(fl), 2), "weekly", round(a.resample("W").sum().corr(fl.resample("W").sum()), 2)); np.savez_compressed(D / "nonflow.npz", raw=avg.to_numpy(np.float32), vt=W.to_numpy(np.float32), days=di.to_numpy(), cols=np.array([c.split(":")[1] for c in P.cols])); log(rows)
