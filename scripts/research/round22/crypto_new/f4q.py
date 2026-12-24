"""The strict chain: which of all 118 Gate fact-directions to trade is itself chosen from the past, each January or each quarter, with at least a year of history or with whatever there is. Beside the three-fact book on the same days."""
import g3, g5
from g2 import *
from f1 import rep
m = P.idx >= pd.Timestamp("2023-11-01"); ix = P.idx[m]; A = {**{f"g3_{k}": v for k, v in g3.F.items()}, **{f"g5_{k}": v for k, v in g5.F.items()}}; WW = {}; R = {}
for k, F in A.items():
    for sg in (1, -1): w = sleeves(sg * F, U, 14); WW[f"{k}|{sg}"] = w.astype("float32"); R[f"{k}|{sg}"] = book(P, w)[0][m]
R = pd.DataFrame(R, ix); print("facts x directions", R.shape[1], "| positive on the whole sample", int((R.mean() > 0).sum())); rows = []; Y3 = pd.read_csv(HERE / "returns_gate_crowd3.csv", index_col=0, parse_dates=True).iloc[:, 0]
for how, cuts in (("each January", pd.to_datetime(["2024-01-01", "2025-01-01", "2026-01-01"])), ("each quarter", pd.date_range("2024-01-01", "2026-12-01", freq="QS"))):
    for top in (5, 10, 20):
        W = np.zeros(P.o.shape)
        for a, b in zip(cuts, [*cuts[1:], pd.Timestamp("2027-01-01")]): h = R[R.index < a]; p = h.apply(lambda v: st(v)["sh"] if len(v) > 50 else v.mean()).nlargest(top).index; t = (P.idx >= a) & (P.idx < b); W[t] = (sum(WW[k] for k in p) / top)[t]
        t = P.idx >= "2024-01-01"; n1 = book(P, W)[0]; y = pd.Series(n1[t], P.idx[t]); s = rep(y, f"{how}, best {top}"); y2 = pd.Series(book(P, W, 2.0)[0][t], P.idx[t]); s2 = st(y2); late = st(y["2025":]); print(f"      2x costs {s2['cagr']:.1f}% Sh {s2['sh']:.2f} | from 2025 only {late['cagr']:.1f}% Sh {late['sh']:.2f} dd {late['dd']:.1f} | correlation with the three-fact book {y.corr(Y3):.2f} | gross {np.abs(W[t]).sum(1).mean():.2f}"); rows.append(["strict_chain", f"{how}|{top}", round(s["cagr"], 1), round(s["sh"], 2), round(s["dd"], 1), "", ""])
        if top == 10: y.rename("ret").rename_axis("date").to_csv(D / f"tmp_strict_{how.split()[1]}.csv"); print("      last choice", [k.replace("g3_", "").replace("g5_", "") for k in p])
s = st(Y3["2025":]); print("three-fact book from 2025 only", {k: round(float(v), 2) for k, v in s.items()}); log(rows)
