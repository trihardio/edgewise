"""US feature cube, each known at the close of day t. feats(Z) -> dict name -> float32 (day, sym)."""
from us_lib import *
def feats(Z):
    O, H, L, C, DV = (Z[k] for k in ("O", "H", "L", "C", "DV")); U = Z["U"]; lC = lag(C); r = C / lC - 1; O = np.where(np.isfinite(O), O, lC)
    mk = np.nanmean(np.where(U, r, np.nan), 1); xr = np.nan_to_num(mk)[:, None].astype("float32") * np.ones_like(C); f = {}
    beta = (roll(r * xr, 250, "mean", 120) - roll(r, 250, "mean", 120) * roll(xr, 250, "mean", 120)) / roll(xr, 250, "var", 120); e = r - np.clip(beta, 0, 3) * xr; f["beta"] = beta
    es = roll(e, 60, "std"); f["evol"] = es; dv = roll(DV, 20, "mean"); rv = DV / lag(dv); f["rvol"] = np.log(rv + .01); f["size"] = np.log(dv + 1)
    f["e1"] = e / es; f["e1xlowvol"] = f["e1"] * (rv < 1.3)
    ce = np.cumsum(np.nan_to_num(e), 0, dtype="float64"); S = lambda n: (ce - lag(ce, n)).astype("float32")
    f["e5"], f["e20"] = S(5) / es, S(20) / es
    f["emom"] = (lag(ce, 21) - lag(ce, 252)).astype("float32") / es; f["emom6"] = (lag(ce, 21) - lag(ce, 126)).astype("float32") / es; f["mom"] = lag(C, 21) / lag(C, 252) - 1
    f["hi52"] = C / roll(C, 250, "max"); f["ma200"] = C / roll(C, 200, "mean") - 1; f["max20"] = roll(r, 20, "max"); f["pos"] = (C - L) / np.where(H > L, H - L, np.nan)
    on, inn = O / lC - 1, C / O - 1; f["on20"], f["in20"] = roll(on, 20, "mean"), roll(inn, 20, "mean"); f["on120"], f["in120"] = roll(on, 120, "mean"), roll(inn, 120, "mean")
    # the last big news day in the past 60 sessions: size of its residual move, sign kept, and its age
    ev = (rv > 2.5) & (np.abs(e) > 2 * es); last = np.full(C.shape[1], np.nan, "float32"); age = np.full(C.shape[1], 99., "float32"); N, A = np.empty_like(C), np.empty_like(C)
    for t in range(len(C)): age += 1; k = ev[t]; last[k] = e[t, k] / es[t, k]; age[k] = 0; N[t] = np.where(age <= 60, last, 0); A[t] = np.minimum(age, 61)
    f["news"], f["news_age"] = N, A
    f["seas"] = np.nanmean([lag(C, 252 * q - 21) / lag(C, 252 * q) - 1 for q in (1, 2, 3)], 0).astype("float32")   # same calendar month in past years
    f["skew"] = roll(e, 60, "skew"); f["dvol"] = roll(r, 10, "std") / roll(r, 120, "std"); f["illiq"] = roll(np.abs(r) / (DV / 1e9 + 1e-6), 60, "mean")
    return {k: v.astype("float32") for k, v in f.items()}
def setup():
    Z = load(); Z["U"] = (Z["sp500"] | Z["sp400"] | Z["sp600"] | Z["ndx"]) & (Z["raw"] > 5); Z["big"] = Z["U"] & (Z["sp500"] | Z["ndx"]); Z["dt"] = pd.DatetimeIndex(Z["day"]); return Z
def fwd(Z, h, U=None):
    """open of t+1 to close of t+h; a stock that stops trading is held at its last price"""
    C = pd.DataFrame(Z["C"]).ffill(limit=250).to_numpy("float32"); O = np.where(np.isfinite(Z["O"]), Z["O"], C); f = np.full_like(C, np.nan); f[:-h] = C[h:] / O[1:len(C) - h + 1] - 1; return f
