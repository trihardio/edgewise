"""The reviewer's 1,440 Leaders versions (round19/review_idx52w/grid.py) on one table. leaders_grid.py old|new <q> <wd or none> -> data/out/L_<v>_<wd>_<q>.parquet. With `picked`, only versions the yearly choice ever used."""
import sys, itertools, pathlib, time, json
v, q, wd = sys.argv[1], float(sys.argv[2]), sys.argv[3]; D = pathlib.Path("scripts/research/round22/idx_dead/data").resolve(); O = D / "out"; O.mkdir(exist_ok=True); sys.dont_write_bytecode = True
sys.path.insert(0, str(D / f"mirror/{v}/scripts/research/round19/review_idx52w"))
import numpy as np, pandas as pd, mysim as m
m.WD = None if wd in ("none", "2x") else float(wd); cost = 2. if wd == "2x" else 1.; only = set(json.load(open(O / f"L_picks_{v}.json"))) if len(sys.argv) > 4 else None
x = pd.read_csv(m.ME.parent / "idx52w/data/jkse.csv", index_col=0, parse_dates=True).close; X = x.reindex(m.days, method="ffill"); s50, s200 = X.rolling(50).mean(), X.rolling(200).mean()
G = {"none": np.ones(m.nd, bool), "br3": m.breadth > .3, "br4": m.breadth > .4, "x50": (X > s50).to_numpy(), "bull": ((X > s200) & (s50 > s200)).to_numpy()}
base = m.uni & (m.s50 > m.s200) & (m.C > m.s50) & (m.C >= .95 * m.hc250); R, I, X_ = {}, {}, {}; t0 = time.time()
for g, ch in itertools.product(G, ("any", "nc")):
    e = base & (m.prk >= q) & G[g][:, None]
    if ch == "nc": e = e & (m.r5 < .2)
    for N, py, st, tm in itertools.product((5, 7, 10, 15), ("p0", "py"), (3, 5), (2.5, 3, 4)):
        k = f"{q}|{g}|N{N}|{py}|{ch}|s{st}|t{tm:g}"
        if only is not None and k not in only: continue
        m.DEAD.clear(); s = m.run(slots=N, pyr=py == "py", cap=2 / N, stopk=st, trail=tm, sel=e, start="2005-12-29", cost=cost); R[k] = s.astype("float32"); I[k] = s.attrs["inv"]; s.attrs = {}; X_[k] = [(str(a), str(b)[:10], round(float(w), 4)) for a, b, w in m.DEAD]
    print(q, g, ch, round(time.time() - t0), "s", flush=True)
if R and wd != "none": json.dump(X_, open(O / f"L_{v}_{wd}_{q}_dead.json", "w"))
if R: pd.DataFrame(R).to_parquet(O / f"L_{v}_{wd}_{q}.parquet"); pd.Series(I).to_csv(O / f"L_{v}_{wd}_{q}_inv.csv")
