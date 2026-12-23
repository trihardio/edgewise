"""Ownership features by month (2010-2026), as cross-section ranks among tradable stocks, with the next 20 and 60 sessions' returns. Yahoo prices before 2020, exchange prices after."""
import numpy as np, pandas as pd, panel, panel_long, lib, ksig
KS = ["LINST","LMF","LIS","LPF","LID","LCP","LSC","LFD","LIB","LOT","F","FMF","FIB","FPF","FCP","FID","FSC","FIS","FOT","INST","RET","CP","SC","hhi"]
def era(m, W, mv, lo, hi):
    days = m["C"].index; C = m["C"]; X = {}; u = (m["val20"] >= mv) & m["traded"] & (m["close"] >= 60)
    dates = ksig.at(W["F"], days).index; dates = dates[(dates >= lo) & (dates < hi)]; at = lambda w: ksig.at(w, days).reindex(index=dates, columns=C.columns); U = u.reindex(dates)
    rk = lambda s: s.where(U).rank(axis=1, pct=True) - .5
    for k in KS:
        X[f"{k}.lvl"] = rk(at(W[k]))
        for n in (1, 3, 6, 12): X[f"{k}.{n}"] = rk(at(W[k] - W[k].shift(n)))
    for n in (20, 60, 120, 240): X[f"mom{n}"] = rk((C / C.shift(n) - 1).reindex(dates))
    X["vol60"] = rk(C.pct_change(fill_method=None).rolling(60).std().reindex(dates)); X["val"] = rk(m["val20"].reindex(dates)); X["hi250"] = rk((C / C.rolling(250, min_periods=120).max()).reindex(dates)); X["issue"] = rk(-at(np.log(W["num"] / W["num"].shift(12))).abs())
    for k in (20, 60): f = lib.fwd(m, k).reindex(dates).where(U); X[f"y{k}"] = f; X[f"x{k}"] = f.clip(-.9, 3).sub(f.clip(-.9, 3).mean(axis=1), axis=0)
    d = pd.concat({k: v.stack() for k, v in X.items()}, axis=1); d.index.names = ["date", "code"]; return d[d["mom120"].notna()].astype("float32")
if __name__ == "__main__":
    W = ksig.frac(); old = panel_long.load(); a = era(old, W, 2e9, "2010-01-01", "2020-01-03"); del old; m = panel.load(["O","C","close","traded","lock_up","val20"]); b = era(m, W, 5e9, "2020-07-01", "2027"); d = pd.concat([a, b]); d.to_parquet(panel.D / "feat.parquet"); print(d.shape, d.groupby(d.index.get_level_values(0).year).size().to_dict())
