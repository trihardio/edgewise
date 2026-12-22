"""Layer definitions (all known at the close of t) and the paired-seed runner."""
from lib18 import *
FE = ["resmom", "smooth", "mom252", "illiq", "vshock1", "beta", "atrp", "dbr10", "br50", "shock20", "xm20"]


def context(m, f, P, RR):
    idx = P["idx"]; X = m["X"]; br = m["br50"]; xr = X.pct_change(); c = {}
    c["shock"] = ((xr < -.03) | (X / X.shift(5) - 1 < -.05)).astype(float); c["shock20"] = c["shock"].rolling(20, min_periods=1).max()
    c["br"] = br; c["dbr10"] = br - br.shift(10); c["xm20"] = X / X.shift(20) - 1
    ret = m["ret"].to_numpy(float); v = np.nan_to_num(P["R"] * m["V"].to_numpy(float)); v20 = pd.DataFrame(v).rolling(20).mean().shift(1).to_numpy()
    c["dist"] = (ret < -.05) & (v > 3 * v20)
    st = {n: f[n].to_numpy(float) for n in ("resmom", "smooth", "mom252", "illiq", "vshock1", "beta")}; st["atrp"] = RR["v10"]["a"] / P["Cf"]; st["illiq"] = np.log(st["illiq"] + 1e-9); st["vshock1"] = np.log(np.maximum(st["vshock1"], .01))
    n, s = P["C"].shape
    for k, q in (("dbr10", c["dbr10"]), ("br50", br), ("shock20", c["shock20"]), ("xm20", c["xm20"])): st[k] = np.broadcast_to(np.nan_to_num(q.to_numpy(float))[:, None], (n, s))
    c["st"] = st; c["U"] = (m["liq"] | m["mid"]).to_numpy(); return c


def trail_pct(x, s, minn=60):
    """Percentile of each signal's value among the same rule's EARLIER signals (0.99 until 60 exist)."""
    out = np.full(x.shape, np.nan); hist = []
    for t in np.where(s.any(axis=1))[0]:
        js = np.where(s[t])[0]
        for j in js: out[t, j] = np.mean(np.array(hist) < x[t, j]) if len(hist) >= minn and np.isfinite(x[t, j]) else .99
        hist += [x[t, j] for j in js if np.isfinite(x[t, j])]
    return out


def meta(c, P, RR, T, first, last, lam=30.):
    """Ridge on R (clipped -1.5..5), refitted each January on trades CLOSED before it; scale = percentile among training predictions."""
    idx = P["idx"]; st = c["st"]; out = {n: np.full(P["C"].shape, np.nan) for n in RR}; F = np.column_stack([np.column_stack([st[k][T.s, T.j] for k in FE])] + [(T.rule == r).to_numpy(float) for r in ("alt", "calm")]); y = T.r.clip(-1.5, 5).to_numpy(); coef = {}
    for yr in range(first, last + 1):
        a, b = idx.searchsorted(pd.Timestamp(yr, 1, 1)), idx.searchsorted(pd.Timestamp(yr + 1, 1, 1)); k = (T.x < a).to_numpy() & np.isfinite(F).all(axis=1)
        if k.sum() < 200: continue
        mu, sd = F[k].mean(0), F[k].std(0) + 1e-9; Z = np.clip((F[k] - mu) / sd, -3, 3); w = np.linalg.solve(Z.T @ Z + lam * np.eye(Z.shape[1]), Z.T @ (y[k] - y[k].mean())); tp = np.sort(Z @ w); coef[yr] = w
        for i, r in enumerate(RR):
            s = RR[r]["s"][a:b]; tt, jj = np.where(s)
            if not len(tt): continue
            g = np.column_stack([np.column_stack([st[q][a:b][tt, jj] for q in FE]), np.full(len(tt), r == "alt", float), np.full(len(tt), r == "calm", float)]); p = np.clip(np.nan_to_num((g - mu) / sd), -3, 3) @ w
            out[r][a + tt, jj] = np.searchsorted(tp, p) / len(tp)
    return out, coef


def layer_kw(name, c, P, R, r, mt):
    """kwargs for acct by layer name; `r` the parent's name."""
    st, s = c["st"], R["s"]; third = lambda q: np.where(q < 1 / 3, .5, 1.)
    if " & " in name: return {k: v for x in name.split(" & ") for k, v in layer_kw(x, c, P, R, r, mt).items()}
    if name == "base": return {}
    if name[:3] == "pyr": k, n = name[3:].split("x"); return dict(pyr=float(k), pmax=int(n))
    if name == "size resmom third": return dict(rs=third(trail_pct(st["resmom"], s)))
    if name == "size resmom ramp": return dict(rs=.25 + .75 * trail_pct(st["resmom"], s))
    if name[:7] == "resmom>": lo = float(name[7:]); return dict(rs=lo + (1 - lo) * trail_pct(st["resmom"], s))
    if name == "size resmom cross": q = pd.DataFrame(np.where(c["U"], st["resmom"], np.nan)).rank(axis=1, pct=True).to_numpy(); return dict(rs=np.where(np.isfinite(q), np.clip((q - .4) / .5, 0, 1) * .75 + .25, .6))
    if name == "size smooth ramp": return dict(rs=.25 + .75 * trail_pct(st["smooth"], s))
    if name == "size 3mom ramp": return dict(rs=.25 + .75 * sum(trail_pct(st[x], s) for x in ("resmom", "smooth", "mom252")) / 3)
    if name == "size shock20": return dict(day=np.where(c["shock20"] > 0, 1., .5))
    if name == "size meta ramp": return dict(rs=np.where(np.isfinite(mt[r]), .25 + .75 * mt[r], .6))
    if name == "size meta half": return dict(rs=np.where(np.isfinite(mt[r]), np.where(mt[r] < .5, .5, 1.), .75))
    if name == "size br ramp": return dict(day=np.clip(c["br"].to_numpy(float) / .6, .25, 1.))
    if name == "size atr half": q = trail_pct(st["atrp"], s); return dict(rs=np.where(q > .5, .5, 1.))
    if name == "key 3mom": return dict(key=sum(trail_pct(st[x], s) for x in ("resmom", "smooth", "mom252")))
    if name == "key meta": return dict(key=np.nan_to_num(mt[r]))
    if name[:5] == "heat5": return dict(heat=.05, heatmode="trail" if "trail" in name else "init") | (layer_kw(name.split("+")[1], c, P, R, r, mt) if "+" in name else {})
    if name[:6] == "ownvol": q = name.split(); return dict(ownvol=(float(q[1]), int(q[2])))
    if name[:3] == "cut": q = name.split(); ev = (c["br"].to_numpy(float) < float(q[1][2:])) if q[1][:2] == "br" else c["dist"] if q[1] == "dist" else c["shock"].to_numpy() > 0; return dict(cut=ev, cutf=float(q[2]), cutwhich="losers" if len(q) > 3 else "all")
    if name[:5] == "block": q = name.split(); ev = c["shock"].rolling(int(q[2]), min_periods=1).max().to_numpy() > 0; return dict(block=ev)
    raise KeyError(name)


def score(P, R, a, b, kw, seeds, k=1.0, masks=None):
    rows = []
    for sd in seeds:
        e, T = acct(P, R, a, b, seed=sd, k=k, **kw); d = summ(e, T); d["cal"] = d["cagr"] / -d["dd"]
        for n, q in (masks or {}).items(): z = stats(e, None, q); d["sh_" + n], d["cg_" + n] = z["sh"], z["cagr"]
        rows.append(d)
    return pd.DataFrame(rows)


def table(P, RR, c, mt, a, b, names, seeds=range(15), ks=(1.0,), masks=None, logto="versions.csv", base={}):
    out = []
    for r, R in RR.items():
        for k in ks:
            if (r, k) not in base: base[r, k] = score(P, R, a, b, {}, seeds, k, masks)
        for n in names:
            kw = layer_kw(n, c, P, R, r, mt)
            for k in ks:
                S = score(P, R, a, b, kw, seeds, k, masks) if n != "base" else base[r, k]; B = base[r, k]; q = S.median()
                d = dict(rule=r, layer=n, k=k) | {x: q[x] for x in ("cagr", "sh", "dd", "cal", "mr", "win", "be", "n_yr", "tot", "expo", "rw")} | {("sh_" + x): q["sh_" + x] for x in (masks or {})}
                d |= {("d_" + x): (S["sh_" + x] - B["sh_" + x]).median() for x in (masks or {})} | {"beat": ((S.sh > B.sh).mean()), "beatC": (S.cagr > B.cagr).mean()}; out.append(d)
    D = pd.DataFrame(out).round(3)
    if logto: p = L18 / logto; D.to_csv(p, mode="a", header=not p.exists(), index=False)
    return D
