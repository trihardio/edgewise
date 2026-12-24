"""Let winners run: no calendar. A slot is filled at the next close by the best-ranked member in a rising trend and sold only when the trend breaks; the weight is never trimmed. Idle slots sit in QQQ or in bills. Several first days, because the path depends on it."""
from sim import *
import grid
X = np.cumsum(np.log1p(R), 0); dfx = pd.DataFrame(X)
def book(S, cand, exit_, n, idle, cap=.35, start=2011, firsts=(0, 13, 26, 39, 52)):
    out = np.zeros((T, len(firsts))); a0 = np.searchsorted(yr, start) - 1; trades = []
    for fi, f0 in enumerate(firsts):
        h = {}; cash = 1.; eq0 = 1.                            # h: name -> value; cash is held in the idle asset
        for t in range(a0 + f0, T - 1):
            r = R[t + 1]; cash *= 1 + idle[t + 1]; h = {k: v * (1 + r[k]) for k, v in h.items()}; E = cash + sum(h.values())
            # orders decided on the evening of t, done at the close of t+1
            for k in [k for k in h if exit_[t, k]]: v = h.pop(k); cash += v * (1 - COST); trades.append((t, k, -1))
            for k in [k for k, v in h.items() if v > cap * E]: x = h[k] - .75 * cap * E; h[k] -= x; cash += x * (1 - COST)
            free = n - len(h)
            if free > 0:
                s = np.where(cand[t] & M[t] & ~exit_[t], S[t], -np.inf); s[list(h)] = -np.inf; o = np.argsort(-s)[:free]
                for k in o[np.isfinite(s[o])]:
                    v = min(E / n, cash)
                    if v <= 0: break
                    cash -= v; h[k] = v * (1 - COST); trades.append((t, k, 1))
            E = cash + sum(h.values()); out[t + 1, fi] = E / eq0 - 1; eq0 = E
    book.trades = len(trades) / 2 / len(firsts) / ((T - a0) / 252); return out
if __name__ == "__main__":
    ma = lambda n: X > dfx.rolling(n, min_periods=int(.8 * n)).mean().values; up = ma(50) & (F("ma50_200") > 0); hi = F("hi252") > -.05; nh = F("hi252") > -.15; tr = lambda d: X < dfx.rolling(126, min_periods=20).max().values - d; o = []; off = (0, 21, 42)
    show("QQQ", qqq)
    CA = {"up": up, "up+near high": up & nh, "at high": hi}; EX = {"<100d": ~ma(100), "<200d": ~ma(200), "trail 25%": tr(np.log(1 / .75)), "50<200": F("ma50_200") <= 0}
    for sn, S in (("mom", grid.MOM), ("rm252", rk("rm252")), ("cash_mom", rk(comp(["f_cfoa", "f_fcfa"])) + rk(grid.MOM)), ("size", comp(["lmc"]))):
        for cn, c in CA.items():
            for en, e in EX.items():
                for n in (10,):
                    r = book(S, c, e, n, qqq, firsts=off); a, b, s = (stats(r, *span(*q)) for q in ((2011, 2018), (2019, 2026), (2011, 2026))); o.append((sn, cn, en, n, a["over"], b["over"], a["alpha"], b["alpha"], s["t"], s["sh"], s["cagr"], s["dd"], book.trades))
    o = pd.DataFrame(o, columns="score state exit n over_a over_b al_a al_b t sh cagr dd trades".split()); o.to_csv(D / "trend.csv", index=False); print(o.sort_values("t").round(2).to_string()); log("trend book, slow exits, idle slots in QQQ", len(o), "4 rankings x 3 entry states x 4 exits, 10 slots", "see NOTES")
