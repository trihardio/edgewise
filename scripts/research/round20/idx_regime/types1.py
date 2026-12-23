"""What to hold in each regime: weekly returns (close t+1 to close t+6) of kinds of liquid stocks, by fifth of the local score. 2008 on, before costs."""
from dial import *
F, Y, cash, idx = load(); R = rank(feats(F, Y)); sc = R[["br50", "br200", "nhnl", "x200", "y60", "spr200", "idr60", "rv"]].mean(axis=1); q5 = np.ceil(rank(sc) * 5)
m = pd.read_pickle(R19 / "idx52w/data/panel.pkl"); C, Rr, V = m["C"], m["R"], m["V"]; del m
Cf = C.ffill(limit=20).astype("float32"); val = (Rr * V).fillna(0).astype("float32"); v20 = val.rolling(20).mean(); act = C.notna().rolling(20).sum() >= 18; age = C.notna().cumsum(); r = Cf.pct_change(fill_method=None)
liq = act & (v20 >= 1e9) & (Rr.ffill(limit=20) >= 60) & (age >= 260); t = np.arange(0, len(idx) - 7, 5); t = t[idx[t] >= "2008"]
fw = (Cf.shift(-6) / Cf.shift(-1) - 1).iloc[t].clip(-.6, 1.5); L = liq.iloc[t]; vol = r.rolling(60, min_periods=40).std(); mk = r.where(liq).mean(axis=1); 
beta = r.rolling(120, min_periods=80).cov(mk).div(mk.rolling(120).var(), axis=0)
K = {"mom252/vol": (Cf / Cf.shift(250) - 1) / vol, "ret60": Cf / Cf.shift(60) - 1, "ret20": Cf / Cf.shift(20) - 1, "ret5": Cf / Cf.shift(5) - 1, "vol60": vol, "beta": beta, "value": v20, "surge": v20 / val.rolling(120).mean(), "nearhigh": Cf / Cf.rolling(250, min_periods=200).max()}
o = {"all liquid": fw.where(L).mean(axis=1)}
for k, s in K.items():
    p = s.iloc[t].where(L).rank(axis=1, pct=True); o[k + " top"] = fw.where(p > .8).mean(axis=1); o[k + " bottom"] = fw.where(p <= .2).mean(axis=1)
o = pd.DataFrame(o).fillna(0); o.to_parquet(D / "types_weekly.parquet"); g = q5.iloc[t]; e = o.index.year < 2018
T = pd.DataFrame({**{f"q{i}": o[g == i].mean() * 100 for i in range(1, 6)}, "q5 t": o[g == 5].mean() / o[g == 5].std() * (g == 5).sum() ** .5, "q5 08-17": o[(g == 5) & e].mean() * 100, "q5 18-26": o[(g == 5) & ~e].mean() * 100, "q1 08-17": o[(g == 1) & e].mean() * 100, "q1 18-26": o[(g == 1) & ~e].mean() * 100})
print("mean % a week; weeks per fifth", g.value_counts().sort_index().to_dict()); print(T.round(2).to_string())
