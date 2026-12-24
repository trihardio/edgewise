"""Which scores rank coins? Daily rank correlation of each score with the net return after it, by year, and the best tenth minus the worst tenth."""
import sys

from lib import *

F = np.load(H / "data/fwd.npz")
N = ["flow", "floww", "tk", "oi", "ls", "carry", "fund7", "lean", "leanb", "pick", "up30", "pmean", "mlb", "has_ls", "vol30", "ban_b", "ban_u"]
S = scores("rank", "mqv", "age", *N)
U = (S["rank"] <= 200) & (S["mqv"] >= 2e6) & (S["age"] >= 30)
S["fund7"] = -S["fund7"]
S["lowvol"] = -S.pop("vol30")
c = daily("close")
cd = pd.DataFrame(c)
S["mom30"] = cd.pct_change(30, fill_method=None).to_numpy("float32")
S["mom7"] = cd.pct_change(7, fill_method=None).to_numpy("float32")
S["mom1"] = cd.pct_change(1, fill_method=None).to_numpy("float32")
S["hi20"] = (cd / cd.rolling(20).max()).to_numpy("float32")
yr = days.year.to_numpy()
rows = []
for h in (1, 7, 14):
    y = np.where(U, F[f"ret{h}"] - F[f"fund{h}"], np.nan)
    y = y - np.nanmean(y, 1, keepdims=True)
    for k in [n for n in S if n not in ("rank", "mqv", "age")]:
        ok = np.isfinite(y) & np.isfinite(S[k]) & U
        a, b = pct(S[k], ok), pct(y, ok)
        n = ok.sum(1)
        a0, b0 = a - np.nanmean(a, 1, keepdims=True), b - np.nanmean(b, 1, keepdims=True)
        with np.errstate(all="ignore"):
            ic = np.nansum(a0 * b0, 1) / np.sqrt(np.nansum(a0 ** 2, 1) * np.nansum(b0 ** 2, 1))
            top = np.nanmean(np.where(a > .9, y, np.nan), 1) - np.nanmean(np.where(a <= .1, y, np.nan), 1)
        ic[n < 20] = np.nan
        top[n < 20] = np.nan
        m, t, _ = nw(ic, h)
        q, qt, nn = nw(top, h)
        rows.append(dict(h=h, score=k, ic=100 * m, t=t, top_bot=100 * q, t2=qt, days=nn, **{str(v): round(100 * float(np.nanmean(ic[yr == v])), 1) for v in range(2021, 2027)}))
pd.set_option("display.width", 200)
print(pd.DataFrame(rows).round(2).to_string(index=False))
