"""Lab's returns files against mine, and the claimed numbers from the lab's own file."""
import pandas as pd
from pathlib import Path
from c1_util import st, tt
H = Path(__file__).resolve().parent; V = H.parent / "vetoes"; rd = lambda p: pd.read_csv(p, index_col=0, parse_dates=True).iloc[:, 0]
for b, n in (("lean", "big_money_lean"), ("flow", "flow_v2"), ("picker", "winner_picker")):
    a, m = rd(V / f"returns_{n}_with_do_not_hold_list.csv"), rd(H / f"data/my_{b}_picks.csv"); a = a["2024":]; m = m.shift(1, freq="D") if b == "lean" else m
    j = pd.concat([a, m], axis=1).dropna(); print(b, "lab", st(a), a.index[[0, -1]].date, "| mine", st(m), "corr", round(j.corr().iloc[0, 1], 4), "sum abs gap", round(float((j.iloc[:, 0] - j.iloc[:, 1]).abs().sum()), 3))
