"""Reviewer's own carry engine: any number of versions in ONE account. Each version owns 1/K of the account for sizing; the margin
test of an exchange covers all pairs together; opposite trades of two versions in the same pair on one day are netted.
Data panels: round 20 (raw daily bars, funding, T-bills). Decide and fill at 00:00 UTC of day d with bars closed before it."""
import itertools
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
D = ROOT / "scripts/research/round20/carry/data"
SPOTS, PERPS = ("spot", "gs", "bs"), ("bn", "by", "hl")
rd = lambda v, f: pd.read_parquet(D / f"p_{v}_{f}.parquet").astype(float)
raw = {(v, f): rd(v, f) for v in SPOTS for f in "ocq"} | {(v, f): rd(v, f) for v in PERPS for f in "ohcfq"}
for (v, f), x in pd.read_pickle(ROOT / "scripts/research/round20/review_carry/data/dec_patch.pkl").items():  # December bars the lab lacked
    raw[v, f] = raw[v, f].combine_first(x.astype(float).reindex(raw[v, f].index).reindex(columns=[c for c in x if c in raw[v, f]]))
DAYS = raw["bn", "o"].index
COINS = sorted({c for v in SPOTS for c in raw[v, "o"]} & {c for v in PERPS for c in raw[v, "o"]})
A = {k: x.reindex(index=DAYS, columns=COINS).to_numpy() for k, x in raw.items()}
for v in SPOTS + PERPS:   # 30-day median volume, known the evening before
    A[v, "m"] = pd.DataFrame(A[v, "q"]).rolling(30, min_periods=20).median().shift(1).to_numpy()
t = pd.read_parquet(D / "tbill.parquet").tbill; t.index = pd.DatetimeIndex(t.index).tz_localize("UTC") if t.index.tz is None else t.index
TB = t.shift(1).reindex(DAYS, method="ffill").to_numpy() / 36500
MAJ = np.array([c in ("BTC", "ETH", "BNB", "SOL", "XRP") for c in COINS]); M = 1 / 3; CAP = 1 + M
FS, SS, FP = dict(spot=10, gs=20, bs=10), dict(spot=10, gs=35, bs=20), dict(bn=5, by=5.5, hl=4.5)
KEYS = [(s, p) for s in SPOTS for p in PERPS]
SETTINGS = list(itertools.product((7, 14, 30), (10, 20), (10, 20, 40), (0., .5), (False, True)))


def one_way(k, mult):
    s, p = KEYS[k]; ss = np.where(MAJ & (s == "spot"), 2, SS[s]); sp = np.where(MAJ, 2, 10)
    return mult * (FS[s] + ss + FP[p] + sp) / 1e4


class Prep:
    """Signals for one N, one delay: signal by venue, best pair and its net edge for a hold."""
    def __init__(self, N, mult=1., lag=0, close_gap=.03):
        self.cost = np.array([one_way(k, mult) for k in range(len(KEYS))]); self.sig = {}
        for p in PERPS:
            f = pd.DataFrame(A[p, "f"]); x = np.fmin(f.rolling(3, min_periods=3).mean(), f.rolling(N, min_periods=N).mean()).where(f.notna())
            self.sig[p] = x.shift(1 + lag).to_numpy()
        self.ok = []; sh = lambda x, n: pd.DataFrame(x).shift(n).to_numpy()
        for s, p in KEYS:
            with np.errstate(all="ignore"):
                gap = np.abs(sh(A[p, "c"], 1 + lag) / sh(A[s, "c"], 1 + lag) - 1) < close_gap
                self.ok.append((sh(A[p, "m"], lag) > 5e6) & (sh(A[s, "m"], lag) > 5e5) & gap & (A[s, "o"] > 0) & (A[p, "o"] > 0))
        self.edge = {}

    def best(self, hold):
        if hold not in self.edge:
            E = np.stack([np.where(self.ok[k], self.sig[p] * hold - 2 * self.cost[k] - (TB * hold * CAP)[:, None], -9.) for k, (s, p) in enumerate(KEYS)])
            E = np.where(np.isnan(E), -9., E); self.edge[hold] = E.argmax(0), E.max(0)
        return self.edge[hold]


PRE = {}
def prep(N, mult=1., lag=0):
    return PRE.setdefault((N, mult, lag), None) or PRE.__setitem__((N, mult, lag), Prep(N, mult, lag)) or PRE[N, mult, lag]


def account(plan, t0, t1="2026-12-21", mult=1., lag=0, dead="prev", net=True, log=None):
    """plan: {year: [settings]}; returns the daily series, labelled by the day the money was earned."""
    i0, i1 = DAYS.get_loc(pd.Timestamp(t0, tz="UTC")), DAYS.get_loc(pd.Timestamp(t1, tz="UTC"))
    eq, H, out, orders = 1., [], [], 0
    for d in range(i0, i1 + 1):
        r_day = 0.
        if d > i0:
            y = d - 1; used = sum(h["q"] * (h["S"] + M * h["P"]) for h in H); pnl = max(eq - used, 0) * TB[y]; loss, mar = {}, {}
            for h in H:
                hi = A[h["p"], "h"][y, h["c"]]; hi = max(hi, h["P"]) if hi > 0 else h["P"]; h["bad"] = h["q"] * (hi - h["P"])
                loss[h["p"]] = loss.get(h["p"], 0) + h["bad"]; mar[h["p"]] = mar.get(h["p"], 0) + h["q"] * h["P"] * M
            forced = set()
            for p in loss:
                for h in sorted((h for h in H if h["p"] == p), key=lambda h: -h["bad"]):
                    if loss[p] <= .9 * mar[p]: break
                    forced.add(id(h)); loss[p] -= h["bad"]; mar[p] -= h["q"] * h["P"] * M
            keep = []
            for h in H:
                So, Po = A[h["s"], "o"][d, h["c"]], A[h["p"], "o"][d, h["c"]]; gone = not (So > 0 and Po > 0); f = A[h["p"], "f"][y, h["c"]]; f = 0. if np.isnan(f) else f
                if gone and dead == "prev": So, Po, f = h["S"], h["P"], 0.
                elif gone:
                    So = A[h["s"], "c"][y, h["c"]]; Po = A[h["p"], "c"][y, h["c"]]; So = So if So > 0 else h["S"]; Po = Po if Po > 0 else h["P"]
                g = h["q"] * (So - h["S"] - Po + h["P"] + f * h["P"])
                if id(h) in forced: g = min(g, 0) - .04 * h["q"] * h["P"]
                if log is not None: log.append((DAYS[y], COINS[h["c"]], h["s"], h["p"], g / eq, h["S"], So, h["P"], Po, f, gone, id(h) in forced))
                h["S"], h["P"] = So, Po; pnl += g
                if gone or id(h) in forced: pnl -= h["pre"].cost[h["k"], h["c"]] * h["q"] * So; orders += 1
                else: keep.append(h)
            H = keep; r_day = pnl / eq; eq += pnl
        T = {}   # today's trades by pair: net and gross value of coin bought
        def deal(k, c, value):
            a = T.setdefault((k, c), [0., 0.]); a[0] += value; a[1] += abs(value)
        vers = plan(DAYS[d]) if callable(plan) else plan[DAYS[d].year]; K = len(vers); new = []
        for h in H:
            if h["v"] not in vers: deal(h["k"], h["c"], -h["q"] * h["S"])
        for v in vers:
            N, slots, hold, leave, swap = v; pre = prep(N, mult, lag); k_, e_ = pre.best(hold); own = eq / K; slot = own / slots; fee = 0.
            mine = [h for h in H if h["v"] == v]; z = lambda h: np.nan_to_num(pre.sig[h["p"]][d, h["c"]])
            room = lambda h: h["q"] * (h["S"] + M * h["P"]); c1 = lambda h: pre.cost[h["k"], h["c"]]
            for h in list(mine):
                if pre.sig[h["p"]][d, h["c"]] < leave * TB[d] * CAP:
                    x = h["q"] * h["S"]; deal(h["k"], h["c"], -x); fee += c1(h) * x; mine.remove(h)
            for h in mine:
                u = room(h)
                if u > 1.35 * h["u0"] and u > slot:
                    h["u0"] = max(slot, h["u0"]); q = h["q"] * h["u0"] / u; x = (h["q"] - q) * h["S"]; deal(h["k"], h["c"], -x); fee += c1(h) * x; h["q"] = q
            used = sum(map(room, mine))
            if used > own - fee:
                f = (own - fee) / used
                for h in mine:
                    x = h["q"] * (1 - f) * h["S"]; deal(h["k"], h["c"], -x); fee += c1(h) * x; h["q"] *= f; h["u0"] = min(h["u0"], room(h))
                used *= f
            def buy(c, size):
                nonlocal fee
                k = k_[d, c]; s, p = KEYS[k]; So, Po = A[s, "o"][d, c], A[p, "o"][d, c]; q = size / (So + M * Po)
                deal(k, c, q * So); fee += pre.cost[k, c] * q * So; mine.append(dict(v=v, k=k, s=s, p=p, c=c, q=q, S=So, P=Po, u0=size, pre=pre))
            n = {}
            for h in mine: n[h["c"]] = n.get(h["c"], 0) + 1
            limit = lambda c: 3 if MAJ[c] else 1
            queue = [c for c in np.argsort(-e_[d], kind="stable") if e_[d, c] > 0 for _ in range(limit(c) - n.get(c, 0))]
            for c in queue:
                free = own - fee - used
                if free < .5 * slot: break
                buy(c, min(slot, free)); used += min(slot, free); n[c] = n.get(c, 0) + 1
            if swap and used > .85 * own:
                for c in queue:
                    if n.get(c, 0) >= limit(c) or not mine: continue
                    w = min(mine, key=z)
                    if (pre.sig[KEYS[k_[d, c]][1]][d, c] - z(w)) * hold - 2 * pre.cost[k_[d, c], c] < .02: break
                    u = room(w); x = w["q"] * w["S"]; deal(w["k"], w["c"], -x); fee += c1(w) * x; mine.remove(w); n[w["c"]] -= 1; buy(c, min(u, slot)); n[c] = n.get(c, 0) + 1
            new += mine
        H = new; pc = prep(vers[0][0], mult, lag).cost
        paid = sum(pc[k, c] * (abs(a) if net else b) for (k, c), (a, b) in T.items()); orders += sum(abs(a) > 1e-9 for a, b in T.values())
        if d > i0: out.append((1 + r_day) * (1 - paid / eq) - 1)
        elif paid: first = paid / eq
        eq -= paid
    if first := locals().get("first"): out[0] = (1 + out[0]) * (1 - first) - 1
    end = sum(h["pre"].cost[h["k"], h["c"]] * h["q"] * h["S"] for h in H) / eq; out[-1] = (1 + out[-1]) * (1 - end) - 1
    s = pd.Series(out, DAYS[i0:i1]); s.attrs["orders"] = orders / len(out); return s


def stats(r):
    b = pd.Series(TB, DAYS).reindex(r.index); y = len(r) / 365; e = (1 + r).cumprod(); g = (1 + r).groupby(r.index.year).prod(); ex = r[r.index.year != g.idxmax()]
    return dict(cagr=round(100 * (e.iloc[-1] ** (1 / y) - 1), 2), sharpe=round((r - b).mean() / (r - b).std() * 365 ** .5, 2), dd=round(100 * (1 - e / e.cummax().clip(lower=1)).max(), 2),
                nobest=round(100 * ((1 + ex).prod() ** (365 / len(ex)) - 1), 1), years=" ".join(f"{k % 100}:{100 * v - 100:+.1f}" for k, v in g.items()))
