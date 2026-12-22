"""Real per-coin fills for cascade buys: equal dollars in every member at the next hour's open, untouched until the exit open, real funding. Saves the value path of each basket."""
import pathlib, sys, numpy as np, pandas as pd
H = pathlib.Path(__file__).parent; P = H.parents[1] / "round16/p2_data"; sys.path.insert(0, str(P)); import panel
R = pd.read_parquet(H / "data/basket_1h.parquet").fillna(0); R["1-100"] = R["1-40"] * .4 + R["41-100"] * .6; t = R.index; hot = np.zeros(len(t), bool)
for k in R:
    e = (1 + R[k]).cumprod()
    for look, th in ((1, -.05), (4, -.07), (12, -.1), (24, -.13)): hot |= (e / e.shift(look) - 1 <= th).values
ev = np.where(hot)[0]; ev = ev[(ev > 30) & (ev + 100 < len(t))]; K = 97; rk = panel.ranks(); rk = rk[(rk.exchange == "binance") & rk.tier.isin(["1-40", "41-100"])]
acc = {q: np.zeros((len(ev), K)) for q in ("1-40", "41-100")}; cnt = {q: np.zeros((len(ev), 1)) for q in acc}; per = t[ev].tz_localize(None).to_period("M").astype("int64").values
for s, g in rk.groupby("symbol"):
    try: b = panel.load(s, "1h")[["open", "close"]].reindex(t)
    except Exception: continue
    o = b.open.values; f = P / f"binance/funding/{s}.parquet"; fu = np.zeros(len(t))
    if f.exists(): z = pd.read_parquet(f).rate; z.index = z.index.floor("h"); z = z.groupby(level=0).sum(); fu = z.reindex(t).fillna(0).values
    cf = np.concatenate([[0], np.cumsum(fu)]); c = pd.Series(o).ffill().values
    for q, gg in g.groupby("tier"):
        w = np.isin(per, pd.PeriodIndex(gg.month.dt.tz_localize(None), freq="M").astype("int64")) & np.isfinite(o[ev + 1]) & np.isfinite(o[ev])
        if not w.any(): continue
        i = ev[w][:, None] + 1 + np.arange(K); i = np.minimum(i, len(t) - 1); path = c[i] / o[ev[w] + 1][:, None] - (cf[np.minimum(i + 1, len(t))] - cf[ev[w] + 2][:, None])       # funding paid from the hour after entry
        acc[q][w] += path; cnt[q][w] += 1
np.savez_compressed(H / "data/casc_paths.npz", ev=ev, **{"p" + q: acc[q] / np.maximum(cnt[q], 1) for q in acc}, **{"n" + q: cnt[q] for q in cnt}); print(len(ev), cnt["1-40"].mean(), cnt["41-100"].mean())
