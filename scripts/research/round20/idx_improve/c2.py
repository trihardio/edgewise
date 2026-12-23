from chain2 import *; import time
t0 = time.time(); R = table(); z = R["2011":]; q = pd.DataFrame([{**st(z[c]), **xs(z[c])} for c in z], index=z.columns); P = pd.DataFrame([c.split("|") for c in z], index=z.columns, columns="mix size streak risk gross".split()); print(len(OV), "versions", f"{time.time() - t0:.0f}s"); print(q.quantile([.05, .5, .95]).round(2).to_string())
for c in P: print(q.groupby(P[c]).median().round(2).to_string())
for how in ("mar", "sharpe"):
    for M in (1, 5, 20, 60): full(f"rolling, best {M} by {how}", run([], W=book(choose(R, how, M)), **KW)["2011":], M == 20)
pk = choose(R); W = book(pk); np.save(ME / "data/W_vote.npy", W); [print(y, pd.Series(pk[y]).str.split("|", expand=True).apply(lambda c: c.value_counts().head(2).to_dict()).tolist()) for y in (2012, 2016, 2021, 2024, 2027)]
for n, sub in (("L voters only", lambda c: c.startswith("L1|")), ("N voters only", lambda c: c.startswith("N1|")), ("plain: L only, no overlay", lambda c: c == "L1|flat|full|none|1.0"), ("plain: N only, no overlay", lambda c: c == "N1|flat|full|none|1.0")): W1 = book(choose(R, "mar", 20, sub)); full(n, run([], W=W1, **KW)["2011":]); np.save(ME / f"data/W_{n.replace(' ', '_').replace(':', '').replace(',', '')}.npy", W1)
