"""Overlooked Results (reviewer's repaired table, rank t6.sc) as lots for the account: one return column an event, exit day for 21, 42 and 63 sessions -> data/or.npz. Check: the 72 versions rebuilt as pots equal the reviewer's invested books."""
import numpy as np, pandas as pd; from pathlib import Path
H = Path(__file__).resolve().parent; RV = H.parents[1] / "round22/review_nasdaq_small/data"; Q = np.load(RV / "paths_b.npz"); dy = np.load(RV / "paths.npz")["days"].astype("datetime64[D]"); PL, PH = Q["L"], Q["has"]; days = np.load(H / "data/acct.npz")["days"].astype("datetime64[D]"); T = len(days); mp = np.searchsorted(days, dy); inn = (mp < T) & (days[np.minimum(mp, T - 1)] == dy)
print("calendar of the review", dy[[0, -1]], len(dy), "ours", days[[0, -1]], T, "days of theirs we lack", int((~inn).sum()), dy[~inn][:5]); t = pd.read_parquet(RV / "t6.parquet"); t = t[(t.cap < 3e8) & (t.jump > np.log(1.05)) & (t.sc > .5) & (t.e1 >= 0)].reset_index(drop=True); print(len(t), t.kind.value_counts().to_dict())
R = np.zeros((T, len(t)), "f4"); X = np.zeros((len(t), 3), "i4"); TT = len(dy)
for i, e in enumerate(t.itertuples()):
    L, hs, K, a = PL[e.row], PH[e.row], int(e.k), int(e.e1); last = int(e.last)
    for u, h in enumerate((21, 42, 63)):
        s = a + h
        while s < TT and not (s > last or hs[min(s - K, len(L) - 1)] or s >= a + h + 10): s += 1
        X[i, u] = min(min(s, last + 1), TT)
    end = X[i, 2]; s = np.arange(a + 1, min(end + 1, TT)); lv = np.exp(L[np.minimum(s - K, len(L) - 1)] - L[np.minimum(s - 1 - K, len(L) - 1)]) - 1; ok = inn[s]; R[mp[s[ok]], i] = lv[ok]
    if e.unex and last + 1 < TT and end > last: R[mp[last + 1], i] = -.5
mx = lambda x: np.where(x >= TT, T + 99, mp[np.minimum(x, TT - 1)])
np.savez(H / "data/or.npz", R=np.nan_to_num(R), i=mp[t.e1.values], x=mx(X), hc=t.s.values + .0005, sc=t.sc.values, cap=t.cap.values, jump=t.jump.values, j=t.j.values, dead=(t.kind == "sec").values)
