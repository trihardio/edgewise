"""Last choice before the freeze, on odd quarters: share sold, first target, stop. One shared exit for A and B: highest sum of p5_o with win_o at least 70%."""
from rule import *
m, f, P = setup(); S = signals(m, f, P); rows = []
for n in ("A", "B"):
    F = fills_open(P, S[n], START, END)
    for f1 in (1 / 3, .5):
        for tp in (2, 2.5):
            for sl in (5, 6): rows.append(line2(f"D3 {n} f1={f1:.2f} tp1={tp} sl={sl}", P, F, **{**EXIT, "f1": f1, "tp1": tp, "sl": sl})[0])
show(rows, "name yr win_o be_o net_o p5_o o2x win_e be_e net_e p5_e win net net2x".split())
