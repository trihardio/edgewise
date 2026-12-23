"""High-concentration notices (IDX and KSEI, from April 2026): what the named stocks did after."""
import glob, sys, numpy as np, pandas as pd, panel
sys.path.insert(0, str(panel.R19)); import ix
m = panel.load(); x = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(str(panel.R19 / "data/idx_ann/*.parquet")))]).drop_duplicates("Id2"); x["t"] = pd.to_datetime(x.TglPengumuman); q = x[x.JudulPengumuman.str.lower().str.contains("terkonsentrasi tinggi")].copy()
q["c2"] = q.JudulPengumuman.str.extract(r"\(([A-Z]{4})\)")[0]; q["c1"] = q.code.str.strip(); print(len(q), q.c1.str[:20].value_counts().head(5).to_dict(), q.c2.notna().sum()); print(q[q.c2.isna()][["t", "c1", "JudulPengumuman", "PerihalPengumuman"]].head(6).to_string(max_colwidth=90))
q["code"] = q.c2.where(q.c2.notna(), q.c1.where(q.c1.str.len() == 4)); q = q[q.code.notna()].sort_values("t").drop_duplicates("code"); print("stocks", len(q), "dates", q.t.dt.date.nunique(), q.t.dt.to_period("M").value_counts().sort_index().to_dict())
s = ix.study(m, q[["code", "t"]], ks=(1, 5, 20, 40, 60, 100), minval=0); ix.show("concentration all", s, ks=(1, 5, 20, 40, 60, 100)); f = s[s.fill]; print(f.assign(mon=f.t.dt.to_period("M")).groupby("mon")[["pre20", "gap", "r5", "m5", "r20", "m20", "r60", "m60"]].mean().mul(100).round(1).to_string()); print(f.groupby("mon" if "mon" in f else f.t.dt.to_period("M")).size().to_dict())
