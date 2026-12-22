"""IDX event book: accounts-plan (P), split-plan (S) and dividend-anniversary (H) buys in one cash account of Rp 100m. All decisions use the close before the
fill or older. Fill = next open plus a tick (the day's close where no source has an open), 0.15% buy, 0.25% sell, 5% of the 20-day median value at most."""
import itertools, sys, numpy as np, pandas as pd, ix, ix_divhunt as dh
from ix_ann_map import x
m = dh.prep(ix.load()); D = m["C"].index; C = m["C"]; cols = {c: j for j, c in enumerate(C.columns)}; names = np.array(C.columns); N = len(D)
O_, C_, TR, LU, LD, V, A = (m[k].values for k in ("O", "C", "traded", "lock_up", "lock_dn", "val20", "adj"))
MA = (C / C.rolling(100, min_periods=40).mean() - 1).values; _i = (1 + m["mkt"]).cumprod(); G = (_i > _i.rolling(100).mean()).values
nxt = lambda t: D.searchsorted(t.normalize(), "left" if 0 < t.hour * 60 + t.minute < 525 else "right")
def plan():
    q = x[x["T"].str.contains("rencana penyampaian laporan keuangan")].sort_values("t"); q = q[~(q.groupby("code").t.diff() < pd.Timedelta("90D"))]
    return pd.DataFrame([(nxt(t), cols[c]) for c, t in zip(q.code, q.t) if c in cols], columns=["i", "j"]).query("i < @N - 1 and i > 0")
def split():
    f = m["fac"].values; q = x[x["T"].str.contains(r"stock ?split|pemecahan (?:nilai nominal )?saham|pemecahan nilai nominal|perubahan nominal saham") & ~x["T"].str.contains("reverse|penggabungan")].sort_values("t"); q = q[~(q.groupby("code").t.diff() < pd.Timedelta("120D"))]; R = []
    for c, t in zip(q.code, q.t):
        if c not in cols: continue
        i, j = nxt(t), cols[c]; e = [k for k in range(max(i - 1, 0), min(i + 90, N)) if f[k, j] <= .67]; e = e[0] if e else 10 ** 6
        if i < N - 1 and e > i + 1: R.append((i, j, e - 1))
    return pd.DataFrame(R, columns=["i", "j", "end"])
def div(ymin, before): z = dh.events(m, before, ymin); return pd.DataFrame(dict(i=z.i, j=[cols[c] for c in z.code], end=z.ex - 1))
PL, SP, DH = plan(), split(), {(y, b): div(y, b) for y in (.05, .08, .1) for b in (60, 45)}
def events(P=(.05, True, 60, .25), S=True, H=(.08, 60, False)):
    L = []
    if P: ma, g, hold, tr = P; e = PL[[(ma is None or MA[i - 1, j] > ma) and (not g or G[i - 1]) for i, j in zip(PL.i, PL.j)]]; L.append(e.assign(end=10 ** 6, cap=hold, trail=tr, k="P", mv=1e9))
    if S: L.append(SP.assign(cap=60, trail=9., k="S", mv=5e8))
    if H: y, b, g = H; e = DH[(y, b)]; e = e[G[e.i.values - 1]] if g else e; L.append(e.assign(cap=60, trail=9., k="H", mv=1e9))
    return pd.concat(L, ignore_index=True).sort_values("i", kind="stable")
def book(ev, slots=20, cost=1., start=None, late=0, equity0=1e8):
    due = {}; [due.setdefault(r.i + late, []).append(r) for r in ev.itertuples()]; first = D.searchsorted(pd.Timestamp(start)) if start else min(due); cash, pos, eq, T, last = 1., {}, [1.], [], {}; expo = []
    tk = lambda p, i, j: ix.tick(p / A[i, j]) * A[i, j] * cost
    def sell(i, j, px): nonlocal cash; p = pos.pop(j); s = (px - tk(px, i, j)) * (1 - .0025 * cost); cash += p["n"] * s; T.append((names[j], p["k"], D[p["i"]], D[i], s / p["b"] - 1, p["w"]))
    for i in range(first, N):
        for j in list(pos):
            if pos[j]["out"] and TR[i, j] and not LD[i, j]: sell(i, j, O_[i, j])
        for r in due.get(i, []):
            j = r.j
            if j in pos or not TR[i, j] or LU[i, j] or not V[i - 1, j] >= r.mv or len(pos) >= slots or r.end <= i: continue
            b = (O_[i, j] + tk(O_[i, j], i, j)) * (1 + .0015 * cost); w = min(eq[-1] / slots, cash, .05 * V[i - 1, j] / equity0); real = b / A[i, j]; w = np.floor(w * equity0 / (real * 100)) * real * 100 / equity0   # 100-share lots
            if w <= 0: continue
            pos[j] = dict(n=w / b, b=b, i=i, hi=b, out=False, end=min(r.end, r.i + r.cap - 1), trail=r.trail, k=r.k, w=w); cash -= w
        for j in list(pos):
            p = pos[j]; c = C_[i, j]; p["hi"] = max(p["hi"], c)
            if i >= p["end"] and TR[i, j] and not LD[i, j] and i > p["i"]: sell(i, j, c)                       # planned date: sold at that close
            elif c < p["hi"] * (1 - p["trail"]): p["out"] = True
        v = sum(p["n"] * C_[i, j] for j, p in pos.items()); eq.append(cash + v); expo.append(v / eq[-1])
    r = pd.Series(np.array(eq[1:]) / np.array(eq[:-1]) - 1, index=D[first:]); return r, pd.DataFrame(T, columns=["code", "k", "in", "out", "ret", "w"]), float(np.mean(expo))
def row(n, r, t, e): s = ix.stat(r); print(f"{n:34s} cagr {s['cagr']:+.1f} sh {s['sharpe']} dd {s['dd']} expo {e*100:.0f}% n{len(t)} win {(t.ret>0).mean()*100:.0f}% avg {t.ret.mean()*100:+.1f}", s["years"])
if __name__ == "__main__":
    s0 = "2023-07-20"
    for sl in (10, 20):
        for n, k in (("P gate ma5 60", dict(S=False, H=None)), ("P nogate ma5 60", dict(P=(.05, False, 60, .25), S=False, H=None)), ("S", dict(P=None, H=None)), ("H 8% 60d", dict(P=None, S=False)), ("H 8% gate", dict(P=None, S=False, H=(.08, 60, True))), ("P+S+H", {}), ("P(nogate)+S+H", dict(P=(.05, False, 60, .25))), ("P+S+H gate", dict(H=(.08, 60, True)))): row(f"{n} slots{sl}", *book(events(**k), sl, start=s0))
    for y, b in DH:
        for g in (False, True): row(f"H {y} {b} gate{g} from 2020-07", *book(events(P=None, S=False, H=(y, b, g)), 10, start="2020-07-01"))
