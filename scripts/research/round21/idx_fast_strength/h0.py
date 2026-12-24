"""Hourly bars on disk (Yahoo, Dec 2024 to Nov 2026): price known at 15:00 Jakarta (close of the 14:00 bar), at 14:00, and the closing-auction bar, lined up with the panel (adjusted)."""
from fs import *; import glob, re, collections
fs_ = collections.defaultdict(list)
for f in glob.glob(str(ME.parents[3] / "data/cache/IDX-*_1h_*.csv")): fs_[re.search(r"IDX-(.+?)_1h", f).group(1)].append(f)
pos = {s[4:]: j for j, s in enumerate(COLS)}; P14, P15, PC, V15 = (np.full((T, N), np.nan, "float32") for _ in range(4)); hrs = collections.Counter()
for s, f in fs_.items():
    if s not in pos: continue
    x = pd.concat([pd.read_csv(q) for q in sorted(f)]).drop_duplicates("time", keep="last").reset_index(drop=True); x["t"] = pd.to_datetime(x.time, utc=True).dt.tz_convert("Asia/Jakarta"); x["d"] = x.t.dt.tz_localize(None).dt.normalize(); h = x.t.dt.hour; hrs.update(h.tolist()); x = x.sort_values("t").reset_index(drop=True); h = x.t.dt.hour
    for A, k in ((P14, h <= 13), (P15, h <= 14), (PC, h <= 23)):
        g = x[k.loc[x.index]].groupby("d").close.last(); i = IDX.get_indexer(g.index); o = i >= 0; A[i[o], pos[s]] = g.to_numpy()[o]
    g = x[(h <= 14).loc[x.index]].groupby("d").volume.sum(); i = IDX.get_indexer(g.index); o = i >= 0; V15[i[o], pos[s]] = g.to_numpy()[o]
print("bars by Jakarta hour", sorted(hrs.items())); R = np.asarray(m("R")); C = m("C"); U = np.asarray(m("U")); e = PC / R - 1; k = U & np.isfinite(e); print("last hourly price equals the official close %", round(100 * np.mean(np.abs(e[k]) < .002), 1), "stock-days", k.sum())
adj = np.where(np.abs(e) < .02, C / R, np.nan); np.save(D / "p14.npy", (P14 * adj).astype("float32")); np.save(D / "p15.npy", (P15 * adj).astype("float32")); np.save(D / "v15.npy", V15)
for y in (2025, 2026): z = U & (YR == y)[:, None]; print(y, "pool stock-days with a 15:00 price %", round(100 * np.isfinite((P15 * adj)[z]).mean(), 1), "15:00 to close mean %", round(100 * np.nanmean((C / (P15 * adj) - 1)[z]), 3))
