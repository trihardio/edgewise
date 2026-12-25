"""4. Sizing by the swings of the account and by its fall, for the whole account (rest in bills) and for the coin positions only. Every rule at several base sizes so that it can be read at a 35% bad case."""
import sys, numpy as np, pandas as pd
from sim import *
S = [int(a) for a in sys.argv[1:]] or [1, 2]; F = (1.5, 2., 2.5, 3.); A = .11                          # A: usual yearly swing of the account
def dd(t, W): w = W[:, max(0, t - 1094):t + 2]; return 1 - w[:, -1] / w.max(1)
def vol(t, W, n):
    if t < n: return np.full(len(W), A)
    r = np.diff(np.log(np.maximum(W[:, t + 1 - n:t + 2], 1e-9)), axis=1); return r.std(1) * 365 ** .5
def once(f):                                                                                            # looked at weekly
    c = {}
    def g(t, W):
        if t % 7 == 0 or "x" not in c: c["x"] = f(t, W)
        return c["x"]
    return g
def hyst(cut, back, size):
    st = {}
    def f(t, W): d = dd(t, W); a = st.get("a", np.zeros(len(W), bool)); a = np.where(a, d > back, d > cut); st["a"] = a; return np.where(a, size, 1.)
    return f
MK = {"none": None, "cut to half at -10%, back at -5%": lambda: hyst(.10, .05, .5), "cut to half at -15%, back at -8%": lambda: hyst(.15, .08, .5), "cut to a quarter at -20%, back at -10%": lambda: hyst(.20, .10, .25), "size shrinks with the fall": lambda: (lambda t, W: np.clip(1 - 2 * dd(t, W), .3, 1)),
      "more after a fall of 10% (1.3x)": lambda: hyst(.10, .05, 1.3), "swings, 60 days, at most 1x": lambda: (lambda t, W: np.clip(A / vol(t, W, 60), .3, 1)), "swings, 20 days, at most 1x": lambda: (lambda t, W: np.clip(A / vol(t, W, 20), .3, 1)), "swings, 60 days, 0.5 to 1.5x": lambda: (lambda t, W: np.clip(A / vol(t, W, 60), .5, 1.5))}
if __name__ == "__main__":
    o = []
    for s in S:
        X, hit, out, _ = paths(s, 3000)
        for n, mk in MK.items():
            for how in ("coins", "all"):
                if how == "all" and ("1.3x" in n or "1.5x" in n) or (n == "none" and how == "all"): continue
                for f in F:
                    k = {} if mk is None else {"lscale" if how == "coins" else "scale": once(mk())}; W, p = run(X, W27, L(f), hit, out, **k); o.append(dict(seed=s, rule=n, on=how, f=f, **score(W), cost=100 * p.mean()))
    d = pd.DataFrame(o); d.to_csv(H / "data/r4.csv", index=False); g = d.groupby(["on", "rule", "f"])[["bad", "log"]].mean(); z = d[d.f == 2].groupby(["on", "rule"])[["yr", "log", "dd", "bad", "half", "cost"]].mean(); z["log_at35"] = {i: np.interp(35, g.loc[i].bad, g.loc[i].log) for i in z.index}; z["best size"] = {i: np.interp(35, g.loc[i].bad, g.loc[i].index) for i in z.index}; print(z.round(2).to_string())
