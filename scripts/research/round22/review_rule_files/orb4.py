"""Opening Range Break v4: what the lab's lock test is worth. It compares an hourly bar with the bar before, so a stock held at its daily limit since the hour before counts as free to trade."""
import numpy as np, pandas as pd
import orb
from orb import *
from orb2_go import go, S, A, ST
T = {n: pd.DatetimeIndex(A[n]["T"]) for n in ST}
for n in ST:                                                                                                # every signal's next bar: is it at the daily upper limit?
    a = A[n]; t, j = np.nonzero(S[n]); C = a["C"]; fin = np.isfinite(C); x = []
    for u, v in zip(t, j):
        w = np.flatnonzero(fin[u + 1:u + 15, v]);
        if len(w) == 0: continue
        q = u + 1 + w[0]; k = a["rawk"][q, v]; ref = a["pc"][q, v] * k; ro = a["O"][q, v] * k; up = .35 if ref < 200 else .25 if ref <= 5000 else .2; x.append((ro / ref - 1 > up - .015, a["H"][q, v] == a["L"][q, v], a["V"][q, v] == 0, ro / ref - 1))
    x = pd.DataFrame(x, columns="atlimit flat novol up".split()); print(n, "signals", len(x), "next bar opens at the daily upper limit", int(x.atlimit.sum()), "of those flat all hour", int((x.atlimit & x.flat).sum()), "next bar without volume", int(x.novol.sum()), "median rise on the day at the fill", round(100 * x.up.median(), 1), "%", flush=True)
v = {n: S[n] & (pd.DataFrame(np.nan_to_num(A[n]["V"] * A[n]["C"] * A[n]["rawk"])).rolling(140, min_periods=70).mean().to_numpy() * 7 >= 1e9) for n in ST}
J = go("daily limits respected", v, ns=9, const=True); K = go("the lab's lock test", v, ns=9, const=True, barlock=True); go("daily limits, account that grows", v, ns=9)
D = go("daily limits, double costs", v, const=True, cost=2.); go("daily limits, an hour late", v, const=True, late=1)
c = [(1 + J[x]).prod() for x in J]; m = J.iloc[:, int(np.argsort(c)[4])]; m.rename("ret").rename_axis("date").to_csv(H / "returns_opening_range_v4_corrected.csv"); print("median account", {k: float(q) for k, q in stats(m).items()}, "joined on 242 days a year", round(100 * ((1 + m).prod() ** (242 / len(m)) - 1), 1), "years", {k: float(q) for k, q in years(m).items()})
for f in ("W", "ME"): z = m.groupby(pd.Grouper(freq=f)).apply(lambda g: (1 + g).prod() - 1 if len(g) else np.nan).dropna(); print(f, "green", round(100 * float((z > 1e-9).mean())))
print("days green", round(100 * float((m > 1e-9).mean())), "worst", m.idxmin().date(), round(100 * m.min(), 1))
L = pd.read_csv(H.parent / "rule_files/returns_opening_range_v4.csv", index_col=0, parse_dates=True).ret
for nm, q in (("mine", J.mean(axis=1)), ("lab's test", K.mean(axis=1)), ("lab", L)): e = (1 + q[:"2023"]).cumprod(); d = 1 - e / e.cummax(); print(nm, "first period fall", round(100 * d.max(), 1), "from", e[:d.idxmax()].idxmax().date(), "to", d.idxmax().date(), {str(k): round(100 * float(z), 1) for k, z in ((1 + q["2020-11":"2021-04"]).groupby(q["2020-11":"2021-04"].index.to_period("M")).prod() - 1).items()})
