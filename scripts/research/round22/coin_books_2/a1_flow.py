"""Flow Book v2's raw daily targets: parts of K days, held or resized every day. Same signal and same averaging, so the difference is only what happens between renewals."""
from sim import *
Z = np.load(ME / "data/panel.npz", allow_pickle=True); D = pd.DatetimeIndex(Z["days"]); ret, net, al, side = (Z[k].astype(float) if k != "alive" else Z[k] for k in ("ret", "net", "alive", "side"))
sh = lambda W: np.vstack([np.zeros(W.shape[1]), W[:-1]]).astype(float)
if __name__ == "__main__":
    which = sys.argv[1]; a = D.searchsorted(pd.Timestamp("2020-09-01"))
    if which == "flow": W = sh(Z["flow_raw"])
    else: W = sh(Z["trend"])
    W, ret, net, al = W[a:], ret[a:], net[a:], al[a:]; d = D[a:]; R = {}
    for K in (1, 5, 10, 14, 20, 28, 42):
        for lo, so in (("fix", "fix"), ("drift", "drift"), ("drift", "fix"), ("fix", "drift")):
            if K == 1 and (lo, so) != ("fix", "fix"): continue
            x, tn, gr = run(W, ret, net, al, side, K, lo, so); x = pd.Series(x, d)["2021":]; R[K, lo, so] = x
            line(f"{which} K{K} long {lo} short {so}", x, R.get((K, "fix", "fix")) if lo + so != "fixfix" else None, tn[d >= "2021"].mean())
    pd.DataFrame(R).to_parquet(ME / f"data/a1_{which}.parquet")
