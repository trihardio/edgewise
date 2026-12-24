"""More facts, same rules as feat.py: night and day halves of past returns, same calendar month in earlier years, strength of the industry and strength against it, a fresh dip inside a rising stock, weekly pattern. -> data/feat2.npz"""
import duckdb
from sim import *
O19 = D.parents[2] / "round19/us_factory/data"; G = {}; X = np.cumsum(np.log1p(R), 0); lag = lambda a, n: np.r_[np.full((n,) + a.shape[1:], np.nan), a[:-n]]; rs = lambda a, n, m=None: pd.DataFrame(a).rolling(n, min_periods=m or int(.7 * n)).sum().values
O = z["O"].astype("f8"); O[(O <= .5) | (O >= 2)] = np.nan; day = -np.log(O); night = np.log1p(R) - day; flat = pd.DataFrame(np.where(np.abs(day) < 1e-9, 1., np.where(np.isfinite(day), 0., np.nan))); print("opens that copy the close, by year", {int(y): round(float(np.nanmean(np.where(M, flat.values, np.nan)[yr == y])), 3) for y in range(2010, 2027)})
for n in (21, 126, 252): G[f"night{n}"] = rs(night, n); G[f"day{n}"] = rs(day, n)
G["tug126"] = G["night126"] - G["day126"]
mo = days.astype("datetime64[M]").astype(int); LX = np.vstack([np.zeros(K), X]); s = []
for y in (1, 2, 3, 4, 5):          # the 21 sessions that followed this date in earlier years (252 sessions a year)
    a = np.full((T, K), np.nan); i = np.arange(252 * y, T); a[i] = LX[i - 252 * y + 22] - LX[i - 252 * y + 1]; s.append(np.where(np.abs(a) > 0, a, np.nan))
G["season"] = np.nanmean(s[:3], 0); G["season5"] = np.nanmean(s, 0); G["season1"] = s[0]
c = duckdb.connect(); ck = np.load(O19 / "meta.npz")["ciks"].astype(str); w = pd.DataFrame({"cik": [ck[j] for j in z["j"] if j >= 0], "n": [i for i, j in enumerate(z["j"]) if j >= 0]}); c.register("w", w); sic = c.execute(f"select n, mode(sic) s from '{O19}/idx/*.parquet' i join w on i.cik=w.cik group by 1").df().set_index("n").s; sic = np.array([int(sic.get(i) or 0) for i in range(K)])
sic[[i for i, n in enumerate(NAME) if n in ("ASML", "NXPI")]] = 3674; sic[[i for i, n in enumerate(NAME) if n in ("BIDU", "JD", "NTES", "TCOM", "SHOP", "CTRP")]] = 7370
grp = np.select([np.isin(sic, (3674, 3559, 3570, 3571, 3572, 3576, 3577, 3827, 3825, 3661, 3663, 3669, 3672)), (sic >= 7370) & (sic <= 7379), np.isin(sic, (2833, 2834, 2835, 2836, 8731, 3841, 3842, 3843, 3845, 3844, 8071)), ((sic >= 4800) & (sic < 4900)) | ((sic >= 7800) & (sic < 7950)), ((sic >= 5200) & (sic < 6000)) | (sic == 5000)], [1, 2, 3, 4, 5], 0); print("industries (0 other, 1 chips and hardware, 2 software and internet, 3 health, 4 media and telecom, 5 shops)", np.bincount(grp).tolist())
for n in (21, 126, 252):
    r = X - lag(X, n); gm = np.full((T, K), np.nan)
    for g in range(6): m = M & (grp == g); gm[:, grp == g] = np.nanmean(np.where(m, r, np.nan), 1)[:, None]
    G[f"ind{n}"] = gm; G[f"rel{n}"] = r - gm
G["dip"] = -(X - lag(X, 5)) / (VOL * 5 ** .5) * (F("ma200") > 0); G["accel"] = F("r63") - F("r126") / 2; G["range"] = F("lo252") / (F("lo252") - F("hi252")); G["dd3y"] = X - pd.DataFrame(X).rolling(756, min_periods=126).max().values
P = z["P"].astype("f8"); G["lprice"] = np.log(pd.DataFrame(P).ffill().values); G["capshare"] = F("lmc") - lag(F("lmc"), 252)
np.savez(D / "feat2.npz", names=np.array(list(G)), grp=grp, **{k: v.astype("f4") for k, v in G.items()}); print(len(G), "facts")
