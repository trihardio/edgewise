"""Hourly opens and funding of all perps, 2021-05 to 2026-11, day x hour x coin: data/px24.npy, data/fu24.npy (funding stamped in that hour), data/px24_meta.npz."""
from acc import *
S = ME.parents[1] / "round16/p2_data/binance"; Z = np.load(ME.parents[1] / "round22/coin_books_2/data/panel.npz", allow_pickle=True); cols = [str(c) for c in Z["cols"]]
V = np.load(ME.parents[1] / "round22/review_coin_books_2/data/panel.npz"); extra = [str(c) for c in V["coins"] if str(c) not in cols]; print("coins only in the lean panel", extra); cols += extra
d = pd.date_range("2021-05-01", "2026-12-01"); T = len(d); P = np.full((T, 24, len(cols)), np.nan, np.float32); F = np.zeros((T, 24, len(cols)), np.float32); miss = []
for j, c in enumerate(cols):
    f = S / f"1h/{c}.parquet"
    if f.exists():
        x = pd.read_parquet(f, columns=["open"]); i = x.index.tz_localize(None) if getattr(x.index, "tz", None) is not None else x.index; k = d.get_indexer(i.floor("D")); ok = k >= 0; P[k[ok], i.hour[ok], j] = x.open.to_numpy()[ok]
    elif c in extra or True:
        miss.append(c)
        if c in list(V["coins"]):
            i = pd.DatetimeIndex(V["grid"]); k = d.get_indexer(i.floor("D")); ok = k >= 0; P[k[ok], i.hour[ok], j] = V["O"][ok, list(V["coins"]).index(c)]
    f = S / f"funding/{c}.parquet"
    if f.exists():
        x = pd.read_parquet(f); r = x[[q for q in x.columns if "rate" in q.lower()][0]].astype(float)
        i = pd.DatetimeIndex(x.index if isinstance(x.index, pd.DatetimeIndex) else pd.to_datetime(x[[q for q in x.columns if "time" in q.lower()][0]], unit=None if not np.issubdtype(x[[q for q in x.columns if "time" in q.lower()][0]].dtype, np.integer) else "ms")); i = i.tz_localize(None) if i.tz is not None else i; i = i.round("h"); k = d.get_indexer(i.floor("D")); ok = k >= 0; np.add.at(F, (k[ok], i.hour[ok].to_numpy(), j), r.to_numpy()[ok])
print("no 1h file", len(miss), miss[:30]); np.save(ME / "data/px24.npy", P); np.save(ME / "data/fu24.npy", F); np.savez(ME / "data/px24_meta.npz", d=d.to_numpy(), cols=np.array(cols)); print(P.shape, np.isfinite(P).mean(), "coins a year", {y: int(np.isfinite(P[d.year == y]).any((0, 1)).sum()) for y in range(2021, 2027)}, "coins with funding", int((F != 0).any((0, 1)).sum()))
