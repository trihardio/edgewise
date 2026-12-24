"""Every account version tried, in one file."""
import pandas as pd
from pathlib import Path
P = Path(__file__).resolve().parent; o = []
for f, k in (("changes.csv", "name fc fu"), ("menus.csv", "name fc fu"), ("leverage.csv", "name fc fu"), ("moonshot.csv", "name caps fc fu"), ("weights.csv", "weights fc"), ("voltarget.csv", "crypto most_scaled_up"), ("old_new.csv", "account version"), ("rolling_menus.csv", "account k by pool")):
    d = pd.read_csv(P / f); o.append(pd.DataFrame(dict(step=f[:-4], version=[" | ".join(f"{c} {r[c]}" for c in k.split()) for _, r in d.iterrows()], tested=d.yr, sharpe=d.sr, fall=d.dd, planned=d.get("plan"), bad_fall=d.get("bad"))))
d = pd.read_csv(P / "add_one.csv")
for f in ("1x", "2x"): o.append(pd.DataFrame(dict(step="add_one", version=d.when + " | " + d.book + f" | crypto {f}", tested=d[f"yr@{f}"], fall=d[f"dd@{f}"], planned=d[f"plan@{f}"], bad_fall=d[f"bad@{f}"])))
t = pd.concat(o); t.to_csv(P / "trials.csv", index=False); print(len(t), t.groupby("step").size().to_dict())
