from lib18 import *
import v10, time
m, f, P = setup(); U = m["liq"] | m["mid"]; R = rules(m, P, U); idx = P["idx"]; a, b = idx.searchsorted(pd.Timestamp("2005-01-01")), len(idx)
sg = v10.v10_signals(m, P, U, m["bull"]); print("signals equal", (sg[0] == R["v10"]["s"]).all(), {k: int(r["s"][a:].sum()) for k, r in R.items()}, len(idx), idx[a], idx[-1])
t = time.time()
for sd in (0, 1):
    e0, T0 = v10.run_v10(P, sg, "2005-01-01", "2020-01-01", seed=sd); e1, T1 = acct(P, R["v10"], a, b, seed=sd)
    print("equity max gap", float((e0 / e1 - 1).abs().max()), len(T0), len(T1), {k: round(float(v), 2) for k, v in summ(e1, T1).items()})
print(time.time() - t, "s")
import pickle; pickle.dump((idx, a, b, {k: P[k] for k in P if k != "C"}, R, m["br50"], m["X"], m["bull"], m["liq"].to_numpy(), list(m["C"].columns)), open("cache/design.pkl", "wb"), 4)
