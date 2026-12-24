"""Round 19 panel and raw (unsmoothed) targets of the coin books, saved once as npz. python panel.py"""
from sim import *
sys.path.insert(0, str(RR / "round19/flowbook"))
import core, v2
P = core.Panel(); G = core.Sig(P); raw = 0
for top, wt in v2.UNI.items():
    q_ = 0
    for s in v2.SETS.values():
        S = G(s, top)
        for q in v2.QS: q_ = q_ + core.fifths(P, S, q)
    raw = raw + wt * q_ / len(v2.SETS) / len(v2.QS)
T2 = pd.read_parquet(RR / "round19/flowbook/data/T_v2.parquet").to_numpy(float); mine = sum(w * core.hold(raw, H) for H, w in v2.HOLDS.items()).to_numpy(); print("v2 raw cells rebuilt, max gap", np.abs(mine - T2).max())
TR = pd.read_parquet(RR / "round19/flowbook/data/T_trend.parquet").to_numpy(np.float32)
np.savez(ME / "data/panel.npz", ret=P.ret.fillna(0).to_numpy(np.float32), net=P.net.fillna(0).to_numpy(np.float32), alive=P.o.notna().to_numpy(), cret=P.c.pct_change(fill_method=None).fillna(0).to_numpy(np.float32), cols=np.array([c.split(":")[1] for c in P.cols]), days=P.idx.tz_localize(None).to_numpy(),
         flow_raw=raw.to_numpy(np.float32), trend=TR, vol=P.vol.to_numpy(np.float32), med=P.med.to_numpy(np.float32), rank=P.rank.to_numpy(np.float32), age=P.age.to_numpy(np.float32), side=sides(P.cols), side0=P.side)
print(P.idx[-1], len(P.cols), "memecoins", (sides(P.cols) > .01).sum())
