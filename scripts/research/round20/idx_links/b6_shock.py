"""Big overnight commodity shocks into the few names with a small tick. Fill at the next Jakarta open, which already shows the gap."""
from ln import *
p = load("2006-01-01", ("O", "Cf", "U", "v20", "tick", "tr", "ara")); idx, pos, U, tk = p["idx"], p["pos"], p["U"], p["tick"]; T = len(idx)
def drv(t):
    d = pd.read_parquet(D / "world" / (t.replace("=", "_") + ".parquet")).set_index("date").adj; d.index = d.index.astype("datetime64[ns]"); return d[d > 0]
d = drv("MTF=F"); r = d.pct_change(); print("coal futures bars by year: unchanged share", (r == 0).groupby(r.index.year).mean().round(2).to_dict(), "days", r.groupby(r.index.year).size().to_dict())
P = {"palm": (("ZL=F", "CPO=F"), "AALI LSIP SIMP TAPG SMAR SSMS DSNG"), "coal": (("MTF=F",), "ITMG PTBA ADRO AADI HRUM INDY BUMI UNTR"), "nickel": (("NICK.L",), "INCO ANTM MBMA NCKL"), "gold": (("GC=F", "GDX"), "ANTM MDKA BRMS PSAB ARCI HRTA"), "oil": (("BZ=F", "CL=F"), "MEDC ENRG ELSA AKRA PGAS"), "copper": (("HG=F",), "MDKA AMMN INCO ANTM TINS")}
F = {h: fwd(p, h) for h in (1, 2, 3, 5, 10)}; X = {h: exc(p, np.clip(F[h], -.5, .6)) for h in F}; n = 0; ev = []
for nm, (ds, fs) in P.items():
    z = 0
    for t in ds: s = np.log(drv(t)); q = s.reindex(s.index.union(idx)).ffill(limit=7).reindex(idx).diff(); z = z + (q / q.rolling(120, min_periods=60).std().shift(1)).fillna(0).to_numpy()
    z = z / len(ds) ** .5; js = [pos[c] for c in fs.split() if c in pos]; low = np.where(U[:, js] & (tk[:, js] < .006), 1., np.nan)                     # a tick under 0.6% of the price
    for lo in (1.5, 2.2, 3.):
        k = np.where(z > lo)[0]; k = k[k < T - 12]; o = []; n += 1
        for h in F: y = np.nanmean(X[h][k][:, js] * low[k], 1); y = y[np.isfinite(y)]; o.append(f"h{h} {100 * y.mean():+.2f}(t{y.mean() / y.std() * len(y) ** .5:+.1f})")
        y3 = pd.Series(np.nanmean(X[3][k][:, js] * low[k], 1), idx.year[k]); a3 = np.nanmean(F[3][k][:, js] * low[k]); c = np.nanmean((.004 + 2 * tk[k][:, js]) * low[k]); print(f"{nm:<7} z>{lo} n{len(y):>4} {' '.join(o)} abs3 {100 * a3:+.2f} cost {100 * c:.2f} | h3 06-15 {100 * y3[y3.index <= 2015].mean():+.2f} 16-26 {100 * y3[y3.index > 2015].mean():+.2f}", flush=True)
log("b6_shock", n, "large overnight commodity moves into low-tick names")
