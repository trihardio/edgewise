"""Shared simulator. A score is known on the evening of session t; the trade is at the close of t+1; 0.05% a side; weights drift between rebalances; one account for every possible start day."""
import csv, numpy as np, pandas as pd, warnings
from pathlib import Path
from walk import D
warnings.filterwarnings("ignore"); z = np.load(D / "ndx.npz"); days, M, R, NAME, qqq, spy, bil = (z[k] for k in ("days", "M", "R", "name", "qqq", "spy", "bil")); R = np.clip(R.astype("f8"), -.95, 5); T, K = R.shape; yr = days.astype("datetime64[Y]").astype(int) + 1970
f = np.load(D / "feat.npz"); COST = .0005; LOG = Path(__file__).parent / "trials.csv"
def F(k): return f[k].astype("f8")
def rk(k):
    """rank among that evening's members, -1 to 1; missing = 0 (the middle)"""
    a = F(k) if isinstance(k, str) else k; r = pd.DataFrame(np.where(M, a, np.nan)).rank(axis=1); n = r.notna().sum(axis=1).values[:, None]; return np.nan_to_num((2 * (r.values - .5) / np.maximum(n, 1) - 1))
def comp(ks): return sum(rk(k[1:]) * -1 if k[0] == "-" else rk(k) for k in ks) / len(ks)
VOL = F("vol63"); CAP = np.exp(F("lmc")); CAP = np.where(np.isfinite(CAP), CAP, np.nanmedian(np.where(M, CAP, np.nan), axis=1)[:, None])
def weights(t, h, how):
    if not len(h): return np.array([])
    if how == "eq": w = np.ones(len(h))
    elif how == "iv": w = 1 / np.maximum(np.nan_to_num(VOL[t, h], nan=.03), .005)
    elif how == "cap": w = CAP[t, h]
    elif how == "scap": w = CAP[t, h] ** .5
    w = np.nan_to_num(w, nan=np.nanmedian(w)); w = w / w.sum(); cap = max(.25, 1.5 / len(h))          # no name above a quarter
    for _ in range(5):
        o = w > cap
        if not o.any() or o.all(): break
        w[o] = cap; w[~o] *= (1 - cap * o.sum()) / w[~o].sum()
    return w
def run(S, N=10, H=21, keep=None, how="eq", start=2011, offs=None, cost=COST, picks=None):
    """-> (T, offsets) daily returns of the stock sleeve, always invested; keep = rank a held name may fall to before it is sold"""
    S = np.where(M, S, np.nan); a0 = np.searchsorted(yr, start) - 1; offs = range(H) if offs is None else offs; out = np.zeros((T, len(offs))); keep = keep or N; turn = 0; reb = 0
    order = np.argsort(np.where(np.isfinite(S), -S, np.inf), 1, kind="stable")
    for oi, o in enumerate(offs):
        hold = np.array([], int); w = np.array([])
        for t in range(a0 + o, T - 1, H):
            od = order[t]; n_ok = int(np.isfinite(S[t]).sum()); rank = np.full(K, 9999); rank[od[:n_ok]] = np.arange(n_ok); st = [k for k in hold if rank[k] < keep]; st = sorted(st, key=lambda k: rank[k])[:N]
            new = st + [k for k in od[:min(n_ok, N + len(st))] if k not in st][:N - len(st)]; new = np.array(new, int); wn = weights(t, new, how); old = dict(zip(hold, w)); tr = sum(abs(x - old.pop(k, 0)) for k, x in zip(new, wn)) + sum(old.values())
            if picks is not None: picks.append((t, o, new, wn))
            e = min(T - 1, t + 1 + H); g = np.cumprod(1 + R[t + 2:e + 1, new], 0) * wn; v = np.r_[1, g.sum(1)] if len(g) and len(new) else np.ones(max(len(g), 0) + 1); r = v[1:] / v[:-1] - 1; out[t + 2:e + 1, oi] = r; out[t + 1, oi] -= tr * cost; turn += tr; reb += 1
            hold = new; w = g[-1] / g[-1].sum() if len(g) and len(new) else wn
    run.turn = turn / reb * 252 / H / 2; return out
def ann(r): return (1 + r).prod() ** (252 / len(r)) - 1
def stats(r, a=None, b=None):
    """r (days, accounts) or (days,) -> averages over the accounts: CAGR, Sharpe over bills, worst fall, alpha and t against QQQ, QQQ at the same swings"""
    r = r[:, None] if r.ndim == 1 else r; s = slice(a, b); r, q, c = r[s], qqq[s], bil[s]; x = r - c[:, None]; y = q - c; sh = x.mean(0) / x.std(0) * 252 ** .5; be = ((x - x.mean(0)) * (y - y.mean())[:, None]).mean(0) / y.var(); al = x.mean(0) - be * y.mean(); e = x - be * y[:, None] - al; ta = al / (e.std(0) / len(q) ** .5); eq = np.cumprod(1 + r, 0); dd = (1 - eq / np.maximum.accumulate(np.maximum(eq, 1), 0)).max(0); k = x.std(0) / y.std(); qk = np.array([ann(c + kk * y) for kk in k])
    cg = np.array([ann(r[:, i]) for i in range(r.shape[1])]); return dict(cagr=100 * cg.mean(), lo=100 * cg.min(), hi=100 * cg.max(), sh=sh.mean(), dd=100 * dd.mean(), alpha=25200 * al.mean(), t=ta.mean(), beta=be.mean(), qqq_same=100 * qk.mean(), over=100 * (cg - qk).mean())
def span(a, b): return np.searchsorted(yr, a), np.searchsorted(yr, b + 1)
def years(r, a=2011): r = r[:, None] if r.ndim == 1 else r; return {int(y): round(100 * float(((1 + r[yr == y]).prod(0) - 1).mean()), 1) for y in range(a, 2027)}
def log(idea, n, what, result):
    new = not LOG.exists()
    with open(LOG, "a", newline="", encoding="utf-8") as h: w = csv.writer(h); [w.writerow(["idea", "versions", "what", "result"])] if new else None; w.writerow([idea, n, what, result])
def show(nm, r, **k): s = stats(r, *span(k.get("a", 2011), k.get("b", 2026))); print(f"{nm:34s}" + " ".join(f"{q} {v:.{2 if q in ('sh', 't', 'beta') else 1}f}" for q, v in s.items()), flush=True); return s
