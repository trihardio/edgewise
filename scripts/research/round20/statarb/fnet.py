"""Crash Net, exact simulator from raw 15-minute bars. Every R bars an order to buy each coin at open*(1-m*v) is placed (v = hourly volatility of the
last 30 days, known at the day's start) and stays for R bars. Fill: the bar's low must trade 0.1% through it, at the order's price.
Exit: market order at the open H bars after the fill bar, or a resting sell at f+tp*(open-f). One position a coin. Weight 1/top each."""
from q15 import *
from grid import st, yrs, log
TV = L("tv"); RK = pd.DataFrame(L("dqv").T).rolling(14, min_periods=10).median().shift(1).rank(axis=1, ascending=False).to_numpy().T; MEME = C.cls.to_numpy() == "meme"
def coins(top=100): return [i for i in range(N) if not MEME[i] and (U[i] & (RK[i] <= top)).any()]
def run(params, top=100, k=1.0, thru=.001, uni_=None, bars_=bars, cost=None, maker=.0002, ids=None, tv_=None, tn=T4, fund=True, lat=0):
    """params: list of (m, R, off, H, tp). Returns {param: (daily pnl on weight 1/top, worst intraday mark, trades)}. lat = the order is priced from the open `lat` bars before it goes out (a slow bot)."""
    out = {p: [np.zeros(tn+400), np.zeros(tn+400), []] for p in params}; U_ = (U & (RK <= top)) if uni_ is None else uni_; V = TV if tv_ is None else tv_; F_ = L("fund", "r") if fund else None
    for i in (coins(top) if ids is None else ids):
        d = bars_(i); o, h, l, c = (d[x].to_numpy(np.float64) for x in ("open", "high", "low", "close")); u = np.repeat(U_[i], 96) & np.isfinite(o); v = np.repeat(V[i], 96); cf = pd.Series(c).ffill().to_numpy(); co = (COST[i] if cost is None else cost)*k
        fh = np.concatenate([[0], np.cumsum(np.nan_to_num(np.asarray(F_[i])), dtype=np.float64)]) if fund else None
        for p in params:
            m, R, off, H, tp = p; ref = np.arange(tn)-((np.arange(tn)-off) % R); ref = np.maximum(ref, 0); rp = np.maximum(ref-lat, 0); f = o[rp]*(1-m*v[ref]); ok = u[ref] & np.isfinite(f) & (f < o[ref]*.999) & (m*v[ref] >= .015) & (m*v[ref] < .8)
            hit = np.flatnonzero(ok & (l < f*(1-thru))); hit = hit[(hit > 200) & (hit < tn-H-2)]; free = 0; pnl, low, tr = out[p]
            for t in hit:
                if t < free or ref[t] < free-1: continue      # an order is only out for a coin that is flat when the block starts
                e = t+1+H; px = np.where(np.isfinite(o[t+1:e+1]), o[t+1:e+1], cf[t:e]); ff = f[t]; mk = False; j = H
                if tp is not None:
                    q = np.flatnonzero(h[t+1:e] >= (ff+tp*(o[rp[t]]-ff))*(1+thru))
                    if len(q): j, mk = int(q[0])+1, True
                x = px[:j+1].copy() if not mk else np.append(px[:j], ff+tp*(o[rp[t]]-ff)); g = np.diff(np.append(1., x/ff))/top; g[0] -= maker*k/top; g[-1] -= (maker*k if mk else co)*x[-1]/ff/top
                if fund: a, b = t//4+1, (t+j)//4+1; fr = fh[min(b, T)]-fh[min(a, T)]; g[-1] -= fr/top
                pnl[t:t+len(g)] += g; w = l[t:t+len(g)]/ff-1; low[t:t+len(g)] += np.nan_to_num(np.minimum(w, 0))/top; tr.append((t, i, j, (g.sum())*top, l[t]/ff-1, o[ref[t]], ff)); free = t+1+j
    r = {}
    for p, (pnl, low, tr) in out.items(): r[p] = (pnl[:tn].reshape(-1, 96).sum(1), low[:tn].reshape(-1, 96).min(1), pd.DataFrame(tr, columns="t i j r low ref f".split()))
    return r
def line(fam, ver, x, a=2020, lo=60, pr=True):
    d, w, r = x; c, sr, dd = st(d[lo:]); g = r.groupby(r.t//96).r.mean(); s = f"{ver:34s} {c:5.1f}% SR {sr:4.2f} dd {dd:4.1f} wd {d.min()*100:5.1f} low {w.min()*100:4.0f} n {len(r)}/{len(g)}d {r.r.mean()*1e4:.0f}bp win {(r.r > 0).mean()*100:.0f}% | {yrs(d, a)}"
    if pr: print(s)
    log([(fam, ver, "", round(c, 2), round(sr, 3), round(dd, 1), len(r), f"mean {r.r.mean()*1e4:.0f}bp days {len(g)} low {w.min()*100:.0f}% | "+yrs(d, a))])
if __name__ == "__main__":
    P = [(m, R, 0, 16, None) for m in (7, 10, 14) for R in (1, 2, 4, 16)]+[(10, 4, o, 16, None) for o in (1, 2, 3)]+[(10, 1, 0, 16, .8), (10, 4, 0, 16, .8)]
    x = run(P)
    for p in P: line("fnet", str(p), x[p])
    d, w, r = x[(10, 1, 0, 16, None)]; r.to_parquet(D/"trades_m10.parquet")
    for day in ("2021-05-19", "2024-03-05", "2024-01-03", "2025-10-10"):
        q = r[r.t//96 == np.searchsorted(days, pd.Timestamp(day, tz="UTC"))]; print(day, len(q), "fills; bars", {str(ix[t])[11:16]: int(n) for t, n in q.t.value_counts().sort_index().items()} if len(q) else "", "mean", round(q.r.mean(), 3), [(SYM[a.i], round(a.ref, 4), round(a.f, 4), round(a.r, 2)) for a in q.head(4).itertuples()])
