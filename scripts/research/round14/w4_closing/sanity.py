"""Step 2: bar sanity of the closing structure (counts and volumes only, no returns). Writes sanity.json."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import core

d = pd.read_parquet(core.WORK / "days.parquet")
U = core.universe(d)
d["inU"] = [(r.date in U.get(r.code, {})) for r in d.itertuples()]
d["year"] = d["date"].dt.year
d["fri"] = d["date"].dt.dayofweek == 4
out = {}
def blk(x):
    r = {"stock_days": len(x), "have_closing_print": float(x.cprint.notna().mean()),
         "have_cont": float(x.last_c.notna().mean())}
    y = x[x.cprint.notna()]
    r["cp_mod_counts"] = {int(k): int(v) for k, v in y.cp_mod.value_counts().head(4).items()}
    r["cp_flat_share"] = float(y.cp_flat.mean())
    z = x[x.last_c.notna()]
    r["last_c_mod_counts"] = {int(k): int(v) for k, v in z.last_c_mod.value_counts().head(4).items()}
    r["last_mod_max_counts"] = {int(k): int(v) for k, v in y.last_mod.value_counts().head(4).items()}
    r["zero_cprint"] = int((y.cprint <= 0).sum()); r["zero_last_c"] = int((z.last_c <= 0).sum())
    r["post_vol_pos_share"] = float((y.v_post > 0).mean())
    r["median_post_over_auc"] = float((y.v_post / y.v_auc.replace(0, np.nan)).median())
    r["pre_vol_median_share_of_day"] = float((y.pre_vol / y.vol.replace(0, np.nan)).median())
    return r
for yr in (2021, 2022, 2023):
    out[f"all_{yr}"] = blk(d[d.year == yr]); out[f"U_{yr}"] = blk(d[(d.year == yr) & d.inU])
out["U_friday"] = blk(d[d.inU & d.fri]); out["U_monthu"] = blk(d[d.inU & ~d.fri])
# date coverage and the last week
out["dates"] = [str(d.date.min().date()), str(d.date.max().date())]
out["last_week_cp_mod"] = {int(k): int(v) for k, v in d[d.date >= "2023-01-02"].cp_mod.value_counts().head(3).items()}
out["median_U_per_day"] = float(d[d.inU].groupby("date").size().median())
json.dump(out, open(core.HERE / "sanity.json", "w"), indent=1)
for k in ("U_2021", "U_2022", "U_2023", "U_friday"):
    r = out[k]
    print(k, r["stock_days"], "cp", round(r["have_closing_print"], 3), "flat", round(r["cp_flat_share"], 3),
          "post>0", round(r["post_vol_pos_share"], 3), "post/auc", round(r["median_post_over_auc"], 3), r["cp_mod_counts"], r["last_c_mod_counts"])
print("median U/day", out["median_U_per_day"], out["dates"], out["last_week_cp_mod"])
