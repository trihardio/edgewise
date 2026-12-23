"""Fade of 15-minute spikes with an order m hourly volatilities away: day-clustered means after costs by breadth, exit time and year."""
from core import *
E_ = pd.read_parquet(D/"events15.parquet"); P = np.load(D/"paths15.npy", mmap_mode="r"); k = (~E_.meme).to_numpy(); E_ = E_[k].reset_index(drop=True); P = P[k]; y = YR[E_.t//4]
def pnl(E, P, m, j, sd):
    """Return on notional at the fill, exit at the open of bar j+1 after the fill bar."""
    f = 1-sd*m*E.v.to_numpy(); return sd*(P[:, j, 0]/f-1)-.0002-COST[E.i]*P[:, j, 0]/f-sd*0*f
def m_(x, t): g = pd.Series(x).groupby(np.asarray(t)//96).mean(); return f"{x.mean()*1e4:5.0f}/{g.mean()*1e4:4.0f}({g.mean()/g.std()*len(g)**.5:4.1f},{len(g)})"
if __name__ == "__main__":
    for sd in (-1, 1):
        for m in (3.5, 5, 7, 10):
            f = ((E_.sd == sd) & (E_.move*E_.v >= m*E_.v+.001)).to_numpy()
            for lab, nn in (("n1", E_.n == 1), ("n2-5", (E_.n > 1) & (E_.n <= 5)), ("n6+", E_.n > 5)):
                a = f & nn.to_numpy(); 
                if a.sum() < 60: continue
                e, p = E_[a], P[a]; x = {j: pnl(e, p, m, j, sd) for j in (0, 3, 15, 95)}; print("sell" if sd < 0 else "buy", m, lab, a.sum(), " ".join(f"{(j+1)*15}m {m_(x[j], e.t)}" for j in x), "| 1h", " ".join(f"{str(q)[2:]}:{x[3][y[a] == q].mean()*1e4:.0f}" for q in range(2020, 2027) if (y[a] == q).any()))
