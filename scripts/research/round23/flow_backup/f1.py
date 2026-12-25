"""A better Flow Book? Its taker-buying ranks cleaned, coin by coin on each day, of what they share with the coin's own price moves (and swings, size). Everything else of the book stays. 2020-21 was not looked at when the idea came."""
from c import *
core, v2, P, G = flow(); di = P.idx.tz_localize(None); lc = np.log(P.c); TR = pd.read_parquet(RS / "round19/flowbook/data/T_trend.parquet"); rows = []; X = {}
MOM = {f"m{n}": (lc - lc.shift(n)).to_numpy() for n in (1, 3, 7, 14, 28)}; OTH = {"vol": P.vol.to_numpy(), "size": P.med.to_numpy(), "beta": None, "tk90": P.taker.rolling(90, min_periods=60).mean().to_numpy()}
r = P.c.pct_change(fill_method=None); b = r["binance:BTCUSDT"]; OTH["beta"] = (r.rolling(60, min_periods=30).cov(b).div(b.rolling(60, min_periods=30).var(), axis=0)).to_numpy()
CT = {"moves": list(MOM), "moves 3-28": ["m3", "m7", "m14", "m28"], "same window": None, "vol size beta": ["vol", "size", "beta"], "moves vol size beta": [*MOM, "vol", "size", "beta"], "own 90-day habit": ["tk90"], "moves + habit": [*MOM, "tk90"]}
A = MOM | OTH
def clean(U, key, how):
    """the group's rank mean, minus its daily cross-section fit on the ranks of the controls"""
    fs = core.GRP[key]; out = 0; ctl = {}
    for f, sg in fs:
        y = np.nan_to_num(sg * core.rk(np.where(U, G.R[f], np.nan))); cs = CT[how] if CT[how] else ["m" + "".join(c for c in f if c.isdigit())]; Z = []
        for c in cs:
            if c not in ctl: ctl[c] = np.nan_to_num(core.rk(np.where(U, A[c], np.nan)))
            Z.append(ctl[c])
        Z = np.stack(Z, 2).astype(np.float32); e = np.zeros(y.shape, np.float32)
        for t in np.flatnonzero(U.sum(1) >= 15): m = U[t]; q = Z[t, m]; q = q - q.mean(0); v = y[t, m] - y[t, m].mean(); e[t, m] = v - q @ np.linalg.lstsq(q, v, rcond=None)[0]
        out = out + core.rk(np.where(U, e, np.nan))
    return np.nan_to_num(core.rk(np.where(U, out, np.nan))).astype(np.float32)
def grid(how=None, groups=("flow7", "flowM"), sets=v2.SETS):
    out = 0
    for top, wt in v2.UNI.items():
        U = P.uni(top).to_numpy() & ~np.isnan(G.R["tk7"]); C = {g: clean(U, g, how) for g in groups} if how else {}; raw = 0
        for s in sets.values():
            S = 0
            for g in s:
                if g in C: S = S + C[g]
                else: G((g,), top); S = S + G.c[g, top, 2e6]
            S = pd.DataFrame(np.where(U, S, np.nan), P.idx, P.cols)
            for q in v2.QS: raw = raw + core.fifths(P, S, q)
        out = out + wt * sum(w * core.hold(raw / len(sets) / 3, H) for H, w in v2.HOLDS.items())
    return out
def pn(T, k=1.): z = core.pnl(P, T, k); z.index = di; return z
def full(T): return core.band(P, core.vol_target(P, T + TR), .002)
base = grid(); f0 = full(base); B = pn(base), pn(f0), pn(f0, 2)
def rep(nm, T):
    a = pn(T); F = full(T); f, f2 = pn(F), pn(F, 2); X[nm] = f; X[nm + "|2x"] = f2; g = lambda x, y, z: (lambda e: f"{e.mean()*36500:+.1f} t {tst(e):.1f}")((x * y.std() / x.std() - y)[z]); s = st(f["2022":])
    print(f"{nm:26s} grid 20-21 {sh(a['2020-12':'2021']):.2f} 22-26 {sh(a['2022':]):.2f} | full book 22-26 {s['cagr']:.1f}% {s['sh']:.2f} dd {s['dd']:.1f} 2x {st(f2['2022':])['sh']:.2f} | gain full 20-21 {g(f, B[1], slice('2020-12', '2021'))}, 22-26 {g(f, B[1], slice('2022', None))}, 2x {g(f2, B[2], slice('2022', None))} | {yrs(f['2022':], 's')}", flush=True); rows.append(["clean flow", nm, round(s["cagr"], 1), round(s["sh"], 2), round(s["dd"], 1), ""])
rep("as it is", base)
for how in CT: T = grid(how); rep(how, T); np.save(D / f"f1_{how.replace(' ', '_')}.npy", T.to_numpy(np.float32)) if how in ("moves", "moves vol size beta") else None
for how in ("moves", "moves vol size beta"): rep(how + ", OI flow too", grid(how, ("flow7", "flowM", "flowOI")))
pd.DataFrame(X).to_parquet(D / "f1.parquet"); log(rows)
