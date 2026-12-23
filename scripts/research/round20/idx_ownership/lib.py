"""Signal map and book simulator for IDX, long only, on panel.py's frames. Signals are read at the close of t and filled at the open of t+1."""
import csv
import numpy as np, pandas as pd, panel
BUY, SELL = .0015, .0025
def log(kind, name, setup, result):
    f = panel.H / "trials.csv"; new = not f.exists()
    with open(f, "a", newline="") as h:
        w = csv.writer(h); w.writerow(["kind", "name", "setup", "result"]) if new else None; w.writerow([kind, name, setup, result])
def run(m, s, name, rows, **k):
    """book + one line in trials.csv; returns daily returns."""
    r, t, to = book(m, s, **k); q = stat(r); rows.append(dict(name=name, cagr=float(q["cagr"]), sh=float(q["sh"]), dd=float(q["dd"]), to=round(to, 1), n=len(t), **{str(a)[2:]: b for a, b in q["yr"].items()}))
    log("book", name, " ".join(f"{a}={'yes' if hasattr(b, 'index') else b}" for a, b in k.items()), f"cagr {q['cagr']} sharpe {q['sh']} dd {q['dd']}"); return r
def tick(p): return np.select([p < 200, p < 500, p < 2000, p < 5000], [1, 2, 5, 10], 25).astype(float)

def fwd(m, k):
    """Open(t+1) to open(t+1+k), gross; names that cannot be bought at t+1 (no trade, locked up) are NaN; a name that stops trading keeps its last close."""
    O = m["O"].where(m["O"].notna(), m["C"]); e = m["O"].where(m["traded"] & ~m["lock_up"]).shift(-1); return O.shift(-1 - k) / e - 1

def smap(m, sig, name, ks=(5, 20, 60), minval=5e9, q=5, step=5, lo=None, hi=None, pr=True, gap=None, cut="2023-07"):
    """Quantile excess returns (against the same-day universe mean) and rank IC, every `step` sessions; t-stat on non-overlapping blocks of k."""
    sig = sig.reindex(columns=m["C"].columns); u = ((m["val20"] >= minval) & m["traded"] & (m["close"] >= 60)).reindex(sig.index) & sig.notna(); rows = []; s = sig.where(u)
    if lo: s = s[s.index >= lo]
    if hi: s = s[s.index < hi]
    s = s.iloc[::step] if not gap else s[s.notna().sum(axis=1) >= 4 * q]; r = s.rank(axis=1, pct=True)
    for k in ks:
        f = fwd(m, k).clip(-.9, 3).reindex(s.index).where(s.notna()); f = f[f.notna().sum(axis=1) >= 4 * q]; x = f.sub(f.mean(axis=1), axis=0); rr = r.reindex(f.index)
        ic = rr.corrwith(f.rank(axis=1), axis=1); b = max(1, int(np.ceil(k / (gap or step)))); qs = []
        for i in range(q):
            g = x.where((rr > i / q) & (rr <= (i + 1) / q)).mean(axis=1); qs.append(g)
        t = lambda g: (lambda h: h.mean() / h.std() * len(h) ** .5 if len(h) > 3 else np.nan)(g.groupby(np.arange(len(g)) // b).mean())
        top = qs[-1]; hal = [top[top.index < cut].mean() * 100, top[top.index >= cut].mean() * 100]
        rows.append(dict(sig=name, k=k, n=int(f.notna().sum(axis=1).mean()), days=len(f), ic=ic.mean() * 100, t_ic=t(ic), **{f"q{i+1}": g.mean() * 100 for i, g in enumerate(qs)}, t_top=t(top), t_bot=t(qs[0]), top_a=hal[0], top_b=hal[1]))
    d = pd.DataFrame(rows)
    log("map", name, f"minval={minval:g} q={q} step={step} {lo or ''}-{hi or ''}", "; ".join(f"k{a.k}: top {getattr(a, f'q{q}'):.2f}% t {a.t_top:.1f} ic {a.ic:.1f}" for a in d.itertuples()))
    if pr: print(d.round(2).to_string(index=False, header=pr != "nh"))
    return d

def book(m, score, n=10, every=20, minval=5e9, keep=2.0, gate=None, cost=1.0, eq0=1e8, start=None, off=0, w="eq", cap=.05, cash=0.0, lots=True):
    """Top-n of `score` (NaN = not wanted), refreshed every `every` sessions; a holding stays while its rank is within keep*n. Decided at close t, traded at open t+1
    with one tick a side, 100-share lots, 5% of 20-day median value, no buy on a locked or silent day; a sale that cannot trade waits. gate: bool series, False = go to cash."""
    D_ = m["C"].index; O, C, A, tr, lu, ld, V = (m[k].reindex(columns=score.columns).values for k in ("O", "C", "adj", "traded", "lock_up", "lock_dn", "val20")); S = score.reindex(D_).values
    u = (V >= minval) & tr; S = np.where(u, S, np.nan); i0 = D_.searchsorted(pd.Timestamp(start)) if start else int(np.argmax(np.isfinite(S).any(axis=1)))
    g = np.ones(len(D_), bool) if gate is None else gate.reindex(D_).fillna(False).values.astype(bool); money, pos, eq, want, tr_, turn = eq0, {}, [], None, [], 0.0; tk = lambda p, a: tick(p / a) * a * cost
    for i in range(i0, len(D_)):
        if want is not None:
            for j in [j for j in pos if j not in want]:
                if tr[i, j] and not ld[i, j] and O[i, j] > 0:
                    x = pos[j]; px = (O[i, j] - tk(O[i, j], A[i, j])) * (1 - SELL * cost); money += x["n"] * px; turn += x["n"] * px; tr_.append((j, D_[x["i"]], D_[i], px / x["px"] - 1)); del pos[j]
            new = [j for j in want if j not in pos]; val = money + sum(p["n"] * C[i - 1, j] for j, p in pos.items())
            for j in new:
                if len(pos) >= n: break
                if not (tr[i, j] and not lu[i, j] and O[i, j] > 0): continue
                px = (O[i, j] + tk(O[i, j], A[i, j])) * (1 + BUY * cost); sz = min(val / n, money, V[i - 1, j] * cap); lot = 100 / A[i, j] if lots else 1e-9; q = np.floor(sz / px / lot) * lot
                if q > 0: pos[j] = dict(n=q, px=px, i=i); money -= q * px; turn += q * px
        want = want if want is None or (want - set(pos)) == set() else want
        eq.append(money + sum(p["n"] * C[i, j] for j, p in pos.items())); money *= 1 + cash / 244
        if (i - i0 + off) % every == 0 or (not g[i] and pos) or (g[i] and i > 0 and not g[i - 1]):
            if not g[i]: want = set()
            else:
                o = np.argsort(-np.where(np.isfinite(S[i]), S[i], -np.inf)); o = [j for j in o[: int(n * keep) + 1] if np.isfinite(S[i, j])]; rk = {j: k for k, j in enumerate(o)}
                stay = [j for j in pos if j in rk and rk[j] < n * keep]; want = set(stay) | set([j for j in o if j not in stay][: max(0, n - len(stay))])
    e = pd.Series(eq, index=D_[i0:]); r = e.pct_change().fillna(e.iloc[0] / eq0 - 1); T = pd.DataFrame(tr_, columns=["j", "in", "out", "ret"]); T["code"] = [score.columns[j] for j in T.j]
    return r, T, turn / e.mean() / (len(e) / 244)

def stat(r, per=244):
    r = r.dropna(); e = (1 + r).cumprod(); y = len(r) / per
    return dict(cagr=round((e.iloc[-1] ** (1 / y) - 1) * 100, 1), sh=round(r.mean() / r.std() * per ** .5, 2), dd=round((1 - e / e.cummax()).max() * 100, 1), yr=((1 + r).groupby(r.index.year).prod().sub(1) * 100).round(0).astype(int).to_dict())
