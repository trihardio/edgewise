"""Another-listing fade: short a coin whose perp is already old when the calendar says it is being listed on one more exchange. Yearly choice among the versions, luck checks, costs."""
import heapq, itertools; from cc import *
fst = np.array([hour(t) for t in C.first_traded_bar]); KR = "Upbit|Bithumb|Coinbase"
def load():
    z = pd.read_parquet(D / "calx.parquet"); z = z[(z.cat == "listing") & ~z.title.str.contains("delist", case=False)].copy(); z["h"] = z.pubh; z["age"] = (z.h - fst[z.i.values]) / 24; z["kr"] = z.title.str.contains(KR, case=False); z["dd"] = z.h // 24
    g = z.sort_values("h").groupby(["i", "dd"]).agg(h=("h", "min"), age=("age", "first"), kr=("kr", "any"), title=("title", "first")).reset_index(); return panel(g)
AG = (14, 45, 120); VN = ("all", "no Korea or Coinbase"); RU = ("any", "up24", "up72"); HS = (72, 168, 336); HG = ("majors", "alts"); G = list(itertools.product(AG, VN, RU, HS, HG)); _t = {}
def tr(i, h, H, hg, stop=None):
    k = (i, h, H, hg, stop)
    if k not in _t:
        g = trade(i, h, H, -1, hg, 0., stop); _t[k] = None if g is None else (h // 24, np.pad(g, (h % 24, -(h % 24 + len(g)) % 24)).reshape(-1, 24).sum(1), g.sum())
    return _t[k]
def pick(e, c): q = e[e.age >= c[0]]; q = q[~q.kr] if c[1] != "all" else q; return q[q.p24 > 0] if c[2] == "up24" else q[q.p72 > 0] if c[2] == "up72" else q
def bk(q, H, hg, w=.1, mult=1., late=0, stop=None, T=None):
    x = np.zeros(ND + 20); o = []; tot = 0.; last = {}; hc = .0007 if hg == "majors" else .0012
    for i, h in zip(q.i.values.tolist(), (q.h.values + late).tolist()):
        if h < 200 or h + H > NH - 30 or last.get(i, -1) > h: continue
        while o and o[0][0] <= h: tot -= heapq.heappop(o)[1]
        k = min(w, 1 - tot)
        if k < .02: continue
        r = tr(i, h, H, hg, stop)
        if r is None: continue
        d, a, s = r; c = (COST[i] + hc) * mult; x[d:d + len(a)] += k * a; x[d] -= k * c; x[d + len(a) - 1] -= k * c; heapq.heappush(o, (h + H, k)); tot += k; last[i] = h + H
        if T is not None: T.append((h, s - 2 * c, i))
    return x[:ND]
def mat(e, **kw): return np.array([bk(pick(e, c).sort_values("h"), c[3], c[4], **kw) for c in G])
if __name__ == "__main__":
    e = load(); y0 = max(2022, int(e.groupby("y").size().loc[lambda s: s >= 40].index[0]) + 1); print(len(e), "coin days", e.groupby("y").size().to_dict()); A = mat(e); a0 = np.flatnonzero(np.abs(A).sum(0) > 0)[0]; Y = YR[YR >= y0]
    sh = A[:, a0:].mean(1) / A[:, a0:].std(1) * 365 ** .5; print("versions", len(G), "share positive", (sh > 0).mean().round(2), "median Sharpe", np.median(sh).round(2))
    for k in np.argsort(-sh)[:6]: T = []; bk(pick(e, G[k]).sort_values("h"), G[k][3], G[k][4], T=T); tline(np.array(T), str(G[k])); print("     ", round(sh[k], 2), {k_: float(v) for k_, v in yrs(A[k], YR).items() if v})
    for K in (1, 5, 10, len(G)): r, pk = roll(A, y0, K, a0); print("ROLL", K, st(r), {k: float(v) for k, v in yrs(r, Y).items()})
    r, pk = roll(A, y0, 5, a0); print("picks", {y: [G[j] for j in p[:2]] for y, p in pk.items()}); pd.DataFrame(dict(date=day[YR >= y0].strftime("%Y-%m-%d"), ret=r)).to_csv(D / "list2_ret.csv", index=False); real = np.prod(1 + r) - 1
    for nm, kw in (("costs x2", dict(mult=2.)), ("1 h late", dict(late=1)), ("12 h late", dict(late=12)), ("24 h late", dict(late=24)), ("stop 30%", dict(stop=.3))): q, _ = roll(mat(e, **kw), y0, 5, a0); print("  ", nm, st(q), {k: float(v) for k, v in yrs(q, Y).items()}, flush=True)
    rng = np.random.default_rng(5); lk = []
    for _ in range(30):
        q = e.copy(); q["h"] = q.h + rng.choice([-1, 1], len(q)) * rng.integers(15 * 24, 75 * 24, len(q)); q["age"] = (q.h - fst[q.i.values]) / 24; q = q[(q.age > 14) & (q.h < NH - 400)]; q = panel(q[["i", "h", "age", "kr"]]); lk.append(np.prod(1 + roll(mat(q), y0, 5, a0)[0]) - 1); [_t.pop(k) for k in list(_t) if len(_t) > 60000]
    print("LUCK, same coins 15 to 75 days away: mean", round(100 * np.mean(lk), 1), "95th", round(100 * np.quantile(lk, .95), 1), "best", round(100 * max(lk), 1), "real", round(100 * real, 1))
