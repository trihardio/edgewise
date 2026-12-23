"""Hand-over numbers: returns files, luck checks, sizes, fills, losing-half odds."""
from final import *
z = np.load(D / "final_grid.npz"); G, nm_ = z["G"], [str(x) for x in z["names"]]; r, ch = roll(G, nm_, "sh", 5); rs = {}
def save(nm2, r): pd.DataFrame({"date": days[d0:], "ret": np.round(r[d0:], 7)}).to_csv(ME / f"returns_{nm2}.csv", index=False)
save("filing_drift", r); g2, n2, _ = grid(GR, idle=SPY_); rspy, _ = roll(g2, n2, "sh", 5); save("filing_drift_spy", rspy); full(r, "Filing Drift"); full(rspy, "Filing Drift + SPY")
v = r[d0:].std(); s = SPY_[d0:]; k_ = v / s.std(); tb = tbill()[d0:]; x = k_ * s + (1 - k_) * tb; full(np.r_[np.zeros(d0), x], f"SPY x {k_:.2f} (same volatility)"); v2 = rspy[d0:].std() / s.std(); full(np.r_[np.zeros(d0), v2 * s + (1 - v2) * tb], f"SPY x {v2:.2f} (same vol as +SPY)"); full(np.r_[np.zeros(d0), tb], "T-bills")
print("corr with SPY", np.corrcoef(r[d0:], s)[0, 1].round(2), "with IWM", np.corrcoef(r[d0:], IWM_[d0:])[0, 1].round(2))
k = picks(GR, "50-300m", .99); k = k[yr[np.minimum(a[k], T - 1)] >= 2016]; print("picks > 0.99 2016 on", len(k), "days", len(np.unique(a[k])), "a year", round(len(k) / 11, 1)); k = picks(GR, "50-300m", .97); k = k[yr[np.minimum(a[k], T - 1)] >= 2016]; print("picks > 0.97 2016 on", len(k), "days", len(np.unique(a[k])))
print("fixed versions"); 
for th, n in ((.99, 5), (.99, 10), (.98, 10), (.98, 20), (.97, 30)):
    kk = picks(GR, "50-300m", th); a1, inv, tr = book(kk, GR, 21, n, idle=tbill()); tr = [q for q in tr if q[1] >= d0]; pr(f"50-300m >{th} H21 n{n}", a1, inv, tr, d0)
    if (th, n) == (.98, 20): W = tr
g_ = np.array([q[3] for q in W]); L_ = -g_[g_ <= 0].mean(); print("trades", len(g_), "win", (g_ > 0).mean().round(3), "avg win", g_[g_ > 0].mean().round(3), "avg loss", -L_.round(3), "worst", g_.min().round(2), "best", g_.max().round(2))
op = e2["op"]; kk = picks(GR, "50-300m", .98); kk = kk[(yr[np.minimum(a[kk], T - 1)] >= 2016) & (SRC[j[kk]] == 1)]; print("open of the entry day against its close", np.nanmean(1 / op[kk] - 1).round(4), "(gain if bought at the open instead)")
for st_ in (.15, .25): a1, inv, tr = book(picks(GR, "50-300m", .98), GR, 21, 20, idle=tbill(), stop=st_); pr(f"  with a stop at -{st_}", a1, inv, tr, d0)
rng = np.random.default_rng(7); base = st(book(picks(GR, "50-300m", .98), GR, 21, 20, idle=tbill())[0], d0); ok = np.isfinite(GR); out = []
for q in range(150): f = rng.random(len(a)); f[~ok] = np.nan; out.append(st(book(picks(np.where(f > .98, f, 0), "50-300m", .98), f, 21, 20, idle=tbill())[0], d0)); 
c_ = np.array([o["cagr"] for o in out]); h_ = np.array([o["sh"] for o in out]); print("150 random pickers, same band, cut, slots: CAGR mean", c_.mean().round(1), "95%", np.quantile(c_, .95).round(1), "max", c_.max().round(1), "Sharpe max", h_.max().round(2), "| ours", round(base["cagr"], 1), round(base["sh"], 2))
for lev, rr_ in (("1x", r), ("+SPY", rspy), ("2x", 2 * r - tbill() * 1.0 - .015 / 252)):
    y = rr_[d0:]; B_ = 21; nb = 252 * 5 // B_; i0 = rng.integers(0, len(y) - B_, (4000, nb)); p_ = np.concatenate([y[i0 + q][:, :, None] for q in range(B_)], 2).reshape(4000, -1); e_ = np.cumprod(1 + p_, 1); dd = (e_ / np.maximum.accumulate(e_, 1)).min(1); print(lev, "five years: chance of a fall of half from a peak", (dd < .5).mean().round(4), "median worst fall", (1 - np.median(dd)).round(2), "chance of ending below the start", (e_[:, -1] < 1).mean().round(3)); print("   ", {k: (round(v, 2) if not isinstance(v, dict) else None) for k, v in st(rr_, d0).items()})
m = pd.Series(np.log1p(r[d0:])).groupby(mo[d0:]).sum(); print("months up", (m > 0).mean().round(2), "worst month", (np.exp(m.min()) - 1).round(3))
