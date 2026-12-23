"""Rolling proof of the net: 384 versions, each year the version with the best Sharpe on earlier years only is traded in the next year."""
from lad import *
import itertools
if __name__ == "__main__":
    base = {}; low = {}; n_ = {}
    for m, H, top, tp, nm in itertools.product((5, 7, 10, 14, 20), (4, 16, 48, 95), (20, 40, 100), (None, .8), (1, 6)):
        d, l, r = net2(m, H, 1, nm, top=top, tp=tp); base[(m, H, top, tp, nm)] = d.astype(np.float32); low[(m, H, top, tp, nm)] = l.reshape(-1, 96).min(1).astype(np.float32); n_[(m, H, top, tp, nm)] = len(r)
    sets = [(5,), (7,), (10,), (14,), (5, 10), (7, 14), (5, 7, 10, 14), (7, 10, 14, 20)]; V, Lw = {}, {}
    for ms in sets:
        for H, top, tp, nm in itertools.product((4, 16, 48, 95), (20, 40, 100), (None, .8), (1, 6)):
            k = f"{'/'.join(map(str, ms))}|H{H/4:.0f}|top{top}|tp{tp}|nmin{nm}"; V[k] = sum(base[(m, H, top, tp, nm)] for m in ms)/len(ms); Lw[k] = sum(low[(m, H, top, tp, nm)] for m in ms)/len(ms)
    V = pd.DataFrame(V); V.to_parquet(D/"net_versions.parquet"); pd.DataFrame(Lw).to_parquet(D/"net_lows.parquet"); log([("netgrid", k, "", *[round(float(a), 3) for a in st(V[k].to_numpy()[60:])], "", yrs(V[k].to_numpy())) for k in V])
