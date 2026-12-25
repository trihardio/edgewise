import pandas as pd; from pathlib import Path
D = Path(__file__).resolve().parent / "data"
for i in range(5):
    o = []
    for m in (1, 2): r = pd.read_csv(D / f"picks_{i}_{m}x.csv", index_col=0).ret; q = (1 + r).cumprod(); o += [round(100 * (q / q.cummax() - 1).min(), 1), round(100 * r.min(), 1)]
    print(i, "fall, worst day at 1x and 2x costs", o)
