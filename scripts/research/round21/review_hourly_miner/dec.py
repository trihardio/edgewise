"""December 1-21, 2026 on reviewer's account: lab targets of 2026, raw December bars and funding. Then a small coins / biggest weights check."""
from attack2 import *
RS = ME.parents[1]; X = RS / "round19/ml_crypto/data"; h = pd.read_parquet(X / "dec_h.parquet"); f = pd.read_parquet(X / "dec_f.parquet"); print(list(h.columns), h.index.names, h.index.get_level_values(1).min(), h.index.get_level_values(1).max(), h.index.get_level_values(0).nunique())
LD = ME.parent / "hourly_miner/data"; c = json.load(open(LD / "c2026/meta.json"))["cols"]; id_ = pd.DatetimeIndex(np.load(LD / "c2026/idx.npy")).tz_localize("UTC"); hx = pd.date_range("2026-01-01", "2026-12-21 23:00", freq="h", tz="UTC"); x = 0
for b in SIX: m = np.load(LD / b / "2026.npy", mmap_mode="r")[0].astype(np.float32) / 100; g = pd.Series(np.abs(m).sum(1)).replace(0, np.nan).rolling(720, min_periods=24).mean().to_numpy(); x = x + np.nan_to_num(m / g[:, None])
W = x / pd.Series(np.abs(x).sum(1)).replace(0, np.nan).rolling(720, min_periods=24).mean().to_numpy()[:, None]; q = id_.get_indexer(hx - pd.Timedelta("1h")); tg = np.nan_to_num(np.ascontiguousarray(W[q][::4], np.float32)); t1 = int(np.searchsorted(ix, hx[0])); n0 = T - t1; TT = len(hx); n = len(c)
R = np.zeros((n, TT), np.float32); F = np.zeros((n, TT), np.float32); O = np.full((n, TT), np.nan, np.float32); dx = hx[n0:]; have = set(h.index.get_level_values(0)); hf = set(f.index.get_level_values(0)); a, b, o_ = np.load(D / "Rh.npy", mmap_mode="r"), np.load(D / "Fh.npy", mmap_mode="r"), np.load(D / "O.npy", mmap_mode="r"); nodec = []
for i, s in enumerate(c):
    p = pos[s]; R[i, :n0] = a[p, t1:]; F[i, :n0] = b[p, t1:]; O[i, :n0] = o_[p, t1:]
    if s not in have: nodec.append(s); continue
    y = h.loc[s]; y = y[~y.index.duplicated()].reindex(dx); op, cl = y.open.to_numpy(float), y.close.ffill().to_numpy(float); nx = np.r_[op[1:], np.nan]; nx = np.where(np.isfinite(nx), nx, cl); R[i, n0:] = np.nan_to_num(nx / np.where(np.isfinite(op), op, np.r_[np.nan, cl[:-1]]) - 1); O[i, n0:] = op
    if np.isfinite(op[0]) and np.isfinite(O[i, n0 - 1]): R[i, n0 - 1] = op[0] / O[i, n0 - 1] - 1
    if s in hf: z = f.loc[s]; z = z[z.columns[0]] if "f" not in z else z.f; k = dx.get_indexer(z.index.round("h")); F[i, n0:][k[k >= 0]] = z.to_numpy()[k >= 0]
cc = np.array([pos[s] for s in c]); ct = np.ascontiguousarray(cst[cc]); print("listed without December bars", len(nodec))
def run(tg, band=.006, edge=1, mult=1.):
    r, tu, gr = np.zeros(TT), np.zeros(TT), np.zeros(TT); tg = np.ascontiguousarray(tg, np.float32); L.acct(P(tg), len(tg), n, TT, P(R), P(F), P(O), P(ct), ctypes.c_float(band), edge, 0, 0, ctypes.c_float(mult), P(r), P(tu), P(gr), None); return pd.Series((1 + r).reshape(-1, 24).prod(1) - 1, hx[::24])
d = run(tg); dd = d["2026-12-01":]; print("2026 to Nov", round(100 * ((1 + d[:"2026-11-30"]).prod() - 1), 1), "December 1-21 (spot facts missing)", round(100 * ((1 + dd).prod() - 1), 2), "days", len(dd), "z", round(dd.sum() / (d[:"2026-11-30"].std() * len(dd) ** .5), 2))
r3 = d.rolling(21).sum().dropna(); print("share of 21-day stretches in 2026 as bad or worse", round(float((r3[:"2026-11-30"] <= dd.sum()).mean()), 3)); dd.rename("ret").rename_axis("date").to_csv(D / "december.csv")
zp = np.load(D / "lab_six_past.npy"); print("largest |target| ever", np.abs(zp[H("2022-01-01") // 4:]).max().round(3), "99.9%", np.quantile(np.abs(zp[H("2022-01-01") // 4:][zp[H("2022-01-01") // 4:] != 0]), .999).round(3)); show("no coin above 5%", jit(np.clip(zp, -.05, .05), 6)[1])
