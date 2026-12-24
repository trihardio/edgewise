"""dead.csv: every company that left the exchange since 2020, or that is listed but has not traded for 60 sessions; with the last price and what is known about the end."""
import numpy as np, pandas as pd, pathlib
D = pathlib.Path("scripts/research/round22/idx_dead/data"); o = pd.read_parquet(D / "names.parquet"); o = o[o.index.str.fullmatch("[A-Z]{4}")]; x = pd.read_parquet(D / "official.parquet", columns=["date", "code", "volume", "close"]); S = np.sort(x.date.unique()); end = S[-1]
nm = pd.read_parquet("data/cache/brief/idx_official.parquet", columns=["code", "name", "date"]).sort_values("date").drop_duplicates("code", keep="last").set_index("code").name
idle = pd.Series(len(S) - 1 - np.searchsorted(S, o["lt"].fillna(pd.Timestamp("2019-12-30")).to_numpy()), o.index); left = o["last"] < end; k = o[left | (idle >= 60)].copy(); k["status"] = np.where(left[k.index], "left the exchange", "suspended, still listed")
v = x[x.volume > 0].sort_values("date"); lp = v.groupby("code").close.last(); hi = v.groupby("code").close.max(); k["last_price"] = lp.reindex(k.index); k["fall_from_top_since_2020_pct"] = (100 * (lp / hi - 1)).round(0).reindex(k.index); k["name"] = nm.reindex(k.index)
BUY = {"TURI": "taken private", "RMBA": "taken private", "MASA": "taken private", "MFIN": "taken private", "CNTX": "taken private", "CNTB": "taken private", "FREN": "merged into EXCL", "SCBD": "taken private"}; k["end"] = [BUY.get(c, "struck off" if s[0] == "l" else "") for c, s in zip(k.index, k.status)]
k = k.rename(columns={"lt": "last_trade", "last": "last_listed"}).sort_values("last_trade")[["name", "status", "end", "last_trade", "last_listed", "last_price", "fall_from_top_since_2020_pct"]]; k.to_csv(D.parent / "dead.csv")
print(k.status.value_counts().to_dict(), "by year of last trade", k.last_trade.dt.year.value_counts(dropna=False).sort_index().to_dict()); z = k[k.last_trade >= "2020-01-01"]; print("last price at 50 or lower", int((z.last_price <= 50).sum()), "of", len(z), "| 60 or more", int((z.last_price >= 60).sum()))
# suspensions of 60 sessions or more that ended: what the first price after them was worth
T = x.pivot(index="date", columns="code", values="volume").gt(0); C = x.pivot(index="date", columns="code", values="close"); P = x.pivot(index="date", columns="code", values="close") if False else None; r = []
for c in T.columns:
    t = np.flatnonzero(T[c].to_numpy()); g = np.diff(t); 
    for i in np.flatnonzero(g > 60): a, b = t[i], t[i + 1]; b20 = min(b + 20, len(S) - 1); r.append((c, S[a], S[b], g[i], C[c].iat[a], C[c].iat[b], C[c].iat[b20]))
r = pd.DataFrame(r, columns="code stop back sessions before first after20".split()); r["ret"] = r["first"] / r.before - 1; r["ret20"] = r.after20 / r.before - 1; r = r[r.before >= 60]; r.to_csv(D.parent / "reopened.csv", index=False)
print("reopened after 60+ sessions, price 60+", len(r), "first price", r.ret.describe().round(2).to_dict(), "| 20 sessions later mean", round(r.ret20.mean(), 2), "median", round(r.ret20.median(), 2))
