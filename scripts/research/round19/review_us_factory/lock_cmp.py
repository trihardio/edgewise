import warnings; warnings.filterwarnings("ignore")
import pickle, numpy as np, pandas as pd
from lock_book import *
from lock_own import L
C = pd.read_pickle(O / "cands.pkl"); C["y"] = yr[C.i]; C["cik"] = [U[n]["cik"] for n in C.n]; C["d"] = [str(U[n]["d"])[:10] for n in C.n]
B = pickle.load(open(O / "B.pkl", "rb")); pk = chain(B)[2]
for y in (2025,):
    for v in pk[y]:
        g = []; sim(C, v, log=g); print(y, v, [(a, str(b), str(e), round(-r, 2)) for a, b, e, r, _ in g if str(e)[:4] == str(y)])
I = pd.read_parquet(L / "ipo.parquet"); I["d"] = I.d.astype(str).str[:10]
a, b = set(I.cik), set(C.cik); print("lab", len(a), "mine", len(b), "both", len(a & b))
m = C[(C.b == 15)].drop_duplicates("cik").merge(I, on="cik", suffixes=("", "_l")); print("same 424B4 date", (m.d == m.d_l).mean(), "entry price ratio", (m.p / [U[n]["p"][i - U[n]["lo"]] for n, i in zip(m.n, m.i)]).describe().round(3).to_dict())
F = C[(C.b == 15) & ok(C, "win", 1e7)]; F = F.assign(inlab=F.cik.isin(a)); F["r"] = [-(U[n]["p"][min(e, T - 1) - U[n]["lo"]] / U[n]["p"][i - U[n]["lo"]] - 1) for n, i, e in zip(F.n, F.i, F.e)]
print("win trades in lab list", F.inlab.sum(), F[F.inlab].r.mean(), "not", (~F.inlab).sum(), F[~F.inlab].r.mean()); print(F[~F.inlab][["tk", "cik", "d", "mc", "gain", "dv", "src", "r"]].round(2).tail(25).to_string())
