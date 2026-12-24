"""Miner All: the reviewer's raw targets, smoothed 5 days (live) or held in parts. Costs with memecoins at 1% a side."""
from held import *
Q = np.load(ME / "data/miner.npz", allow_pickle=True); d = pd.DatetimeIndex(Q["days"]); a = d.searchsorted(pd.Timestamp("2021-06-01")); sh = lambda W: np.vstack([np.zeros(W.shape[1]), W[:-1]])[a:].astype(float)
W, ret, net, al, side = sh(Q["P"]), Q["ret"][a:].astype(float), Q["net"][a:].astype(float), Q["alive"][a:], Q["side"]; d = d[a:]; R = {}
def go(nm, W, base=None, band=0., sd=side, k=1.):
    x, tn = acct(W, ret, net, al, sd, band, k); x = pd.Series(x, d)["2022":"2026-12-20"]; R[nm] = x; line(nm, x, R.get(base), tn[d >= "2022"].mean()); return x
if __name__ == "__main__":
    ew = pd.DataFrame(W).ewm(span=5, adjust=False).mean().to_numpy()
    go("live ewm5, own costs", ew, sd=Q["side0"]); go("live ewm5", ew); go("live ewm5 2x", ew, k=2); go("ewm5 band .2%", ew, "live ewm5", band=.002)
    for K in (3, 5, 7, 10, 14, 20, 28):
        B, S = held([(W, K, 1.)], ret, net, al), resized([(W, K, 1.)]); go(f"held {K}", B, "live ewm5"); go(f"resized {K}", S, "live ewm5"); go(f"held {K} band .2%", B, "live ewm5", band=.002); go(f"resized {K} band .2%", S, "live ewm5", band=.002)
        if K in (5, 10): go(f"held {K} 2x", B, "live ewm5 2x", k=2)
    pd.DataFrame(R).to_parquet(ME / "data/a4.parquet")
