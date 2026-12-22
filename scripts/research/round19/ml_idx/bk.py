"""One long-only IDX account. Decide at the close of t, trade at the open of t+lag (or that day's close with at='close').
Costs times k: 0.15% buy, 0.25% sell, one tick a side; 100-share lots; no buy on an open locked at the upper limit or without a trade; no sale on
a day locked at the lower limit or without a trade (tried again next day); a holding with no trade for 60 sessions is halved and dropped.
Lots and the 5%-of-daily-value limit are judged at a steady account of `cap` rupiah, so growth in the past does not shrink today's result."""
import sys, pathlib
sys.dont_write_bytecode = True
import numpy as np, pandas as pd
ME = pathlib.Path(__file__).resolve().parent; D = ME / "data"; BUY, SELL = .0015, .0025


def wide(p, L, s):
    """Long scores as a session x stock matrix, NaN where not eligible."""
    W = np.full(p["Cf"].shape, np.nan, "float32"); W[L.i.to_numpy(), L.j.to_numpy()] = s; return W


def pct(W): return pd.DataFrame(W).rank(axis=1, pct=True).to_numpy("float32")


def trails(p, wide_=3.0, ma=100):
    """Session x stock: is this close an exit for a trailing holder."""
    Cf = pd.DataFrame(p["Cf"]); H, L = p["H"], p["L"]; pc = Cf.shift(1).to_numpy(); a = pd.DataFrame(np.fmax(H - L, np.fmax(abs(H - pc), abs(L - pc)))).ewm(alpha=1 / 22, min_periods=22, ignore_na=True).mean().to_numpy()
    x = p["Cf"] < Cf.rolling(22, min_periods=20).max().to_numpy() - wide_ * a
    return x | (p["Cf"] < Cf.rolling(ma, min_periods=int(.9 * ma)).mean().to_numpy()) if ma else x


def sim(p, S, a, b, N=10, keep=2.5, every=5, off=0, exit=None, gate=None, gate_exit=False, cap=1e8, k=1., lag=1, at="open", adv=.05, minpct=None, wgt=None, seed=None, full=False, grow=False, secmax=None):
    """S: score at each close, higher is better, NaN = not eligible. exit None: every `every` sessions sell what fell out of the best keep*N and buy
    the best N. exit matrix: check every day, sell on the exit flag only, refill empty slots with the best names. minpct: least day-percentile to buy."""
    C, tk, R, v20, ara, ns, tr = (p[x] for x in ("Cf", "tick", "R", "v20", "ara", "nosell", "tr")); F = p["O"] if at == "open" else np.where(tr, C, np.nan); sec = p["sec"]
    rng = np.random.default_rng(seed); cash = cap; pos = {}; sell = {}; buys = []; q = []; eq = np.empty(b - a); inv = np.empty(b - a); out = []; e0 = cap; turn = 0.
    for t in range(a, b):
        if q and q[0][0] <= t: _, sl, buys = q.pop(0); sell |= {j: 1 for j in sl if j in pos}
        for j in list(sell):
            if j not in pos: sell.pop(j); continue
            f = F[t, j]
            if np.isfinite(f) and f > 0 and not ns[t, j]: s = pos.pop(j); got = s["sh"] * f * (1 - k * tk[t, j]) * (1 - k * SELL); cash += got; turn += got / e0; out.append((s["t"], t, j, s["paid"], got, s["e0"])); sell.pop(j)
        z = 1. if grow else e0 / cap
        for j in buys:
            f = F[t, j]
            if j in pos or len(pos) >= N or not np.isfinite(f) or not f > 0 or (ara[t, j] if at == "open" else (C[t, j] >= p["H"][t, j] and C[t, j] / C[t - 1, j] > 1.095)): continue
            w = 1 / N if wgt is None else min(wgt[t - 1, j], 3 / N); rp = min(w * e0, cash, adv * z * v20[t - lag, j]); lot = 100 * z * R[t - 1, j] if np.isfinite(R[t - 1, j]) else 100 * z * R[t, j]
            rp = np.floor(rp / lot) * lot if lot > 0 else 0
            if rp > .1 * e0 / N: pos[j] = dict(sh=rp / (f * (1 + k * tk[t, j]) * (1 + k * BUY)), t=t, paid=rp, seen=t, e0=e0); cash -= rp; turn += rp / e0
        buys = []; mv = 0.
        for j in list(pos):
            s = pos[j]
            if tr[t, j]: s["seen"] = t
            elif t - s["seen"] >= 60: got = .5 * s["sh"] * C[t, j]; got = got if np.isfinite(got) else 0.; cash += got; out.append((s["t"], t, j, s["paid"], got, s["e0"])); pos.pop(j); continue
            c = C[t, j]; s["c"] = c if np.isfinite(c) else s.get("c", 0.); mv += s["sh"] * s["c"]
        e0 = cash + mv; eq[t - a] = e0; inv[t - a] = mv / e0; g = gate is None or gate[t]; row = S[t]
        if exit is None and (t - off) % every: continue
        sl = [j for j in pos if exit[t, j]] if exit is not None else []
        if not g and gate_exit: q.append((t + lag, list(pos), [])); continue
        ok = np.where(np.isfinite(row))[0]
        if len(ok) < (2 * N if exit is None else 1): q.append((t + lag, sl, [])); continue
        o = rng.permutation(ok) if seed is not None else ok[np.argsort(-row[ok], kind="stable")]
        if exit is None: top = set(o[:int(keep * N)].tolist()); sl = [j for j in pos if j not in top]; o = o[:N]
        if minpct is not None and seed is None: o = o[:max(1, int(len(ok) * (1 - minpct)))]
        room = N - len(pos) + len(sl); w = [j for j in o.tolist() if j not in pos and (exit is None or not exit[t, j])]
        if secmax:
            cnt = {}; w2 = []
            for j in [j for j in pos if j not in sl]: cnt[sec[j]] = cnt.get(sec[j], 0) + 1
            for j in w:
                if cnt.get(sec[j], 0) < secmax: w2.append(j); cnt[sec[j]] = cnt.get(sec[j], 0) + 1
            w = w2
        q.append((t + lag, sl, w[:room] if g else []))
    for j, s in pos.items(): out.append((s["t"], b - 1, j, s["paid"], s["sh"] * s["c"], s["e0"]))
    e = pd.Series(eq, p["idx"][a:b]); r = e.pct_change(); r.iloc[0] = e.iloc[0] / cap - 1
    T = pd.DataFrame(out, columns="in out j paid got e0".split()); T["ret"] = T.got / T.paid - 1; T["pnl"] = (T.got - T.paid) / T.e0
    return (r, T, pd.Series(inv, r.index), turn / ((b - a) / 243)) if full else r


def met(r):
    r = r.fillna(0); q = (1 + r).cumprod(); return round(100 * (q.iloc[-1] ** (243 / len(r)) - 1), 1), round(r.mean() / r.std() * 243 ** .5, 2) if r.std() > 0 else 0., round(-100 * (q / q.cummax().clip(lower=1) - 1).min(), 1)


def years(r): return {str(y)[2:]: int(round(v)) for y, v in (100 * ((1 + r.fillna(0)).groupby(r.index.year).prod() - 1)).items()}


def gates(p):
    X = pd.Series(p["X"]); br = p["br"]; m200, m50 = X.rolling(200).mean(), X.rolling(50).mean(); return {"none": None, "br40": br > .4, "x200": (X > m200).to_numpy(), "either": ((X > m200).to_numpy()) | (br > .5), "notbear": ~((X < m200) & (m50 < m200)).to_numpy()}
