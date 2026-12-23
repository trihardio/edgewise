"""A: lab's published weights priced with the reviewer's returns and costs. B: families without currencies, chosen each January. C: storage first prints against the history file."""
from roll import *
import ast
LAB = pd.read_csv(LD.parent / "returns_physical_book.csv", parse_dates=["date"]).set_index("date").ret
w = pd.read_parquet(LD / "phys_weights.parquet"); w.columns = [ast.literal_eval(c) if isinstance(c, str) else c for c in w.columns]
w.index = pd.to_datetime(w.index).astype("datetime64[ns]")
B = baskets(); NM = {"US": "us", "CANADA": "ca", "COAL": "coal", "PIPES": "pipe", "USERS": "user", "UTIL": "util"}
tot = 0; parts = {}; Cst = {}
for (p, i) in w.columns:
    x = w[p, i].reindex(DAYS).ffill(limit=3).fillna(0)
    if i in NM: b, m, be = B[NM[i]]; be = be.shift(1); r = b - be * m; c = .0008 * (1 + be.abs()); hold = .01 / 252
    else:
        q = "GAS_US" if i == "GAS" else i; r = R0.reindex(DAYS)[q]; cc, ry = futcost([q]); c = cc[q]; hold = c * 2 * ry[q] / 252
    g = (x * r).fillna(0); t = (x.diff().abs() * c + x.abs() * hold).fillna(0); parts[p, i] = g; Cst[p, i] = t
G, T = pd.DataFrame(parts), pd.DataFrame(Cst); y = (G - T).sum(axis=1)["1998":]
print("A repriced", stat(y), "lab file", stat(LAB), "corr", round(y.corr(LAB), 4)); print("cost a year %", round(100 * T["1998":].sum(axis=1).mean() * 252, 2))
s = (G - T)["1998":].sum(); print("gain by leg %", (100 * s).round(0).astype(int).to_dict())
for n in (1, 2, 5):   # one or more days later or earlier
    z = 0
    for (p, i) in w.columns:
        x = w[p, i].reindex(DAYS).ffill(limit=3).fillna(0).shift(n); m = i in NM; q = "GAS_US" if i == "GAS" else i
        r = (B[NM[i]][0] - B[NM[i]][2].shift(1) * B[NM[i]][1]) if m else R0.reindex(DAYS)[q]; z = z + (x * r).fillna(0) - Cst[p, i].shift(n).fillna(0)
    print("weights held", n, "days later: Sharpe", round(sr(z["1998":]), 2))
