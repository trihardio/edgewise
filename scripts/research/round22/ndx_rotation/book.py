"""The chain as one account. D[t] = the list wanted on the evening of session t (every start-day tranche with its own drift, summed). Orders are fixed that evening in shares and filled in session t+1, at the open or the close, 0.05% a side. -> data/book_D.npz"""
import functools
from sim import *
from chain import chain
SETS = {"6m": ["r126", "r126_21", "rm126"], "12m": ["r252_21", "sr252", "rm252", "rel252"], "all": ["r126", "r126_21", "rm126", "r252_21", "sr252", "rm252", "rel252", "hi252"]}
crank = pd.DataFrame(np.where(M, CAP, np.nan)).rank(axis=1, ascending=False).values; g2 = np.load(D / "feat2.npz"); ST = functools.lru_cache(None)(lambda k: rk(g2[k].astype("f8") if k in g2.files else k).astype("f4"))
OP = np.clip(np.nan_to_num(z["O"].astype("f8"), nan=1.), .5, 2.)          # open over close of the same day; 1 where no open is known (filled at the close)
def target(S, N, H, keep, how, start=2011, drop=()):
    S = np.where(M, S, np.nan); S[:, list(drop)] = np.nan; a0 = np.searchsorted(yr, start) - 1; off = range(5) if H == 5 else range(0, 21, 4) if H == 21 else range(0, 63, 12); W = np.zeros((T, K)); order = np.argsort(np.where(np.isfinite(S), -S, np.inf), 1, kind="stable")
    for o in off:
        hold = np.array([], int)
        for t in range(a0 + o, T, H):
            od = order[t]; n_ok = int(np.isfinite(S[t]).sum()); rank = np.full(K, 9999); rank[od[:n_ok]] = np.arange(n_ok); st = sorted([k for k in hold if rank[k] < keep], key=lambda k: rank[k])[:N]; new = np.array(st + [k for k in od[:min(n_ok, N + len(st))] if k not in st][:N - len(st)], int); wn = weights(t, new, how); e = min(T, t + H)
            W[t, new] += wn                                                      # evening t: the new list is wanted; it is bought in t+1 and drifts from t+2
            if e > t + 1: g = np.vstack([wn, np.cumprod(1 + R[t + 2:e, new], 0) * wn])[:e - t - 1]; W[t + 1:e, new] += g / g.sum(1, keepdims=True)
            hold = new
    return (W / len(off)).astype("f4")
@functools.lru_cache(None)
def version(v, drop=()):
    s, U, H, N, kf, how = v.split("|")[:6]; N, H = int(N), int(H); return np.mean([target(np.where(crank <= int(U), ST(k), np.nan), N, H, N * int(kf), how, drop=drop) for k in SETS[s]], 0)
def capped(W, cap, spill="names"):
    W = W.astype("f8").copy(); rest = np.zeros(len(W))
    if cap < 1:
        for _ in range(8):
            over = np.maximum(W - cap, 0).sum(1); W = np.minimum(W, cap)
            if spill == "QQQ": rest += over; break
            room = np.where((W > 0) & (W < cap - 1e-9), W, 0); s = room.sum(1); W += np.where(s[:, None] > 0, room / np.maximum(s, 1e-12)[:, None] * over[:, None], 0); rest += np.where(s > 0, 0, over)
    return W, rest
def trade(W, cap=1., cost=COST, fill="close", spill="names", scale=None, first=2014, band=.005, stop=None):
    """-> daily return, one-way turnover a year, average number of names. band: a difference under half a point of the account is left alone. stop: sell a name at the close after it closes this far under its best close since bought; not bought again for 10 sessions."""
    W, rest = capped(W, cap, spill)
    if scale is not None: W *= scale[:, None]; rest = rest * scale
    out, to, cnt = np.zeros(T), np.zeros(T), np.zeros(T); a = np.searchsorted(yr, first); h = np.zeros(K); hq = 0.; ban = np.zeros(K, int)
    for t in range(a, T):
        want, wq = W[t - 1].copy(), rest[t - 1]
        if stop: want[ban > 0] = 0; ban = np.maximum(ban - 1, 0)
        d = want - h; d[(np.abs(d) < band) & (want > 0)] = 0; dq = wq - hq if abs(wq - hq) > band or wq == 0 else 0.                # evening of t-1, in shares of the account then
        on = (1 + R[t]) * OP[t] - 1 if fill == "open" else R[t]; onq = 0. if fill == "open" else qqq[t]
        paid = (d * (1 + on)).sum() + dq * (1 + onq); c = cost * (np.abs(d) * (1 + on)).sum() + cost * abs(dq) * (1 + onq); cash = (1 - h.sum() - hq) * (1 + bil[t]) - paid - c; v = (h + d) * (1 + R[t]); v = np.where(np.abs(v) < 1e-9, 0, v); vq = (hq + dq) * (1 + qqq[t]); E = v.sum() + vq + cash; out[t] = E - 1; to[t] = np.abs(d).sum() + abs(dq); h, hq = v / E, vq / E; cnt[t] = (h > .005).sum()
        if stop: DDN[:] = np.where(h > 0, np.minimum(0, DDN + np.log1p(R[t])), 0); hit = DDN < np.log(1 - stop); ban[hit] = 10; DDN[hit] = 0
    s = slice(a, T); return out, to[s].mean() * 126, cnt[s].mean()
PK, DDN = np.zeros(K), np.zeros(K)
def picked(k=5, how="sharpe", pool="stock"):
    v = np.load(D / "votes.npz"); nm = v["nm"].astype(str); ix = np.array([n.endswith(pool) for n in nm]); return chain(v["X"][ix].astype("f8"), nm[ix], 2014, k, how, 2011)
def assemble(p, drop=()):
    """D for the chain: the versions chosen in January y give the orders from the last evening of the year before"""
    W = np.zeros((T, K), "f4")
    for y, vs in p.items(): a, b = np.searchsorted(yr, y) - 1, np.searchsorted(yr, y + 1) - (y < 2026); W[a:b] = np.mean([version(x, drop)[a:b] for x in vs], 0)
    return W
def line(nm, r, extra="", a=2014, b=2026): s = stats(r, *span(a, b)); print(f"{nm:34s} {s['cagr']:5.1f}% sh {s['sh']:.2f} dd {s['dd']:.0f} alpha {s['alpha']:.1f} t {s['t']:.1f} over {s['over']:.1f} {extra}", flush=True); return s
if __name__ == "__main__":
    r0, p = picked(); line("QQQ", qqq); line("chain as in votes.py", r0); W = assemble(p); np.savez(D / "book_D.npz", W=W); r, to, n = trade(W); line("one account, close of the next day", r, f"turnover {to:.1f} a year, names {n:.1f}, largest name {W[W.any(1)].max(1).mean():.2f}")
    for lab, kw in (("double costs", dict(cost=2 * COST)), ("next open instead of close", dict(fill="open")), ("cap 35%", dict(cap=.35)), ("cap 25%", dict(cap=.25)), ("cap 20%", dict(cap=.20)), ("cap 25%, rest in QQQ", dict(cap=.25, spill="QQQ")), ("cap 20%, rest in QQQ", dict(cap=.20, spill="QQQ")), ("cap 15%, rest in QQQ", dict(cap=.15, spill="QQQ")), ("stop 15%", dict(stop=.15)), ("stop 20%", dict(stop=.20)), ("stop 25%", dict(stop=.25)), ("stop 30%", dict(stop=.30))):
        PK[:] = 0; DDN[:] = 0; r, to, n = trade(W, **kw); line(lab, r, f"turnover {to:.1f}, names {n:.1f}")
    log("one account", 12, "cap, spill, stop, fill and cost checks on the chain", "see NOTES")
