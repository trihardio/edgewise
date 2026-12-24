"""The worst 5% of 8-K sessions: what is left after the borrow fee? Loss-free ends (a short gains nothing from an unexplained last print). Fee = round 20's calibrated model (fitted to IBKR's list of 23 Dec 2026)"""
from book22 import *
e = pd.read_parquet(W / "k8_tab.parquet"); z = np.load(W / f"ml_{sys.argv[1]}.npz"); e["hs"] = z["hs"]; FE = np.load(UT / "fee3.npy", mmap_mode="r"); e["fee"] = [FE[a, b] for a, b in zip(e.k, e.j)]; print("fee known", np.isfinite(e.fee).mean().round(2), e.fee.quantile([.1, .5, .9, .99]).round(3).tolist())
for lo, hi in ((4e7, 3e8), (3e8, 1e9)):
    for c0, c1 in ((0, .02), (.02, .05), (.05, .1), (.1, .2)):
        for f0, f1 in ((0, .03), (.03, .1), (.1, .3), (.3, 9)):
            u = e[(z["all_mix"] >= c0) & (z["all_mix"] < c1) & (e.mc >= lo) & (e.mc < hi) & (e.p0 >= 2) & (e.fee >= f0) & (e.fee < f1)]
            if len(u) < 60: continue
            a = [cm(u[f"z{h}"], u.k) for h in (21, 42, 63)]; fd = 100 * u.fee.mean() * 63 / 252; print(f"{hi/1e6:.0f}m {c0}-{c1} fee {f0}-{f1} n{len(u):5d} stocks {u.j.nunique():4d}", " ".join("%d:%.1f(%.1f)" % (h, 100 * x[0], x[1]) for h, x in zip((21, 42, 63), a)), "med63 %.1f" % (100 * u.z63.median()), "fee63 %.1f hs %.2f" % (fd, 100 * u.hs.mean()), "worst1%% %.0f" % (100 * u.z63.quantile(.99)))
