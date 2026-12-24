"""What each coin book would lose if every coin sat at its worst price of 10 October 2025 at once (longs at the low, shorts at the high), from the reviewers' own weights. Same reading as rounds 20 and 21."""
from mix22 import *
O = RS / "round17/data"; o, h, l = (pd.read_parquet(O / f"{k}.parquet") for k in ("open", "high", "low")); t = pd.Timestamp("2025-10-10", tz=o.index.tz); key = {c.split(":")[-1]: c for c in o.columns if c.lower().startswith("binance")}; rows = {}
def go(name, w):
    w = w[w.abs() > 1e-6]; k = [key.get(c) for c in w.index]; ok = np.array([x is not None and np.isfinite(o.loc[t, x]) for x in k]); kk = [x for x, y in zip(k, ok) if y]; v = w[ok].to_numpy(); up, dn = ((q.loc[t, kk] / o.loc[t, kk] - 1).to_numpy(float) for q in (h, l))
    x = -(np.where(v > 0, v * dn, 0).sum() - np.where(v < 0, -v * up, 0).sum()); g = np.abs(v).sum(); rows[name] = dict(gross=float(w.abs().sum()), priced=g, net=float(w.sum()), lost=round(x * float(w.abs().sum()) / g, 3)); print(name, rows[name])
B = R22 / "review_coin_books_2/data"; z = np.load(B / "panel.npz"); d, c = pd.DatetimeIndex(z["days"]), [str(x) for x in z["coins"]]; w = np.load(B / "w.npz"); i = d.get_loc(pd.Timestamp("2025-10-10")); L = w["B"].astype(float), w["G"], w["O"]
def ban(W, bad): a = W.clip(0); k = np.where(bad, 0, a); s = k.sum(); return k * min(a.sum() / s, 2) + W.clip(max=0)
for n, x in (("lean_old", w["BG"][i]), ("leanokx2", w["Gx"][i]), ("lean_two", (w["BG"][i].astype(float) + w["Gx"][i]) / 2), ("lean_all", (L[0][i] + L[1][i] + L[2][i]) / 3), ("crowdf", np.load(B / "w_crowd.npy")[i])): go(n, pd.Series(ban(np.asarray(x, float), w["bad"][i]), c))
G2 = R22 / "review_crypto_new/data"; q = np.load(G2 / "panel.npz", allow_pickle=True); go("gate", pd.Series(np.load(G2 / "W_strict.npy", mmap_mode="r")[list(q["idx"]).index("2025-10-10")].astype(float), [str(x) for x in q["cols"]]))
T = pd.read_parquet(R22 / "review_picks_coins/data/trades.parquet", columns=["i", "sym", "side", "wt", "b", "y"]); i0 = T.i[T.y == 2025].min() + (t.tz_localize(None) - pd.Timestamp("2025-01-01")).days          # row of 10 October 2025
T = T[(T.i > i0 - 7) & (T.i <= i0)]; go("pickbook", (T.side * T.wt).groupby(T.sym).sum() / T.b.nunique())          # every pick of the last seven days counted as still open: too harsh, some had hit a stop or target
pd.DataFrame(rows).T.rename_axis("book").to_csv(P / "data/crash.csv")
