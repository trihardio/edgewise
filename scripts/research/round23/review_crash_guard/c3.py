"""Does the lab hold the Flow Book that runs? Scale over time, returns against the book's own file, and the money needed on 41 crash days and with the 10 October 2025 prices on every day's book."""
import sys; sys.path.insert(0, "scripts/research/round23/review_crash_guard"); from lib import *
import glob
un, fl, le, k, cols = weights(); k22 = k["2022":"2026-11-30"]; print("scale by year mean / 95% / max", {y: (round(float(a.mean()), 2), round(float(a.quantile(.95)), 2), round(float(a.max()), 2)) for y, a in k22.groupby(k22.index.year)}, "| 10 Oct 2025", round(float(k["2025-10-10"]), 2))
S0 = pd.read_parquet(B + "round23/review_costs_crypto/data/flow_scaled.parquet").reindex(columns=cols).fillna(0); a = S0["2022":"2023"]; raw = un.mul(k, axis=0).loc[a.index]; print("my scaled weights against the other reviewer's, 2022-23 gross", round(float(a.abs().sum(axis=1).mean()), 3), round(float(raw.abs().sum(axis=1).mean()), 3))
o = px("open", cols); ret = (o.shift(-1) / o - 1).fillna(0); f = pd.read_parquet(B + "round21/review_portfolio/Rc.parquet", columns=["flowc"]).flowc.dropna()
for n, W in (("raw (lab)", un), ("scaled", fl)): x = (W * ret.reindex(W.index).fillna(0)).sum(axis=1)["2022":"2026-10-31"]; y = f.reindex(x.index); print(f"flowc, book's own returns, against {n}: corr {x.corr(y):.3f} sd {x.std()*365**.5:.3f} vs {y.std()*365**.5:.3f}, slope {np.polyfit(x, y.fillna(0), 1)[0]:.2f}")
N = dict(lab=UF * un + UL * le, live=UF * fl + UL * le); A2 = {n: (UF * z.abs().sum(axis=1) + UL * le.abs().sum(axis=1)) for n, z in (("lab", un), ("live", fl))}
for n in N: g = N[n].abs().sum(axis=1)["2024-07":"2026-11"]; print(n, "netted positions per crypto dollar at 1x by year", g.groupby(g.index.year).mean().round(2).to_dict(), "max", round(float(g.max()), 2), "| netted / added", (g / A2[n].reindex(g.index)).groupby(g.index.year).mean().round(3).to_dict())
def read(w, A):
    ok = np.isfinite(A[:, :, 3]).sum(0) > 60; A, w = A[:, ok], w[ok]; c = pd.DataFrame(A[:, :, 3]).ffill(); o = pd.DataFrame(A[:, :, 0]).bfill().iloc[0]; c = c.fillna(o).to_numpy(); o = o.to_numpy(); lo, hi = (np.where(np.isfinite(A[:, :, i]), A[:, :, i], c) / o - 1 for i in (2, 1)); c = c / o - 1; p, s = np.maximum(w, 0), np.minimum(w, 0)
    Lo, Sc, Lc, Sh = lo @ p, c @ s, c @ p, hi @ s; gone = -min((Sc + np.minimum.accumulate(Lo[::-1])[::-1]).min(), 0); return dict(worst=-(lo.min(0).clip(max=0) @ p + hi.max(0).clip(min=0) @ s), gone=gone, path=-min((Lo + Sh).min(), 0), close=(Lc + Sc)[-1], g=np.abs(w).sum())
R = {}
for q in sorted(glob.glob(B + "round23/crash_guard/data/m1/*_klines.npz")):
    d = q.split("/")[-1][:10]; z = np.load(q); nm = [str(x) for x in z["names"]]; A = z["A"].astype(float); R[d] = {f"{n}_{a}": b for n in N for a, b in read(N[n].loc[pd.Timestamp(d)].reindex(nm).fillna(0).to_numpy(), A).items()}
R = pd.DataFrame(R).T; need = pd.DataFrame({f"{n}_{a}": 200 * (R[f"{n}_{a}"] + .03 * R[f"{n}_g"]) for n in N for a in ("path", "gone", "worst")}); need["g_live"] = R.live_g; need["scale"] = k.reindex(pd.DatetimeIndex(need.index)).to_numpy(); need.to_csv(OUT + "need_2x.csv", float_format="%.2f")
print(len(R), "crash days. Money needed at 2x, % of crypto money (loss + 3% of positions), the 10 biggest by the book that runs\n", need.sort_values("live_gone").tail(10).round(1).to_string()); e = need[need.index < "2024-10-01"]; print("biggest before October 2024:", e.max().round(1).to_dict()); print("after:", need[need.index >= "2024-10-01"].max().round(1).to_dict())
z = np.load(B + "round23/crash_guard/data/m1/2025-10-10_klines.npz"); nm = [str(x) for x in z["names"]]; A = z["A"].astype(float); T = pd.date_range("2024-01-01", "2026-11-30"); o = {}
for t in T:
    for n in N: w = N[n].loc[t]; v = w.reindex(nm).fillna(0).to_numpy(); r = read(v, A); u = r["g"] / max(w.abs().sum(), 1e-9); o[(t, n)] = (r["worst"], r["gone"], w.abs().sum(), u)
o = pd.DataFrame(o, index=["worst", "gone", "g", "priced"]).T; o.index.names = ["day", "book"]; o = o.reset_index(); o.to_csv(OUT + "data/shock_any_day.csv", index=False)
for a, b in (("2025-07-01", "2026-01-30"), ("2024-01-01", "2026-11-30")):
    for n in N: x = o[(o.book == n) & (o.day >= a) & (o.day <= b)]; m = 2 * (x.gone + .03 * x.g); print(a, b, n, len(x), "days | 1x worst at once mean/max", (100 * x.worst).mean().round(1), (100 * x.worst).max().round(1), "| shorts gone mean/max", (100 * x.gone).mean().round(1), (100 * x.gone).max().round(1), "| days on which 2x needs over 50%:", int((m > .5).sum()), "| priced", x.priced.mean().round(3))
