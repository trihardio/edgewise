from chain import *; import time
t0 = time.time(); R = table(); z = R["2011":]; q = pd.DataFrame([st(z[c]) for c in z], index=z.columns); P = pd.DataFrame([c.split("|") for c in z], index=z.columns, columns="mix size least gross band cap".split()); print(len(OV), "overlays", f"{time.time() - t0:.0f}s"); print(q.quantile([.05, .5, .95]).round(2).to_string())
for c in P: print(q.groupby(P[c]).median().round(2).to_string())
kw = dict(rate=RP, minw=.004)
for how in ("mar", "sharpe"):
    for M in (1, 5, 20, 60): pk = choose(R, how, M); W = book(pk); full(f"rolling, best {M} by {how}", run([], W=W, **kw)["2011":])
pk = choose(R, "mar", 20); W = book(pk); np.save(ME / "data/W_vote.npy", W); print({y: pd.Series([x.split("|")[0] + " " + x.split("|")[1] for x in v]).value_counts().head(3).to_dict() for y, v in pk.items() if y in (2012, 2015, 2019, 2023, 2027)})
for n, sub in (("L voters only", lambda c: c.startswith("L1|")), ("N voters only", lambda c: c.startswith("N1|")), ("both families", lambda c: c[1] == ".")): W1 = book(choose(R, "mar", 20, sub)); full(n + ", same choice", run([], W=W1, **kw)["2011":]); np.save(ME / f"data/W_{n[:2].strip()}.npy", W1)
