"""How much rests on hindsight: my 192 cells by model type and slice, the yearly choice inside each, and with the lab's other model families put back."""
from sim import *
SL = [(1,100),(1,150),(21,100),(41,120),(41,150),(61,150),(61,200),(81,200)]; VR = ['mean','soft2','ridge3','ridge10','ridge30','rff10','rff100','rff1000']
y0 = days.get_loc(pd.Timestamp("2022-01-01", tz="UTC"))
N = pd.DataFrame({(f"{a}-{b}", H, v): run(np.load(f"data/W_{a}_{b}.npy", mmap_mode="r")[i * 8 + j]) for a, b in SL for i, H in enumerate((7, 14, 28)) for j, v in enumerate(VR)}, days)
N.to_pickle("data/cells.pkl"); q = N.iloc[y0:]
sh = q.mean() / q.std() * 365 ** .5
for l, n in ((2, "model"), (0, "slice"), (1, "hold")): print(n, sh.groupby(level=l).median().round(2).to_dict())
h = N["2021-07-15":"2021-12-31"]; print("median cell Sharpe Jul-Dec 2021 %.2f"%((h.mean() / h.std()).median() * 365 ** .5))
def ch(D, n=20):
    o = []
    for y in range(2022, 2027):
        p = D["2021-07-15":f"{y-1}-12-30"]; s = (p.mean() / p.std()).replace(np.inf, np.nan).nlargest(n).index; o.append((D.loc[str(y), s] / p[s].std() * .0075).mean(axis=1))
    return pd.concat(o)
def P(n, x): print(f"{n:42}", *stat(x.to_numpy(), x.index).values(), flush=True)
P("my cells, best 20, equal past vol", ch(N)); P("linear cells only", ch(N[[c for c in N if not c[2].startswith("rff")]])); P("plain mean only, no choice", N[[c for c in N if c[2] == "mean"]].mean(axis=1)[q.index])
import sys; L = "./scripts/research/round19/ml_crypto/"; sys.path.insert(0, L)
import opt; from opt import wide, lin; opt.ME  # the lab's helpers, read only, nothing logged
from base import Panel, pnl; from pathlib import Path; M = Path(L)
A = Panel(); G = pd.read_parquet(M.parent / "flowbook/data/long.parquet", columns=["d", "s"]); O = {}
for f in ("s1", "s4"):
    V = pd.read_parquet(M / f"data/{f}.parquet")
    for k in V: O[f + k] = pnl(A, lin(A, wide(A, G, V[k].to_numpy()), H=14))
O |= {f"small {k}": v for k, v in pd.read_pickle(M / "data/R9c.pkl").items()} | {f"s15 {k}": v for k, v in pd.read_pickle(M / "data/X15.pkl").items() if "rff" not in k[1]}
O = pd.DataFrame(O).reindex(days); C2 = pd.read_parquet(M / "data/cells.parquet"); C2.columns = ["lab " + c for c in C2]
print("other families", O.shape[1]); O2 = O.copy(); O2.columns = [("o", i, str(c)) for i, c in enumerate(O)]
P("lab cells alone", ch(C2))
for n in (10, 20, 40): P(f"others alone, best {n}", ch(O, n)); P(f"lab cells + others, best {n}", ch(pd.concat([C2, O], axis=1), n)); P(f"my cells + others, best {n}", ch(pd.concat([N.set_axis([str(c) for c in N], axis=1), O], axis=1), n))
x = ch(pd.concat([C2, O], axis=1), 20); x.rename("ret").set_axis(x.index.strftime("%Y-%m-%d")).rename_axis("date").to_csv("corrected_ml_book_choice_from_all_models.csv")
for k in (y for y in range(2022, 2027)): e = x[x.index.year != k]; print("without", k, stat(e.to_numpy(), e.index)["cagr"], end=" ")
print("vol %.1f"%(x.std() * 1910))
a, b = np.load("data/F_chooser.npy"), np.load("data/ext/F_chooser.npy")[:2526]; print("future-data check, my weights to 30 Nov with and without December:", float(np.abs(a - b).max()))
