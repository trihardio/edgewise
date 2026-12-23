"""Weekly peer matrices from the correlation of 4-hour residual returns over the last 60 days. peers.npz: W[week, N, K] peer ids and their correlations."""
from core import *
K = 15; e = L("e"); x = e.reshape(N, T//4, 4).sum(2); del e  # NaN if any hour is missing
wk = np.arange(0, ND, 7); U = uni(150); I = np.full((len(wk), N, K), -1, np.int16); R = np.zeros((len(wk), N, K), np.float32)
for j, d in enumerate(wk):
    if d < 60: continue
    m = np.flatnonzero(U[:, d]); a = x[m, (d-60)*6:d*6]; ok = np.isfinite(a).mean(1) > .6; m, a = m[ok], a[ok]
    if len(m) < 25: continue
    s = np.nanstd(a, 1, keepdims=True); a = np.clip(np.nan_to_num(a)/np.maximum(s, 1e-9), -4, 4); c = np.corrcoef(a); np.fill_diagonal(c, -9)
    p = np.argsort(-c, 1)[:, :K]; I[j, m] = m[p]; R[j, m] = np.take_along_axis(c, p, 1)
np.savez(D/"peers.npz", I=I, R=R)
print("mean corr of the top 1,5,15 peers by year"); y = DYR[wk]
for yy in range(2020, 2027): q = R[y == yy]; q = q[q[:, :, 0] != 0]; print(yy, q[:, 0].mean().round(2), q[:, 4].mean().round(2), q[:, 14].mean().round(2), len(q))
for d in ("2021-09-06", "2024-03-04", "2026-06-01"):
    j = np.searchsorted(days[wk], pd.Timestamp(d, tz="UTC"))
    for s in ("SANDUSDT", "ARBUSDT", "WIFUSDT", "FETUSDT", "UNIUSDT"):
        i = np.flatnonzero(SYM == s)
        if len(i) and I[j, i[0], 0] >= 0: print(d, s, [f"{SYM[k][:-4]} {c:.2f}" for k, c in zip(I[j, i[0], :5], R[j, i[0], :5])])
