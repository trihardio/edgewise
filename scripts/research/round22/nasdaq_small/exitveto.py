"""Sell what we hold when a warning filing arrives (next close): on Overlooked Results and on Filing Drift's simple form. Against random early exits of the same number."""
from final import *
e, r = tables(); fl = pd.read_parquet(W / "flags.parquet"); k8 = pd.read_parquet(W / "k8_tab.parquet", columns=["j", "k"]); rk = np.load(W / "ml_a.npz")["all_mix"]; from ph import hits
z = np.load(W / "fd.npz"); fd = pd.DataFrame({"j": z["j"], "ent": z["a"].astype(int) + 1, "io": z["opn"], "hs": z["hs"], "mc": z["mc"], "p": z["px"], "sc": z["g"]}); ov = np.array([float(O[min(k, T - 1), j]) for k, j in zip(fd.ent, fd.j)]); fd["io"] = fd.io & np.isfinite(ov) & (ov > .3); fd = fd[(fd.sc > .98) & (fd.mc >= 5e7) & (fd.mc < 3e8) & (fd.hs < .015) & (fd.p >= 2) & (fd.ent < T - 1)]
rd = hits("regdirect"); V = {"offering forms (S-1, S-3, 424B)": fl[fl.t.isin(["fS-1", "fS-3", "f424B5", "f424B3", "f424B4"])], "late report, listing notice, share sale": fl[fl.t.isin(["fNT 10-K", "fNT 10-Q", "i3.01", "i3.02", "i4.02", "p_cequity", "p_prefund"])], "registered direct": rd, "filing score worst 10%": k8[rk < .1], "filing score worst 20%": k8[rk < .2]}
u = events(e, r, (3e8, .05, .7, 42, 20, 1e9))
for nm, ev, H in (("Overlooked Results", u, 42), ("Filing Drift simple", fd, 21)):
    b, i, t = book(ev, H, 20, d0=d1); line(nm, b, i); R_ = np.random.default_rng(3)
    for n, q in V.items():
        s = set(zip(q.j.astype(int), q.k.astype(int))); x, i2, t2 = book(ev, H, 20, d0=d1, veto=lambda j, k: (j, k) in s); d = (x - b)[a6:]; early = ((t2.t1 - t2.t0) < H - 1).sum(); line(f"  sell on: {n}", x, i2); print("     early exits %d, gain a year %.1f, t %.1f, hedged %.1f%% sharpe %.2f" % (early, 25200 * d.mean(), d.mean() / d.std() * len(d) ** .5, st(hedged(x, i2))["cagr"], st(hedged(x, i2))["sh"]), flush=True)
