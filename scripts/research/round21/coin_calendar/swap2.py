"""Swap Reopen Fade. An exchange closes a coin for a token swap, migration or rebrand, swaps the balances, and says 'completed'. Short the perp at the first full hour after that notice, hedged. Yearly choice, luck, costs, lateness."""
import itertools, heapq; import svc1; from svc1 import *
fst = np.array([hour(t) for t in C.first_traded_bar]); HS = (72, 168, 336); HG = ("majors", "alts", "none"); SZ = ("eq", "vol"); FL = ("any", "perp 30 d old", "not down 10% in 24 h", "Binance or KuCoin"); G = list(itertools.product(FL, HS, HG, SZ)); W0 = .25; _t = {}
def events(kinds=("swap",), done=True):
    q = e[e.kind.isin(kinds) & (e.done == done)]; q = ok(panel(first(q))); q["age"] = (q.h - fst[q.i.values]) / 24; q = q[[np.isfinite(arr(int(i))[0][int(h)]) for i, h in zip(q.i, q.h)]]; return q.sort_values("h").reset_index(drop=True)
FN = {"any": lambda q: q, "perp 30 d old": lambda q: q[q.age >= 30], "not down 10% in 24 h": lambda q: q[~(q.p24 < -.1)], "Binance or KuCoin": lambda q: q[q.src.isin(["binance", "kucoin"])]}
def tr(i, h, H, hg, stop=None):
    k = (i, h, H, hg, stop)
    if k not in _t:
        o = arr(i)[0]; v = np.nanstd(np.diff(np.log(o[max(0, h - 168):h + 1]))) * 24 ** .5 if np.isfinite(o[max(0, h - 168):h + 1]).sum() > 24 else .08; g = trade(i, h, H, -1, hg, 0., stop); _t[k] = None if g is None else (h // 24, np.pad(g, (h % 24, -(h % 24 + len(g)) % 24)).reshape(-1, 24).sum(1), g.sum(), float(v))
    return _t[k]
def bk(q, H, hg, sz, mult=1., late=0, stop=None, T=None, w=W0):
    x = np.zeros(ND + 20); o = []; tot = 0.; hc = dict(majors=.0007, alts=.0012, none=0.)[hg]
    for i, h in zip(q.i.values.tolist(), (q.h.values + late).tolist()):
        if h + H > NH - 30: continue
        while o and o[0][0] <= h: tot -= heapq.heappop(o)[1]
        r = tr(i, h, H, hg, stop)
        if r is None: continue
        d, a, s, v = r; k = min(w if sz == "eq" else min(1.2 * w, w * .06 / max(v, .02)), 1 - tot)
        if k < .02: continue
        c = (COST[i] + hc) * mult; x[d:d + len(a)] += k * a; x[d] -= k * c; x[d + len(a) - 1] -= k * c; heapq.heappush(o, (h + H, k)); tot += k
        if T is not None: T.append((h, s - 2 * c, i))
    return x[:ND]
def mat(q, **kw): return np.array([bk(FN[c[0]](q), c[1], c[2], c[3], **kw) for c in G])
P = lambda d: {k: float(v) for k, v in d.items()}
if __name__ == "__main__":
    y0 = 2022; Y = YR[YR >= y0]; a0 = np.flatnonzero(YR == 2020)[0] + 60
    for nm, q in (("SWAP completed", events()), ("SWAP, UPGRADE, DEPOSITS open again", events(("swap", "up", "dep")))):
        A = mat(q); sh = A[:, a0:].mean(1) / (A[:, a0:].std(1) + 1e-9) * 365 ** .5; print("=====", nm, len(q), "events", q.groupby("y").size().to_dict(), "| versions", len(G), "positive", (sh > 0).mean().round(2), "median Sharpe", np.median(sh).round(2))
        for H in HS:
            for hg in HG: T = []; bk(q, H, hg, "eq", T=T, w=.05); tline(np.array(T), f"  {H}h {hg}")
        T = []; bk(q, 168, "majors", "eq", T=T, w=.05); T = np.array(T); s = np.sort(T[:, 1]); print("  168h: median", round(100 * np.median(s), 2), "without the best 5", round(100 * s[:-5].mean(), 2), "worst", s[:4].round(2).tolist(), "by year", P((100 * pd.Series(T[:, 1]).groupby(YR[(T[:, 0] // 24).astype(int)]).mean()).round(1)))
        for K in (1, 5, 10, len(G)): r, pk = roll(A, y0, K, a0); print("  ROLL", K, st(r), P(yrs(r, Y)))
        r, pk = roll(A, y0, 5, a0); real = np.prod(1 + r) - 1; print("  picks", {y: G[p[0]] for y, p in pk.items()}); yy = P(yrs(r, Y)); b = max(yy, key=yy.get); print("  without", b, st(r[Y != b])); pd.DataFrame(dict(date=day[YR >= y0].strftime("%Y-%m-%d"), ret=r)).to_csv(D / ("swap2_ret.csv" if nm.endswith("completed") else "reopen_ret.csv"), index=False)
        for lab, kw in (("costs x2", dict(mult=2.)), ("1 h late", dict(late=1)), ("6 h late", dict(late=6)), ("24 h late", dict(late=24)), ("stop 25%", dict(stop=.25))): x, _ = roll(mat(q, **kw), y0, 5, a0); print(f"    {lab:10s}", st(x), P(yrs(x, Y)))
        rng = np.random.default_rng(4); lk = []
        for _ in range(60):
            z = q.copy(); z["h"] = np.clip(z.h + rng.choice([-1, 1], len(z)) * rng.integers(20 * 24, 120 * 24, len(z)), 300, NH - 400); z = z[[np.isfinite(arr(int(i))[0][int(h)]) for i, h in zip(z.i, z.h)]]; z = z.drop(columns=[c for c in z if re.match(r"[prf]\d", c)] + ["d", "y"]); z = panel(z); z["age"] = (z.h - fst[z.i.values]) / 24; lk.append(np.prod(1 + roll(mat(z.sort_values("h")), y0, 5, a0)[0]) - 1)
            if len(_t) > 60000: _t.clear()
        print("  LUCK same coins, other days: mean", round(100 * np.mean(lk), 1), "95th", round(100 * np.quantile(lk, .95), 1), "best", round(100 * max(lk), 1), "real", round(100 * real, 1), flush=True)
