"""What does a coin do after each kind of Binance notice? Entry at the first full hour after release; move against the average coin; costs and funding shown apart."""
from notice_ev import *
T0 = pd.Timestamp("2019-12-01", tz="UTC"); op = np.load(S / "open.npy", mmap_mode="r"); fu = np.load(S / "fund.npy", mmap_mode="r"); NH = op.shape[1]; H = (1, 4, 12, 24, 72, 168, 336)
def market():
    f = D / "mkt.npy"
    if f.exists(): return np.load(f)
    s = np.zeros(NH); n = np.zeros(NH)
    for i in range(len(op)):
        x = np.log(np.asarray(op[i], np.float64)); r = np.clip(np.diff(x, prepend=np.nan), -.3, .3); g = np.isfinite(r); s[g] += r[g]; n[g] += 1
    m = np.cumsum(s / np.maximum(n, 1)); np.save(f, m); return m
def panel(e):
    M = market(); hr = ((e.ms / 1000 - T0.timestamp()) / 3600); e = e.assign(h=np.ceil(hr + 1 / 60).astype(int)); e = e[(e.h > 200) & (e.h < NH - 340)].sort_values(["i", "h"]).reset_index(drop=True); A = np.full((len(e), len(H)), np.nan); P = np.full((len(e), 3), np.nan); F = A.copy()
    for i, g in e.groupby("i"):
        x = np.log(np.asarray(op[i], np.float64)); f = np.nancumsum(np.asarray(fu[i], np.float64)); q = g.h.values; ok = np.isfinite(x[q]); lx = pd.Series(x).ffill(limit=336).values
        for k, b in enumerate(H): A[g.index, k] = np.where(ok, lx[q + b] - x[q], np.nan) - (M[q + b] - M[q]) * 1.; F[g.index, k] = f[q + b] - f[q]
        for k, b in enumerate((24, 72, 168)): P[g.index, k] = np.where(ok, x[q] - lx[q - b], np.nan) - (M[q] - M[q - b])
    for k, b in enumerate(H): e[f"r{b}"] = np.exp(A[:, k].clip(-2, 1.5)) - 1; e[f"f{b}"] = F[:, k]
    for k, b in enumerate((24, 72, 168)): e[f"p{b}"] = P[:, k]
    e["day"] = e.h // 24; e["cost"] = 2 * (C.fee + C.slip).values[e.i]; e["cls"] = C.cls.values[e.i]; return e[e.r1.notna()]
def line(x, tag):
    g = x.groupby("day")[[f"r{b}" for b in H] + ["p24", "p168"]].mean(); t = g.mean() / g.std() * len(g) ** .5
    print(f"{tag:14s} n {len(x):4d} d {len(g):4d} pre24 {100*g.p24.mean():+.1f} " + " ".join(f"{b}h {100*g[f'r{b}'].mean():+.1f}({t[f'r{b}']:+.1f})" for b in H) + f" | med168 {100*x.r168.median():+.1f}")
if __name__ == "__main__":
    e = panel(pd.read_parquet(D / "notice_ev.parquet")); e.to_parquet(D / "notice_pan.parquet"); print("excess over the average coin, %, t by day")
    for k, g in e.groupby("tag"):
        if len(g) >= 25: line(g, k)
