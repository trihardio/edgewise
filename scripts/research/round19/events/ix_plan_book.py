import pandas as pd, numpy as np, ix, itertools
from ix_ann_map import x
m = ix.load(); q = x[x["T"].str.contains("rencana penyampaian laporan keuangan")].sort_values("t"); q = q[~(q.groupby("code").t.diff() < pd.Timedelta("90D"))]; D = m["C"].index
print("market equal weight liquid:", ix.stat(m["mkt"][m["mkt"].index >= "2023-08"]))
rows = []
for hold, slots, delay, trail in itertools.product((40, 60, 90, 120), (20, 40), (0, 5), (None, .25)):
    r, t = ix.book(m, q, hold, slots, delay=delay, trail=trail); s = ix.stat(r); rows.append(dict(hold=hold, slots=slots, delay=delay, trail=trail, n=len(t), win=round((t.ret > 0).mean() * 100), avg=round(t.ret.mean() * 100, 1), **{k: v for k, v in s.items() if k != "years"}, **{str(a): float(b) for a, b in s["years"].items()}))
print(pd.DataFrame(rows).to_csv(index=False, sep=" "))
