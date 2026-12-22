import pandas as pd, numpy as np
r = pd.read_parquet("data/rv_panel.parquet"); r["yr"] = pd.to_datetime(r.t, unit="s").dt.year
m = r.drop_duplicates("id")
print("outs", m.outs.value_counts().head(4).to_dict()); print("fee", m.feeType.fillna("none").value_counts().to_dict())
print("yes payoff", m.yes.round(2).value_counts().head(5).to_dict()); print("full", m.full.value_counts(dropna=False).to_dict())
x = r[r.p_tr.notna() & r.px_le.notna()]
for c in ("px_le", "px_safe"): print(c, "vs last trade: mean diff", round((x[c] - x.p_tr).mean(), 4), "abs med", round((x[c] - x.p_tr).abs().median(), 4))
d = (m.close - m.end) / 86400; print("close-end days", d.describe(percentiles=[.01, .05, .25, .5, .75, .95, .99]).round(2).to_dict())
for lo, hi in ((-999, -30), (-30, -7), (-7, -1), (-1, 3), (3, 30), (30, 999)):
    z = d[(d > lo) & (d <= hi)]; print(lo, hi, len(z), "YES share", round(m.loc[z.index].yes.mean(), 3))
print("yr thursdays-rows", r.groupby("yr").size().to_dict()); print("dup ids", (m.groupby("id").src.nunique() > 1).sum(), "events in both", (m.groupby("ev").src.nunique() > 1).sum())
