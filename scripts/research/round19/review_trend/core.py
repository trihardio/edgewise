"""Own rebuild of the BTC/ETH trend sleeve and of the joint account (rotation + sleeve, total gross capped at 1x)."""
from rot import *
import rot
hi, lo = Z["high"], Z["low"]; root = H.parents[3] / "data/cache/binance_vision/funding"; J = [btc, eth]
O, C, HI, LO = (x[:, J] for x in (op, cl, hi, lo)); dfu = pd.DatetimeIndex(dates).tz_localize("UTC")
FUND = np.zeros((T, 2))
for j, s in enumerate(("BTCUSDT", "ETHUSDT")):          # a stamp at 00:00 is paid by whoever held the day before
    q = pd.read_parquet(root / f"{s}.parquet")["rate"]; day = (q.index - pd.Timedelta(minutes=1)).floor("D"); FUND[:, j] = q.groupby(day).sum().reindex(dfu).fillna(0)
def perp(o, c, f):                                        # total-return price of a long perp: spot move less funding
    so, sc, s = np.empty(T), np.empty(T), 1.0
    for d in range(T):
        so[d] = s; sc[d] = s * (c[d] / o[d] - f[d]); s = sc[d] * (o[d + 1] / c[d] if d + 1 < T else 1)
    return so, sc
PP = [perp(O[:, j], C[:, j], FUND[:, j]) for j in (0, 1)]
o4 = np.ascontiguousarray(np.column_stack([O, *[p[0] for p in PP]])); c4 = np.ascontiguousarray(np.column_stack([C, *[p[1] for p in PP]]))
def simx(W, o, c, cost, la):
    r, e, tv = np.zeros(T), np.zeros(T), np.zeros(T); L.sim(T, W.shape[1], o, c, la, np.ascontiguousarray(cost), np.ascontiguousarray(W), 0.0, r, e, tv); return r, e, tv
def roll(x, n, f): return getattr(pd.DataFrame(x).rolling(n), f)().to_numpy()
def state(kind, n):
    if kind == "ma": return np.nan_to_num(np.sign(C / roll(C, n, "mean") - 1))
    if kind == "ret": return np.nan_to_num(np.sign(C / np.vstack([np.full((n, 2), np.nan), C[:-n]]) - 1))
    m = max(n // 2, 5); up, dn, xl, xs = (np.vstack([np.full((1, 2), np.nan), roll(a, k, f)[:-1]]) for a, k, f in ((HI, n, "max"), (LO, n, "min"), (LO, m, "min"), (HI, m, "max")))
    s = np.zeros((T, 2)); p = np.zeros(2)
    for t in range(T):
        p = np.where((p > 0) & (C[t] < xl[t]), 0, p); p = np.where((p < 0) & (C[t] > xs[t]), 0, p); p = np.where(C[t] > up[t], 1, p); p = np.where(C[t] < dn[t], -1, p); s[t] = p
    return s
SETS = {"20": (20,), "50": (50,), "100": (100,), "150": (150,), "200": (200,), "fast": (10, 20, 40), "mid": (30, 60, 90), "slow": (100, 150, 200), "all": (10, 20, 50, 100, 200)}
SIG = {(k, s): sum(state(k, n) for n in ns) / len(ns) for k in ("ma", "ret", "don") for s, ns in SETS.items()}
cv = [dict(kind=k, set=s, short=x, coin=c, tgt=t, q=q) for (k, s) in SIG for x in (0, .5, 1) for c in ("btc", "eth", "both") for t in (0, .4, .6) for q in (False, True)]
VY = VOL[:, J] * np.sqrt(365)
def cw(v):
    s = SIG[v["kind"], v["set"]]; w = np.where(s < 0, s * v["short"], s) * {"btc": (1, 0), "eth": (0, 1), "both": (.5, .5)}[v["coin"]]
    if v["tgt"]: w = w * np.nan_to_num(np.minimum(1, v["tgt"] / VY))
    if v["q"]: w = np.round(w * 4) / 4
    return np.column_stack([np.clip(w, 0, None), np.clip(w, None, 0)])
la4 = np.full(4, T - 1, np.int32); c4c = np.full(4, 0.0012)
def core_chain(vers=cv, n=20, years=range(2020, 2027), GR=None):
    GR = GR if GR is not None else np.array([simx(cw(v), o4, c4, c4c, la4)[0] for v in vers]); W = np.zeros((T, 4)); pk = {}
    for y in years:
        a, b = ybounds(y); x = GR[:, 1:a]; p = np.argsort(-x.mean(1) / (x.std(1) + 1e-12), kind="stable")[:n]; pk[y] = p
        for j in p: W[a - 1:min(b - 1, T)] += cw(vers[j])[a - 1:min(b - 1, T)] / n
    return W, pk, GR
oX, cX = (np.ascontiguousarray(np.column_stack([x, *[p[i] for p in PP]])) for i, x in ((0, op), (1, cl))); laX = np.r_[last, T - 1, T - 1].astype(np.int32); costX = np.r_[COST, .0012, .0012]
def joint(Wrot, Wc, cap=1.0, k=1.0, mult=1.0, fin=0.0):
    W = np.zeros((T, N + 2)); W[:, :N] = Wrot; W[:, btc] += Wc[:, 0]; W[:, eth] += Wc[:, 1]; W[:, N:] = Wc[:, 2:]
    g = (np.abs(Wrot).sum(1) + np.abs(Wc).sum(1)) * mult; W *= (mult * np.minimum(1, cap / np.maximum(g, 1e-9)))[:, None]
    r, e, tv = simx(W, oX, cX, costX * k, laX); return r - np.maximum(e - 1, 0) * fin / 365, e, tv
if __name__ == "__main__":
    a0 = ybounds(2020)[0]; a22 = ybounds(2022)[0] - a0; dd = dates[a0:]; Zc = np.load(H / "data/chain.npz"); WR = Zc["WW"].astype(float)
    def show(n, x): s, t = stats(x, dd), stats(x[a22:], dd[a22:]); q = dd.year != 2021; print(f"{n:32} {s['cagr']:6.1f} sh {s['sh']:.2f} dd {s['dd']:.0f} | 2022 on {t['cagr']:6.1f} sh {t['sh']:.2f} dd {t['dd']:.0f} | no 2021 {stats(x[q], dd[q])['cagr']:.0f} |", " ".join(f"{v:.0f}" for v in s["yr"].values()), flush=True); return x
    print(len(cv)); W, pk, GR = core_chain(); c = show("core sleeve", simx(W, o4, c4, c4c, la4)[0][a0:])
    for y in pk: v = pd.DataFrame([cv[j] for j in pk[y]]); print(y, v.astype(str).agg(lambda s: s.value_counts().index[0]).to_dict())
    j = show("joint, my rotation", joint(WR, W)[0][a0:]); show("joint 2x cost", joint(WR, W, k=2.0)[0][a0:])
    import json; pj = json.load(open(H.parent / "trend/picks.json")); key = {tuple(v[k] for k in "U K lb gate H vt adj".split()): i for i, v in enumerate(VERS)}
    WL, B = np.zeros((T, N)), np.empty((T, N))
    for y in range(2020, 2027):
        a, b = ybounds(y)
        for g in pj[str(y)]: WL[a - 1:min(b - 1, T)] += weights(VERS[key[(g["U"], g["K"], {"mix": "mid"}.get(g["lb"], g["lb"]), g["gate"], g["H"], g["inv"] == "vt", g["adj"])]], B)[a - 1:min(b - 1, T)] / 20
    jl = show("joint, lab rotation picks", joint(WL, W)[0][a0:])
    lab = pd.read_csv(H.parent / "trend/returns_rotation_plus_core.csv").ret.to_numpy(); show("lab file", lab); print("corr with lab", round(np.corrcoef(jl, lab)[0, 1], 4), round(np.corrcoef(j, lab)[0, 1], 4))
    L0 = [v for v in cv if v["short"] == 0]; keep = [i for i, v in enumerate(cv) if v["short"] == 0]; W0 = core_chain(L0, GR=GR[keep])[0]; show("core, long only", simx(W0, o4, c4, c4c, la4)[0][a0:]); show("joint, long-only core", joint(WR, W0)[0][a0:])
    gb = GATE["btc100"].astype(float); b = np.zeros((T, 4)); b[:, 0] = gb; bt = show("BTC trend 100d", simx(b, o4, c4, c4c, la4)[0][a0:]); show("BTC trend at the joint volatility", bt * j.std() / bt.std())
    for nm, a in (("all", 0), ("2022 on", a22)):
        X = np.column_stack([np.ones(len(j) - a), bt[a:]]); y = j[a:]; be = np.linalg.lstsq(X, y, rcond=None)[0]; e = y - X @ be; se = np.sqrt(e.var() * np.linalg.inv(X.T @ X)[0, 0]); print(nm, "beta", round(be[1], 2), "alpha %/yr", round(be[0] * 36500, 1), "t", round(be[0] / se, 2))
    show("core only at the joint volatility", c * j.std() / c.std())
    np.savez(H / "data/core.npz", W=W, j=j, c=c); pd.Series(j, dd, name="ret").to_csv(H / "returns_rotation_plus_core_rebuilt.csv", index_label="date")
