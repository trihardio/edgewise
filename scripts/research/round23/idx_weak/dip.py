"""Capitulation: when breadth first falls under x, buy the ten most traded (or longest dividend-paying, or most fallen of the 30 most traded) stocks at the next open and hold them H sessions without touching them. Per episode against bills, and one account. Yearly choice and mean of all."""
from weak import *
big = P["turnover"]; top30 = pd.DataFrame(np.where(pool, np.asarray(v20), np.nan)).rank(axis=1, ascending=False).to_numpy() <= 30; f60 = 1 - P["return 60"]; SC = {"most traded": big, "dividend payers": P["years with a dividend"] + .01 * big, "most fallen of the 30 biggest": np.where(top30, f60, np.nan)}
Z, A = {}, {}
for x in (.1, .15, .2, .25, .3):
    for H in (10, 20, 40, 60):
        ev, last = [], -999
        for t in range(s.at("2010-12-01"), T - 1):
            if s.br_[t] < x and t - last >= H: ev.append(t); last = t
        for n, sc in SC.items():
            W = np.zeros((T, N), "float32"); g = []
            for t in ev: o = np.where(pool[t] & np.isfinite(sc[t]), sc[t], -np.inf); i = np.argsort(-o)[:10]; W[t:t + H, i] = .1; b = min(t + 1 + H, T - 1); g.append(np.nanmean(O.iloc[b, i].to_numpy() / O.iloc[t + 1, i].to_numpy()) - 1 - .007 - cash.iloc[t:b].sum())
            r_ = s.account(W, band=.03)["ret"]; Z[(n, x, H)] = r_; d = (r_ - cash)["2011":]; A[(n, x, H)] = (len(g), 100 * np.mean(g), 100 * np.mean(np.array(g) > 0), 243 * 100 * d.mean(), d.mean() / d.std() * 243 ** .5)
a = pd.DataFrame(A, index=["episodes", "mean %", "won %", "a year", "Sharpe"]).T.round(2); print(a.sort_values("Sharpe", ascending=False).head(12).to_string()); print("versions", len(a), "above zero", int((a["a year"] > 0).sum()), a.groupby(level=0)[["mean %", "a year", "Sharpe"]].mean().round(2).to_string())
D = pd.DataFrame(Z).sub(cash, axis=0)["2011":]; ch = pd.concat([D[(D[:str(y - 1)].mean() / D[:str(y - 1)].std().replace(0, np.nan)).idxmax()][str(y)] for y in range(2014, 2027)]); m = D.mean(axis=1)["2014":]
for n, z in (("picked each January", ch), ("mean of all", m)): print(f"{n}: over bills {z.mean() * 24300:+.1f} a year, Sharpe {z.mean() / z.std() * 243 ** .5:+.2f} |", " ".join(f"{100 * v:+.0f}" for v in z.groupby(z.index.year).sum()))
