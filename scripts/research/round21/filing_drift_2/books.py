"""Daily book on this lab's event tables, rules of round 20 (slots, measured spread, 0.05% commission, T-bills), with fills at the open or the close: books.py <v>:<facts> ..."""
from early import *
import evbook as B
def load(v, facts="full"):
    if v in ("two", "two1"):                # the release is one chance to buy, the report a second one; two1 = the release text reaches us a session late (its open fills become the next close)
        (e, g), (p, h) = load("qo", facts), load("pr", facts); k = p["e"]
        if v == "two1": p["opn"] = np.zeros(len(h), bool); p["a"] = p["a"] + 1; k = k & (p["a"] < e["a"])
        return {c: np.r_[e[c], p[c][k]] for c in e}, np.r_[g, h[k]]
    e = np.load(DD / f"ev_{v}.npz"); return {k: e[k] for k in ("mc", "px", "hs", "e", "a", "a0", "j", "opn", "g0", "row")}, np.load(DD / f"sc_{v}_{facts}.npz")["grand"]
def picks(e, g, th=.98, lo=5e7, hi=3e8, hsm=.015): return np.flatnonzero((g > th) & (e["mc"] >= lo) & (e["mc"] < hi) & (e["hs"] < hsm) & (e["px"] >= 2))
def book(e, k, sc, H=21, n=20, cost=1., oc=1., comm=.0005, d0=None, idle=None):
    """oc: how many half-spreads a fill at the open pays. Buys at the open use the cash and slots of the evening before; sales are at the close."""
    d0 = d0 or int(np.searchsorted(yr, 2014)); idle = B.tbill() if idle is None else idle; by = {}; a, j, hs = e["a"], e["j"], e["hs"]
    for i in k: by.setdefault((int(a[i]) + 1, bool(e["opn"][i])), []).append(i)
    pos = {}; eq = cash = val = 1.; R_, inv = np.zeros(T), np.zeros(T); tr = []; idv = 0.
    def buy(t, o):
        nonlocal cash, val
        for i in sorted(by.get((t, o), []), key=lambda i: -sc[i]):
            q = int(j[i])
            if q in pos or len(pos) >= n or t >= LAST[q] or t + 1 >= T: continue
            u = (hs[i] * (oc if o else 1) + comm) * cost; w = min(val / n, max(cash, 0) / (1 + u))
            if w < .2 * val / n: continue
            g = float(e["g0"][i]) if o else 1.; pos[q] = dict(v=w * g, c=w, u=u, t=t, x=t + H, i=i, new=o); cash -= w * (1 + u); val += w * (g - 1) - w * u
    for t in range(d0, T):
        cash += idv * idle[t]; val = cash + sum(p["v"] for p in pos.values()); buy(t, True); out = []
        for q, p in pos.items():
            if not p["new"]: g = p["v"] * B.rcol(q)[t]; p["v"] += g; val += g
            p["new"] = False
            if t >= p["x"] or t > LAST[q]: out.append(q)
        for q in out:
            p = pos.pop(q); c = p["v"] * (hs[p["i"]] + comm) * cost if t <= LAST[q] else 0.; cash += p["v"] - c; val -= c; tr.append((p["i"], p["t"], t, (p["v"] - c) / (p["c"] * (1 + p["u"])) - 1))
        buy(t, False); idv = max(cash, 0); R_[t] = val / eq - 1; eq = val; inv[t] = 1 - cash / val
    return R_, inv, tr
if __name__ == "__main__":
    d0 = int(np.searchsorted(yr, 2016))
    for v in sys.argv[1:]:
        e, g = load(*v.split(":"))
        for th, n in ((.98, 20), (.99, 10), (.97, 20)):
            B.pr(f"{v} >{th} n{n}", *book(e, picks(e, g, th), g, 21, n), d0)
            if e["opn"].any() and n == 20: B.pr("   open pays 2 spreads", *book(e, picks(e, g, th), g, 21, n, oc=2.), d0)
