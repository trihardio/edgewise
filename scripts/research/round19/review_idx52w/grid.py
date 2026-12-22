"""Rerun grid 4 (1,440 versions) in my own simulator. usage: grid.py TAG [cost] [fill]"""
import sys, itertools, numpy as np, pandas as pd, mysim as m
tag = sys.argv[1]; cost = float(sys.argv[2]) if len(sys.argv) > 2 else 1.; fill = sys.argv[3] if len(sys.argv) > 3 else "open"
x = pd.read_csv(m.ME.parent / "idx52w/data/jkse.csv", index_col=0, parse_dates=True).close
X = x.reindex(m.days, method="ffill"); s50, s200 = X.rolling(50).mean(), X.rolling(200).mean()
G = {"none": np.ones(m.nd, bool), "br3": m.breadth > .3, "br4": m.breadth > .4, "x50": (X > s50).to_numpy(), "bull": ((X > s200) & (s50 > s200)).to_numpy()}
base = m.uni & (m.s50 > m.s200) & (m.C > m.s50) & (m.C >= .95 * m.hc250); R, I = {}, {}
for q, g, ch in itertools.product((.85, .9, .95), G, ("any", "nc")):
    e = base & (m.prk >= q) & G[g][:, None]
    if ch == "nc": e = e & (m.r5 < .2)
    for N, py, st, tm in itertools.product((5, 7, 10, 15), ("p0", "py"), (3, 5), (2.5, 3, 4)):
        s = m.run(slots=N, pyr=py == "py", cap=2 / N, stopk=st, trail=tm, cost=cost, fill=fill, sel=e, start="2005-12-29")
        k = f"{q}|{g}|N{N}|{py}|{ch}|s{st}|t{tm:g}"; R[k] = s.astype("float32"); I[k] = s.attrs["inv"]; s.attrs = {}
    print(q, g, ch, flush=True)
pd.DataFrame(R).to_parquet(m.ME / f"data/{tag}.parquet"); pd.Series(I).to_csv(m.ME / f"data/{tag}_inv.csv")
