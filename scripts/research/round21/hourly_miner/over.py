"""over.py fastdir: a slow book with and without the fast score. target = slow + kappa x fast, trades only outside the band, so the fast score decides the hour (and part of the size) of trades. Same band choices for both.
Bases: miner = round 20's Miner All targets (8 bags, 5-day smoothing, coins of my hourly panel); flow = 7-day taker share less 3-day funding, top against bottom fifth of the top 100, held 10 days (a stand-in for round 17's Flow Book)."""
from acct import *
fd = sys.argv[1:]; A20 = ME.parents[1] / "round20/alpha_miner/data"; KAP, BD, EV = (0, .25, .5, 1., 2.), (.002, .004, .007, .012), (1, 8); did = pd.DatetimeIndex(np.load(A20 / "crypto/idx.npy")); did = did.tz_localize(None) if did.tz else did; cols = pd.read_csv(A20 / "crypto/cols.csv").iloc[:, 0].str.split(":").str[-1].tolist(); bags = sorted(A20.glob("bag_all_*.npy"))
def base(c, name):
    if name == "flow": P = Meta(); k = {n: i for i, n in enumerate(P.names)}; return shape(c, c.books([([(0, k["Ktk"], 0), (O["RANK"], 0, 0), (0, k["Kfu"], 0), (O["RANK"], 0, 0), (O["SUB"], 0, 0)], 3, 0, 240)], np.ones((1, 1)), 1)[0])
    M = sum(np.load(f, mmap_mode="r")[:len(did)] for f in bags) / len(bags); M = pd.DataFrame(M, did[:len(M)], cols).ewm(span=5, adjust=False).mean()
    M = M.reindex(columns=c.cols).fillna(0); M.index = M.index + pd.Timedelta(hours=23); return shape(c, M.reindex(c.idx, method="ffill").fillna(0).to_numpy(np.float32), 0)   # the target of day d is known at 24:00 and trades from the next open
def fast(c, null=0):
    F = sum(np.load(D / d / f"{c.Y}.npy").astype(np.float32) for d in fd)
    if null:
        g = np.random.default_rng(null)
        for t0 in range(0, c.T, 2184): m = np.nonzero(c.u[:, t0:t0 + 2184].any(1))[0]; F[t0:t0 + 2184][:, m] = F[t0:t0 + 2184][:, g.permutation(m)]
        F = F * c.u.T
    return shape(c, F)
if __name__ == "__main__":
    V, TU = {}, {}
    for Y in range(2021, 2027):
        c = Chunk(Y); F = fast(c)
        for nm in ("miner", "flow"):
            if nm == "miner" and Y < 2022: continue
            B = base(c, nm)
            for ka in KAP:
                W = np.ascontiguousarray(B + ka * F, np.float32); W = shape(c, W)
                for b in BD:
                    for ev in EV:
                        for k in (1, 2): x, tu = sim(c, W, b, 1, ev, k=k); V.setdefault((nm, ka, b, ev, k), []).append(x); TU.setdefault((nm, ka, b, ev, k), []).append(tu)
        N0 = [shape(c, base(c, "flow") + .5 * fast(c, s)) for s in range(1, 6)]
        for s, W in enumerate(N0): V.setdefault(("flow", f"rnd{s}", .007, 8, 1), []).append(sim(c, W, .007, 1, 8)[0])
    V = pd.DataFrame({" ".join(map(str, g)): pd.concat(x) for g, x in V.items()}); V.to_parquet(D / f"over_{'_'.join(fd)}.parquet")
    for nm in ("miner", "flow"):
        print(nm, "kappa x band, Sharpe / cagr / fall / turnover at 1x cost, 2022 on")
        for ka in KAP: print(f"  k{ka:<5}", "  ".join(f"b{b} ev{ev}: {(s := stat(V[f'{nm} {ka} {b} {ev} 1']['2022':]))['sr']:.2f} {s['cagr']:.0f}% {s['dd']:.0f}% t{np.mean(TU[(nm, ka, b, ev, 1)][-5:]):.2f}" for b in BD for ev in EV))
        for ka in KAP:
            c1 = [x for x in V if x.startswith(f"{nm} {ka} ") and x.endswith(" 1")]; y = V[c1]["2022":].mean(axis=1); log("overlay " + "_".join(fd), f"{nm} kappa {ka} mean of 8 bands", y); log("overlay " + "_".join(fd), f"{nm} kappa {ka} mean of 8 bands 2x cost", V[[x[:-1] + "2" for x in c1]]["2022":].mean(axis=1))
    print("random fast score on flow, kappa .5, band .007:", [round(stat(V[f"flow rnd{s} 0.007 8 1"]["2022":])["sr"], 2) for s in range(5)], "real", round(stat(V["flow 0.5 0.007 8 1"]["2022":])["sr"], 2))
