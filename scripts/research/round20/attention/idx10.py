"""IDX: is the crowd itself a season? Market-wide attention as the on/off switch for breakouts, against price breadth (br > .5) and no switch. Attention breadth = share of articles whose views are above their
own past (a28 > 0, yoy28 > 0); crowd = total views of all stock articles over 28 days against the 28-day totals of the past year; saham = views of the articles on shares and the exchange itself are not used (too few).
idx10.py [kr]"""
import sys
KR = len(sys.argv) > 1 and sys.argv[1] == "kr"
if KR: sys.argv[1] = "none"; import kr1 as Z; MK, ANN = "kr", 246
import idx3 as M
from idx3 import np, pd, st, show, log
if not KR: MK, ANN = "idx", 245
F, live = (Z.F, Z.live) if KR else (M.F, M.live); V = Z.V if KR else M.V; pos = Z.pos if KR else M.pos; A = Z.A if KR else M.A
pp = np.maximum(pos, 0); br = M.br; tot = V.where(live).sum(axis=1).rolling(28).sum()
G = {"always": np.ones(M.T, bool), "price breadth": br > .5}
for k in ("a28", "yoy28"): b = (F[k].where(live) > 0).sum(axis=1) / F[k].where(live).notna().sum(axis=1).clip(lower=1); b28 = b.rolling(14).mean(); G[f"{k} breadth over its year median"] = (b28 > b28.rolling(364, min_periods=182).median()).to_numpy()[pp]
G["crowd over year median"] = (tot > tot.rolling(364, min_periods=182).median()).to_numpy()[pp]; G["crowd rising 28d"] = (tot > tot.shift(28)).to_numpy()[pp]
G["price or crowd"] = G["price breadth"] | G["crowd over year median"]; G["price and crowd"] = G["price breadth"] & G["crowd over year median"]
q = M.EV; BK = [(ev, ex, H, at) for ev in ("new250", "new50", "bigup") for ex, H in (("ma20", 0), ("ma50", 0), ("time", 21)) for at in ("a3", "yoy28")]
for n, g in G.items():
    X = pd.DataFrame({f"{ev} {ex}{H or ''} {at}": M.sim(M.EV[ev] & (A[at] > .8), A[at], H, 10, ex, reg=g) for ev, ex, H, at in BK})["2017-07":]; [log(f"{MK}_regime_att", f"{n} {k}", X[k], ANN) for k in X]
    s = [st(X[k], ANN) for k in X]; print(f"{n:32} on {g[M.idx >= '2017-07-01'].mean():.2f} | median of 18: sr {np.median([a['sr'] for a in s]):5.2f} cagr {np.median([a['cagr'] for a in s]):5.1f} dd {np.median([a['dd'] for a in s]):4.0f} | mean book " + " ".join(f"{k}{v:+.0f}" for k, v in ((1 + X.mean(axis=1)).groupby(X.index.year % 100).prod().sub(1) * 100).items()), flush=True)
