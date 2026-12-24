"""Small-Coin Carry with a cap per exchange, my own change to the round 20 reviewer's engine (cc.py), written from the claim before the lab's p1lib.py was opened.
Money at an exchange = spot held there + margin there. Gate, Bybit and Hyperliquid 33% each, Binance free. fail: exchange lost on a day, for the size of the loss."""
import inspect, sys
sys.path.insert(0, "scripts/research/round20/review_carry")
import numpy as np, pandas as pd
import cc, c9
H = "scripts/research/round21/review_more_venues/"
VEN_S, VEN_P = dict(spot="bin", gs="gate", bs="byb"), dict(bn="bin", by="byb", hl="hl")
src = inspect.getsource(cc.run)
def sub(a, b):
    global src
    assert src.count(a) == 1, (src.count(a), a); src = src.replace(a, b)
sub("use=None):", "use=None, caps=None, expo=None):")
# room at the exchanges for a pair of size z (z = q * (S + P * mgn)); share of z that sits at each exchange
sub("    lastS, lastP = {}, {}\n", """    lastS, lastP = {}, {}; caps = caps or {}
    def parts(s, p, So, Po):
        t = So + Po * mgn; o = {VEN_S[s]: So / t}; o[VEN_P[p]] = o.get(VEN_P[p], 0) + Po * mgn / t; return o
    def money():
        o = {}
        for h in H:
            for v, x in parts(h["s"], h["p"], h["S"], h["P"]).items(): o[v] = o.get(v, 0) + x * h["q"] * (h["S"] + h["P"] * mgn)
        return o
    def room(c, k):
        s, p = keys[k]; m = money(); return min([max(caps[v] * (eq - fee) - m.get(v, 0), 0) / x for v, x in parts(s, p, S[s]["o"][d, c], P[p]["o"][d, c]).items() if v in caps] or [9e9])
""")
# cut back an exchange that is 5 points over
sub("        # 4. open, 5. swap\n", """        for v, x in (money().items() if caps else ()):
            if v in caps and x > (caps[v] + .05) * (eq - fee):
                k = caps[v] * (eq - fee) / x
                for h in H:
                    if v in (VEN_S[h["s"]], VEN_P[h["p"]]):
                        y = cst[h["s"], h["p"]][h["c"]] * h["q"] * (1 - k) * h["S"]; fee += y; h["pnl"] -= y; h["q"] *= k; h["u0"] *= k
        used = sum(h["q"] * (h["S"] + h["P"] * mgn) for h in H)
""")
# best route that has room, else the next pair
sub("sz = min(slot, eq - fee - used); buy(c, bk[d, c], sz)", """sz, k = 0, None
            for k_ in (np.argsort(-np.where(np.isnan(E[:, d, c]), -9, E[:, d, c])) if caps else [bk[d, c]]):
                if not E[k_, d, c] > 0: break
                z_ = min(slot, eq - fee - used, room(c, k_)); 
                if z_ >= .5 * slot: sz, k = z_, k_; break
            if k is None: continue
            buy(c, k, sz)""")
sub("""                sz = w["q"] * (w["S"] + w["P"] * mgn); shut(""", """                sz = w["q"] * (w["S"] + w["P"] * mgn)
                if caps:
                    H.remove(w); z_ = min(sz, slot, room(c, k)); H.append(w)
                    if z_ < .5 * slot: continue
                    sz = z_
                shut(""")
sub("        if use is not None:", "        if expo is not None: m_ = money(); expo.append({v: x / eq for v, x in m_.items()} | dict(day=IDX[d]))\n        if use is not None:")
exec(src.replace("def run(", "def run2("), vars(cc) | dict(VEN_S=VEN_S, VEN_P=VEN_P), G_ := {}); run2 = G_["run2"]
assert list(H)                                                                            # folder string, not the book
CAP = dict(gate=.33, byb=.33, hl=.33)


def grid(Ns=(7, 14, 30), **k):
    pk = {a: k.pop(a) for a in ("mult", "lag") if a in k}; out = {}
    for N in Ns:
        p = cc.prep(N, **pk)
        for g in c9.GRID: out[(N, *g)] = run2(p, *g, feas=True, dead="prev", **k)
    return pd.DataFrame(out)


if __name__ == "__main__":
    n = sys.argv[1]; cc.S = cc.S
    if n == "test":                                                                       # without caps my copy must be the reviewer's engine to the last digit
        p = cc.prep(14); print("no cap = cc.run", float((run2(p, 10, 20, 0., True, feas=True, dead="prev", caps={}) - cc.run(p, 10, 20, 0., True, feas=True, dead="prev")).abs().max()))
        ex = []; r = run2(p, 10, 20, 0., True, feas=True, dead="prev", caps=CAP, expo=ex); c9.line("cap, claimed 2027 setting", r["2021":]); e = pd.DataFrame(ex).set_index("day").fillna(0)["2025":]; print(e.describe().loc[["mean", "max"]].round(3).to_string())
    else:
        kw = dict(cap=dict(caps=CAP), nocap={}, cap2x=dict(caps=CAP, mult=2), caplate=dict(caps=CAP, lag=1))[n]
        G = grid(**kw); G.to_pickle(H + f"data/g_{n}.pkl"); r, p = c9.chain(G); r.to_pickle(H + f"data/c_{n}.pkl"); c9.line(n, r); print("  picks", {y: tuple(float(v) for v in k) for y, k in p.items()})
