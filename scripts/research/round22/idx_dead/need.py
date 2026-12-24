"""Which names on the exchange's first 2020 list have no price before 2020 in the old panel, and which of those have a Kaggle daily file."""
import json, pandas as pd, numpy as np
p = pd.read_pickle("scripts/research/round19/idx52w/data/panel.pkl"); C = p["C"]; C.columns = [c[4:] for c in C.columns]; o = pd.read_parquet("scripts/research/round22/idx_dead/data/names.parquet")
pre = C[C.index < "2020-01-01"].notna(); have = set(pre.columns[pre.any()]); jan = o[o["first"] <= "2020-01-10"]; jan = jan[jan.index.str.fullmatch("[A-Z]{4}")]
no = jan[~jan.index.isin(have)]; k = {a[6:-4]: b for a, b in json.load(open("data/cache/kaggle_ihsg/files.json")) if a.startswith("daily/")}
print("listed 10 Jan 2020", len(jan), "with older prices in the panel", len(jan) - len(no), "without", len(no), "of which Kaggle has", sum(c in k for c in no.index))
end = o["last"].max(); fate = np.where(no["last"] < end, "left", np.where(no["lt"] < end - pd.Timedelta(days=90), "frozen", "alive")); print(pd.Series(fate).value_counts().to_dict()); print("no source", [c for c in no.index if c not in k])
print("in panel before 2020 but not on the Jan 2020 list", sorted(have - set(jan.index))[:60]); no.assign(fate=fate, kaggle=[c in k for c in no.index]).to_parquet("scripts/research/round22/idx_dead/data/need.parquet")
n = pre.groupby(pre.index.year).any().sum(axis=1); print("names a year in panel", n.to_dict()); print("MB to fetch", sum(k[c] for c in no.index if c in k) / 1e6)
