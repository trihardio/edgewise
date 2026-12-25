"""Can a small account hold the Commodity Mix? Whole contracts at today's sizes, their own commission and half a tick to a real spread; and China Ranks with only the goods opened to foreigners.
Contract sizes and the list of opened Chinese goods are from memory of the exchanges' specifications, not fetched today."""
from base import *
from nocurve import avg, CURVE
import cn_chain as CC
w, B, r, cost = pd.read_pickle(PC / "data/west3.pkl"); q = avg({g: b.astype(float) for g, b in B.items() if g not in CURVE}, r, cost); ideal = run(q, r, cost, 1)
fr = pd.read_parquet(RS / "round19/macro/data/x_front.parquet"); last = {c: float(fr[c].dropna().iloc[-1]) for c in fr}; print({k: round(v, 3) for k, v in last.items()}, str(fr.index[-1])[:10])
# units per contract in the front's own price unit (cents where the exchange quotes cents), half spread in $, commission 0.85 $ small, 2.40 $ full size
S = dict(CRUDE_W=(100, .5, .85), HEATOIL=(4200, 4, .85), GASOILINE=(4200, 4, .85), GAS_US=(1000, 1, .85), GOLD=(1, .25, .85), SILVER=(1000, 5, .85), PLAT=(50, 10, 2.4), COPPER=(2500, 1.25, .85), CORN=(5, 1.25, .85), WHEAT=(5, 1.25, .85), SOYBEAN=(5, 1.25, .85), SOYMEAL=(10, 1, .85), SOYOIL=(60, .6, .85),
         REDWHEAT=(50, 6.25, 2.4), OATIES=(50, 25, 2.4), RICE=(2000, 10, 2.4), COFFEE=(375, 20, 2.4), COCOA=(10, 10, 2.4), COTTON2=(500, 5, 2.4), SUGAR11=(1120, 5.6, 2.4), LIVECOW=(400, 5, 2.4), LEANHOG=(400, 5, 2.4), FEEDCOW=(500, 12.5, 2.4), PALLAD=(100, 100, 2.4))
N = pd.Series({c: S[c][0] * last[c] for c in S if c in last}); fee = pd.Series({c: S[c][1] + S[c][2] for c in N.index}); print("dollars in one contract today", N.round(-2).astype(int).to_dict()); m = pd.read_csv(RS / "round19/macro/data/meta.csv").set_index("i")
def whole(K):
    """Contracts held for a book of K dollars, positions sized on K all the time; a contract is traded only when the wish is 0.6 or more away from what is held."""
    want = (q[N.index] * K / N).to_numpy(); have = np.zeros_like(want); cur = np.zeros(want.shape[1])
    for t in range(len(want)): x = np.nan_to_num(want[t]); cur = np.where(np.abs(x - cur) >= .6, np.round(x), cur); have[t] = cur
    h = pd.DataFrame(have, q.index, N.index); p = h.shift(2).fillna(0); g = lambda k: ((p * N * r[N.index].fillna(0)).sum(axis=1) - k * (p.diff().abs().fillna(0) * fee).sum(axis=1) - k * (p.abs() * fee * 2 * m.ryr[N.index] / 252).sum(axis=1)) / K
    return g(1), g(2), p
a = ideal["2005":]; print(f"ideal, fractions: 2005 on {sr(a):.2f}, 2018 on {sr(a['2018':]):.2f}, since Apr 2024 {sr(a['2024-04':]):.2f}")
for K in (20e3, 40e3, 100e3, 250e3, 500e3, 1e6):
    y, y2, p = whole(K); x = y["2005":]; print(f"book of ${K:9,.0f}: 2005 on {sr(x):5.2f} (2x costs {sr(y2['2005':]):5.2f}), 2018 on {sr(x['2018':]):5.2f}, since Apr 2024 {sr(x['2024-04':]):5.2f}, a year {stat(x)['cagr']}, fall {stat(x)['dd']}, correlation with ideal {x.corr(a):.2f}, goods held on an average day {(p['2018':] != 0).sum(axis=1).mean():.1f}, gross {float((p.abs() * N).sum(axis=1)['2018':].mean() / K):.2f}")
    y.rename("ret").to_frame().assign(x2=y2).to_parquet(H / f"data/micro_{int(K/1000)}k.parquet")
z = Z.cn_panel(); W = pd.read_pickle(PC / "data/cn_chain.pkl")["all", "best third"][0]; op = [c for c in "SC LU NR I P A M Y TA RM OI PK".split() if c in W]; full = live(Z.cn_run(W, z, 1)); print("China all products", stat(full))
for nm, k in (("only the 12 goods open to foreigners", op), ("everything else", [c for c in W if c not in op])):
    v = CC.cn_scale(W[k].reindex(columns=W.columns).fillna(0), z); y = live(Z.cn_run(v, z, 1)); print("China", nm, {a_: float(b_) for a_, b_ in stat(y).items()}, "2x", round(sr(Z.cn_run(v, z, 2)[y.index[0]:]), 2), yearly(y))
