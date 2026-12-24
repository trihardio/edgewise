import pickle; from lib import *
m = pd.read_pickle(RS / "round19/idx52w/data/panel.pkl"); R, D = m["R"], m["D"].fillna(0); tr = R.notna() & (m["V"] > 0); last = tr.iloc[::-1].idxmax(); a = tr["2020":].any()
dead = [c for c in R if a[c] and last[c] < pd.Timestamp("2026-06-30")]; pay = [c for c in dead if (D[c] > 0).any()]
print("traded since 2020:", int(a.sum()), "stopped before July 2026:", len(dead), "of them with any dividend on file:", len(pay), pay[:12]); alive = [c for c in R if a[c] and c not in dead]; print("alive with a dividend on file", sum((D[c] > 0).any() for c in alive), "of", len(alive))
liq = (R * m["V"]).where(tr, 0).rolling(60).mean(); top = set()
for q in pd.date_range("2020-03-31", "2026-09-30", freq="QE"): top |= set(liq.loc[:q].iloc[-1].nlargest(150).index)
print("ever in the 150 most traded:", len(top), "since dead:", [c for c in top if c in dead], "of them payers:", [c for c in top if c in pay])
p = pickle.load(open(ME / "data/picks.pkl", "rb")); used = {c for b in p.values() for k, w in b.items() if k >= "2020" for c in w}; print("picked since 2020", len(used), "dead among them", [c for c in used if c in dead]); early = {c for b in p.values() for k, w in b.items() if k < "2020" for c in w}; print("picked before 2020", len(early), "dead", [c for c in early if c in dead])
print("max event yields", (D / R.ffill().shift(1)).stack().nlargest(8).round(2).to_dict())
